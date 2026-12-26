"""Score a saved provider file offline. Use the clean package environment."""
import csv, json, sys, paired
from pathlib import Path
from collections import Counter
from added import model, root, scored
from ask import cases
from score import assess, wilson

def score_file(path,out):
    with (root/'runs.tsv').open() as f:
        prompts={(a['case'],a['arm']):json.loads(a['prompt']) for a in csv.DictReader(f,delimiter='\t') if a['model']==model}
    stamps={}
    for arm in paired.ARMS:
        stamp,items=paired.seal(arm)
        for q in items:
            key=q['case'],arm
            prompts[key]=q['prompt']
            stamps[key]=stamp
    seen=set()
    totals=Counter()
    with Path(path).open() as f,Path(out).open('x') as output:
        fields='provider model draw case arm status count false doubt details'.split()
        writer=csv.DictWriter(output,fieldnames=fields,delimiter='\t',lineterminator='\n',extrasaction='ignore')
        writer.writeheader()
        for line in f:
            a=json.loads(line)
            case,arm=a['case'],a['arm']
            key=(a['provider'],a['model'],a['draw'],case,arm)
            if key in seen or prompts.get((case,arm))!=a['prompt']:
                raise ValueError('Duplicate or mismatched prompt')
            if (case,arm) in stamps and float(a['start'])<stamps[case,arm]:
                raise ValueError('Reply predates the seal')
            seen.add(key)
            if a['status']!='complete':
                result=dict(status='unavailable',details='{}')
            elif arm in ('B','C','D'):
                try:
                    hit,fa,doubt,extra=assess(cases[case],a,case[0]!='C')
                    status='caught' if hit else 'missed' if case[0]=='F' else 'alarm' if fa else 'clear'
                    result=dict(status=status,count=hit,false=fa,doubt=doubt,details=json.dumps(extra))
                except Exception:
                    result=dict(status='invalid',details='{}',doubt=1)
            else:result=scored(a)
            writer.writerow({**a,**result})
            totals[key[:3]+(case[0],arm,result['status'])]+=1
    return totals

if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit('Supply the input JSON Lines file and a new output TSV file.')
    for key,n in sorted(score_file(*sys.argv[1:]).items()):print(*key,n)
