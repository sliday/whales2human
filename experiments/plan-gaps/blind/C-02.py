"""Packet 02. Usage: python -I calc.py DATA_DIR. Rule numbers refer to choices.md."""
import sys, os, json
import numpy as np, pandas as pd
D = sys.argv[1]; W = os.path.dirname(os.path.abspath(__file__))
CL = {'2002-09-11': {'sw02_254a': 40164, 'sw02_254b': 37731, 'sw02_254c': 38055}, '2010-08-10': {'pm10_222a': 44400, 'pm10_222b': 45360}, '2010-08-16': {'pm10_228a': 36960, 'pm10_228b': 43560},
      '2014-04-29': {'sw14_119a': 0, 'sw14_119b': 1870.17}, '2015-03-02': {'sw15_061b': 0, 'sw15_061c': 3833.84}, '2015-03-19': {'sw15_078a': 0, 'sw15_078b': 1224.22, 'sw15_078c': 2466.84, 'sw15_078d': 3053.39},
      '2015-03-31': {'sw15_090a': 0, 'sw15_090b': 1449.72}, '2015-04-01': {'sw15_091a': 0, 'sw15_091b': 2011.47}, '2018-05-20': {'sw18_140a': 0, 'sw18_140b': 2093.46}, '2021-08-03': {'sw21_215a': 0, 'sw21_215b': 13570.05}}

def load():
    f = W + '/extract.txt'
    if not os.path.exists(f):
        keys = tuple('"%s"' % t for v in CL.values() for t in v)
        with open(D + '/S429C/clall.txt') as s, open(f, 'w') as o:
            for l in s:
                if any(k in l for k in keys): o.write(l)
    d = pd.read_csv(f, sep=' ', header=None, names=['i', 't', 'tag', 'z'])
    return {k: g for k, g in d.groupby('tag')}

