"""Independent recount from METHOD.md alone. Usage: recount.py [parse|test|run|extra]"""
import sys, os, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)

# ---------- input ----------
def parse():
    tags, ts, zs = [], [], []
    with open(P('clall.txt'), 'rb') as f:
        f.readline()
        rest = b''
        while True:
            buf = f.read(48 << 20)
            if not buf: break
            buf = rest + buf
            k = buf.rfind(b'\n') + 1
            rest, buf = buf[k:], buf[:k]
            w = buf.split(); assert len(w) % 4 == 0
            ts.append(np.array(w[1::4]).astype(float))
            tags.append(np.array(w[2::4], dtype='S16'))
            zs.append(np.array([b'nan' if q == b'NA' else q for q in w[3::4]]).astype(float))
        assert not rest.strip()
    tag = np.concatenate(tags); names, code = np.unique(tag, return_inverse=True)
    names = np.array([n.decode().strip('"') for n in names])
    np.savez(P('clicks.npz'), names=names, code=code.astype(np.int16), t=np.concatenate(ts), z=np.concatenate(zs))
    print('rows', len(tag), 'tags', len(names))

def used():
    out = []
    for l in open(P('ListOfTagsUsed.txt')).read().split('\n')[1:]:
        if l.strip(): out.append(l.split()[1].strip('"'))
    return out

HMS = lambda h, m, s: h*3600 + m*60 + s
START02 = {'sw02_254a': HMS(11,9,24), 'sw02_254b': HMS(10,28,51), 'sw02_254c': HMS(10,34,15)}

def clean(tag, t, z):
    k = ~np.isnan(z) & ~np.isnan(t)
    if tag == 'sw14_106a': k &= t <= 30625
    if tag in START02: k &= t + START02[tag] >= HMS(15,20,0)
    t, z = t[k], z[k]
    o = np.argsort(t, kind='stable'); t, z = t[o], z[o]
    if len(t):
        k = np.r_[True, np.diff(t) > 0]; t, z = t[k], z[k]
    return t, z

def hunts(t):
    if len(t) == 0: return []
    cut = np.flatnonzero(np.diff(t) > 300) + 1
    e = np.r_[0, cut, len(t)]
    return [(a, b) for a, b in zip(e[:-1], e[1:]) if b - a >= 200]

def minutes(t, z, SKIP=5, NMIN=15, ZMIN=150.):
    """rows: hunt number, minute, time, log median gap, log median depth"""
    rows = []
    for h, (a, b) in enumerate(hunts(t)):
        tt, zz = t[a:b], z[a:b]
        g = np.diff(tt); lt = tt[1:]; lz = zz[1:]
        m = np.floor((lt - tt[0]) / 60).astype(int)
        ok = (g > .3) & (g < 2) & (lz > ZMIN) & (m >= SKIP)
        g, lz, m = g[ok], lz[ok], m[ok]
        for k in np.unique(m):
            s = m == k
            if s.sum() >= NMIN:
                rows.append((h, k, tt[0] + 60*k, np.log(np.median(g[s])), np.log(np.median(lz[s]))))
    return np.array(rows).reshape(-1, 5)

def fit(code, y, x):
    """OLS with a level per tag; returns b, c"""
    u = x - 6; X = np.c_[u, u*u]; Y = y.copy()
    n = np.bincount(code)
    dm = lambda v: v - (np.bincount(code, v) / np.maximum(n, 1))[code]
    Xd = np.c_[dm(X[:, 0]), dm(X[:, 1])]
    return np.linalg.lstsq(Xd, dm(Y), rcond=None)[0]

def hunt_table(M, tags, bc=None, col=None, minmin=10):
    """tag -> array(first minute time, last minute time, pace, mean log depth, n minutes)"""
    code = np.concatenate([np.full(len(M[g]), i) for i, g in enumerate(tags)])
    A = np.concatenate([M[g] for g in tags])
    if bc is None: bc = fit(code, A[:, 3], A[:, 4])
    out = {}
    for g in tags:
        m = M[g]; rows = []
        if len(m):
            u = m[:, 4] - 6; r = m[:, 3] - bc[0]*u - bc[1]*u*u
            for h in np.unique(m[:, 0]):
                s = m[:, 0] == h
                if s.sum() >= minmin:
                    rows.append((m[s, 2].min(), m[s, 2].max(), r[s].mean(), m[s, 4].mean(), s.sum(), m[s, 3].mean()))
        out[g] = np.array(rows).reshape(-1, 6)
    return out, bc, len(A)

