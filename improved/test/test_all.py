"""Run: python3 test/test_all.py <inputs folder>. The estimator against statsmodels; a missing input must stop the run; a planted error must change the result."""
import sys, os, subprocess, tempfile, shutil, pandas as pd, statsmodels.formula.api as smf
H = os.path.dirname(os.path.abspath(__file__)); I = os.path.abspath(sys.argv[1]); R = os.path.join(H, '..', 'code', 'run_all.py')
t = tempfile.mkdtemp(); run = lambda i: subprocess.run([sys.executable, '-I', R, i, os.path.join(t, 'out'), os.path.join(t, 'p.csv')], capture_output=True, text=True)
assert run(I).returncode == 0; m = pd.read_csv(os.path.join(t, 'out/table2.tsv'), sep='\t').iloc[0]; d = pd.read_csv(os.path.join(t, 'p.csv'))
f = smf.ols('lgini ~ ai + lned + lncr + to + cg + fdi + C(c) + C(y)', d).fit(cov_type='cluster', cov_kwds=dict(groups=d.y, use_correction=False))
n = len(d); se = f.bse['ai'] * (10 / 9 * (n - 1) / (n - 6 - d.c.nunique())) ** .5
assert abs(f.params['ai'] / m.coefficient - 1) < 1e-4 and abs(se / m.se - 1) < 1e-4; print('passed: same coefficient and standard error with statsmodels', f.params['ai'], se)
j = os.path.join(t, 'inputs'); shutil.copytree(I, j); os.remove(os.path.join(j, 'hdr2122.csv')); r = run(j); assert r.returncode != 0 and 'hdr2122.csv' in r.stderr; print('passed: stops when an input is missing')
s = open(os.path.join(I, 'hdr2122.csv'), encoding='latin-1').read(); open(os.path.join(j, 'hdr2122.csv'), 'w', encoding='latin-1').write(s)
import json; p = os.path.join(j, 'wdi_archive/202112-SP.POP.TOTL.json'); q = json.load(open(p))
for x in q['source']['data']:
    if any(z['id'] == 'ISR' for z in x['variable']) and x['value']: x['value'] *= 10
json.dump(q, open(p, 'w')); assert run(j).returncode == 0
b = pd.read_csv(os.path.join(t, 'out/table2.tsv'), sep='\t').iloc[0]; assert abs(b.coefficient / m.coefficient - 1) > .05; print('passed: a planted error in the population of Israel moves the main number to', b.coefficient)
shutil.rmtree(t)
