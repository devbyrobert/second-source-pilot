"""Generate and validate the three proposed historical comparisons. No model calls."""
import ast, csv, datetime, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ARMS=('DR2','W2','CM')
CHECK=('Code and documentation can both be wrong. Write down the formula from the cited reference '
       'or from your knowledge of the field, check the units of each term and one limiting case, then compare.')
PREDICT={
    'DR2':'An explicit unit and limit check may improve review when source and documentation agree on a mistake.',
    'W2':'An explicit unit and limit check may help the writer challenge an incorrect example. It may also cause clean failures.',
    'CM':'Removing code and documentation may help when they agree on the wrong answer. Sparse reference information may also cause more clean failures.'
}
# Parameter notes contain no result, equation, example value, diagnosis or variant label.
PARAMS={
'H01':'Pr, Prandtl number, dimensionless. Gr, Grashof number based on cylinder height, dimensionless. L, cylinder length in m. D, cylinder diameter in m. Nu_vertical_plate_correlation, optional vertical plate correlation.',
'H02':'T, fluid temperature in K. Tc, critical temperature in K. sigma0, sigma1, sigma2, coefficients in N/m. n0, n1, n2, dimensionless exponents.',
'H03':'u, v, w, wind velocity components in m/s along the x, y and z axes. perturbation, boolean indicating whether inputs are fluctuations. axis, time axis index.',
'H04':'x and y, samples in the same measurement units. paired, boolean for repeated observations. eftype, effect size name.',
'H05':'L, average luminance in cd/m². X_0, horizontal angle in degrees. Y_0, vertical angle in degrees.',
'H06':'ii, integral image array in accumulated pixel units. start, top left coordinates in array indices. end, bottom right coordinates in array indices.',
'H07':'xyY, CIE xyY array. x and y are dimensionless chromaticities. Y is relative luminance on the reference scale.',
'H08':'wavelength, wavelength in micrometres. CO2_concentration, carbon dioxide concentration in parts per million.',
'H09':'RGB, reference-scale red, green and blue components, dimensionless. gamma, lightness exponent, dimensionless. Y_0, white reference luminance on the reference scale.',
'H10':'tdb, dry bulb air temperature in degrees Celsius. rh, relative humidity in percent.'
}
REFS={
'H01':('Popiel (2008), doi:10.1080/01457630801891557. Boetcher (2014), Natural Convection Heat Transfer From Vertical Cylinders.',
       'Popiel, Wojtkowiak and Bober (2007), doi:10.1016/j.expthermflusci.2007.07.003. Popiel (2008), doi:10.1080/01457630801891557. Boetcher (2014), Natural Convection Heat Transfer From Vertical Cylinders.'),
'H02':('Diky et al. (2013), doi:10.1021/ci4005699.',),
'H03':('Garratt (1994).',),
'H04':('Lakens (2013), doi:10.3389/fpsyg.2013.00863. Cumming (2013), Understanding the New Statistics.',
       'Lakens (2013), doi:10.3389/fpsyg.2013.00863. Cumming (2013), Understanding the New Statistics. https://osf.io/vbdah/'),
'H05':('Barten1999, Barten2003, Cowan2004, InternationalTelecommunicationUnion2015.',
       'Barten1999, Barten2003, Cowan2004, InternationalTelecommunicationUnion2015, Watson2012.'),
'H06':('None listed.',),
'H07':('CIETC1-482004h, Wikipedia2005.',),
'H08':('Bodhaine, Wood, Dutton and Slusser (1999).',),
'H09':('Sarifuddin2005, Sarifuddin2005a, Wikipedia2015.',
       'Sarifuddin2005, Sarifuddin2005a, Wikipedia2015, Sarifuddin2021.'),
'H10':('Magnus (1844), Tetens (1930), Murray (1967).','WMO (2024), Guide to Instruments and Methods of Observation.')
}
def sha(data):return hashlib.sha256(data).hexdigest()

def headers():
    # The request and no-tools lines come from the completed historical prompts.
    result={}
    with (ROOT/'runs.tsv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            if r['case']=='H01' and r['arm'] in ('BR','DR') and r['model']=='gpt-6.3-astra':
                result[r['arm']]=json.loads(r['prompt']).split('\n',2)[:2]
    return result

def make_prompt(r,arm,repaired,head):
    t=json.loads(r['fix_text' if repaired else 'parent_text'])
    intro,request=head['DR' if arm=='DR2' else 'BR']
    if arm in ('DR2','W2'):
        return '\n'.join([intro,CHECK,request,t])
    assert arm=='CM'
    node=ast.parse(t).body[0]
    # Keep parameter order and literal defaults without code annotations.
    for arg in node.args.args:arg.annotation=None
    signature=node.name+'('+ast.unparse(node.args)+')'
    key=r['id']
    return '\n'.join([intro,request,signature,PARAMS[key],'References',REFS[key][-1 if repaired else 0]])

def record(arm):
    if arm not in ARMS:raise ValueError('Unknown plan')
    path=ROOT/'history.tsv'
    with path.open(encoding='utf-8') as f:rows=list(csv.DictReader(f,delimiter='\t'))
    head=headers()
    tasks=[]
    for r in rows:
        for repaired in (False,True):
            case=('R' if repaired else 'H')+r['id'][1:]
            text=make_prompt(r,arm,repaired,head)
            tasks.append(dict(case=case,arm=arm,prompt=text,sha256=sha(text.encode())))
    if len(tasks)!=20:raise ValueError('Expected ten pairs')
    return dict(arm=arm,history_sha256=sha(path.read_bytes()),prediction=PREDICT[arm],
        first_draws=1,provider='openai',model='gpt-6.3-astra',reasoning='medium',
        design='H is the first parent. R is the repair. Use one fresh request per case, no tools. The prompt field alone is the user message.',
        rule='Tests on H must pass the repair and fail the parent. Count every clean failure. On R, any test failure is a control alarm. DR2 on H requires the named function and the historical diagnosis pattern. On R, any positive report is an alarm. Preserve disputed text. Exclude missing or invalid replies.',
        tasks=tasks)

def seal(arm,create=False):
    data=record(arm)
    target=ROOT/'seals'/(arm+'.json')
    check=target.with_suffix('.sha256')
    if create:
        stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
        raw=(json.dumps(dict(UTC=stamp,**data),indent=2,ensure_ascii=False)+'\n').encode()
        with target.open('xb') as f:f.write(raw)
        with check.open('x') as f:f.write(sha(raw)+'  '+target.name+'\n')
    raw=target.read_bytes()
    if sha(raw)!=check.read_text().split()[0]:raise ValueError('Prompt seal mismatch')
    saved=json.loads(raw)
    stamp=datetime.datetime.fromisoformat(saved.pop('UTC'))
    if saved!=data:raise ValueError('Prompt definition changed')
    return stamp.timestamp(),saved['tasks']

if __name__=='__main__':
    import sys
    for arm in ARMS:
        _,jobs=seal(arm,sys.argv[1:]==['seal'])
        print(arm,'sealed messages',len(jobs),'distinct',len(set(j['prompt'] for j in jobs)))
