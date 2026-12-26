"""Score extra sessions from saved replies. No model executes or judges a test."""
import ast, csv, doctest, inspect, json, math, re, sys
from pathlib import Path
from itertools import combinations
import numpy as np
from engine import body, root, target
from extend import cases, seal, model
from score import assess, number, parse_answer, wilson

def example_args(r):
    """Expand the pointwise seawater tables. Otherwise keep vectors intact."""
    n=int(r['id'][1:])
    if n==20:yield [7321.45,30],{}
    elif n==21:
        for p in (0,500):
            for s in range(5,41,5):yield [s,p],{}
    elif n==22:
        for p in (500,5000,10000):
            for lat in (0,30,45,90):yield [p,lat],{}
    elif n in (23,24):
        for s in (0,35):
            for t in (0,30/1.00024):
                if n==24:yield [s,t],{}
                else:
                    for p in (0,10000):yield [s,t,p],{}
    elif 31<=n<=35:
        angles=np.deg2rad([51,67,40,109,31,358] if n<=33 else [130,90,0,145]).tolist()
        yield [angles],{}
        if n==33:yield [angles],{'method':'circular'}
    elif n<31:
        doc=ast.get_docstring(ast.parse(body(r,False)).body[0])
        def val(x):
            if isinstance(x,ast.Name) and n==29:
                return np.arange(1,13).reshape(3,4).tolist() if x.id=='a' else np.arange(13,25).reshape(3,4).tolist()
            try:return ast.literal_eval(x)
            except ValueError:return number(ast.unparse(x))
        for ex in doctest.DocTestParser().get_examples(doc):
            if not ex.want:continue
            call=ast.parse(ex.source).body[0].value
            if isinstance(call,ast.Call):
                yield [val(x) for x in call.args],{kw.arg:val(kw.value) for kw in call.keywords}

def example_match(r,args):
    with target(r,False) as f: sig=inspect.signature(f)
    def values(a,k):
        obj=sig.bind(*a,**k)
        obj.apply_defaults()
        return list(obj.arguments.values())
    def equal(x,y):
        if type(x)==list and type(y)==list:return len(x)==len(y) and all(map(equal,x,y))
        if isinstance(x,(float,int)) and isinstance(y,(float,int)):return math.isclose(x,y,rel_tol=1e-13)
        return x==y
    return any(equal(values(args,{}),values(a,k)) for a,k in example_args(r))

def evaluate(r,args,changed):
    if r['id'].startswith('H'):
        from historical import compute
        return compute(r,args,changed)
    if r['module'].startswith(('astropy','skimage')):
        args=[np.asarray(args[0],float),*args[1:]]
    with target(r,changed) as fn:return np.asarray(fn(*args),float).reshape(-1)

def equivalent_sign(r,obj):
    # A sign correction can act at the point of use of a positive coefficient.
    if r['kind']!='sign' or r['before']!='-'+r['after']:return False
    if obj.get('function')!=r['function'] or 'sign' not in obj.get('reason','').lower():return False
    text=body(r,True)
    old,new=[re.sub(r'\s+','',obj.get(k,'')) for k in ('old','new')]
    for node in ast.walk(ast.parse(text)):
        if not isinstance(node,ast.Assign) or ast.get_source_segment(text,node.value)!=r['after']:continue
        var=ast.unparse(node.targets[0])
        if old.startswith('+'+var+'*') and new=='-'+old[1:] and old in re.sub(r'\s+','',text):
            return True
    return False

def additional(a):
    case,arm=a['case'],a['arm']
    historical=case[0] in ('H','R')
    if historical:
        from historical import records, review_hit
        r=records()['H'+case[1:]]
    else:r=cases[case]
    if not historical and arm in ('B2','B3','DR'):
        result=assess(r,{**a,'arm':'D' if arm=='DR' else 'B'},case[0]!='C')
        if arm=='DR' and result[2] and equivalent_sign(r,result[-1]):
            return 1,0,1,result[-1]
        return result
    obj=parse_answer(a['answer'])
    if arm in ('DR','DR2'):
        assert type(obj['fault']) is bool
        if case[0]=='R':return 0,int(obj['fault']),int(obj['fault']),obj
        hit=review_hit(r,obj)
        return int(hit),0,int(obj['fault'] and not hit),obj
    assert len(obj['tests'])==2
    results=[]
    for test in obj['tests']:
        expected=np.asarray(number(test['expected']),float).reshape(-1)
        assert np.isfinite(expected).all()
        row={'expected':expected.tolist()}
        for name,changed in [('clean',False),('other',case[0] not in ('C','R'))]:
            try:
                got=evaluate(r,test['args'],changed)
                row[name]=got.tolist()
                row[name+'_pass']=bool(got.shape==expected.shape and np.allclose(got,expected,rtol=1e-6,atol=1e-14))
            except Exception as e:
                row[name]=type(e).__name__
                row[name+'_pass']=False
        if not historical:row['example']=bool(row['clean_pass'] and example_match(r,test['args']))
        elif arm in ('BR','CR'):
            from historical import historical_example
            row['example']=historical_example(r,test['args'],expected)
        results.append(row)
    return sum(t['clean_pass'] and not t['other_pass'] for t in results),sum(not t['clean_pass'] for t in results),0,results

