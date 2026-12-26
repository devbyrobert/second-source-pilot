"""Replay exact user messages by HTTPS. Only the local tests use HTTP."""
import argparse, csv, http.client, json, os, sys, time
import paired
from pathlib import Path
from decimal import Decimal, InvalidOperation
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED

ROOT=Path(__file__).resolve().parents[1]
PROVIDERS={
    'openai':('api.openai.com','/v1/responses','OPENAI_API_KEY'),
    'anthropic':('api.anthropic.com','/v1/messages','ANTHROPIC_API_KEY')
}
MILLION=Decimal(1000000)

def money(s):
    try:v=Decimal(s)
    except InvalidOperation:raise argparse.ArgumentTypeError('Expected a dollar amount.')
    if not v.is_finite() or v<0:raise argparse.ArgumentTypeError('Use a finite nonnegative price.')
    return v

def options(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider',required=True,choices=PROVIDERS)
    p.add_argument('--model',required=True)
    p.add_argument('--arms',required=True,help='Comma-separated arm names, such as BR,W,CR')
    p.add_argument('--cases',help='Comma-separated case IDs. Default is every available case in each arm.')
    p.add_argument('--draws',type=int,default=1)
    p.add_argument('--jobs',type=int,choices=range(1,9),default=1)
    p.add_argument('--reasoning',choices=('low','medium','high','xhigh','max'),help='OpenAI reasoning effort')
    p.add_argument('--max-tokens',type=int,default=1024)
    for k in ('input','output','cached','write'):
        p.add_argument('--'+k+'-price',type=money,required=k in ('input','output'),
                       help='Dollars per million '+k+' tokens')
    p.add_argument('--dollars',type=money,required=True,help='Total dollar budget for this run')
    p.add_argument('--out',type=Path,required=True,help='New JSON Lines file')
    o=p.parse_args(argv)
    if o.reasoning and o.provider!='openai':p.error('Reasoning effort here requires OpenAI.')
    if min(o.draws,o.max_tokens,o.dollars)<=0:p.error('Draws, tokens and budget must be positive.')
    if o.cached_price is None:o.cached_price=o.input_price
    if o.write_price is None:o.write_price=o.input_price
    if o.input_price+o.output_price==0:p.error('Specify the actual prices for this model.')
    return o

def tasks(o):
    arms=list(dict.fromkeys(o.arms.upper().replace(' ','').split(',')))
    chosen=set(o.cases.upper().replace(' ','').split(',')) if o.cases else None
    work={}
    with (ROOT/'runs.tsv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            if r['model']!='gpt-6.3-astra' or r['arm'] not in arms:continue
            if chosen and r['case'] not in chosen:continue
            k=r['case'],r['arm']
            if k in work:raise ValueError('Duplicate prompt')
            work[k]=json.loads(r['prompt'])
    for arm in paired.ARMS:
        if arm not in arms:continue
        stamp,items=paired.seal(arm)
        if time.time()<stamp:raise ValueError('Clock precedes prompt seal')
        for q in items:
            if chosen and q['case'] not in chosen:continue
            k=q['case'],arm
            if k in work:raise ValueError('Duplicate prompt')
            work[k]=q['prompt']
    if set(arms)!={a for c,a in work} or chosen and chosen!={c for c,a in work}:
        raise ValueError('Unknown or unavailable case or arm')
    for draw in range(1,o.draws+1):
        for (case,arm),prompt in sorted(work.items(),key=lambda x:(x[0][0],arms.index(x[0][1]))):
            yield dict(provider=o.provider,model=o.model,case=case,arm=arm,draw=draw,prompt=prompt,reasoning=o.reasoning,max_tokens=o.max_tokens)

def payload(o,prompt):
    if o.provider=='openai':
        obj=dict(model=o.model,input=prompt,store=False,max_output_tokens=o.max_tokens)
        if o.reasoning:obj['reasoning']={'effort':o.reasoning}
    else:
        obj=dict(model=o.model,messages=[{'role':'user','content':prompt}],max_tokens=o.max_tokens)
    return json.dumps(obj,ensure_ascii=False).encode()

def reserve(o,prompt):
    # Allow one input token per payload byte plus overhead. Settle from actual usage.
    input_bound=len(payload(o,prompt))+256
    return (max(o.input_price,o.write_price,o.cached_price)*input_bound+o.output_price*o.max_tokens)/MILLION

def account(o,usage):
    def tokens(value):
        if type(value)!=int or value<0:raise ValueError('Invalid usage')
        return value
    inp=tokens(usage['input_tokens'])
    out=tokens(usage['output_tokens'])
    if o.provider=='openai':
        info=usage.get('input_tokens_details') or {}
        cached=tokens(info.get('cached_tokens',0))
        writes=tokens(info.get('cache_write_tokens',0))
        inp=tokens(inp-cached-writes)
    else:
        cached=tokens(usage.get('cache_read_input_tokens',0))
        writes=tokens(usage.get('cache_creation_input_tokens',0))
    charge=(o.input_price*inp+o.cached_price*cached+o.write_price*writes+o.output_price*out)/MILLION
    return dict(input=inp+cached+writes,cached=cached,cache_write=writes,output=out,dollars=str(charge))

def extract(o,obj):
    if o.provider=='openai':
        if obj['status']!='completed':raise ValueError('Incomplete response')
        blocks=[b for item in obj['output'] if item.get('type')=='message'
                for b in item['content'] if b.get('type')=='output_text']
    else:
        if obj['stop_reason'] not in ('end_turn','stop_sequence'):raise ValueError('Incomplete message')
        blocks=[b for b in obj['content'] if b.get('type')=='text']
    text=''.join(b['text'] for b in blocks)
    if not text.strip():raise ValueError('Empty answer')
    return text

def call(o,task,key,local_port):
    host,path,_=PROVIDERS[o.provider]
    headers={'Content-Type':'application/json'}
    if o.provider=='openai':headers['Authorization']='Bearer '+key
    else:headers.update({'x-api-key':key,'anthropic-version':'2023-06-01'})
    row=dict(task,start=time.time(),dollars=None,status='error',answer=None)
    conn=(http.client.HTTPConnection('127.0.0.1',local_port,timeout=10) if local_port is not None
          else http.client.HTTPSConnection(host,timeout=120))
    try:
        conn.request('POST',path,body=payload(o,task['prompt']),headers=headers)
        response=conn.getresponse()
        row['http_status']=response.status
        if response.status!=200:return row
        obj=json.loads(response.read())
        row.update(account(o,obj['usage']))
        if obj.get('status')=='incomplete' or obj.get('stop_reason')=='max_tokens':
            row['status']='incomplete'
            return row
        answer=extract(o,obj)
        if key in answer:return row
        row.update(status='complete',answer=answer)
    except Exception:
        # Never retain headers, provider error bodies or exception text.
        pass
    finally:
        conn.close()
        row['seconds']=time.time()-row['start']
    return row

def run(o,local_port=None):
    key=os.environ.get(PROVIDERS[o.provider][2])
    if not key:raise ValueError('Missing credential')
    if local_port is not None and (key!='fake-loopback-only' or not 1<=local_port<=65535):
        raise ValueError('Invalid test connection')
    secrets=[os.environ[k] for _,_,k in PROVIDERS.values() if os.environ.get(k)]
    def sensitive(s):return any(v in s for v in secrets)
    def private_file(path,flags):return os.open(path,flags,0o600)
    queue=iter(tasks(o))
    item=next(queue)
    spent=Decimal(0)
    active={}
    stop=None
    known=True
    partial=False
    with open(o.out,'x',encoding='utf-8',opener=private_file) as file, ThreadPoolExecutor(max_workers=o.jobs) as pool:
        while item is not None or active:
            while not stop and item is not None and len(active)<o.jobs:
                estimate=reserve(o,item['prompt'])
                if spent+sum(active.values())+estimate>o.dollars:break
                if sensitive(json.dumps(item,ensure_ascii=False)):
                    stop='error'
                    break
                active[pool.submit(call,o,item,key,local_port)]=estimate
                item=next(queue,None)
            if not active:
                if item is not None and not stop:stop='budget'
                break
            for future in wait(active,return_when=FIRST_COMPLETED).done:
                estimate=active.pop(future)
                row=future.result()
                if row['dollars'] is not None:
                    charge=Decimal(row['dollars'])
                    spent+=charge
                    if charge>estimate or spent>o.dollars:stop='error'
                else:known=False
                if row['answer'] and sensitive(row['answer']):
                    row.update(answer=None,status='error')
                if row['status']=='incomplete':partial=True
                elif row['status']!='complete':stop='error'
                row['total_dollars']=str(spent) if known else None
                row['prices_per_million']={k:str(getattr(o,k+'_price')) for k in ('input','cached','write','output')}
                line=json.dumps(row,ensure_ascii=False)
                if sensitive(line):raise ValueError('Credential in response')
                file.write(line+'\n')
                file.flush()
    return stop or ('partial' if partial else 'complete')

if __name__=='__main__':
    args=options()
    try:
        status=run(args)
    except Exception:
        sys.exit('Run stopped. Check the provider variable, new output path and case names.')
    print(status)
    if status!='complete':sys.exit(1)
