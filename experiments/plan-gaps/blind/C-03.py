"""Packet 03. Usage: python -I calc.py DATA_DIR [WORK_DIR]. Rule numbers refer to choices.md."""
import sys, os, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
import rdata
D = sys.argv[1]; W = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
CLOCK = {'sw03_253a': 0, 'sw03_253b': 582.55, 'sw03_253c': 2363.91, 'sw18_140a': 0, 'sw18_140b': 2093.46,
         'sw19_241a': 0, 'sw19_241b': 4230, 'sw21_215a': 0, 'sw21_215b': 13570.05}
DATES = {'2003-09-10': ['sw03_253a', 'sw03_253b', 'sw03_253c'], '2018-05-20': ['sw18_140a', 'sw18_140b'],
         '2019-08-29': ['sw19_241a', 'sw19_241b'], '2021-08-03': ['sw21_215a', 'sw21_215b']}
ROW0 = {'sw19_241a': 65.8, 'sw19_241b': 0.8}   # tag second of the first minute row of S160W, from depth

def load():
    f = W + '/extract.txt'
    if not os.path.exists(f):
        with open(D + '/S429C/clall.txt') as s, open(f, 'w') as o:
            keys = tuple('"%s"' % t for t in CLOCK)
            for l in s:
                if any(k in l for k in keys): o.write(l)
    d = pd.read_csv(f, sep=' ', header=None, names=['i', 't', 'tag', 'z'])
    return {t: (g.t.values, g.z.values) for t, g in d.sort_values(['tag', 't']).groupby('tag')}

def usual(t):                                                             # rule 1
    g = np.diff(t); ok = np.ones(len(t), bool); ok[1:] &= g > .2; ok[:-1] &= g > .2
    return ok

def runs_of(t, z):                                                        # rules 2, 3
    cut = np.r_[0, np.flatnonzero(np.diff(t) >= 480) + 1, len(t)]; out = []
    for k in range(len(cut) - 1):
        a, b = cut[k], cut[k + 1]
        out.append(dict(s=t[a], e=t[b-1], hunt=t[b-1] - t[a] >= 600 and np.median(z[a:b]) >= 200,
                        start_seen=not (k == 0 and t[a] < 480), end_seen=k < len(cut) - 2))
    return out

def buzzes(t):                                                            # rule 7
    f = np.r_[0, (np.diff(t) < .1).astype(int), 0]; d = np.diff(f)
    a, b = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    k = b - a >= 10; s, e = t[a[k]], t[b[k]]
    if not len(s): return s, e
    new = np.r_[True, s[1:] - e[:-1] >= 1]
    return s[new], e[np.r_[np.flatnonzero(new)[1:] - 1, len(e) - 1]]

def doubtful(t1, t2):                                                     # rule 13, common clock
    g1, g2 = np.diff(t1), np.diff(t2); bad = np.zeros(len(t1), bool)
    for i in range(len(t1) - 4):
        lo, hi = np.searchsorted(t2, [t1[i] - 2.5, t1[i] + 2.5])
        for j in range(lo, min(hi, len(t2) - 4)):
            if np.all(np.abs(g1[i:i+4] - g2[j:j+4]) <= .002): bad[i:i+5] = True; break
    return t1[bad]

class Tag:
    def __init__(s, name, t, z, opt):
        s.name = name; c = CLOCK[name]; u = usual(t)
        s.ut = t[u] + c; s.uz = z[u]
        s.runs = runs_of(t[u], z[u])
        for r in s.runs: r['s'] += c; r['e'] += c
        s.hunts = [r for r in s.runs if r['hunt'] and r['start_seen']]    # rule 5(a)
        if opt.get('comp') == 'whole': s.hunts = [r for r in s.hunts if r['end_seen']]
        if opt.get('comp') == 'whole70': s.hunts = [r for r in s.hunts if r['end_seen'] and 1200 < r['e'] - r['s'] <= 4200]
        s.be = buzzes(t)[1] + c
    def n(s, a, b): return np.searchsorted(s.be, b, 'right') - np.searchsorted(s.be, a, 'left')
    def rate(s, a, b, opt):                                               # rules 8-11
        """(cue per ten minutes, hunting seconds) in [a,b]; cue None if a piece has no usual rate."""
        obs = exp = T = 0.; ok = True
        for h in s.hunts:
            x, y = max(a, h['s']), min(b, h['e'])
            if y <= x: continue
            p1, p2 = x - h['s'], y - h['s']; n = tt = 0.; each = []
            for o in s.hunts:
                if o is h: continue
                q = min(o['s'] + p2, o['e'])
                if q > o['s'] + p1:
                    k = s.n(o['s'] + p1, q); n += k; tt += q - o['s'] - p1; each.append(k / (q - o['s'] - p1))
            if not tt: ok = False; continue
            T += y - x; obs += s.n(x, y); exp += (np.mean(each) if opt.get('usual') == 'mean' else n / tt) * (y - x)
        if opt.get('allbuzz'): obs = s.n(a, b)
        return ((obs - exp) / T * 600 if ok and T else None), T

def baseline_ok(tab, h, name):                                            # rule 14
    s, e = h['s'] - CLOCK[name], h['e'] - CLOCK[name]
    k0, k1 = int(np.floor((s - ROW0[name]) / 60)), int(np.floor((e - ROW0[name]) / 60)); f = tab[name]
    return k0 >= 0 and k1 < len(f) and f[k0:k1+1].all()

