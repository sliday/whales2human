"""Packet 02: does the speed of swimming set the turning sideways?
usage: python calc.py DATA_FOLDER   (uses clicks_cache.npz beside this file, made by make_cache.py)"""
import sys, os, json
import numpy as np, scipy.io as sio
from scipy.signal import butter, sosfiltfilt
DATA = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
TAGS = ['sw14_106a','sw14_114a','sw14_119a','sw15_061b','sw15_061c','sw15_078a','sw15_078b','sw15_078c','sw15_085a',
        'sw15_090a','sw15_090b','sw15_091a','sw15_091b','sw15_097a','sw15_100a','sw15_100b','sw16_103a','sw16_115b',
        'sw16_133a','sw16_134a']
CLICKNAME = {'sw16_134a': 'sw16_134ad'}
W = 20

def load_clicks(tag):
    cache = os.path.join(HERE, 'clicks_cache.npz')
    return np.unique(np.load(cache)[CLICKNAME.get(tag, tag)][:, 0])

def posture(tag):
    """depth, smoothed tilt and heading (radians) at whole seconds"""
    fn = [f for f in os.listdir(os.path.join(DATA, 'S06')) if f.startswith(tag)][0]
    m = sio.loadmat(os.path.join(DATA, 'S06', fn)); fs = float(m['fs'].ravel()[0])
    p = m['p'].ravel(); t = np.arange(len(p)) / fs
    sos = butter(4, 0.08, fs=fs, output='sos')
    def smooth(X):
        X = X.astype(float).copy()
        for k in range(3):
            ok = np.isfinite(X[:, k]); X[:, k] = np.interp(t, t[ok], X[ok, k])
        return sosfiltfilt(sos, X, axis=0)
    A, M = smooth(m['Aw']), smooth(m['Mw'])
    ph = np.arcsin(A[:, 0] / np.linalg.norm(A, axis=1)); ro = np.arctan2(A[:, 1], A[:, 2])
    y = M[:, 1]*np.cos(ro) - M[:, 2]*np.sin(ro); z = M[:, 1]*np.sin(ro) + M[:, 2]*np.cos(ro)
    x = M[:, 0]*np.cos(ph) - z*np.sin(ph)
    he = np.arctan2(-y, x)
    s = np.arange(int(t[-1]) + 1)
    nose = np.c_[np.cos(ph)*np.cos(he), np.cos(ph)*np.sin(he), np.sin(ph)]
    N = np.c_[[np.interp(s, t, nose[:, k]) for k in range(3)]].T
    N /= np.linalg.norm(N, axis=1)[:, None]
    return np.interp(s, t, p), np.arcsin(N[:, 2]), np.arctan2(N[:, 1], N[:, 0])

def runs(mask):
    d = np.diff(np.r_[0, mask.astype(int), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))

def speed(p, ph, a, b):
    tilt = ph[a:b+1].mean(); s = np.sin(tilt)
    return tilt, (-(p[b] - p[a]) / (b - a) / s if s != 0 else np.nan)

def windows(tag, shift091=False, inside=False):
    c = load_clicks(tag)
    if shift091 and tag == 'sw15_091a': c = np.where(c > 6432, c - 11.23, c)
    p, ph, he = posture(tag)
    dh = np.abs(np.angle(np.exp(1j*np.diff(he)))); side = np.degrees(dh * np.cos((ph[1:] + ph[:-1]) / 2))
    c = np.sort(c); cc = np.r_[-1e9, c, 1e9]; g = np.diff(cc)
    badgap = (g < 0.25) | (g > 4); g0, g1 = cc[:-1][badgap], cc[1:][badgap]
    out = []; tally = dict(all=0, kept=0, only_gap=0, only_few=0, both=0)
    for di, (a, b) in enumerate(runs(p > 200)):
        deep = np.where(p[a:b+1] > 0.7 * p[a:b+1].max())[0] + a
        if deep[-1] - deep[0] < 300: continue
        for s in range(deep[0], deep[-1] - W + 1, W):
            tally['all'] += 1
            if inside: near = ((g0 >= s - 20) & (g1 < s + W + 20)).any()   # other reading of choice 7
            else: near = ((g1 > s - 20) & (g0 < s + W + 20)).any()
            k = c[(c >= s) & (c < s + W)]; few = len(k) < 8
            if near or few:
                tally['both' if near and few else 'only_gap' if near else 'only_few'] += 1; continue
            tally['kept'] += 1
            tilt, U = speed(p, ph, s, s + W); t1, U1 = speed(p, ph, s, s + 10); t2, U2 = speed(p, ph, s + 10, s + 20)
            nb = [speed(p, ph, s - 20, s), speed(p, ph, s + 20, min(s + 40, len(p) - 1))]
            out.append((di, side[s:s+W].mean(), np.median(np.diff(k)), p[s:s+W+1].mean(), (s + W/2 - a) / (b - a),
                        (s + W/2 - deep[0]) / (deep[-1] - deep[0]), tilt, U, t1, U1, t2, U2,
                        nb[0][0], nb[0][1], nb[1][0], nb[1][1]))
    names = 'dive turn gap depth place placeb tilt U t1 U1 t2 U2 tb Ub ta Ua'.split()
    arr = np.array(out).reshape(-1, len(names))
    return {n: arr[:, i] for i, n in enumerate(names)}, tally