def scored(a):
    case=a['case']
    try:hit,fa,doubt,extra=additional(a)
    except Exception as err:
        print('INVALID',case,a['arm'],type(err).__name__,str(err)[:150])
        hit,fa,doubt,extra=None,None,1,dict(error=str(err))
    result='invalid' if hit is None else 'caught' if hit else 'missed' if case[0] not in ('C','R') else 'alarm' if fa else 'clear'
    return dict(source=('H'+case[1:]) if case[0] in ('H','R') else cases[case]['id'],status=result,count=hit,false=fa,doubt=doubt,details=json.dumps(extra))

def collect(batches):
    out=[]
    for batch in batches:
        stamp,items=seal(batch)
        for case,arm,text in items:
            p=Path('additional',batch,case+arm+'.json')
            a=json.loads(p.read_text())
            assert (case,arm,text,model)==tuple(a[k] for k in ('case','arm','prompt','model')) and a['start']>=stamp
            a.update(scored(a))
            for k in ('prompt','answer'):a[k]=json.dumps(a[k],ensure_ascii=False)
            out.append(a)
    return out

def report(data):
    for group,arms in [('F',['A','B','B2','B3','C','D','BR','W','CR','DR']),('H',['BR','CR','DR','B2'])]:
        got={}
        for arm in arms:
            rs=[r for r in data if r['arm']==arm and r['case'][0]==group and r['model'] in (model,'project')]
            if not rs:continue
            c=[r for r in data if group=='F' and r['case'][0]=='C' and r['arm']==arm and r['model'] in (model,'project')]
            valid=[r for r in rs if r['status']!='invalid']
            hits={r['case'] for r in valid if r['status']=='caught'}
            if len(rs)==len(valid):got[arm]=hits
            copies=[r['case'] for r in valid if arm in ('BR','W','CR') for t in json.loads(r['details']) if t.get('example')]
            print(group,arm,len(hits),len(valid)-len(hits),len(rs)-len(valid),wilson(len(hits),len(valid)),
                  'clean failures',sum(int(r['false']) for r in valid),'controls',sum(r['status']=='alarm' for r in c),len(c),
                  'copies',len(copies),copies,'doubt',[r['case'] for r in rs if int(r['doubt'])])
        for a,b in combinations(got,2):
            if group=='F' and not ({a,b}<={'B','B2','B3','C'} or (a,b) in [('BR','CR'),('B','D'),('BR','W'),('W','CR')]):continue
            m,n=len(got[a]-got[b]),len(got[b]-got[a])
            p=min(1,2*sum(math.comb(m+n,k) for k in range(min(m,n)+1))/2**(m+n))
            print(group,a,b,m,n,p)

def replay_extras(data):
    import hashlib
    from historical import verify_history, verify_examples
    import paired
    for plan in paired.ARMS:paired.seal(plan)
    verify_history()
    verify_examples()
    for path in (root/'seals').glob('*.sha256'):
        digest,name=path.read_text().splitlines()[0].split()
        assert hashlib.sha256(path.with_name(name).read_bytes()).hexdigest()==digest
    for name in ('selection','extension','fallback','range'):
        assert (root/'seals'/(name+'.sha256')).is_file()
    extra={(a['case'],a['arm']):a for a in data if a['case'][0]=='H' or a['arm'] not in 'ABCD'}
    expected=set()
    for batch in ('B2','B3','BR','CR','DR','history','OVH','W'):
        stamp,items=seal(batch)
        if batch=='OVH':continue
        for case,arm,text in items:
            key=case,arm
            a=extra[key]
            expected.add(key)
            assert a['model']==model and json.loads(a['prompt'])==text and float(a['start'])>=stamp,key
            supplied={**a,'answer':json.loads(a['answer'])}
            if arm=='B3':assert 'review' in parse_answer(supplied['answer'])
            for k,value in scored(supplied).items():
                assert (a[k] or '')==('' if value is None else str(value)),(key,k)
    assert set(extra)==expected
    assert len(data)==561 and len(extra)==320
    examples=[r for c,r in cases.items() if c.startswith('F') and list(example_args(r))]
    print('Docstrings with numerical answers',len(examples))
    report(data)
    for name in [model,'project','Mistral-Small-3.2-24B-Instruct-2506']:
        rs=[x for x in data if x['model']==name]
        if not rs:continue
        inp,out,cache=[sum(int(r[k] or 0) for r in rs) for k in ('input','output','cached')]
        active=sum(float(r['seconds']) for r in rs)
        wall=max(float(r['start'])+float(r['seconds']) for r in rs)-min(float(r['start']) for r in rs)
        print(name,len(rs),'input',inp,'output',out,'total',inp+out,'cached',cache,'active s',round(active,2),'span s',round(wall,2))

if __name__=='__main__':
    data=list(csv.DictReader(open('scores.tsv'),delimiter='\t'))+collect(sys.argv[1:])
    report(data)
    with open('combined.tsv','w') as stream:
        writer=csv.DictWriter(stream,fieldnames=data[0].keys(),delimiter='\t',lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
