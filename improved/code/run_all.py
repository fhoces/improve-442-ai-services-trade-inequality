"""Study 442: AI investment per head and income inequality, from public data.
Run: python3 code/run_all.py <inputs folder> [output folder]
Every choice is in log/frozen.txt and out/choices.tsv."""
import sys, os, json, zipfile, tempfile
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 2: sys.exit('Give the inputs folder: python3 code/run_all.py <inputs folder> [output folder]')
I = sys.argv[1]; O = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'out')
WB = {'to': 'NE.TRD.GNFS.ZS', 'cr': 'FD.AST.PRVT.GD.ZS', 'fdi': 'BX.KLT.DINV.WD.GD.ZS', 'pop': 'SP.POP.TOTL'}
need = ['paper/work1135.pdf', 'aiindex/quid2019.xlsx', 'wiid/wiidcountry_1.zip', 'look/pwt_a', 'hdr2122.csv'] + \
       [f'wdi_archive/{v}-{k}.json' for v in ('202112', '202207') for k in WB.values()]
miss = [f for f in need if not os.path.exists(os.path.join(I, f))]
if miss: sys.exit('STOP. Missing input(s), see inputs/SOURCES.tsv: ' + ', '.join(miss))
os.makedirs(O, exist_ok=True)
CTL = ['lned', 'lncr', 'to', 'cg', 'fdi']; OUT = ['dy1', 'dy5', 'dy10', 'dp1', 'dp5', 'dp10']
ALIAS = {'Hong Kong SAR': 'HKG', 'Hong Kong': 'HKG', 'Korea': 'KOR', 'South Korea': 'KOR', 'Türkiye': 'TUR', 'Turkey': 'TUR',
         'Czechia': 'CZE', 'Czech Republic': 'CZE', 'Slovakia': 'SVK', 'Russia': 'RUS', 'Egypt': 'EGY', 'Iran': 'IRN', 'Venezuela': 'VEN',
         'Moldova': 'MDA', 'Vietnam': 'VNM', 'North Macedonia': 'MKD'}

# ---- inputs
def wdi(edition, series):
    r = json.load(open(os.path.join(I, f'wdi_archive/{edition}-{series}.json')))
    if r['pages'] != 1: sys.exit('STOP. World Bank file is not complete: ' + series)
    v, n = {}, {}
    for x in r['source']['data']:
        q = {z['concept']: z for z in x['variable']}
        v[(q['Country']['id'], int(q['Time']['id'][2:]))] = x['value']; n[q['Country']['value']] = q['Country']['id']
    return pd.Series(v, dtype=float), n
NAME = wdi('202112', WB['pop'])[1]; code = lambda c: ALIAS.get(c) or NAME.get(c)

def table_a3():
    import fitz
    t = ''.join(p.get_text() for p in fitz.open(os.path.join(I, 'paper/work1135.pdf')))
    i = t.rindex('Table A3'); b = [x.strip() for x in t[i:t.index('The country groups follow', i)].split('\n')[1:]]
    names = [x for x in b if x and 'economies' not in x]
    bad = [x for x in names if not code(x)]
    if bad: sys.exit('STOP. Country names of Table A3 without a code: ' + ', '.join(bad))
    return sorted({code(x) for x in names})
C = table_a3()
full = pd.MultiIndex.from_product([C, range(1990, 2021)], names=['c', 'y'])

def ai_table():
    a = pd.read_excel(os.path.join(I, 'aiindex/quid2019.xlsx'), sheet_name='4.2.2.', header=None)
    h = a.index[a[0] == 'Row Labels'][0]; years = [int(x) for x in a.loc[h].iloc[1:12]]
    a = a.loc[h + 1:].dropna(subset=[0]).set_index(0).iloc[:, :11].astype(float).fillna(0); a.columns = years
    a = a.drop(index='Grand Total'); out = [c for c in a.index if code(c) not in C]
    a = a[[code(c) in C for c in a.index]]; a.index = [code(c) for c in a.index]
    return a.reindex(C).fillna(0), out
AI, AI_OUT = ai_table()

def base(edition):
    with zipfile.ZipFile(os.path.join(I, 'wiid/wiidcountry_1.zip')) as z, tempfile.TemporaryDirectory() as t:
        w = pd.read_stata(z.extract('wiidcountry.dta', t))
    w['year'] = w.year.astype(int); w = w[w.c3.isin(C) & w.year.between(1990, 2020)].groupby(['c3', 'year']).first()
    d = pd.DataFrame({k: w[k].reindex(full).astype(float).values for k in ['gini', 'gini_std'] + OUT}, index=full)
    for k in ('to', 'cr', 'fdi'): d[k] = wdi(edition, WB[k])[0].reindex(full).values
    p = pd.read_stata(os.path.join(I, 'look/pwt_a')); p['year'] = p.year.astype(int)
    d['cg'] = p.set_index(['countrycode', 'year']).csh_g.reindex(full).astype(float).values
    u = pd.read_csv(os.path.join(I, 'hdr2122.csv'), encoding='latin-1').set_index('iso3')
    d['ed'] = [(min(u.at[c, f'eys_{y}'] / 18, 1) + u.at[c, f'mys_{y}'] / 15) / 2 for c, y in full]
    return d

