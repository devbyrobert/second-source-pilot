"""Audit the saved run ledger offline. The project rows use saved pytest evidence."""
import csv, json, hashlib, pathlib
from score import assess, tabulate, compact, parse_answer
from engine import root, rows, body, verify
from ask import cases, prompt
from collections import Counter

digest=hashlib.sha256((root/'faults.tsv').read_bytes()).hexdigest()
assert digest==(root/'faults.sha256').read_text().split()[0]
for r in rows():
    assert verify(r)==(int(r['component']),float(r['clean']),float(r['faulty'])),r['id']
with (root/'runs.tsv').open() as f:
    ledger=list(csv.DictReader(f,delimiter='\t'))
data=[a.copy() for a in ledger if a['arm'] in ('A','B','C','D')]
seen=set()
for a in data:
    key=a['model'],a['case'],a['arm']
    assert key not in seen
    seen.add(key)
    change=a['case'].startswith('F')
    r=cases[a['case']]
    original=json.loads(a['details'])
    if a['arm']=='A':
        assert original['tests']>0 and original['passed']>=len(original['caught'])
        assert not set(original['caught']).intersection(original['false'])
        hit,fa,doubt=len(original['caught']),len(original['false']),0
    else:
        assert json.loads(a['prompt'])==prompt(r,a['arm'],change),key
        a['answer']=json.loads(a['answer'])
        hit,fa,doubt,extra=assess(r,a,change)
        assert original==extra,key
        if a['arm']=='D' and change and hit:
            old,new=map(compact,[extra['old'],extra['new']])
            if compact(body(r,True)).replace(old,new,1)!=compact(body(r,False)):
                print('Alternative wording',a['case'],extra['reason'])
    for k in ['input','output','false','count','doubt']:a[k]=int(a[k])
    a['seconds']=float(a['seconds'])
    assert (hit,fa,doubt)==(a['count'],a['false'],a['doubt']),key
    assert a['status']==('caught' if hit else 'missed' if change else 'alarm' if fa else 'clear'),key
primary=[a for a in data if a['model'] in ('gpt-6.3-astra','project')]
assert {(a['case'],a['arm']) for a in primary}=={(k,arm) for k in cases for arm in 'ABCD'}
assert len(primary)==240
tabulate(primary)
print('Supplementary replies',len(data)-len(primary))

from parent_checks import check
check()
from added import replay_extras
assert len({(a['case'],a['model'],a['arm']) for a in ledger})==len(ledger)
assert len(data)==241
replay_extras(ledger)
print('Verified',len(ledger),'ledger rows.')

# These provider draws repeat the same ten pairs. Keep them separate from the main ledger.
def check_pairs():
    import tempfile
    from decimal import Decimal
    from score_api import score_file
    import paired
    with (root/'paired.tsv').open() as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    plan={(str(d),q['case'],arm) for arm in paired.ARMS for q in paired.seal(arm)[1] for d in (1,2,3)}
    assert len(rows)==len(plan)==180 and {(r['draw'],r['case'],r['arm']) for r in rows}==plan
    cost=Decimal(0)
    with tempfile.TemporaryDirectory() as d:
        path=pathlib.Path(d)/'input.jsonl'
        dest=path.with_suffix('.tsv')
        with path.open('w') as stream:
            for r in rows:
                assert r['model']=='gpt-6.3-astra' and r['reasoning']=='medium' and r['provider']=='openai'
                assert r['source']=='H'+r['case'][1:] and r['max_tokens']=='12000'
                inp,read,write,out=(int(r[k]) for k in ('input','cached','cache_write','output'))
                assert inp>=read+write and min(read,write,out)>=0
                charge=(8*(inp-read-write)+Decimal('0.4')*read+10*write+40*out)/1000000
                assert charge==Decimal(r['dollars'])
                cost+=charge
                item={k:r[k] for k in ('provider','model','draw','case','arm','start')}
                item.update(status='complete',prompt=json.loads(r['prompt']),answer=json.loads(r['answer']))
                stream.write(json.dumps(item)+'\n')
        counts=score_file(path,dest)
        with dest.open() as f:
            checked=list(csv.DictReader(f,delimiter='\t'))
        assert len(rows)==len(checked)
        for saved,actual in zip(rows,checked):
            assert all(saved[k]==v for k,v in actual.items()),(saved['case'],saved['arm'],saved['draw'])
        for key,n in sorted(counts.items()):
            print(*key,n)
    # Report the paired case results by draw. Treat repeated messages as a separate group.
    from added import scored
    by_case={(int(r['draw']),r['case'],r['arm']):r for r in rows}
    pairs=sorted({r['case'][1:] for r in rows})
    groups={'all':pairs,'without H04 H07':[i for i in pairs if i not in ('04','07')]}
    same=[i for i in pairs if by_case[1,'H'+i,'CM']['prompt']==by_case[1,'R'+i,'CM']['prompt']]
    assert same==['02','03','06','07','08']
    for group,ids in groups.items():
        for arm in paired.ARMS:
            samples={'all prompts':ids}
            if arm=='CM':
                samples.update({'same':[i for i in ids if i in same],'different':[i for i in ids if i not in same]})
            for label,subset in samples.items():
                for j in (1,2,3):
                    h=Counter(by_case[j,'H'+i,arm]['status'] for i in subset)
                    r=Counter(by_case[j,'R'+i,arm]['status'] for i in subset)
                    print(group,arm,label,j,'caught',h['caught'],'of',h['caught']+h['missed'],
                          'invalid',h['invalid'],'alarms',r['alarm'],'of',r['alarm']+r['clear'])
    equal_text=0
    for j in (1,2,3):
        for i in same:
            h=by_case[j,'H'+i,'CM']
            r=by_case[j,'R'+i,'CM']
            assert h['prompt']==r['prompt']
            equal_text+=h['answer']==r['answer']
            # Run the second response on both versions. Do not change any sealed score.
            extra=scored(dict(case=h['case'],arm='CM',answer=json.loads(r['answer'])))
            assert extra['status']==h['status']
    assert equal_text==3
    print('Identical CM prompts. Same response text',equal_text,'of 15. Same catch decision 15 of 15.')
    assert cost==Decimal('1.9048912')
    print('Verified',len(rows),'provider rows. Cost in dollars',cost)
check_pairs()
