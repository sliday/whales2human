"""Packet 02: latest against next hunt of the companion. usage: python -I calc.py DATA_FOLDER [EXTRACT_CSV]"""
import sys, os, json
import numpy as np, pandas as pd
from collections import Counter

DATES = {'2002-09-11': dict(sw02_254a=40164, sw02_254b=37731, sw02_254c=38055),
 '2010-08-10': dict(pm10_222a=44400, pm10_222b=45360), '2010-08-16': dict(pm10_228a=36960, pm10_228b=43560),
 '2014-04-29': dict(sw14_119a=0, sw14_119b=1870.17), '2015-03-02': dict(sw15_061b=0, sw15_061c=3833.84),
 '2015-03-19': dict(sw15_078a=0, sw15_078b=1224.22, sw15_078c=2466.84, sw15_078d=3053.39),
 '2015-03-31': dict(sw15_090a=0, sw15_090b=1449.72), '2015-04-01': dict(sw15_091a=0, sw15_091b=2011.47),
 '2018-05-20': dict(sw18_140a=0, sw18_140b=2093.46), '2021-08-03': dict(sw21_215a=0, sw21_215b=13570.05)}
TAGS = {t for v in DATES.values() for t in v}

ext = sys.argv[2] if len(sys.argv) > 2 else None
if ext and os.path.exists(ext): df = pd.read_csv(ext)
else:
    parts = [c[c.tag.isin(TAGS)] for c in pd.read_csv(os.path.join(sys.argv[1], 'S429C', 'clall.txt'), sep=' ', header=0,
             names=['i', 't', 'tag', 'z'], usecols=['t', 'tag', 'z'], chunksize=1_000_000)]
    df = pd.concat(parts)
    if ext: df.to_csv(ext, index=False)

