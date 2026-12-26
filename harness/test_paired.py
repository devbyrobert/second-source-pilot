"""Numerical unit tests for the proposed arms. No remote service."""
import json, tempfile, unittest, csv
from pathlib import Path
from paired import seal, ARMS
from added import scored
from score_api import score_file

def fixture(case,arm,answer):
    return {'case':case,'arm':arm,'answer':json.dumps(answer)}

def tests(v):
    return {'tests':[{'args':[[1,-1],[0,0],[0,0],True],'expected':.5},
                     {'args':[[2,-2],[0,0],[0,0],True],'expected':v}]}

class CheckPaired(unittest.TestCase):
    def test_numeric(self):
        for arm in ['CM','W2']:
            self.assertEqual(scored(fixture('H03',arm,tests(2)))['status'],'caught')
            self.assertEqual(scored(fixture('H03',arm,tests(1)))['status'],'missed')
            self.assertEqual(scored(fixture('R03',arm,tests(2)))['status'],'clear')
            self.assertEqual(scored(fixture('R03',arm,tests(1)))['status'],'alarm')

    def test_review(self):
        reply={'function':'tke','fault':True,'reason':'extra square root'}
        self.assertEqual(scored(fixture('H03','DR2',reply))['status'],'caught')
        self.assertEqual(scored(fixture('R03','DR2',reply))['status'],'alarm')
        reply['function']='another_function'
        self.assertEqual(scored(fixture('H03','DR2',reply))['status'],'missed')
        reply['fault']=False
        self.assertEqual(scored(fixture('R03','DR2',reply))['status'],'clear')

    def test_join(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'dummy.jsonl'
            dest=Path(d)/'result.tsv'
            records=[]
            for arm in ARMS:
                stamp,items=seal(arm)
                for q in items:
                    row=dict(**q,status='complete',start=stamp+1,provider='fake',model='local',draw=1)
                    if q['case'][1:]!='03':row.update(status='incomplete',answer=None)
                    else:row['answer']=json.dumps(tests(2) if arm!='DR2' else {'function':'tke','fault':True,'reason':'remove sqrt'})
                    records.append(row)
            src.write_text(''.join(json.dumps(r)+'\n' for r in records))
            totals=score_file(src,dest)
            self.assertEqual(sum(totals.values()),60)
            with dest.open() as f:data=list(csv.DictReader(f,delimiter='\t'))
            self.assertEqual(sum(x['status']=='caught' for x in data),3)
            self.assertEqual(sum(x['status']=='alarm' for x in data),1)
            self.assertEqual(sum(x['status']=='unavailable' for x in data),54)
            records[0]['prompt']+=' '
            src.write_text(json.dumps(records[0]))
            with self.assertRaises(ValueError):score_file(src,Path(d)/'bad.tsv')

if __name__=='__main__':unittest.main()
