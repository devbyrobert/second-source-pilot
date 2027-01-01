"""Print the table from scored.json."""
import json, sys, math
from decimal import Decimal
rows=json.load(open(sys.argv[1]))
def p(a,b):
    m,n=len(a-b),len(b-a)
    return min(1,2*sum(math.comb(m+n,k) for k in range(min(m,n)+1))/2**(m+n))
for model,draw in sorted({(r['model'],r['draw']) for r in rows}):
    hits={}
    for arm in ('B','C','B2','BR','CR','W'):
        rs=[r for r in rows if (r['model'],r['draw'],r['arm'])==(model,draw,arm)]
        if not rs:continue
        F=[r for r in rs if r['case'][0]=='F'];C=[r for r in rs if r['case'][0]=='C'];H=[r for r in rs if r['case'][0]=='H']
        hits[arm]={r['case'] for r in F if r['status']=='caught'}
        print(f"{model} d{draw} {arm:3} caught {len(hits[arm])}/{sum(r['status']!='invalid' for r in F)} (of {len(F)})"
          f" | control alarms {sum(r['status']=='alarm' for r in C)}/{sum(r['status']!='invalid' for r in C)}"
          f" | clean-test fails on faults {sum(r['false'] or 0 for r in F)}"
          f" | real fixes {sum(r['status']=='caught' for r in H)}/{sum(r['status']!='invalid' for r in H)} fails {sum(r['false'] or 0 for r in H)}"
          f" | invalid {sum(r['status']=='invalid' for r in rs)}"
          f" | ${sum(Decimal(r['dollars']) for r in rs if r['dollars']):.3f}")
    for a,b,c in (('B','C','B2'),('BR','CR','W')):
        if {a,b,c}<=set(hits):
            print(f"  {b}-{a} {len(hits[b])-len(hits[a])} p={p(hits[a],hits[b]):.2g}   {c}-{a} {len(hits[c])-len(hits[a])} p={p(hits[a],hits[c]):.2g}")
print("\nPaired on the faults with a valid reply in both arms (gain of the better arm / n):")
st={(r['model'],r['draw'],r['case'],r['arm']):r['status'] for r in rows}
for model,draw in sorted({(r['model'],r['draw']) for r in rows}):
    out=[]
    for a,b in (('B','C'),('B','B2'),('BR','CR'),('BR','W')):
        pairs=[(st[model,draw,f'F{i:02}',a],st[model,draw,f'F{i:02}',b]) for i in range(1,41)
               if st.get((model,draw,f'F{i:02}',a),'invalid')!='invalid' and st.get((model,draw,f'F{i:02}',b),'invalid')!='invalid']
        if not pairs:continue
        A={i for i,(x,y) in enumerate(pairs) if x=='caught'};Bb={i for i,(x,y) in enumerate(pairs) if y=='caught'}
        out.append(f"{b}-{a} {len(Bb)-len(A):+d}/{len(pairs)} p={p(A,Bb):.2g}")
    if out:print(model,f'd{draw}','  '.join(out))