class Hunt: pass
def hunts(t, z, off):
    o = np.argsort(t, kind='stable'); t, z = t[o], z[o]
    k = np.r_[True, np.diff(t) > 0]; t, z = t[k], z[k]; k = z >= 20; t, z = t[k], z[k]
    g = np.diff(t); us = np.r_[True, g > .2] & np.r_[g > .2, True]; t, z = t[us]+off, z[us]
    br = np.flatnonzero(np.diff(t) > 5); a = np.r_[0, br+1]; b = np.r_[br, len(t)-1]
    tr = [(i, j) for i, j in zip(a, b) if j-i+1 >= 10]; H = []
    for i, j in tr:
        if H and t[i]-t[H[-1][1]] < 300: H[-1][1] = j
        else: H.append([i, j])
    out = []
    for i, j in H:
        T, Z = t[i:j+1], z[i:j+1]
        if T[-1]-T[0] < 600 or np.median(Z) < 200: continue
        h = Hunt(); h.t0, h.t1, h.dur = T[0], T[-1], T[-1]-T[0]
        m = ((T-T[0])//60).astype(int); n = np.bincount(m); s = np.bincount(m, Z); h.k = np.flatnonzero(n); h.md = s[h.k]/n[h.k]
        h.depth = float(np.median(h.md)); h.leave = T[0]-Z[:5].mean()/1.4; out.append(h)
    return out
def cue(h, sec, first=5):
    q = (h.k >= first) & (60*(h.k+1) <= sec)
    return float(np.median(h.md[q])) if q.any() else None

H = {}
for date, v in DATES.items():
    for tag, off in v.items():
        x = df[df.tag == tag]; h = hunts(x.t.to_numpy(float), x.z.to_numpy(float), off)
        H[tag] = [q for q in h if not (date == '2002-09-11' and q.t0 < 55200)]

def cases(first=5):
    out = []
    for date, v in DATES.items():
        for L in v:
            for i, h in enumerate(H[L]):
                if i == 0: continue
                c = Hunt(); c.date, c.tag, c.y = date, L, h.depth
                past = [q.depth for q in H[L][:i]]; c.last, c.m3 = past[-1], float(np.mean(past[-3:])); c.comp = []
                for C in v:
                    if C == L: continue
                    P = [q for q in H[C] if q.dur >= 900]; j = [n for n, q in enumerate(P) if q.t0 <= h.leave-900]
                    if not j or P[j[-1]].t1 < h.leave-3600: continue
                    lat = P[j[-1]]; sec = h.leave-lat.t0; val = cue(lat, sec, first)
                    if val is None: continue
                    n900 = P[j[-1]+1] if j[-1]+1 < len(P) else None
                    n600 = next((q for q in H[C] if q.t0 > lat.t0), None)
                    c.comp.append(dict(tag=C, cue=val, sec=sec, n900=n900, n600=n600, going=lat.t1 > h.leave))
                c.leave = h.leave
                if c.comp: c.cue = float(np.mean([q['cue'] for q in c.comp])); out.append(c)
    return out

def design(S, x): return np.array([[1, s.last, s.m3, v] for s, v in zip(S, x)]), np.array([s.y for s in S])
def wls(X, y, dates):
    n = Counter(dates); w = np.sqrt([1/n[d] for d in dates]); return np.linalg.lstsq(X*w[:, None], y*w, rcond=None)[0]
def score(S, x):
    X, y = design(S, x); d = np.array([s.date for s in S]); b = wls(X, y, d); b0 = wls(X[:, :3], y, d)
    n = Counter(d); w = np.array([1/n[k] for k in d]); sse = lambda r: float(w@r**2); ym = w@y/w.sum()
    e1, e0 = [], []
    for h in n:
        tr = d != h; e1.append(np.abs(y[~tr]-X[~tr]@wls(X[tr], y[tr], d[tr])).mean()); e0.append(np.abs(y[~tr]-X[~tr, :3]@wls(X[tr, :3], y[tr], d[tr])).mean())
    return dict(slope=float(b[3]), r2_gain=(sse(y-X[:, :3]@b0)-sse(y-X@b))/sse(y-ym), heldout_mae=float(np.mean(e1)), heldout_mae_history_only=float(np.mean(e0)))

def check(S, key='n900', by='click', whole=False, any_comp=False, first=5):
    K, a, b = [], [], []
    for s in S:
        ok = []
        for q in s.comp:
            n = q[key]
            if n is None or (n.t0 if by == 'click' else n.leave) <= s.leave: continue
            v = cue(n, np.inf if whole else q['sec'], first)
            if v is not None: ok.append((q['cue'], v))
        if ok and (any_comp or len(ok) == len(s.comp)): K.append(s); m = np.mean(ok, 0); a.append(m[0]); b.append(m[1])
    return K, a, b
def report(K, a, b): return dict(N=len(K), dates=len({s.date for s in K}), latest=score(K, a), next=score(K, b))

S = cases(); K, a, b = check(S)
none = [s for s in S if any(q['n900'] is None for q in s.comp)]
started = [s for s in S if any(q['n900'] is not None and q['n900'].t0 <= s.leave for q in s.comp)]
nonstart = [s for s in S if s not in started]
out = dict(cases=len(S), per_listener=dict(Counter(f'{s.date} {s.tag[-1]}' for s in S)),
  hunts_600=sum(map(len, H.values())), hunts_900=sum(q.dur >= 900 for v in H.values() for q in v),
  case_companion_pairs=sum(len(s.comp) for s in S), pairs_still_going=sum(q['going'] for s in S for q in s.comp),
  excluded_next_hunt_already_started=len(started), excluded_no_next_hunt_on_record=len([s for s in none if s not in started]),
  N_if_missing_next_hunt_were_counted=len(nonstart), N_per_date=dict(Counter(s.date for s in K)),
  all_cases_latest=score(S, [s.cue for s in S]), main=report(K, a, b))
print(json.dumps(out, indent=1, default=float))
print('--- sensitivity (declared in choices.md)')
for name, kw in {'next hunt whole': dict(whole=True), 'next hunt of 600 s or more': dict(key='n600'), 'companion leaving time': dict(by='leave'),
                 'any qualifying companion': dict(any_comp=True), 'any qualifying companion, whole': dict(any_comp=True, whole=True)}.items():
    r = report(*check(S, **kw)); print(name, 'N', r['N'], 'latest %.4f next %.4f' % (r['latest']['slope'], r['next']['slope']))
S4 = cases(4); r = report(*check(S4, first=4)); print('fifth minute on', 'cases', len(S4), 'N', r['N'], 'latest %.4f next %.4f' % (r['latest']['slope'], r['next']['slope']))
