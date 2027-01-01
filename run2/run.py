"""Send the sealed prompts with the unchanged runner of the pilot. Only the task list is ours.
usage: run.py MODEL TAG DOLLARS [--smoke] [--draw N] [--only case:arm,...]
Tasks with a complete or cut reply in an earlier ledger of the same kind and draw are not sent again."""
import hashlib, json, sys, glob
from decimal import Decimal
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'harness'))
import api_run
PRICE={'gpt-6.3-astra':('8','0.40','10','40','medium'),'gpt-6.2-sol':('2','0.10','2.5','10','medium'),
 'gpt-6-luna':('0.10','0.01','0.125','0.50','medium'),'gpt-5.2':('1.75','0.175','1.75','14','medium'),
 'gpt-4.1':('2','0.50','2','8',None)}
argv=sys.argv[1:]
model,tag,limit=argv[:3]
smoke='--smoke' in argv
draw=int(argv[argv.index('--draw')+1]) if '--draw' in argv else 1
seal=dict(l.split()[::-1] for l in open(HERE/'seal.sha256'))
for name,h in seal.items():assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==h,name
items=[json.loads(l) for l in open(HERE/'prompts.jsonl')]
kind='smoke' if smoke else 'full'
(HERE/'ledger').mkdir(exist_ok=True)
old=[json.loads(l) for p in glob.glob(str(HERE/'ledger'/'*.jsonl')) for l in open(p)]
done=set()
for p in glob.glob(str(HERE/'ledger'/(kind+'-'+model+'-d%d-*.jsonl'%draw))):
    done|={(r['case'],r['arm']) for r in map(json.loads,open(p)) if r['status'] in (('complete',) if '--retry-cut' in argv else ('complete','incomplete'))}
spent=sum(Decimal(r['dollars']) for r in old if r['dollars'])
assert spent+Decimal(limit)<=60,('cap',spent)
pick=[i for i in items if (not smoke or i['case'] in ('F01','F02','C01')) and (i['case'],i['arm']) not in done]
if '--only' in argv:
    want={tuple(x.split(':')) for x in argv[argv.index('--only')+1].split(',')}
    pick=[i for i in pick if (i['case'],i['arm']) in want]
if '--arms' in argv:pick=[i for i in pick if i['arm'] in argv[argv.index('--arms')+1].split(',')]
inp,cached,write,out,effort=PRICE[model]
def tasks(o):
    for i in pick:
        yield dict(provider='openai',model=model,case=i['case'],arm=i['arm'],draw=draw,prompt=i['prompt'],reasoning=o.reasoning,max_tokens=o.max_tokens)
api_run.tasks=tasks
args=['--provider','openai','--model',model,'--arms','-','--jobs','6','--max-tokens',argv[argv.index('--max-tokens')+1] if '--max-tokens' in argv else '8000','--input-price',inp,'--cached-price',cached,
      '--write-price',write,'--output-price',out,'--dollars',limit,'--out',str(HERE/'ledger'/f'{kind}-{model}-d{draw}-{tag}.jsonl')]
if effort:args+=['--reasoning',effort]
if not pick:sys.exit('nothing to send')
print(model,len(pick),'calls',api_run.run(api_run.options(args)))
