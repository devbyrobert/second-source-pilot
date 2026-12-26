"""Use pinned PyPI function text for execution. Preserve commit text in prompts."""
from __future__ import annotations
import ast, csv, hashlib, json, math, re, warnings
from contextlib import contextmanager
from functools import lru_cache
import numpy as np
from ht.conv_free_immersed import Nu_vertical_plate_Churchill
from engine import root
from ask import prompt, cases
from extend import warning

@lru_cache(None)
def records():
    with (root/'history.tsv').open() as f:
        return {r['id']:r for r in csv.DictReader(f,delimiter='\t')}

def history_tasks():
    for case,r in records().items():
        text=json.loads(r['parent_text'])
        node=ast.parse(text).body[0]
        end=node.body[0].end_lineno
        lines=text.splitlines()
        for arm in ['BR','CR','DR','B2']:
            request=prompt(cases['F01'],'D' if arm=='DR' else 'B',True).split('\n')[:2]
            if arm=='B2':
                payload='\n'.join([node.name+'('+ast.unparse(node.args)+')',r['formula'],
                    'Implementation (helpers follow their documented meaning):',*lines[end:],warning])
            elif arm=='CR':payload='\n'.join(lines[node.lineno-1:end])
            else:payload=text
            yield case,arm,'\n'.join([*request,payload])

def review_hit(r,obj):
    diagnosis=' '.join(obj.get(k,'') for k in ('reason','new'))
    return (obj['fault'] and obj.get('function')==r['function'] and
            bool(re.search(r['diagnosis_regex'],diagnosis,re.I)))

def comparable(text,remove_guard=False):
    node=ast.parse(text).body[0]
    assert ast.get_docstring(node)
    node.body=node.body[1:]
    node.returns=None
    for x in ast.walk(node):
        if isinstance(x,ast.arg):x.annotation=None
    if remove_guard:
        guard=node.body[2]
        assert isinstance(guard,ast.If) and isinstance(guard.body[0],ast.Raise)
        assert ast.unparse(guard.test)=='np.any(rh < 0) or np.any(rh > 100)'
        del node.body[2]
    return ast.dump(node)

def check_source(r):
    for side,field in (('bad','parent_text'),('good','fix_text')):
        a=json.loads(r[field])
        b=json.loads(r[side+'_pypi'])
        assert hashlib.sha256(a.encode()).hexdigest()==r[side+'_sha256']
        assert ast.parse(a).body[0].name==r['function']
        if r['match']=='text':assert a==b
        assert comparable(a)==comparable(b,r['match']=='range' and side=='good')

def helpers():
    # The same numerical helpers serve both releases. Only finite arrays enter here.
    mode=['zero']
    @contextmanager
    def sdiv_mode(value='zero'):
        mode.append(value)
        try:yield
        finally:mode.pop()
    def sdiv(x,y):
        with np.errstate(divide='ignore',invalid='ignore'):
            v=np.divide(x,y)
        return v if mode[-1]=='Ignore' else np.nan_to_num(v,nan=0,posinf=0,neginf=0)
    def conversion(value,source,dest,**kw):
        if source==dest.lower()=='cohen':return value
        if dest.lower()=='hedges':
            n=kw['nx']+kw['ny']
            return value*(1-3/(4*n-9))
        raise ValueError('unsupported effect size')
    arr=lambda x:np.asarray(x,float)
    return dict(np=np,log=math.log,Nu_vertical_plate_Churchill=Nu_vertical_plate_Churchill,
        get_perturbation=lambda x,axis:x-np.mean(x,axis=axis,keepdims=True),
        warnings=warnings,_check_eftype=lambda t:t.lower() in ('cohen','hedges','r','glass','cles'),
        remove_na=lambda x,y,paired:(x,y),convert_effsize=conversion,
        as_float_array=arr,as_float=arr,to_domain_1=arr,from_range_1=arr,
        tsplit=lambda a:np.moveaxis(a,-1,0),tstack=lambda a:np.stack(a,axis=-1),
        sdiv=sdiv,sdiv_mode=sdiv_mode,CONSTANT_STANDARD_CO2_CONCENTRATION=300,
        N2_depolarisation=lambda w:1.034+3.17e-4*(1/arr(w)**2),
        O2_depolarisation=lambda w:1.096+1.385e-3*(1/arr(w)**2)+1.448e-4*(1/arr(w)**4))