def hunts(g, clock):                                                       # rules 1, 2, 4, 5
    g = g.drop_duplicates('t').sort_values('t'); g = g[g.z >= 20]; t, z = g.t.values, g.z.values
    k = np.diff(t) > .2; u = np.r_[True, k] & np.r_[k, True]; t, z = t[u] + clock, z[u]
    c = np.r_[0, np.flatnonzero(np.diff(t) > 5) + 1, len(t)]; tr = [(a, b - 1) for a, b in zip(c[:-1], c[1:]) if b - a >= 10]
    m = []
    for a, b in tr:
        if m and t[a] - t[m[-1][1]] < 300: m[-1][1] = b
        else: m.append([a, b])
    out = []
    for a, b in m:
        if t[b] - t[a] < 600 or np.median(z[a:b+1]) < 200: continue
        q = ((t[a:b+1] - t[a]) // 60).astype(int); s = pd.Series(z[a:b+1]).groupby(q).mean()
        out.append(dict(s=t[a], e=t[b], m=s.index.values, z=s.values, depth=float(np.median(s.values)), leave=t[a] - z[a:a+5].mean() / 1.4))
    return out

def cue(h, cut, m0=5):                                                     # rule 6; cut = seconds after the first click
    k = (h['m'] >= m0) & (60 * (h['m'] + 1) <= cut)
    return float(np.median(h['z'][k])) if k.any() else None

def fit(c, col):                                                           # rule 9
    n = c.groupby('date').date.transform('size').values; w = 1 / n; X = np.c_[np.ones(len(c)), c['last'], c['mean3'], c[col]]; y = c.y.values
    r = np.sqrt(w)[:, None]; b = np.linalg.lstsq(X * r, y * r[:, 0], rcond=None)[0]; e = y - X @ b
    b0 = np.linalg.lstsq(X[:, :3] * r, y * r[:, 0], rcond=None)[0]; e0 = y - X[:, :3] @ b0
    return dict(slope=float(b[3]), wsse_drop_percent=float(100 * (1 - (w @ e**2) / (w @ e0**2))))

def run(first_minute=5, min_next=900):
    raw = load(); rows = []; H = {}; drop2002 = 0
    for date, v in CL.items():
        for tag, c in v.items():
            h = hunts(raw[tag], c)
            if date == '2002-09-11': k = [x for x in h if x['s'] >= 55200]; drop2002 += len(h) - len(k); h = k
            H[tag] = h
    ex = dict(listener_hunts=0, first_hunt=0, no_cue=0)
    for date, v in CL.items():
        for L in v:
            for k, h in enumerate(H[L]):
                ex['listener_hunts'] += 1
                if k == 0: ex['first_hunt'] += 1; continue
                cs = []
                for C in v:
                    if C == L: continue
                    hs = [x for x in H[C] if x['e'] - x['s'] >= 900]; i = [j for j, x in enumerate(hs) if x['s'] <= h['leave'] - 900]
                    if not i or h['leave'] - hs[i[-1]]['e'] > 3600: continue
                    lat = hs[i[-1]]; q = cue(lat, h['leave'] - lat['s'], first_minute)
                    if q is None: continue
                    nx = next((x for x in H[C] if x['s'] > lat['s'] and x['e'] - x['s'] >= min_next), None)
                    cs.append(dict(cue=q, going=lat['e'] > h['leave'], nx=nx is not None, wait=nx is not None and nx['s'] > h['leave'],
                                   cutc=cue(nx, h['leave'] - lat['s'], first_minute) if nx else None, full=cue(nx, 1e9, first_minute) if nx else None))
                if not cs: ex['no_cue'] += 1; continue
                p = [x for x in cs if x['wait'] and x['cutc'] is not None]; mean = lambda a, f: np.mean([x[f] for x in a]) if a else np.nan
                rows.append(dict(date=date, L=L, y=h['depth'], last=H[L][k-1]['depth'], mean3=np.mean([x['depth'] for x in H[L][max(0, k-3):k]]), cue=mean(cs, 'cue'), nc=len(cs), going=sum(x['going'] for x in cs),
                                 allwait=len(p) == len(cs), anywait=len(p) > 0, nonext=any(not x['nx'] for x in cs), started=any(x['nx'] and not x['wait'] for x in cs),
                                 next_cut=mean(p, 'cutc'), next_full=mean(p, 'full'), cue_p=mean(p, 'cue')))
    return pd.DataFrame(rows), ex, drop2002

if __name__ == '__main__':
    c, ex, d2 = run(); print('exclusions', ex, 'hunts dropped before 15:20', d2)
    print('CASES', len(c), 'companion cues', int(c.nc.sum()), 'still going', int(c.going.sum())); bl = c.groupby('L').size().to_dict(); print(bl)
    print('plan slope, all cases', fit(c, 'cue'))
    N = c[c.allwait]; out = [c[c.nonext], c[~c.nonext & c.started]]
    print('N', len(N), 'by date', N.groupby('date').size().to_dict(), '| out: a companion without a next hunt', len(out[0]), ', next hunt already started', len(out[1]))
    s = dict(latest=fit(N, 'cue'), next_cut=fit(N, 'next_cut'), next_whole=fit(N, 'next_full')); print(json.dumps(s, indent=1))
    A = c[c.anywait]; alt = {'at least one companion passes': dict(N=len(A), latest=fit(A, 'cue_p'), next_cut=fit(A, 'next_cut'), next_whole=fit(A, 'next_full'))}
    for nm, kw in {'next hunt of 600 s or more': dict(min_next=600), 'minutes from the 5th (index 4)': dict(first_minute=4)}.items():
        q = run(**kw)[0]; r = q[q.allwait]; alt[nm] = dict(cases=len(q), N=len(r), latest=fit(r, 'cue'), next_cut=fit(r, 'next_cut'), next_whole=fit(r, 'next_full'))
    q = c[~c.nonext | c.allwait]; nn = c[~c.started]; alt['also dives whose companion has no next hunt (latest only)'] = dict(N=len(nn), latest=fit(nn, 'cue'))
    print(json.dumps(alt, indent=1))
    more = 'latest' if s['latest']['slope'] > s['next_cut']['slope'] else 'next'; print('TELLS MORE:', more)
    json.dump(dict(counts=dict(cases=len(c), cases_by_listener=bl, companion_cues=int(c.nc.sum()), still_going=int(c.going.sum()), exclusions=ex, hunts_2002_before_1520=d2, N=len(N), N_by_date=N.groupby('date').size().to_dict(),
        not_in_N=dict(companion_without_next_hunt=len(out[0]), next_hunt_already_started=len(out[1]))), scores=dict(plan_slope_all_cases=fit(c, 'cue'), on_N=s, other_readings=alt),
        verdict='the %s hunt tells more' % more, verdict_reason='larger slope on the same N dives', blocked=None, saw_published_result=False), open(W + '/result.json', 'w'), indent=1, default=float)
