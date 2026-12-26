"""Recompute the table from raw responses. Never execute model code."""
from engine import *
from ask import cases, first
import re, operator, sys, datetime, time
from collections import defaultdict

def number(value):
    if isinstance(value,list):return [number(x) for x in value]
    def parse(n):
        if isinstance(n,ast.Constant) and type(n.value) in (float,int):return float(n.value)
        if isinstance(n,ast.Name) and n.id=='pi':return math.pi
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)):
            return (-1 if isinstance(n.op,ast.USub) else 1)*parse(n.operand)
        if isinstance(n,ast.BinOp):
            fn={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:math.pow}[type(n.op)]
            return fn(parse(n.left),parse(n.right))
        if isinstance(n,ast.Call) and n.func.id in 'sqrt exp log sin cos atan2 erf'.split() and not n.keywords:
            return getattr(math,n.func.id)(*(parse(a) for a in n.args))
        raise ValueError('bad expression')
    return parse(ast.parse(str(value),mode='eval').body)

def compact(s):return re.sub(r'\s+','',s).lower()
def diagnosis(r,obj):
    if obj.get('function')!=r['function'] or obj.get('fault') is not True: return False
    old,new=map(compact,[obj.get('old',''),obj.get('new','')])
    bad=compact(source(r['module'])[int(r['line'])-1].replace(r['before'],r['after']))
    good=compact(source(r['module'])[int(r['line'])-1])
    if old and old in compact(body(r,True)) and compact(body(r,True)).replace(old,new,1)==compact(body(r,False)):return True
    if old and old in bad and bad.replace(old,new,1)==good:return True
    why=obj.get('reason','').lower()
    aliases={'unit':r'convert|conversion|degrees|radian|kg/mol|decibar|sector|scale',
             'power':r'squar|power|exponent|harmonic|moment|order|variance|norm|gamma',
             'sign':r'sign|subtract|difference|minus|plus|add|revers|negative|positive|opposite',
             'coefficient':r'coefficient|constant|factor|typo|decimal|digit|pressure|value',
             'factor':r'factor|half|twice|divid|double|0\.5|multiply|mean|average'}
    return bool(old and (old in bad or bad in old) and old!=new and (r['hint'].lower() in why+' '+new or re.search(aliases[r['kind']],why)))

def check(r,tests,mutant):
    results=[]
    for test in tests:
        try:
            expected=np.atleast_1d(np.asarray(number(test['expected']),float))
            assert expected.ndim==1 and np.isfinite(expected).all()
        except Exception as exc:
            results.append({'error':type(exc).__name__})
            continue
        result={'expected':expected.tolist()}
        for key,on in [('clean',False),('other',mutant)]:
            try:
                with target(r,on) as fn:
                    got=call(r,fn,test['args'])
                result[key]=got.tolist()
                result[key+'_pass']=bool(got.shape==expected.shape and np.allclose(got,expected,rtol=1e-6,atol=1e-14))
            except Exception as exc:
                result[key]=type(exc).__name__
                result[key+'_pass']=False
        results.append(result)
    return results

def parse_answer(raw):
    return json.loads(raw.strip().removeprefix('```json').removeprefix('```').removesuffix('```').strip())

def assess(r,a,changed):
    obj=parse_answer(a['answer'])
    if a['arm']=='D':
        assert type(obj['fault']) is bool
        hit=changed and diagnosis(r,obj)
        return int(hit),int(not changed and obj['fault']),int(changed and obj['fault'] and not hit),obj
    assert len(obj['tests'])==2
    result=check(r,obj['tests'],changed)
    if any('error' in x for x in result):raise ValueError(result)
    return sum(x['clean_pass'] and not x['other_pass'] for x in result),sum(not x['clean_pass'] for x in result),0,result

def wilson(x,n):
    if not n:return ''
    z=1.959963984540054
    c=(x+z*z/2)/(n+z*z)
    h=z*math.sqrt(x*(n-x)/n+z*z/4)/(n+z*z)
    return f'{100*max(0,c-h):.1f}–{100*min(1,c+h):.1f}'

def tabulate(out):
    groups=defaultdict(list)
    for row in out:groups[row['model'],row['arm']].append(row)
    for key,rs in groups.items():
        f=[r for r in rs if r['case'][0]=='F' and r['status']!='invalid']
        c=[r for r in rs if r['case'][0]=='C' and r['status']!='invalid']
        n=len(f)
        k=sum(r['status']=='caught' for r in f)
        print(*key,k,n-k,wilson(k,n),'invalid',len(rs)-n-len(c),'clean FA',sum(bool(r['false']) for r in c),len(c),'paired FA',sum(r['false'] for r in f),'tokens',sum(r['input']+r['output'] for r in rs),'seconds',round(sum(r['seconds'] for r in rs),1))

def score():
    out=[]
    for case,r in cases.items():
        mutant=case.startswith('F')
        path=pathlib.Path('project',case+'.json')
        if not path.exists():continue
        p=json.loads(path.read_text())
        for a in [dict(model='project',case=case,arm='A',prompt='',answer='',input=0,output=0,cached=0,start=p['start'],seconds=p['seconds'])]+[json.loads(q.read_text()) for q in sorted(pathlib.Path('answers').glob('*/'+case+'?.json'))]:
            if a['arm']=='A':
                hit,fa,doubt,extra=len(p['caught']),len(p['false']),0,p
            else:
                try:hit,fa,doubt,extra=assess(r,a,mutant)
                except Exception as err:
                    print('INVALID',case,a['arm'],str(err)[:160])
                    hit,fa,doubt,extra=None,None,1,{'error':str(err)}
            a.update(source=r['id'],status='invalid' if hit is None else 'caught' if hit else 'missed' if mutant else 'alarm' if fa else 'clear',count=hit,false=fa,doubt=doubt,details=json.dumps(extra))
            a['prompt']=json.dumps(a['prompt'],ensure_ascii=False)
            a['answer']=json.dumps(a['answer'],ensure_ascii=False)
            out.append(a)
    return out

if __name__=='__main__':
    out=score()
    tabulate(out)
    with open('scores.tsv','w') as stream:
        writer=csv.DictWriter(stream,fieldnames=out[0].keys(),delimiter='\t',lineterminator='\n')
        writer.writeheader();writer.writerows(out)
