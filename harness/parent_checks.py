"""Recalculate the six old test targets with pinned bodies and common helpers."""
import csv, math
from historical import compute, records
from engine import root

def check():
    u=[-2,-1,0,1,2]
    items={
        'H01':([.7,1e10,2.5,1],667.2367253322423),
        'H02':([300,1735,.3990499999999977,1.0000000000000073,.14400000000000238,0,0,0],.47404999999999997),
        'H03':([u,[-x for x in u],[2*x for x in u]],math.sqrt(12)/2),
        'H05':([20,60],2.272517118855717),
        'H08':([.555],1.124691670240156),
        'H10':([31.6,59.6],22.6),
    }
    with (root/'parent_tests.tsv').open() as f:
        summary={x['id']:x for x in csv.DictReader(f,delimiter='\t')}
    assert set(summary)==set(records())
    assert {k for k,r in summary.items() if r['result']=='demanded old value'}==set(items)
    for k,(args,expected) in items.items():
        bad,good=[float(compute(records()[k],args,changed)[0]) for changed in (True,False)]
        assert math.isclose(bad,expected,rel_tol=1e-12)
        assert not math.isclose(good,expected,rel_tol=1e-6,abs_tol=1e-14)
        print(k,'parent test asks for',expected,'old',bad,'fixed',good)

if __name__=='__main__':check()
