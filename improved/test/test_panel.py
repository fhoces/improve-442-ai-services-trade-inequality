"""Run: python3 test/test_panel.py <inputs folder>. Added at the second check, 25 December 2026.
The panel itself, computed here a second way from the raw files: AI per head for the countries whose names differ between sources, and single values that Table 1 of the paper prints."""
import sys, os, json, subprocess, tempfile, openpyxl, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); I = os.path.abspath(sys.argv[1]); t = tempfile.mkdtemp()
R = sys.argv[2] if len(sys.argv) > 2 else os.path.join(H, '..', 'code', 'run_all.py')
r = subprocess.run([sys.executable, '-I', R, I, os.path.join(t, 'out'), os.path.join(t, 'p.csv')], capture_output=True, text=True); assert r.returncode == 0, r.stderr
d = pd.read_csv(os.path.join(t, 'p.csv')).set_index(['c', 'y'])
pop = {}
for x in json.load(open(os.path.join(I, 'wdi_archive/202112-SP.POP.TOTL.json')))['source']['data']:
    k = {z['concept']: z['id'] for z in x['variable']}; pop[k['Country'], int(k['Time'][2:])] = x['value']
rows = {str(q[0]).strip(): q[1:12] for q in openpyxl.load_workbook(os.path.join(I, 'aiindex/quid2019.xlsx'), read_only=True, data_only=True)['4.2.2.'].iter_rows(values_only=True)}
assert [int(v) for v in rows['Row Labels']] == list(range(2009, 2020))
bad = []; n = 0
for name, c in {'South Korea': 'KOR', 'Hong Kong': 'HKG', 'Russia': 'RUS', 'Turkey': 'TUR', 'Czech Republic': 'CZE', 'Slovakia': 'SVK', 'Egypt': 'EGY', 'Iran': 'IRN', 'Vietnam': 'VNM', 'Israel': 'ISR', 'United States': 'USA'}.items():
    for y in d.loc[c].index:
        want = sum(v or 0 for v in rows[name][max(0, y - 2013):y - 2008]) / pop[c, y]; n += 1
        if abs(d.ai[c, y] - want) > 1e-9 * max(1, want): bad.append(f'{c} {y}: {d.ai[c, y]:.4f}, not {want:.4f}')
print(f'AI per head, {n} country-years of 11 countries:', 'passed' if not bad else 'FAILED ' + '; '.join(bad[:3]))
for c, y, k, v, q in [('ARG', 2015, 'to', 22.49, 2), ('SDN', 2014, 'cr', 8.15, 2), ('CYP', 2016, 'cr', 217.54, 2), ('MLT', 2011, 'fdi', 80.99, 2), ('LUX', 2014, 'dy5', 86255, 0), ('ZAF', 2013, 'dp10', 53.17, 2), ('ZAF', 2010, 'gini', 72.88, 2)]:
    ok = round(d.at[(c, y), k], q) == v; bad += [] if ok else [k]
    print(f'{k}, {c} {y}, against a value printed in Table 1:', 'passed' if ok else 'FAILED', round(d.at[(c, y), k], q), v)
sys.exit(1 if bad else 0)
