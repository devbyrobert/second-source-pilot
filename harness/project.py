"""Run project tests locally. Save test identities for the paired comparison."""
from ask import cases, first
from engine import *
import os, pytest, time, sys, contextlib, doctest, io
lib=pathlib.Path(sysconfig.get_paths()['purelib'])
paths={'fluids':'fluids-1.2.0/tests/test_core.py','ht':'ht-1.1.0/tests/test_conv_internal.py','chemicals':'chemicals-1.3.2/tests/test_vapor_pressure.py','scipy':lib/'scipy/spatial/tests/test_distance.py','skimage':lib/'skimage/color/tests/test_colorconv.py','astropy':lib/'astropy/stats/tests/test_circstats.py'}

class Record:
    def __init__(self):
        self.items={}
    def pytest_runtest_logreport(self,report):
        if report.when=='call':
            self.items[report.nodeid]=report.outcome
        elif report.failed: raise RuntimeError(report.nodeid)

def run(r,changed):
    p=r['module'].split('.')[0]
    with target(r,changed):
        if p=='seawater':
            mod=importlib.import_module(r['module'])
            out={}
            for t in doctest.DocTestFinder().find(mod):
                if not t.examples: continue
                runner=doctest.DocTestRunner(optionflags=doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE)
                out[t.name]='failed' if runner.run(t).failed else 'passed'
            return out
        rec=Record()
        path=pathlib.Path(paths[p]).resolve()
        args=[str(path),'--import-mode=importlib','--noconftest','-p','no:cacheprovider','--disable-warnings','--tb=short','-q']
        if p=='scipy': args.extend(['-k','correlation or braycurtis or dice or seuclidean or jensenshannon or minkowski'])
        code=pytest.main(args,plugins=[rec])
        if code not in (0,1) or not rec.items: raise RuntimeError((p,code))
        return rec.items

if __name__=='__main__':
    pathlib.Path('project').mkdir(exist_ok=True)
    for case,r in cases.items():
        if 'small' in sys.argv and case not in [f'F{i:02}' for i in first]: continue
        file=pathlib.Path('project',case+'.json')
        if file.exists():continue
        start=time.time()
        with file.with_suffix('.log').open('w') as stream, contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
            a=run(r,False)
            b=run(r,case.startswith('F'))
        assert a.keys()==b.keys()
        fails=[x for x in a if a[x]=='failed']
        catches=[x for x in a if a[x]=='passed' and b[x]=='failed']
        info=dict(start=start,seconds=time.time()-start,tests=len(a),passed=list(a.values()).count('passed'),false=fails,caught=catches)
        file.write_text(json.dumps(info))
        print(case,len(a),len(fails),len(catches),round(info['seconds'],2),flush=True)