# ---------- pairs ----------
SETA = [{'pm10_222a':0,'pm10_222b':960},{'pm10_228a':0,'pm10_228b':6600},
        {'sw03_253a':0,'sw03_253b':582.55,'sw03_253c':2363.91},{'sw14_106a':0,'sw14_106b':12898},
        {'sw14_114a':0,'sw14_114b':4286},{'sw15_100a':0,'sw15_100b':2751}]
SETB = [{'sw14_119a':0,'sw14_119b':1870.17},{'sw15_061b':0,'sw15_061c':3833.84},
        {'sw15_078a':0,'sw15_078b':1224.22,'sw15_078c':2466.84},{'sw15_078c':2466.84,'sw15_078d':3053.39},
        {'sw15_090a':0,'sw15_090b':1449.72},{'sw15_091a':0,'sw15_091b':2011.47},{'sw18_140a':0,'sw18_140b':2093.46},
        {'sw21_215a':0,'sw21_215b':13570.05},{'sw02_254a':40164,'sw02_254b':37731,'sw02_254c':38055}]
day = lambda g: re.match(r'.*_\d+', g).group(0)

def couples(Ha, Hb, oa, ob, share=300.):
    r = []
    for i in range(len(Ha)):
        for j in range(len(Hb)):
            s = min(Ha[i,1]+oa, Hb[j,1]+ob) - max(Ha[i,0]+oa, Hb[j,0]+ob)
            if s >= share: r.append((i, j))
    return np.array(r, int).reshape(-1, 2)

def make_pairs(S, H, mincouples=4, verbose=True, share=300.):
    out = []
    for grp in S:
        g = list(grp)
        for i in range(len(g)):
            for j in range(i+1, len(g)):
                c = couples(H[g[i]], H[g[j]], grp[g[i]], grp[g[j]], share)
                if len(c) >= mincouples: out.append((g[i], g[j], c))
                elif verbose: print('   left out: %s %s, %d couples (usable hunts %d, %d)' % (g[i], g[j], len(c), len(H[g[i]]), len(H[g[j]])))
    return out

def corr(a, b):
    """row-wise correlation"""
    a = a - a.mean(-1, keepdims=True); b = b - b.mean(-1, keepdims=True)
    return (a*b).sum(-1) / np.sqrt((a*a).sum(-1) * (b*b).sum(-1))

def real_score(prs, H, col=2):
    r = np.array([corr(H[a][c[:,0], col], H[b][c[:,1], col]) for a, b, c in prs])
    w = np.array([len(c) - 1 for *_, c in prs], float)
    return r, w, (r*w).sum()/w.sum()

def strangers(prs, H, tags, N, rng, col=2, keepstruct=False, sameplace=None):
    """N draws, first half keeps first whale, second half the second"""
    half = N // 2; tot = []
    w = np.array([len(c) - 1 for *_, c in prs], float)
    for side in (0, 1):
        s = np.zeros(half)
        for (a, b, c), ww in zip(prs, w):
            kept, repl = (a, b)[side], 1 - side
            o = np.lexsort((c[:, repl], c[:, side])); cc = c[o]
            k = H[kept][cc[:, side], col]
            if keepstruct:   # stranger's run takes the place of the replaced whale's own hunts, repeats kept
                lo = cc[:, repl].min(); idx = cc[:, repl] - lo; n = idx.max() + 1
            else:
                n = len(cc); idx = np.arange(n)
            runs = [np.lib.stride_tricks.sliding_window_view(H[g][:, col], n) for g in tags
                    if day(g) != day(a) and len(H[g]) >= n and (sameplace is None or sameplace[g] == sameplace[a])]
            R = np.concatenate(runs)
            allr = corr(k[None, :], R[:, idx])
            s += ww * allr[rng.integers(len(R), size=half)]
        tot.append(s / w.sum())
    return np.concatenate(tot)

def report(name, prs, H, tags, N=20000, seed=1, col=2, show=True, **kw):
    r, w, sc = real_score(prs, H, col)
    d = strangers(prs, H, tags, N, np.random.default_rng(seed), col, **kw)
    ge = (d >= sc).sum()
    if show:
        for (a, b, c), q in zip(prs, r):
            print('   %s %s couples %2d (different hunts %d, %d) r %+.3f' % (a, b, len(c), len(set(c[:,0])), len(set(c[:,1])), q))
    print('%s: pairs %d couples %d score %.4f p %.5f (%d of %d) strangers mean %.4f sd %.4f 95%% %.4f' % (
        name, len(prs), int(w.sum()+len(w)), sc, (1+ge)/(1+len(d)), ge, len(d), d.mean(), d.std(), np.quantile(d, .95)))
    h = len(d)//2
    print('     keep first: p %.4f mean %.4f; keep second: p %.4f mean %.4f' % ((1+(d[:h]>=sc).sum())/(1+h), d[:h].mean(), (1+(d[h:]>=sc).sum())/(1+h), d[h:].mean()))
    return sc, d

