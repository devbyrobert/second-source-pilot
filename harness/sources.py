import urllib.request as u,hashlib,tarfile,json,pathlib
for n,v in [('fluids','1.2.0'),('ht','1.1.0'),('chemicals','1.3.2'),('seawater','3.3.5')]:
 d=json.load(u.urlopen('https://pypi.org/pypi/'+n+'/'+v+'/json'))
 entry=next(z for z in d['urls'] if z['packagetype']=='sdist')
 path=pathlib.Path(entry['filename'])
 if not path.exists():path.write_bytes(u.urlopen(entry['url']).read())
 assert hashlib.sha256(path.read_bytes()).hexdigest()==entry['digests']['sha256']
 with tarfile.open(path) as t:
  files=[x for x in t if '/tests/' in x.name and x.isfile() and x.name.endswith('.py')]
  print(n,len(files),[x.name for x in files if any(y in x.name for y in ['core','conv_internal','vapor_pressure','eos80']) or n=='seawater'],flush=True)
  for x in files: t.extract(x,filter='data')
