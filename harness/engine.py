"""Use the installed function and change just its code object in memory."""
import ast, csv, hashlib, importlib, json, math, pathlib, sysconfig, types
from contextlib import contextmanager
import numpy as np
from functools import lru_cache

root = pathlib.Path(__file__).resolve().parents[1]
def rows():
    return list(csv.DictReader((root/'faults.tsv').open(),delimiter='\t'))

@lru_cache(None)
def source(module):
    path = pathlib.Path(sysconfig.get_paths()['purelib'],module.replace('.','/')+'.py')
    return path.read_text().splitlines()

def body(row, changed):
    lines = source(row['module'])[int(row['start'])-1:int(row['end'])]
    if changed:
        i = int(row['line'])-int(row['start'])
        assert lines[i].count(row['before']) == 1
        lines[i] = lines[i].replace(row['before'],row['after'])
    return '\n'.join(lines)

@contextmanager
def target(row, changed):
    obj = getattr(importlib.import_module(row['module']),row['function'])
    while hasattr(obj,'__wrapped__'):
        obj = obj.__wrapped__
    original = obj.__code__
    try:
        if changed:
            program = compile('\n'*(int(row['start'])-1)+body(row,True),original.co_filename,'exec')
            obj.__code__ = next(c for c in program.co_consts if isinstance(c,types.CodeType) and c.co_name == row['function'])
        yield getattr(importlib.import_module(row['module']),row['function'])
    finally:
        obj.__code__ = original

def call(row,fn,args,example=False):
    if row['module'].startswith('astropy'):
        args = [np.deg2rad(args[0]),*args[1:]]
    if row['module'].startswith('skimage'):
        if example:
            from skimage import data,color
            img = data.astronaut()
            if row['function'].startswith('xyz'):
                img = color.rgb2xyz(img)
            return np.asarray(fn(img))[0,0]
        args = [np.asarray([args[0]],float)]
    return np.asarray(fn(*args),float).reshape(-1)

def verify(row):
    values=[]
    for changed in [False,True]:
        with target(row,changed) as f:
            values.append(np.atleast_1d(call(row,f,json.loads(row['example']),True)))
    index = np.argmax(abs(values[0]-values[1]))
    a,b = [float(v[index]) for v in values]
    assert math.isfinite(a) and math.isfinite(b) and a!=b
    return int(index),a,b

if __name__ == '__main__':
    for r in rows():
        i,a,b = verify(r)
        assert [i,a,b]==[int(r['component']),float(r['clean']),float(r['faulty'])], r['id']
        print(r['id'],a,b)