def panel(d, raw_gini=False):
    g = d.groupby(level=0); x = d.copy(); dep = ['gini', 'gini_std'] + OUT; con = ['to', 'cr', 'fdi', 'cg', 'ed']
    if not raw_gini: x[dep] = g[dep].transform(lambda s: s.interpolate(limit_area='inside'))
    x[con] = g[con].transform(lambda s: s.interpolate(limit_direction='both'))
    pop = wdi('202112', WB['pop'])[0].reindex(full)
    tot = lambda c, y, a, b: sum(AI.at[c, q] for q in range(y - a, y - b + 1) if q in AI.columns)
    x['ai_total'] = [tot(c, y, 4, 0) for c, y in full]; x['ai'] = x.ai_total / pop.values
    x['ai_lag'] = np.array([tot(c, y, 5, 1) for c, y in full]) / pop.values
    return x

# ---- estimation
from scipy.stats import t as T
def ols(x, y, k='ai', fe=True):
    x = x.dropna(subset=[y, k] + CTL); c, yr = x.index.get_level_values(0), x.index.get_level_values(1)
    D = [pd.get_dummies(yr, drop_first=fe).values.astype(float)]
    if fe: D.append(pd.get_dummies(c).values.astype(float))
    X = np.column_stack([x[[k] + CTL].values] + D); Y = x[y].values; s = np.abs(X).max(0); X = X / s
    B = np.linalg.pinv(X.T @ X); b = B @ X.T @ Y; e = Y - X @ b; G = len(set(yr)); n = len(Y); K = 6 + (len(set(c)) if fe else 1)
    M = sum(np.outer(v, v) for v in (X[yr == g].T @ e[yr == g] for g in sorted(set(yr))))
    V = B @ M @ B * G / (G - 1) * (n - 1) / (n - K)
    se = np.sqrt(V[0, 0]) / s[0]; co = b[0] / s[0]
    return dict(coefficient=co, se=se, p=2 * T.sf(abs(co / se), G - 1), r2=1 - e @ e / ((Y - Y.mean()) ** 2).sum(), rows=n, countries=len(set(c)))
r4 = lambda v: round(v + 0.0, 4)
passes = lambda r: r4(r['coefficient']) == 0.0005 and r4(r['se']) == 0.0002 and 0.01 < r['p'] < 0.05
def prep(x, a=2010, b=2019, cut=False, gini='gini'):
    x = x[(x.index.get_level_values(1) >= a) & (x.index.get_level_values(1) <= b)].dropna(subset=[gini]).copy()
    if cut:
        for k in ['ai', 'to', 'cr', 'fdi', 'cg', 'ed']: x[k] = x[k].clip(x[k].quantile(.01), x[k].quantile(.99))
    x['lgini'] = np.log(x[gini]); x['lncr'] = np.log(x.cr); x['lned'] = np.log(x.ed); return x

d = base('202112'); P = panel(d); M = prep(P); tg = pd.read_csv(os.path.join(HERE, 'targets.tsv'), sep='\t')
rows = [dict(column=t.column, outcome=t.outcome, printed=t.coefficient, printed_se=t.se, **ols(M, t.outcome)) for t in tg.itertuples()]
main = pd.DataFrame(rows); main['within_4_percent'] = (main.coefficient / main.printed - 1).abs() <= .04; m = rows[0]
V = {'main': (M, 'ai'), 'V1 sum t-5 to t-1': (M, 'ai_lag'), 'V2 cut at 1 and 99': (prep(P, cut=True), 'ai'), 'V3 2010-2018, cut': (prep(P, b=2018, cut=True), 'ai'),
     'V4 2010-2018': (prep(P, b=2018), 'ai'), 'V5 Gini not interpolated': (prep(panel(d, True)), 'ai'), 'V6 gini_std': (prep(P, gini='gini_std'), 'ai'),
     'V7 World Bank July 2022': (prep(panel(base('202207'))), 'ai'), 'V8 2013-2019': (prep(P, a=2013), 'ai')}