def cases(tags, tab, dbt, opt):
    rows = []; exc = {}
    for date, names in DATES.items():
        for L in names:
            x = exc.setdefault(L, {}); me = tags[L]
            def drop(why): x[why] = x.get(why, 0) + 1
            for h in me.runs:
                if not h['hunt']: continue
                x['hunting runs'] = x.get('hunting runs', 0) + 1
                n = h['e'] - h['s']
                if not (h['start_seen'] and h['end_seen']): drop('an end unseen'); continue
                if n <= 1200: drop('20 min or less'); continue
                if n > 4200: drop('over 70 min'); continue
                if L in tab and not baseline_ok(tab, h, L): drop('not baseline'); continue
                if any(len(q) and np.abs(q - h['e']).min() <= 60 for q in (dbt[L, C] for C in names if C != L)): drop('end beside doubtful click'); continue
                t0 = h['s']; T = t0 + 1200; cue = []; nxt = []; short = nouse = 0
                for C in names:
                    if C == L: continue
                    c = tags[C]
                    ov = sum(max(0, min(T, r['e']) - max(t0, r['s'])) for r in c.hunts)
                    if ov < 600: short += 1; continue                      # rule 6
                    v = c.rate(t0, T - 5, opt)[0]
                    if v is None: nouse += 1; continue
                    cue.append(v); w = c.rate(T + 1e-6, T + 1200, opt)[0]
                    if w is not None: nxt.append(w)
                if not cue: drop('no usual rate' if nouse else 'companion hunted under 10 min'); continue
                own = me.rate(t0, T - 5, opt)[0]
                if own is None: drop('no usual rate, own'); continue
                rows.append(dict(date=date, L=L, t0=t0, cue=np.mean(cue), nc=len(cue), own=own, stay=(h['e'] - T) / 60, nxt=np.mean(nxt) if nxt else np.nan))
    r = pd.DataFrame(rows); m = r.groupby('L').L.transform('size') >= 3
    for L in r.L[~m]: exc[L]['listener under 3'] = exc[L].get('listener under 3', 0) + 1
    return r[m].reset_index(drop=True), exc

def dm(v, g): return v - (np.bincount(g, v) / np.bincount(g))[g]
def slope(y, x, o, g):                                                    # rule 16
    X = np.c_[dm(x, g), dm(o, g)]; return np.linalg.lstsq(X, dm(y, g), rcond=None)[0][0]
def test(r, x='cue', draws=9999, seed=1):                                 # rule 17
    g = pd.factorize(r.L)[0]; y, c, o = r.stay.values, r[x].values, r.own.values
    s = slope(y, c, o, g); rng = np.random.default_rng(seed); k = 0
    ix = [np.flatnonzero(g == i) for i in range(g.max() + 1)]; p = np.arange(len(r))
    for _ in range(draws):
        for i in ix: p[i] = rng.permutation(i)
        k += slope(y[p], c, o[p], g) >= s - 1e-12
    return s, (1 + k) / (1 + draws)

def main():
    clicks = load(); b = rdata.read_rda(D + '/S160W/Supplementary_data.Rdata'); m = b['mtab']; f = np.asarray(b['fitBool_baseline'], bool)
    tab = {t: f[(m.ind == t).values] for t in ROW0}
    def build(opt): return {t: Tag(t, *clicks[t], opt) for t in CLOCK}
    tags = build({}); dbt = {(a, c): doubtful(tags[a].ut, tags[c].ut) for v in DATES.values() for a in v for c in v if a != c}
    r, exc = cases(tags, tab, dbt, {}); s, p = test(r)
    print('buzzes per tag', {t: len(tags[t].be) for t in tags}); print('doubtful clicks', {'%s|%s' % k: len(v) for k, v in dbt.items()})
    print(pd.DataFrame(exc).fillna(0).astype(int).to_string()); print(r.round(2).to_string())
    by = {d: int((r.date == d).sum()) for d in DATES}; print('hunts', by, len(r), 'listeners', r.L.nunique()); print('SLOPE', s, 'p', p)
    g = pd.factorize(r.L)[0]; print('sd within listener: cue', np.sqrt(np.mean(dm(r.cue.values, g)**2)), 'stay', np.sqrt(np.mean(dm(r.stay.values, g)**2)))
    loo = {}
    for d in DATES:
        q = r[r.date != d]; loo[d] = slope(q.stay.values, q.cue.values, q.own.values, pd.factorize(q.L)[0]) if len(q) < len(r) else s
    q = r[r.nxt.notna()].reset_index(drop=True); gg = pd.factorize(q.L)[0]
    fut = slope(q.stay.values, q.nxt.values, q.own.values, gg); cur = slope(q.stay.values, q.cue.values, q.own.values, gg)
    print('without a date', loo, '\nnext 20 min slope', fut, 'heard slope on the same', len(q), 'hunts', cur)
    alt = {}
    for nm, opt in {'companion whole hunts only': {'comp': 'whole'}, 'companion whole 20-70 min only': {'comp': 'whole70'}, 'usual = mean of hunts': {'usual': 'mean'}, 'all buzzes in the window': {'allbuzz': 1}}.items():
        rr, _ = cases(build(opt), tab, dbt, opt); a = test(rr, draws=1999); alt[nm] = dict(n=len(rr), by={d: int((rr.date == d).sum()) for d in DATES}, slope=a[0], p=a[1]); print('ALT', nm, alt[nm])
    json.dump(dict(by=by, n=len(r), exc=exc, slope=s, p=p, loo=loo, future=fut, cur=cur, alt=alt), open(W + '/numbers.json', 'w'), indent=1, default=float)
main()
