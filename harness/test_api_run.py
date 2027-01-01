"""Loopback tests with dummy values. No real API connection or key."""
import json, tempfile, threading, time, unittest, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from decimal import Decimal
import api_run as api

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*_):pass
    def do_POST(self):
        s=self.server
        with s.lock:
            s.active+=1
            s.peak=max(s.peak,s.active)
        try:
            data=json.loads(self.rfile.read(int(self.headers['content-length'])))
            time.sleep(.025)
            s.calls.append((self.path,data,self.headers))
            if self.path=='/v1/responses':
                answer={'status':'completed','output':[{'type':'message','content':[{'type':'output_text','text':'OK'}]}],
                        'usage':{'input_tokens':100,'input_tokens_details':{'cached_tokens':30},'output_tokens':20}}
            else:
                answer={'stop_reason':'end_turn','content':[{'type':'text','text':'OK'}],
                        'usage':{'input_tokens':70,'cache_read_input_tokens':30,'cache_creation_input_tokens':5,'output_tokens':20}}
            if s.mode=='unknown':del answer['usage']
            if s.mode=='paired':
                answer['usage']['input_tokens_details']['cache_write_tokens']=10
                answer['output'][0]['content'][0]['text']='{"function":"demo","fault":false}' if 'Review this Python function' in data['input'] else '{"tests":[{"args":[],"expected":0},{"args":[],"expected":1}]}'
            if s.mode=='truncated':answer['status']='incomplete'
            if s.mode=='echo':answer['output'][0]['content'][0]['text']=self.headers['Authorization']
            content=json.dumps(answer).encode()
            self.send_response(429 if s.mode=='refuse' else 200)
            self.send_header('Content-Length',str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        finally:
            with s.lock:s.active-=1

class Server(ThreadingHTTPServer):
    request_queue_size=64   # the default of 5 resets some of 8 parallel connections

class ApiTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.file=Path(self.temp.name)/'results.jsonl'
        s=self.s=Server(('127.0.0.1',0),Handler)
        s.active=s.peak=0
        s.calls=[]
        s.lock=threading.Lock()
        s.mode='normal'
        t=threading.Thread(target=s.serve_forever,args=(.01,),daemon=True)
        t.start()
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)

    def simulate(self,provider='openai',workers=1,draws=1,budget='1'):
        options=api.options(['--provider',provider,'--model','dummy','--arms','W','--cases','F01',
            '--draws',str(draws),'--jobs',str(workers),'--input-price','2','--output-price','4',
            '--cached-price','0.5','--write-price','3','--dollars',budget,'--out',str(self.file)])
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake-loopback-only','ANTHROPIC_API_KEY':'fake-loopback-only'},clear=True):
            result=api.run(options,local_port=self.s.server_port)
        self.assertNotIn('fake-loopback-only',self.file.read_text())
        return result,[json.loads(x) for x in self.file.read_text().splitlines()]

    def test_openai(self):
        status,rows=self.simulate()
        self.assertEqual(status,'complete')
        self.assertEqual(Decimal(rows[0]['dollars']),Decimal('.000235'))
        path,body,headers=self.s.calls[0]
        self.assertEqual(path,'/v1/responses')
        self.assertFalse(body['store'])
        self.assertEqual(body['input'],rows[0]['prompt'])
        self.assertEqual(headers['Authorization'],'Bearer fake-loopback-only')
        self.assertEqual(rows[0]['answer'],'OK')
        self.assertEqual(self.file.stat().st_mode & 0o777,0o600)

    def test_anthropic(self):
        status,rows=self.simulate('anthropic')
        self.assertEqual(status,'complete')
        self.assertEqual(Decimal(rows[0]['dollars']),Decimal('.000250'))
        path,body,headers=self.s.calls[0]
        self.assertEqual(path,'/v1/messages')
        self.assertEqual(body['messages'],[{'role':'user','content':rows[0]['prompt']}])
        self.assertEqual(headers['x-api-key'],'fake-loopback-only')
        self.assertEqual(headers['anthropic-version'],'2023-06-01')

    def test_concurrency(self):
        status,rows=self.simulate(workers=8,draws=12)
        self.assertEqual(len(rows),12)
        self.assertEqual({r['draw'] for r in rows},set(range(1,13)))
        self.assertTrue(1<self.s.peak<=8)

    def test_budget(self):
        status,rows=self.simulate(draws=5,budget='0.000001')
        self.assertEqual((status,len(rows),len(self.s.calls)),('budget',0,0))

    def test_usage_stop(self):
        o=api.options(['--provider','openai','--model','dummy','--arms','W','--cases','F01',
            '--input-price','2','--output-price','4','--cached-price','0.5','--write-price','3','--dollars','1','--out',str(self.file)])
        money=api.reserve(o,next(api.tasks(o))['prompt'])+Decimal('.000100')
        status,rows=self.simulate(draws=7,budget=str(money),workers=8)
        self.assertEqual((status,len(rows),len(self.s.calls)),('budget',1,1))

    def test_echo(self):
        self.s.mode='echo'
        status,rows=self.simulate(draws=3)
        self.assertEqual(status,'error')
        self.assertEqual(len(self.s.calls),1)
        self.assertNotIn('fake-loopback-only',str(rows))

    def test_unknown_cost(self):
        self.s.mode='unknown'
        status,rows=self.simulate(draws=3)
        self.assertEqual((status,len(self.s.calls)),('error',1))
        self.assertIsNone(rows[0]['dollars'])
        self.assertIsNone(rows[0]['total_dollars'])

    def test_invalid_port(self):
        o=api.options(['--provider','openai','--model','dummy','--arms','W','--input-price','1','--output-price','2','--dollars','1','--out',str(self.file)])
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake-loopback-only'},clear=True):
            with self.assertRaises(ValueError):api.run(o,local_port=0)

    def test_other_credential(self):
        o=api.options(['--provider','openai','--model','dummy','--arms','W','--input-price','1','--output-price','2','--dollars','1','--out',str(self.file)])
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake-loopback-only','ANTHROPIC_API_KEY':'dummy'},clear=True):
            self.assertEqual(api.run(o,local_port=self.s.server_port),'error')
        self.assertFalse(self.s.calls)
        self.assertEqual(self.file.read_text(),'')

    def test_paired_plan(self):
        self.check_plan(1,2)

    def test_paired_three_draws(self):
        self.check_plan(3,4)

    def check_plan(self,draws,budget):
        import paired
        self.s.mode='paired'
        args=api.options(['--provider','openai','--model','gpt-6.3-astra','--reasoning','medium',
            '--arms','DR2,W2,CM','--draws',str(draws),'--jobs','2','--max-tokens','12000','--input-price','8',
            '--cached-price','0.4','--write-price','10','--output-price','40','--dollars',str(budget),'--out',str(self.file)])
        planned={(j['case'],j['arm']):j['prompt'] for arm in paired.ARMS for j in paired.seal(arm)[1]}
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake-loopback-only'},clear=True):
            self.assertEqual(api.run(args,local_port=self.s.server_port),'complete')
        rows=[json.loads(line) for line in self.file.read_text().splitlines()]
        self.assertEqual(len(rows),60*draws)
        for n in range(1,draws+1):
            self.assertEqual({(r['case'],r['arm']):r['prompt'] for r in rows if r['draw']==n},planned)
        self.assertCountEqual([c[1]['input'] for c in self.s.calls],list(planned.values())*draws)
        self.assertTrue(all(c[1]['reasoning']=={'effort':'medium'} and c[1]['max_output_tokens']==12000 for c in self.s.calls))
        self.assertTrue(all(set(c[1])=={'store','input','model','reasoning','max_output_tokens'} for c in self.s.calls))
        self.assertTrue(all(r['input']==100 and r['cache_write']==10 and r['cached']==30 for r in rows))
        self.assertEqual(Decimal(rows[-1]['total_dollars']),Decimal('.001392')*60*draws)
        self.assertEqual(self.s.peak,2)

    def test_bad_cache_count(self):
        o=api.options(['--provider','openai','--model','demo','--arms','CM','--input-price','8','--output-price','40','--dollars','2','--out',str(self.file)])
        with self.assertRaises(ValueError):
            api.account(o,dict(input_tokens=10,input_tokens_details={'cached_tokens':8,'cache_write_tokens':5},output_tokens=1))

    def test_truncated(self):
        self.s.mode='truncated'
        status,rows=self.simulate(draws=2)
        self.assertEqual(status,'partial')
        self.assertEqual(len(rows),2)
        self.assertTrue(all(r['status']=='incomplete' and r['dollars'] is not None for r in rows))

    def test_refused(self):
        self.s.mode='refuse'
        status,rows=self.simulate(draws=3)
        self.assertEqual((status,len(self.s.calls)),('error',1))
        self.assertIsNone(rows[0]['dollars'])
        self.assertIsNone(rows[0]['total_dollars'])

if __name__=='__main__':unittest.main()
