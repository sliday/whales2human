"""Second scorer for T-1651, written from the words of the plan alone, before the plan's program was read.
trains RAW_FOLDER OUT.npz [workers], then score OUT.npz [heldout]. Rule numbers and order follow monterey-pace-plan.md."""
import sys, os, re, datetime as dt
from collections import defaultdict
import numpy as np
from numba import njit
U = 32000
M = 1_000_000

def marks(path):
    with open(path, encoding='utf-8') as f:
        head = f.readline().rstrip('\r\n').split('\t')
        iv, ib = head.index('View'), head.index('Begin Time (s)')
        t = []
        for line in f:
            c = line.rstrip('\r\n').split('\t')
            if len(c) > max(iv, ib) and c[iv].startswith('Spectrogram'):
                t.append(float(c[ib]))
    x = np.array(t, float) * U
    r = np.rint(x)
    off = np.abs(x - r).max() if len(x) else 0.
    return np.unique(r.astype(np.int64)), off

@njit(cache=True)
def links(t, lo, hi):
    """links grouped by last mark j, inside a group by first mark i ascending"""
    n = len(t)
    start = np.zeros(n + 1, np.int64)
    first = np.zeros(n, np.int64)
    a = 0; b = 0
    for j in range(n):
        while a < n and t[j] - t[a] > hi: a += 1
        if b < a: b = a
        while b < j and t[j] - t[b] >= lo: b += 1
        first[j] = a
        start[j + 1] = start[j] + (b - a)
    m = start[n]
    score = np.zeros(m, np.int64); prev = np.full(m, -1, np.int64)
    I = np.zeros(m, np.int64); J = np.zeros(m, np.int64)
    lg = np.zeros(m)
    for j in range(n):
        for k in range(start[j], start[j + 1]):
            i = first[j] + k - start[j]
            I[k] = i; J[k] = j
            lg[k] = np.log((t[j] - t[i]) / 32000.)
            best = 1000000; bp = -1
            for q in range(start[i], start[i + 1]):   # h ascending: first maximum is the earlier h
                d = (lg[k] - lg[q]) / 0.15
                if d > -1. and d < 1.:
                    s = score[q] + 1000000 - np.int64(np.rint(d * d * 1000000.))
                    if s > best:
                        best = s; bp = q
            score[k] = best; prev[k] = bp
    return I, J, score, prev

@njit(cache=True)
def pick(order, I, J, prev, n):
    used = np.zeros(n, np.bool_)
    out = []; ends = [0]
    buf = np.zeros(n, np.int64)
    for k in order:
        if used[J[k]]: continue
        c = 0
        buf[c] = J[k]; c += 1
        q = k
        while q >= 0:
            i = I[q]
            if used[i]: break
            buf[c] = i; c += 1
            q = prev[q]
        if c >= 12:
            for x in range(c - 1, -1, -1):
                out.append(buf[x]); used[buf[x]] = True
            ends.append(len(out))
    return np.array(out + [0])[:-1], np.array(ends)