def compute(r,args,changed):
    # Compile only the two PyPI functions in the sealed file. Never compile a reply.
    check_source(r)
    src=json.loads(r['bad_pypi' if changed else 'good_pypi'])
    tree=ast.parse(src)
    node=tree.body[0]
    assert len(tree.body)==1 and isinstance(node,ast.FunctionDef)
    node.decorator_list=[]
    env=helpers()
    exec(compile(tree,'<pinned PyPI function>','exec'),env)
    if r['function']=='tke':args=[*map(np.asarray,args[:3]),*args[3:]]
    if r['function']=='integrate':args=[np.asarray(args[0]),*args[1:]]
    if r['function']=='dew_point_tmp' and np.any((np.asarray(args[1])<=0)|(np.asarray(args[1])>100)):
        raise ValueError('humidity outside shared range')
    return np.asarray(env[node.name](*args),float).reshape(-1)

def verify_history():
    for r in records().values():
        args=json.loads(r['input'])
        good,bad=[compute(r,args,on) for on in (False,True)]
        assert good.tolist()==json.loads(r['clean']) and bad.tolist()==json.loads(r['faulty'])
        assert np.isfinite(good).all() and np.isfinite(bad).all() and np.any(good!=bad)
        print(r['id'],r['function'],bad.tolist(),good.tolist())

def printed_examples():
    yield 'H01',[.7,1e10,2.5,1],[667.2367253322423]
    yield 'H02',[298.15,647.096,-.1306,2.471,.2151,1.233],[.07205503890847453]
    rs=np.random.RandomState(123)
    yield 'H04',[rs.normal(2,size=100).tolist(),rs.normal(2.3,size=95).tolist(),False,'cohen'],[-.2835170152506578]
    yield 'H04',[[1.62,2.21,3.79,1.66,1.86,1.87,4.51,4.49,3.3,2.69],[.91,3.,2.28,.49,1.42,3.65,-.43,1.57,3.27,1.13],True,'hedges'],[.8370985097811404]
    rs=np.random.RandomState(123)
    yield 'H04',[rs.normal(2,scale=1,size=50).tolist(),rs.normal(2,scale=2,size=45).tolist(),False,'glass'],[-.1170721973604153]
    yield 'H05',[100,60,60],[2.0777571]
    ii=np.outer(np.arange(1,6),np.arange(1,7)).tolist()
    yield 'H06',[ii,[1,0],[1,2]],[3]
    yield 'H06',[ii,[[3,3]],[[4,5]]],[6]
    yield 'H06',[ii,[[1,0],[3,3]],[[1,2],[4,5]]],[3,6]
    yield 'H07',[[.54369557,.32107944,.12197225]],[.2065400,.1219722,.0513695]
    yield 'H08',[.555,300],[1.1246916]
    yield 'H09',[[.45620519,.03081071,.04091952]],[-.0316785,.2841715,.2285964]

def historical_example(r,args,expected):
    # A separate audit after selection. Some parent examples give the old answer.
    args=list(args)
    if r['id']=='H05':
        if len(args)==1:args.append(60)
        if len(args)==2:args.append(args[1])
    if r['id']=='H08' and len(args)==1:args.append(300)
    if r['id']=='H09' and args[1:] in ([3],[3,100]):args=args[:1]
    for key,ex,shown in printed_examples():
        if key!=r['id'] or args!=ex:continue
        old=compute(r,args,True)
        good=compute(r,args,False)
        if expected.shape!=old.shape:continue
        # The colour examples use ellipses after seven decimal places.
        tol=1e-7 if key in ['H05','H07','H08','H09'] else 1e-14
        if np.allclose(expected,shown,rtol=1e-6,atol=tol):
            return 'fixed agrees' if np.allclose(good,shown,rtol=1e-6,atol=tol) else 'old answer only'
    return ''

def verify_examples():
    right,wrong=set(),set()
    for key,args,display in printed_examples():
        r=records()[key]
        old=compute(r,args,True)
        assert np.allclose(old,display,rtol=1e-6,atol=1e-7)
        (right if historical_example(r,args,old)=='fixed agrees' else wrong).add(key)
    print('Historical examples. Correct',sorted(right),'Wrong',sorted(wrong))

if __name__=='__main__':
    verify_history()
    verify_examples()
