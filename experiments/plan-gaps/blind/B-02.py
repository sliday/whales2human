"""Packet 02. usage: python -I calc.py DATA_FOLDER"""
import sys, json
import numpy as np, pandas as pd

GROUPS = {
 '2002-09-11': {'sw02_254a': 40164, 'sw02_254b': 37731, 'sw02_254c': 38055},
 '2010-08-10': {'pm10_222a': 44400, 'pm10_222b': 45360},
 '2010-08-16': {'pm10_228a': 36960, 'pm10_228b': 43560},
 '2014-04-29': {'sw14_119a': 0, 'sw14_119b': 1870.17},
 '2015-03-02': {'sw15_061b': 0, 'sw15_061c': 3833.84},
 '2015-03-19': {'sw15_078a': 0, 'sw15_078b': 1224.22, 'sw15_078c': 2466.84, 'sw15_078d': 3053.39},
 '2015-03-31': {'sw15_090a': 0, 'sw15_090b': 1449.72},
 '2015-04-01': {'sw15_091a': 0, 'sw15_091b': 2011.47},
 '2018-05-20': {'sw18_140a': 0, 'sw18_140b': 2093.46},
 '2021-08-03': {'sw21_215a': 0, 'sw21_215b': 13570.05},
}

def load(data):
    tags = [t for g in GROUPS.values() for t in g]
    parts = []
    for c in pd.read_csv(data + '/S429C/clall.txt', sep=' ', header=None, skiprows=1,
                         names=['i', 'sss', 'tag', 'z'], usecols=['sss', 'tag', 'z'], chunksize=2_000_000):
        parts.append(c[c.tag.isin(tags)])
    return pd.concat(parts)

