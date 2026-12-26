"""Seal each new set of prompts before the first session. Never overwrite a seal."""
import ast, csv, datetime, hashlib, json, pathlib, sys, time
from ask import cases, prompt, request
from engine import body, root, source
model='gpt-6.3-astra'
warning='The code can be wrong. Take each expected value from the formula, never from the code.'
review='First compare the implementation with the formula and name each difference in a field review. Then write the tests from the formula.'
doc_warning='The code can be wrong. Take each expected value from the documented formula, never from the code.'
guesses={
    'W':'The warning may help with original documentation, but gaps in those documents may keep W below the 40 B2 catches.',
    'B2':'A single warning may close the gap with C. If it does, the warning could suffice. If it does not, hiding code may still help.',
    'B3':'A review before tests may close the gap with C, since D found all 40 faults.',
    'BR':'Examples with answers in the original documentation may reduce or erase the effect of code access.',
    'CR':'Original documentation alone may lose the advantage of the supplied formula.',
    'DR':'Review may catch fewer errors without the prepared formula.',
    'history':'A real bug may survive despite a warning. The advantage of hiding code may disappear on historical cases.',
    'OVH':'Another model family may show a different code effect or a different response to the warning.'
}
def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

def question(r,arm,changed):
    if arm=='W':return question(r,'BR',changed)+'\n'+doc_warning
    original=prompt(r,'B',changed)
    if arm=='B2':return original+'\n'+warning
    if arm=='B3':
        prefix,rest=original.split('\n',1)
        return prefix+'\n'+review+'\n'+rest.replace('{"tests":[','{"review":"...","tests":[',1)
    if arm in ('B','C'):return prompt(r,arm,changed)
    header=prompt(r,'D' if arm=='DR' else 'B',changed).split('\n',2)[:2]
    text=body(r,changed)
    node=ast.parse(text).body[0]
    decorators=source(r['module'])[int(r['start'])-2:int(r['start'])-1]
    if decorators and decorators[0].lstrip().startswith('@'):text=decorators[0]+'\n'+text
    if arm=='CR':
        text='\n'.join(body(r,False).splitlines()[:node.body[0].end_lineno])
    return '\n'.join(header+[text])

def tasks(batch):
    if batch=='history':
        from historical import history_tasks
        yield from history_tasks()
        return
    for case,r in cases.items():
        changed=case.startswith('F')
        if not changed and batch not in ('B3','W'):continue
        for arm in (['B','B2','C'] if batch=='OVH' else [batch]):
            yield case,arm,question(r,arm,changed)

def seal(batch,write=False):
    items=list(tasks(batch))
    record=dict(batch=batch,prediction=guesses[batch],model=('Mistral-Small-3.2-24B-Instruct-2506' if batch=='OVH' else model),
        cases_sha256=hashlib.sha256((root/('history.tsv' if batch=='history' else 'faults.tsv')).read_bytes()).hexdigest(),
        prompts=[(case,arm,digest(text)) for case,arm,text in items])
    record['rule']='A test must pass clean and fail faulty. Record clean failures. Review must identify function or line and kind. Compare paired outcomes with two-sided exact McNemar.'
    if batch in ('BR','CR','DR','W'):
        record['examples']='Count a copy only for the same numerical arguments and expected result as a displayed example. Equivalent numbers count. Exclude input-only examples. Native units and JSON arrays apply.'
    dest=root/'seals'/(batch+'.json')
    if write:
        record['UTC']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        string=json.dumps(record,indent=2,ensure_ascii=False)+'\n'
        with dest.open('x') as out:out.write(string)
        with dest.with_suffix('.sha256').open('x') as out:out.write(digest(string)+'  '+dest.name+'\n')
        print(batch,len(items),record['UTC'],digest(string),flush=True)
    data=json.loads(dest.read_text())
    assert digest(dest.read_text())==dest.with_suffix('.sha256').read_text().split()[0]
    timestamp=datetime.datetime.fromisoformat(data.pop('UTC')).timestamp()
    assert data==json.loads(json.dumps({k:v for k,v in record.items() if k!='UTC'}))
    return timestamp,items

if __name__=='__main__':
    action,*batches=sys.argv[1:]
    for batch in batches:
        stamp,items=seal(batch,write=action=='seal')
        if action!='run':continue
        if batch=='OVH':raise SystemExit('Provider declined. No calls.')
        path=pathlib.Path('additional',batch)
        path.mkdir(exist_ok=True,parents=True)
        for case,arm,text in items:
            out=path/(case+arm+'.json')
            if out.exists():
                old=json.loads(out.read_text())
                assert old['prompt']==text and old['start']>=stamp
                continue
            start=time.time()
            assert start>=stamp
            msg,ti,to,cached=request(text,model)
            duration=time.time()-start
            data=dict(model=model,case=case,arm=arm,prompt=text,answer=msg,input=ti,output=to,cached=cached,start=start,seconds=duration)
            with out.open('x') as f:json.dump(data,f)
            print(case,arm,round(duration,2),ti,to,flush=True)