okU = lambda u: (u > 0.3) & (u < 5)
def select(w, lim=20, halves=False):
    L = np.radians(lim)
    ok = (np.abs(w['tilt']) > L) & (np.abs(w['t1']) > L) & (np.abs(w['t2']) > L) & okU(w['U'])
    if halves: ok &= okU(w['U1']) & okU(w['U2'])
    if ok.any():
        d = w['dive']; ok &= np.array([(d[ok] == x).sum() >= 4 for x in d])
    return {k: v[ok] for k, v in w.items()} if ok.sum() >= 25 else None

def design(w, place='place', controls=True):
    D = (w['dive'][:, None] == np.unique(w['dive'])[None]).astype(float)
    if not controls: return D
    z = lambda x: (x - x.mean()) / (x.std() or 1)
    pl = w[place]; t = w['tilt']
    return np.c_[D, z(w['depth']), z(pl), z(pl)**2, z(t), z(np.abs(t)), z(t**2)]

def residual(X, y): return y - X @ np.linalg.lstsq(X, y, rcond=None)[0]

def analyse(sel, place='place', neighbours=False, seed=1, draws=20000):
    tags, sg, su, n, r1, r2, q1, q2, scat, allU = [], [], [], [], [], [], [], [], [], []
    for tag, w in sel.items():
        u = np.log(w['U'])
        if neighbours:
            ok = okU(w['Ub']) & okU(w['Ua']) & (np.abs(w['tb']) > np.radians(20)) & (np.abs(w['ta']) > np.radians(20))
            ok &= np.array([(w['dive'][ok] == x).sum() >= 4 for x in w['dive']])
            if ok.sum() < 25: continue
            w = {k: v[ok] for k, v in w.items()}; u = (np.log(w['Ub']) + np.log(w['Ua'])) / 2
        X = design(w, place); lg = np.log(w['gap'])
        beta = np.linalg.lstsq(np.c_[X, lg, u], np.log(w['turn']), rcond=None)[0]
        tags.append(tag); sg.append(beta[-2]); su.append(beta[-1]); n.append(len(u)); allU.append(w['U'])
        scat.append(residual(design(w, controls=False), np.log(w['U'])))
        h = okU(w['U1']) & okU(w['U2']); wh = {k: v[h] for k, v in w.items()}
        Xh = np.c_[design(wh, place), np.log(wh['gap'])]; Xd = design(wh, controls=False)
        for U, r, q in (('U1', r1, q1), ('U2', r2, q2)):
            r.append(residual(Xh, np.log(wh[U]))); q.append(residual(Xd, np.log(wh[U])))
    if not tags: return None
    sg, su, n = map(np.array, (sg, su, n)); wt = np.sqrt(n)
    sb = lambda a, b: (lambda r: 2*r/(1+r))(np.corrcoef(np.concatenate(a), np.concatenate(b))[0, 1])
    trust, trust_d = sb(r1, r2), sb(q1, q2)
    dates = np.array([t[:8] for t in tags]); ud = np.unique(dates); rng = np.random.default_rng(seed)
    cnt = np.array([(rng.integers(0, len(ud), len(ud))[:, None] == np.arange(len(ud))).sum(0) for _ in range(draws)])
    mult = cnt[:, np.searchsorted(ud, dates)] * wt
    boot = lambda s: np.percentile((mult @ s) / mult.sum(1), [2.5, 97.5])
    m = (wt @ su) / wt.sum(); ci = boot(su)
    return dict(tags=len(tags), dates=len(ud), windows=int(n.sum()), dives=int(sum(len(np.unique(sel[t]['dive'])) for t in tags)),
                median_speed=float(np.median(np.concatenate(allU))), scatter=float(np.concatenate(scat).std()),
                trust=float(trust), trust_dive_means_only=float(trust_d), half_windows=int(sum(map(len, r1))),
                raw=float(m), raw_lo=float(ci[0]), raw_hi=float(ci[1]),
                slope=float(m/trust), lo=float(ci[0]/trust), hi=float(ci[1]/trust),
                gap_slope=float((wt @ sg)/wt.sum()), gap_ci=[float(x) for x in boot(sg)],
                per_tag={t: (int(k), round(float(b), 3)) for t, k, b in zip(tags, n, su)})