def hunts(t, z):
    """list of hunts; each has t0, t1, leave, depth, minute numbers and minute depths"""
    t, i = np.unique(t, return_index=True); z = z[i]
    k = z >= 20; t, z = t[k], z[k]
    near = np.diff(t) <= 0.2
    usual = ~(np.r_[False, near] | np.r_[near, False])
    t, z = t[usual], z[usual]
    cut = np.flatnonzero(np.diff(t) > 5) + 1
    trains = [(a, b) for a, b in zip(np.r_[0, cut], np.r_[cut, len(t)]) if b - a >= 10]
    spans = []
    for a, b in trains:
        if spans and t[a] - t[spans[-1][1] - 1] < 300: spans[-1][1] = b
        else: spans.append([a, b])
    out = []
    for a, b in spans:
        tt, zz = t[a:b], z[a:b]
        if tt[-1] - tt[0] < 600 or np.median(zz) < 200: continue
        m = ((tt - tt[0]) // 60).astype(int)
        mins = np.unique(m)
        md = np.array([zz[m == q].mean() for q in mins])
        out.append(dict(t0=tt[0], t1=tt[-1], leave=tt[0] - zz[:5].mean() / 1.4,
                        depth=np.median(md), mins=mins, md=md))
    return out

def cue(h, elapsed):
    k = (h['mins'] >= 5) & (60 * (h['mins'] + 1) <= elapsed)
    return np.median(h['md'][k]) if k.any() else np.nan

def fit(rows, col, w=None):
    y = np.array([r['y'] for r in rows]); X = np.array([[1, r['last'], r['mean3'], r[col]] for r in rows])
    d = pd.Series([r['date'] for r in rows]); n = d.map(d.value_counts()).to_numpy()
    s = np.sqrt(1 / n)
    return np.linalg.lstsq(X * s[:, None], y * s, rcond=None)[0]

def heldout(rows, col):
    """mean over dates of mean absolute error, date held out; col None = own history only"""
    errs = []
    for d in sorted({r['date'] for r in rows}):
        tr = [r for r in rows if r['date'] != d]; te = [r for r in rows if r['date'] == d]
        c = col or 'zero'
        b = fit(tr, c)
        errs.append(np.mean([abs(r['y'] - b @ [1, r['last'], r['mean3'], r[c]]) for r in te]))
    return float(np.mean(errs))

def main(data):
    df = load(data)
    H = {}
    for d, g in GROUPS.items():
        for tag, off in g.items():
            x = df[df.tag == tag]
            hs = hunts(x.sss.to_numpy() + off, x.z.to_numpy())
            if d == '2002-09-11': hs = [h for h in hs if h['t0'] >= 55200]
            H[tag] = hs
    cases = []; ncomp = going = 0; nohistory = nocue = 0; per = {}
    for d, g in GROUPS.items():
        for tag in g:
            hs = H[tag]; per[tag] = 0
            for j, h in enumerate(hs):
                L = h['leave']; comps = []
                for o in g:
                    if o == tag: continue
                    long = [q for q in H[o] if q['t1'] - q['t0'] >= 900]
                    began = [k for k, q in enumerate(long) if q['t0'] <= L - 900]
                    if not began: continue
                    k = began[-1]; q = long[k]
                    if q['t1'] < L - 3600: continue
                    c = cue(q, L - q['t0'])
                    if np.isnan(c): continue
                    nx = long[k + 1] if k + 1 < len(long) else None
                    status = 'none' if nx is None else ('open' if nx['t0'] > L else 'started')
                    comps.append(dict(cue=c, going=q['t1'] > L, status=status,
                                      next_cut=cue(nx, L - q['t0']) if nx else np.nan,
                                      next_all=cue(nx, np.inf) if nx else np.nan))
                if j == 0: nohistory += 1; continue
                if not comps: nocue += 1; continue
                per[tag] += 1; ncomp += len(comps); going += sum(c['going'] for c in comps)
                prev = [p['depth'] for p in hs[max(0, j - 3):j]]
                ok = [c for c in comps if c['status'] == 'open']
                r = dict(date=d, tag=tag, y=h['depth'], last=prev[-1], mean3=np.mean(prev), zero=0.0,
                         cue=np.mean([c['cue'] for c in comps]), ncomp=len(comps),
                         st=[c['status'] for c in comps], all_open=len(ok) == len(comps), any_open=bool(ok))
                r['next'] = np.mean([c['next_cut'] for c in comps]); r['next_whole'] = np.mean([c['next_all'] for c in comps])
                if ok:
                    r['cue_b'] = np.mean([c['cue'] for c in ok]); r['next_b'] = np.mean([c['next_cut'] for c in ok])
                    r['nextw_b'] = np.mean([c['next_all'] for c in ok])
                cases.append(r)
    sub = [r for r in cases if r['all_open']]; subb = [r for r in cases if r['any_open']]
    out = dict(counts=dict(hunts=sum(map(len, H.values())), cases=len(cases), first_hunts=nohistory, no_cue=nocue,
                           companion_hunts=ncomp, still_going=going, per_listener=per, N=len(sub),
                           N_by_date=pd.Series([r['date'] for r in sub]).value_counts().sort_index().to_dict(),
                           not_N_next_already_started=sum(('started' in r['st']) and not r['all_open'] for r in cases),
                           not_N_only_no_next_on_record=sum(('started' not in r['st']) and not r['all_open'] for r in cases),
                           N_any_companion=len(subb)),
               scores=dict(slope_all_cases_latest=fit(cases, 'cue')[3],
                           slope_N_latest=fit(sub, 'cue')[3], slope_N_next=fit(sub, 'next')[3],
                           slope_N_next_whole_hunt=fit(sub, 'next_whole')[3],
                           alt_any=dict(latest=fit(subb, 'cue_b')[3], next_cut=fit(subb, 'next_b')[3], next_whole=fit(subb, 'nextw_b')[3]),
                           heldout_error_m=dict(own=heldout(sub, None), latest=heldout(sub, 'cue'), next=heldout(sub, 'next'),
                                                next_whole=heldout(sub, 'next_whole'))))
    print(json.dumps(out, indent=1, default=float))
    return out

if __name__ == '__main__':
    main(sys.argv[1])
