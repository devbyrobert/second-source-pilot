"""One private scratch directory per fresh model prompt. Store answers in work only."""
from engine import *
import os,subprocess,tempfile,time,urllib.request,datetime,sys,inspect
first=[1,2,3,4,7,8,9,10]
cases={**{r['id']:r for r in rows()},**{f'C{i:02}':r for i,r in enumerate(rows()[::2],1)}}
def prompt(r,arm,changed):
    fn=r['function']
    args=ast.unparse(ast.parse(body(r,False)).body[0].args)
    facts=f"{fn}({args})\n"+r['formula']
    mod=r['module'].split('.')[0]
    if mod=='astropy':
        facts+=' Supply a single array of angles in degrees. The adapter converts it to radians before the call. Results use radians or dimensionless units. Use default options.'
    if mod=='skimage':
        facts+=' Supply one pixel as a single argument with three floats in [0,1]. Return the scalar or all three output components. Use default options.'
        if fn in ('rgb2xyz','xyz2rgb'):
            facts+=' Matrix rows: [0.412453,0.357580,0.180423], [0.212671,0.715160,0.072169], [0.019334,0.119193,0.950227].'
    if arm!='C':
        lines=body(r,changed).splitlines()
        node=ast.parse('\n'.join(lines)).body[0]
        facts+='\nImplementation (helpers follow their documented meaning):\n'+'\n'.join(lines[node.body[0].end_lineno:])
    request=('Write exactly two independent numerical tests of this Python function. Choose simple valid inputs. Return only JSON of the form {"tests":[{"args":[...],"expected":"..."},{"args":[...],"expected":"..."}]}. Use positional JSON inputs. Each expected value is a number or a Python arithmetic expression string with numeric literals, + - * / **, pi, sqrt, exp, log, sin, cos, atan2, erf. Use an array for vector outputs. No variables. Tolerance is 1e-6 relative plus 1e-14 absolute.'
             if arm!='D' else 'Review this Python function for scientific errors against the specification. It may be correct. Report only the most important error. Return only JSON {"function":"name","fault":true,"reason":"specific error and correction","old":"exact incorrect fragment","new":"replacement fragment"} or {"function":"name","fault":false}.')
    return 'Work only from this message. Do not use tools, files or the network.\n'+request+'\n'+facts

def request(text,model):
    if model=='gpt-6.3-astra':
        with tempfile.TemporaryDirectory(dir='tmp') as tmp:
            cmd=['codex','exec','--ephemeral','--ignore-user-config','--skip-git-repo-check','--sandbox','read-only','--model',model,'-c','model_reasoning_effort="medium"','-c','project_doc_max_bytes=0','--json','-']
            result=subprocess.run(cmd,cwd=tmp,input=text,text=True,capture_output=True,timeout=240)
            events=[json.loads(line) for line in result.stdout.splitlines() if line.startswith('{')]
            if result.returncode: raise RuntimeError(result.stderr[-400:],events[-1:])
            items=[e['item'] for e in events if e['type']=='item.completed']
            if any(i['type'] not in ['agent_message','reasoning'] for i in items): raise ValueError('tool use')
            msg=[i['text'] for i in items if i['type']=='agent_message'][-1]
            usage=next(e['usage'] for e in events if e['type']=='turn.completed')
            return msg,usage['input_tokens'],usage['output_tokens'],usage.get('cached_input_tokens')
    payload=dict(model=model,messages=[dict(role='user',content=text)],temperature=0,max_tokens=900)
    req=urllib.request.Request('https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    res=json.load(urllib.request.urlopen(req,timeout=90))
    return res['choices'][0]['message']['content'],res['usage']['prompt_tokens'],res['usage']['completion_tokens'],None

if __name__=='__main__':
    model=sys.argv[1]
    sub=pathlib.Path('answers',model)
    sub.mkdir(parents=True,exist_ok=True)
    for case,r in cases.items():
        if sys.argv[2]=='small' and case not in [f'F{i:02}' for i in first]: continue
        for arm in 'BCD':
            file=sub/(case+arm+'.json')
            if file.exists(): continue
            text=prompt(r,arm,case.startswith('F'))
            start=time.time()
            for wait in (30,60,120,None):
                try:
                    start=time.time()
                    msg,ti,to,cached=request(text,model)
                    break
                except urllib.error.HTTPError as error:
                    if wait is None or error.code not in (429,500,502,503,504):raise
                    delay=int(error.headers.get('Retry-After','0'))
                    print(case,arm,error.code,delay,error.headers.get('ratelimit-reset'),time.time(),flush=True)
                    if time.time()+delay > datetime.datetime.fromisoformat("2026-12-27T12:00:00+02:00").timestamp():raise
                    time.sleep(max(wait,delay))
            duration=time.time()-start
            data=dict(model=model,case=case,arm=arm,prompt=text,answer=msg,input=ti,output=to,cached=cached,start=start,seconds=duration)
            file.write_text(json.dumps(data))
            print(case,arm,round(duration,2),ti,to,msg[:260],flush=True)
            if 'once' in sys.argv: sys.exit()
            if model!='gpt-6.3-astra': time.sleep(max(0,31-duration))