def vote(lo, hi):
    if hi < 1 and lo < 0: return 'the speed does not set the turning'
    if lo > 0 and lo <= 1 <= hi: return 'the speed does'
    if lo > 0 and hi < 1: return 'a mixture'
    return 'undecided'

if __name__ == '__main__':
    R = {}
    raw = {t: windows(t) for t in TAGS}
    tal = {k: sum(v[1][k] for v in raw.values()) for k in ('all', 'kept', 'only_gap', 'only_few', 'both')}
    kept = {t: v[1]['kept'] for t, v in raw.items()}; search = [t for t in TAGS if kept[t] >= 40]
    print('search windows', tal); print('per tag', kept); print('tags with 40:', len(search), 'dates', len({t[:8] for t in search}), 'windows', sum(kept[t] for t in search))
    R['search'] = dict(tally=tal, per_tag=kept, tags40=len(search), dates40=len({t[:8] for t in search}), windows40=sum(kept[t] for t in search))
    def go(name, tags=search, data=raw, lim=20, halves=False, **kw):
        sel = {t: s for t in tags if (s := select(data[t][0], lim, halves)) is not None}
        r = analyse(sel, **kw); R[name] = r
        if r is None: print(name, 'no tag left'); return
        r['vote'] = vote(r['lo'], r['hi'])
        print(f"{name:26s} tags {r['tags']} dates {r['dates']} dives {r['dives']} windows {r['windows']} U {r['median_speed']:.3f} scatter {r['scatter']:.3f} trust {r['trust']:.4f} ({r['trust_dive_means_only']:.4f}) "
              f"raw {r['raw']:+.4f} slope {r['slope']:+.4f} [{r['lo']:+.4f} {r['hi']:+.4f}] gap {r['gap_slope']:+.3f} [{r['gap_ci'][0]:+.3f} {r['gap_ci'][1]:+.3f}] -> {r['vote']}")
    go('MAIN'); print(R['MAIN']['per_tag'])
    go('steep30', lim=30); go('steep40', lim=40)
    go('neighbour speeds', neighbours=True)
    go('alt: halves in limits', halves=True); go('alt: place in bottom', place='placeb'); go('alt: no 40 rule', tags=TAGS)
    sh = dict(raw); sh['sw15_091a'] = windows('sw15_091a', True); go('alt: 091a moved', data=sh)
    ins = {t: windows(t, inside=True) for t in TAGS}
    tal2 = {k: sum(v[1][k] for v in ins.values()) for k in tal}; s2 = [t for t in TAGS if ins[t][1]['kept'] >= 40]
    print('gaps wholly inside: search windows', tal2, 'tags with 40:', len(s2), 'dates', len({t[:8] for t in s2}), 'windows', sum(ins[t][1]['kept'] for t in s2))
    R['search_gaps_wholly_inside'] = dict(tally=tal2, tags40=len(s2), windows40=sum(ins[t][1]['kept'] for t in s2))
    go('alt: gaps wholly inside', tags=s2, data=ins); go('  same, halves in limits', tags=s2, data=ins, halves=True)
    go('  same, steep30', tags=s2, data=ins, lim=30); go('  same, steep40', tags=s2, data=ins, lim=40)
    go('  same, neighbour speeds', tags=s2, data=ins, neighbours=True)
    # check of the program against the step of T-1894 (slope of sideways turning on the gap, no speed)
    for nm, dat, tg in (('main windows', raw, search), ('gaps wholly inside', ins, s2)):
        b, k = [], []
        for t in tg:
            w = dat[t][0]; X = np.c_[design(w), np.log(w['gap'])]
            b.append(np.linalg.lstsq(X, np.log(w['turn']), rcond=None)[0][-1]); k.append(np.median(w['turn'] * w['gap']))
        print('check, slope on gap alone,', nm, 'mean over tags %.3f' % np.mean(b), 'below zero', int((np.array(b) < 0).sum()), 'of', len(b), 'step deg median %.3f' % np.median(k))
        R['check_gap_slope_' + nm.replace(' ', '_')] = float(np.mean(b))
    json.dump(R, open(os.path.join(HERE, 'numbers.json'), 'w'), indent=1)
