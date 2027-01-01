import json
from decimal import Decimal
S=json.load(open('scored.json'))
names=['gpt-6.3-astra','gpt-6.2-sol','gpt-5.2','gpt-6-luna','gpt-4.1']
print('| Model | Draw | Arm | Caught of 40 (valid) | False alarms of 20 (valid) | Real fixes | Invalid | Cost $ |\n|---|---:|---|---:|---:|---:|---:|---:|')
for m in names:
    for d in (1,2):
        for a in ('B','B2','C','BR','W','CR'):
            r=[s for s in S if (s['model'],s['draw'],s['arm'])==(m,d,a)]
            if not r:continue
            g=lambda k:[s for s in r if s['case'][0]==k];v=lambda x:sum(s['status']!='invalid' for s in x)
            F,C,H=g('F'),g('C'),g('H')
            print(f"| {m} | {d} | {a} | {sum(s['status']=='caught' for s in F)} ({v(F)}) | {sum(s['status']=='alarm' for s in C)} ({v(C)}) | "
              f"{str(sum(s['status']=='caught' for s in H))+' ('+str(v(H))+')' if H else '-'} | {len(r)-v(r)} | {sum(Decimal(s['dollars']) for s in r):.3f} |")
for m in names:
    r=[s for s in S if s['model']==m]
    print('TOTAL',m,'invalid d1',sum(s['status']=='invalid' for s in r if s['draw']==1),'of',sum(s['draw']==1 for s in r),'cost all draws %.2f'%sum(Decimal(s['dollars']) for s in r))
