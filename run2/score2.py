"""Score ledgers with the scorer of the pilot, unchanged. Run with an empty environment. No model code runs.
usage: score2.py LEDGER.jsonl ... | score2.py --pilot"""
import csv, json, sys
from decimal import Decimal
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'harness'))
from added import scored
from ask import cases
from score import assess

def score(a):
    if a.get('status','complete')!='complete':return dict(status='invalid',count=None,false=None,why=a['status'])
    case,arm=a['case'],a['arm']
    if arm in ('B','C'):
        try:hit,fa,_,_=assess(cases[case],a,case[0]!='C')
        except Exception as e:return dict(status='invalid',count=None,false=None,why=type(e).__name__)
        return dict(status='caught' if hit else 'missed' if case[0]=='F' else 'alarm' if fa else 'clear',count=hit,false=fa,why='')
    r=scored(a)
    return dict(status=r['status'],count=r['count'],false=r['false'],why='' if r['status']!='invalid' else r['details'])

def rows(argv):
    if argv==['--pilot']:
        csv.field_size_limit(10**9)
        for r in csv.DictReader(open(HERE.parent/'runs.tsv'),delimiter='\t'):
            if r['model']=='gpt-6.3-astra' and r['arm'] in ('B','C','B2','BR','CR','W'):
                yield dict(model='pilot-codex',case=r['case'],arm=r['arm'],draw=1,answer=json.loads(r['answer']))
    else:
        for p in argv:
            for line in open(p):yield json.loads(line)

if __name__=='__main__':
    real,sys.stdout=sys.stdout,sys.stderr   # the scorer prints its INVALID lines
    out={}
    for a in rows(sys.argv[1:]):
        key=a['model'],a['draw'],a['case'],a['arm']
        if a.get('status')=='error':continue
        if a.get('status')=='incomplete' and key in out:continue
        assert key not in out or out[key]['why']=='incomplete',key
        out[key]=dict(score(a),dollars=str(Decimal(a.get('dollars') or 0)+Decimal(out.get(key,{}).get('dollars') or 0)))
    json.dump([dict(zip(('model','draw','case','arm'),k),**v) for k,v in out.items()],real)