def day(path):
    t, off = marks(path)
    name = os.path.basename(path)
    date = dt.datetime.strptime(re.search(r'(\d{8})T000000Z', name).group(1), '%Y%m%d').date().toordinal()
    trains, info = [], [name, len(t), off, 0]
    if len(t) > 1:
        I, J, sc, pv = links(t, (35 * U) // 100, (25 * U) // 10)
        k = np.flatnonzero(sc >= 6 * M)
        k = k[np.lexsort((I[k], J[k], -sc[k]))]
        flat, ends = pick(k, I, J, pv, len(t))
        info[3] = len(ends) - 1
        for a, b in zip(ends[:-1], ends[1:]):
            idx = flat[a:b]; x = t[idx]; g = np.diff(x)
            if len(x) < 20: continue
            if not np.median(np.abs(np.diff(np.log(g)))) < 0.05: continue
            if not (idx[-1] - idx[0] + 1 - len(x)) * U < x[-1] - x[0]: continue
            # nearest mark to the middle, in units: |2m-(a+b)| < 0.15 gap  -> 20|2m-(a+b)| < 3 gap
            mid2 = x[:-1] + x[1:]
            p = np.searchsorted(2 * t, mid2)
            d = np.minimum(np.abs(2 * t[np.clip(p, 0, len(t) - 1)] - mid2), np.abs(2 * t[np.clip(p - 1, 0, None)] - mid2))
            if not 5 * int((20 * d < 3 * g).sum()) < 2 * len(g): continue
            s = x / U; n = np.arange(len(x)); sc_ = s - s.mean(); nc = n - n.mean()
            res = sc_ - nc * (nc @ sc_) / (nc @ nc)
            trains.append(dict(x=x, pace=np.median(g) / U, sd=np.sqrt((res ** 2).mean())))
    keep = np.ones(len(trains), bool)
    for m in trains:
        if m['sd'] < 0.005:
            for q, o in enumerate(trains):
                if abs(np.log(o['pace'] / m['pace'])) < 0.01: keep[q] = False
    # other marks of each clock hour: no train that counts (machines count)
    own = np.concatenate([m['x'] for m in trains]) if trains else np.zeros(0, np.int64)
    rest = np.setdiff1d(t, own)
    h, c = np.unique(rest // (3600 * U), return_counts=True)
    H0 = date * 24
    T = [(date, H0 + int(m['x'][0] // (3600 * U)), date * 86400 * U + int(m['x'][0]), date * 86400 * U + int(m['x'][-1]), len(m['x']), m['pace'], m['sd'], bool(k)) for m, k in zip(trains, keep)]
    return info, T, [(H0 + int(a), int(b)) for a, b in zip(h, c)], int(t[-1]) if len(t) else 0

def make(raw, out, workers):
    from multiprocessing import Pool
    files = sorted(os.path.join(raw, f) for f in os.listdir(raw) if f.endswith('.txt'))
    with Pool(workers) as p: R = p.map(day, files, 8)
    T = [x for r in R for x in r[1]]; O = [x for r in R for x in r[2]]
    print('tables', len(R), 'marks', sum(r[0][1] for r in R), 'first-stage trains', sum(r[0][3] for r in R),
          'max off-grid', max(r[0][2] for r in R), 'latest mark h', max(r[3] for r in R) / U / 3600)
    np.savez(out, T=np.array(T, dtype=[('date', 'i8'), ('hour', 'i8'), ('a', 'i8'), ('b', 'i8'), ('n', 'i8'), ('pace', 'f8'), ('sd', 'f8'), ('keep', '?')]),
             O=np.array(O, dtype='i8').reshape(-1, 2))

def hours(T, O, heldout=False):
    T = T[T['keep']]
    dates = np.unique(T['date'])
    vis = {}; v = -1; last = None; first = {}
    for d in dates:
        if last is None or d - last > 2: v += 1; first[v] = d
        vis[d] = v; last = d
    cut = dt.date(2019, 1, 1).toordinal()
    other = dict(map(tuple, O.tolist()))
    H = []
    for h in np.unique(T['hour']):
        q = T[T['hour'] == h]
        vv = vis[q['date'][0]]
        if heldout and first[vv] < cut: continue
        H.append((h, vv, np.median(np.log(q['pace'])), q['a'].min(), q['b'].max(), max(1, other.get(h, 0)),
                  dt.date.fromordinal(int(h // 24)).month, h % 24, first[vv]))
    return np.array(H, dtype=[('h', 'i8'), ('v', 'i8'), ('lp', 'f8'), ('a', 'i8'), ('b', 'i8'), ('o', 'i8'), ('mon', 'i8'), ('tod', 'i8'), ('first', 'i8')])

LAGS = [('next', 1, 1), ('2-6', 2, 6), ('7-12', 7, 12), ('18-30', 18, 30), ('42-54', 42, 54)]

def pairs(H, lo, hi, noise=False, limit=True):
    P = []
    dm = np.abs(H['mon'][:, None] - H['mon'][None]); dm = np.minimum(dm, 12 - dm)
    dh = np.abs(H['tod'][:, None] - H['tod'][None]); dh = np.minimum(dh, 24 - dh)
    like = (dm <= 1) & (dh <= 1) & (H['v'][:, None] != H['v'][None])
    if noise:
        big = np.maximum(H['o'][:, None], H['o'][None]); small = np.minimum(H['o'][:, None], H['o'][None])
        like &= big < 2 * small
    for j in range(len(H)):
        prv = np.flatnonzero((H['v'] == H['v'][j]) & (H['h'][j] - H['h'] >= lo) & (H['h'][j] - H['h'] <= hi))
        o = np.flatnonzero(like[j])
        uv, inv = np.unique(H['v'][o], return_inverse=True)
        if len(uv) < 5: continue
        for i in prv:
            if limit and H['a'][j] - H['b'][i] < 3600 * U: continue
            ab = np.abs(H['lp'][o] - H['lp'][i])
            far = (np.bincount(inv, ab) / np.bincount(inv)).mean()
            P.append((H['v'][i], far - abs(H['lp'][i] - H['lp'][j]), H['lp'][i], H['lp'][j]))
    P = np.array(P).reshape(-1, 4)
    g = {int(v): P[P[:, 0] == v, 1].mean() for v in np.unique(P[:, 0])}
    if len(P) > 1:
        c = defaultdict(int)
        for v in P[:, 0]: c[v] += 1
        w = np.array([1 / c[v] for v in P[:, 0]])
        x = P[:, 2] - np.average(P[:, 2], weights=w); y = P[:, 3] - np.average(P[:, 3], weights=w)
        r = (w * x * y).sum() / np.sqrt((w * x * x).sum() * (w * y * y).sum())
    else: r = np.nan
    return P, g, r

def pval(x, n=20000):
    x = np.asarray(x, float)
    if not len(x): return 1.
    s = np.random.default_rng(1218).integers(0, 2, (n, len(x))) * 2 - 1
    return (1 + int((s @ x >= x.sum()).sum())) / (n + 1)

def tests(H):
    _, g, r = pairs(H, 2, 6)
    P2, gn, rn = pairs(H, 2, 6, noise=True)
    _, gd, _ = pairs(H, 18, 30)
    both = sorted(set(g) & set(gd)); d = [g[v] - gd[v] for v in both]
    G = np.array(list(g.values())); N = np.array(list(gn.values()))
    return dict(n=len(G), gain=G.mean() if len(G) else np.nan, p=pval(G), nn=len(N), ngain=N.mean() if len(N) else np.nan, pn=pval(N), nd=len(d), dgain=np.mean(d) if d else np.nan, dup=sum(x > 0 for x in d), pd=pval(d), r=r)

def verdict(t):
    if t['n'] < 40: return 'too few'
    if not (t['gain'] >= .05 and t['p'] < .01): return 'main fails'
    if not t['pn'] < .01: return 'noise fails'
    return 'all pass' if t['pd'] < .025 else 'decay open'

def score(f, heldout):
    z = np.load(f); T, O = z['T'], z['O']
    print('trains that count', len(T), 'machine trains out', int((~T['keep']).sum()), 'on dates', len(np.unique(T['date'][~T['keep']])))
    H = hours(T, O, heldout)
    print('hours', len(H), 'visits', len(np.unique(H['v'])))
    for name, lo, hi in LAGS:
        P, g, r = pairs(H, lo, hi, limit=name != 'next'); G = np.array(list(g.values()))
        print(f'{name:6s} pairs {len(P)} visits {len(G)} closer {(G > 0).sum()} gain {G.mean():.5f} r {r:.4f} p {pval(G):.5f}')
        if name == '2-6':
            first = dict(zip(H['v'].tolist(), H['first'].tolist()))
            with open(f[:-4] + '-visits.txt', 'w') as o:
                for v in g: o.write(f'{dt.date.fromordinal(first[v])} {g[v]:.6f}\n')
    P, g, r = pairs(H, 2, 6, noise=True); G = np.array(list(g.values()))
    print(f'noise  pairs {len(P)} visits {len(G)} closer {(G > 0).sum()} gain {G.mean():.5f} r {r:.4f} p {pval(G):.5f}')
    t = tests(H); print(f"decay  larger in {t['dup']} of {t['nd']} mean {t['dgain']:.5f} p {t['pd']:.5f}"); print('verdict:', verdict(t))

if __name__ == '__main__':
    if sys.argv[1] == 'trains': make(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 3)
    else: score(sys.argv[2], len(sys.argv) > 3)