var = pd.DataFrame([dict(version=k, **(r := ols(x, 'lgini', a)), rule=passes(r)) for k, (x, a) in V.items()])
M['level'] = M.gini; f = {'T1 AI not per head': ols(M, 'lgini', 'ai_total'), 'T2 Gini in levels': ols(M, 'level'), 'T3 no country effects': ols(M, 'lgini', fe=False)}
rng = np.random.default_rng(442); n = 0
for _ in range(200):
    q = dict(zip(C, rng.permutation(C))); z = M.copy(); z['ai'] = P.ai.reindex([(q[c], y) for c, y in M.index]).values; n += passes(ols(z, 'lgini'))
L = []; ck = lambda s, a, b, ok: L.append(f"{'passed' if ok else 'FAILED'}\t{s}\t{a}\t{b}")
ck('main (a): coefficient, rounds to the printed', f"{m['coefficient']:.6f}", 0.0005, r4(m['coefficient']) == .0005)
ck('main (b): standard error, rounds to the printed', f"{m['se']:.6f}", 0.0002, r4(m['se']) == .0002)
ck('main (c): p value for two stars', f"{m['p']:.4f}", '0.01 to 0.05', .01 < m['p'] < .05)
ck('R-squared to two digits', f"{m['r2']:.4f}", 0.9806, round(m['r2'], 2) == .98)
ck('countries', m['countries'], 86, m['countries'] == 86); ck('observations', m['rows'], 701, m['rows'] == 701)
for r in main.iloc[1:].itertuples(): ck(f'column {r.column}, within 4 percent', f'{r.coefficient:.4f} ({r.se:.4f})', f'{r.printed} ({r.printed_se})', r.within_4_percent)
ck('smallest and largest Gini', f'{M.gini.min():.2f} {M.gini.max():.2f}', '15.16 72.88', (round(M.gini.min(), 2), round(M.gini.max(), 2)) == (15.16, 72.88))
ck('mean and s.d. of AI per head, within 4 percent', f'{M.ai.mean():.2f} {M.ai.std():.2f}', '5.10 13.67', abs(M.ai.mean() / 5.10 - 1) < .04 and abs(M.ai.std() / 13.67 - 1) < .04)
for k, r in f.items(): ck(k + ': must not pass the rule', f"{r['coefficient']:.3g} ({r['se']:.3g})", 'rule not met', not passes(r))
ck('T4 AI given to other countries at random: share that passes', n / 200, 'at most 0.10', n / 200 <= .1)
ok = passes(m); L.append(f"MAIN NUMBER: {'match' if ok else 'miss'}")
open(os.path.join(O, 'checks.txt'), 'w').write('result\tcheck\tours\tpaper or rule\n' + '\n'.join(L) + '\n')
main.to_csv(os.path.join(O, 'table2.tsv'), sep='\t', index=False, float_format='%.6g'); var.to_csv(os.path.join(O, 'variants.tsv'), sep='\t', index=False, float_format='%.6g')
a1 = M[M.index.get_level_values(0) != 'ISR']; a2 = M.copy(); a2['ai'] = a2.ai.clip(upper=65.01)   # after the fact, to explain the miss
a3 = a2[a2.index.get_level_values(1) < 2019]   # added at the second check, 25 December 2026
dia = pd.DataFrame([dict(after_the_fact='without Israel', **ols(a1, 'lgini')), dict(after_the_fact='AI per head capped at 65.01, the largest value of Table 1', **ols(a2, 'lgini')),
                    dict(after_the_fact='the same cap, years 2010 to 2018', **ols(a3, 'lgini'))])
dia['ai_mean'] = [q.ai.mean() for q in (a1, a2, a3)]; dia['ai_sd'] = [q.ai.std() for q in (a1, a2, a3)]
# Table 1 beside our panel, with and without 2019 (added at the second check; it changes no choice)
t1 = pd.read_csv(os.path.join(HERE, 'table1_printed.tsv'), sep='\t'); M8 = M[M.index.get_level_values(1) < 2019]
for w, q in (('2010_2019', M), ('2010_2018', M8)): t1['mean_' + w] = [q[k].mean() for k in t1.variable]; t1['sd_' + w] = [q[k].std() for k in t1.variable]
t1.to_csv(os.path.join(O, 'table1.tsv'), sep='\t', index=False, float_format='%.5g')
dia.to_csv(os.path.join(O, 'diagnostics.tsv'), sep='\t', index=False, float_format='%.6g')
open(os.path.join(O, 'notes.txt'), 'w').write('Countries in the AI table that are not in Table A3 and are left out: ' + ', '.join(AI_OUT) + '\n')
if len(sys.argv) > 3: M.reset_index().to_csv(sys.argv[3], index=False)
print('\n'.join(L)); print(var.to_string(index=False)); print(dia.to_string(index=False))
