"""Repeat the score of the second run. No model call. Exit with an error on any difference."""
import contextlib, hashlib, io, json, subprocess, sys, warnings
from decimal import Decimal
from pathlib import Path
warnings.filterwarnings('ignore')
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from score2 import score

def check(ok,what):
    if not ok:sys.exit('run2 DIFFERS: '+str(what))

for line in (HERE/'seal.sha256').read_text().splitlines():
    digest,name=line.split()
    check(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,name)
prompts={(i['case'],i['arm']):i['prompt'] for i in map(json.loads,(HERE/'prompts.jsonl').open())}
calls,total,replies=0,Decimal(0),{}
for path in sorted((HERE/'ledger').glob('*.jsonl')):
    for row in map(json.loads,path.open()):
        calls+=1
        check(prompts[row['case'],row['arm']]==row['prompt'],(path.name,'prompt',row['case'],row['arm']))
        price={k:Decimal(v) for k,v in row['prices_per_million'].items()}
        plain=row['input']-row['cached']-row['cache_write']
        charge=(price['input']*plain+price['cached']*row['cached']+price['write']*row['cache_write']+price['output']*row['output'])/1000000
        check(charge==Decimal(row['dollars']),(path.name,'charge',row['case'],row['arm']))
        total+=charge
        if path.name.startswith('full-'):
            key=row['model'],row['draw'],row['case'],row['arm']
            # A cut reply counts only until the same prompt has a complete one.
            if key not in replies or replies[key][-1]['status']!='complete':replies.setdefault(key,[]).append(row)
            else:check(row['status']!='complete',('two complete replies',key))
saved={(r['model'],r['draw'],r['case'],r['arm']):r for r in json.load((HERE/'scored.json').open())}
check(set(saved)==set(replies),'set of scored replies')
for key,rows in replies.items():
    best=next((r for r in rows if r['status']=='complete'),rows[-1])
    with contextlib.redirect_stdout(io.StringIO()):got=score(best)
    for field in ('status','count','false'):
        check(got[field]==saved[key][field],(key,field,got[field],saved[key][field]))
    check(sum(Decimal(r['dollars']) for r in rows)==Decimal(saved[key]['dollars']),(key,'dollars'))
table=subprocess.run([sys.executable,'-B',str(HERE/'table.py'),str(HERE/'scored.json')],capture_output=True,text=True,check=True).stdout
check(table==(HERE/'table.txt').read_text(),'table.txt')
invalid=sum(r['status']=='invalid' for r in saved.values())
print(f'run2: {calls} calls, {len(saved)} scored replies ({invalid} INVALID, as saved), ${total:.2f}, no difference')