def load_minutes(**kw):
    D = np.load(P('clicks.npz')); tags = used(); names = list(D['names'])
    code, t, z = D['code'], D['t'], D['z']; M = {}
    for g in tags:
        k = code == names.index(g); M[g] = minutes(*clean(g, t[k], z[k]), **kw)
    return tags, M

# ---------- tests on things checkable by hand ----------
def test():
    # two hunts, 1.0 s then 0.5 s gaps, separated by 301 s; 12 full minutes each
    t = np.r_[np.arange(0, 721, 1.0), 720 + 301 + np.arange(0, 720.1, .5)]
    z = np.full(len(t), 400.)
    assert [b-a for a, b in hunts(t)] == [721, 1441]
    m = minutes(t, z)
    assert m[0, 1] == 5 and m[0, 2] == 300 and np.isclose(m[0, 3], 0) and np.isclose(m[-1, 3], np.log(.5))
    assert (m[:, 0] == 0).sum() == 7 and (m[:, 0] == 1).sum() == 7   # minutes 5..11; the single click at minute 12 is too few
    assert len(minutes(t, np.full(len(t), 150.))) == 0 and len(hunts(t[:199])) == 0
    t2 = np.r_[np.arange(0, 721, 1.0), 720 + 300 + np.arange(0, 720.1, .5)]; assert len(hunts(t2)) == 1
    # overlap
    A = np.array([[300, 900, 0, 0, 0, 0.]]); assert len(couples(A, A, 0, 300)) == 1 and len(couples(A, A, 0, 301)) == 0
    # correlation
    x = np.array([1., 2, 3, 4]); assert np.isclose(corr(x, np.array([1., 3, 2, 4])), .8)
    rng = np.random.default_rng(0)
    # fit
    c = np.repeat(np.arange(5), 200); xx = rng.normal(6, .4, 1000); lev = rng.normal(0, 1, 5)
    assert np.allclose(fit(c, lev[c] + .3*(xx-6) - .2*(xx-6)**2, xx), [.3, -.2])
    # made-up whales: 60 loners, 10 pairs with known link rho; p must be flat at rho=0 and score near rho
    for rho in (0., .5):
        ps, sc = [], []
        for rep in range(200):
            H = {}; S = []; n = 8
            for q in range(60): H['xx_%03da' % q] = np.c_[np.arange(n)*3000., np.arange(n)*3000.+2000, rng.normal(size=(n, 4))]
            for q in range(10):
                u = rng.normal(size=n); a, b = 'yy_%03da' % q, 'yy_%03db' % q
                for g in (a, b):
                    e = rng.normal(size=(n, 4)); e[:, 0] = np.sqrt(rho)*u + np.sqrt(1-rho)*e[:, 0]
                    H[g] = np.c_[np.arange(n)*3000., np.arange(n)*3000.+2000, e]
                S.append({a: 0, b: 100})
            prs = make_pairs(S, H); r, w, s = real_score(prs, H); d = strangers(prs, H, list(H), 1000, rng)
            ps.append((1+(d >= s).sum())/1001); sc.append(s)
        print('made-up, true link %.1f: mean score %.3f, share p<0.05 %.3f, mean p %.3f' % (rho, np.mean(sc), np.mean(np.array(ps) < .05), np.mean(ps)))
    print('tests passed')

def run():
    tags, M = load_minutes()
    H, bc, n = hunt_table(M, tags)
    print('tags %d, minutes %d, b %.5f c %.5f, usable hunts %d in %d tags' % (len(tags), n, *bc, sum(map(len, H.values())), sum(len(h) > 0 for h in H.values())))
    np.savez(P('minutes.npz'), **M)
    for nm, S in (('Set A', SETA), ('Set B', SETB)):
        print(nm); prs = make_pairs(S, H); report(nm, prs, H, tags)

if __name__ == '__main__':
    {'parse': parse, 'test': test, 'run': run}[sys.argv[1]]()
