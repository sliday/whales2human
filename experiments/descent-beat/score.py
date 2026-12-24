"""The beat of a sperm whale's clicks early in a descent, and how deep that dive goes.

python3 -I score.py CLALL TAGS count          eligible dives per place, no outcome is printed
python3 -I score.py CLALL TAGS dev            development tags: leave-one-date-out, prints the refit beside the frozen model.json
python3 -I score.py CLALL TAGS score          A, B, the spent Dominica dates and each sea, with the frozen model.json
"""
import csv, hashlib, json, os, re, sys
import numpy as np

SIDES, SEAS = ['dev', 'A', 'B', 'spent'], ['GoM', 'Mediterranean', 'Delaware', 'Kaikoura', 'Norway']
SHA = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
HERE = os.path.dirname(os.path.abspath(__file__))
GAP, WIN, LATE, LOW, HIGH, MIN_ALL, MIN_LATE, DOWN = 300., 180., 120., .2, 3., 30, 10, .5
BASE = ['d_z0', 'd_zw', 'd_v', 'd_v2', 'd_prev']     # forecast of dy without the beat, changes from the earlier dives
INNER = ['z0', 'zw', 'v', 'v2', 'prev']              # known in the within-whale comparison


def side(t, p, y):
    if (p, y) in {('Dominica', 2014), ('Dominica', 2015), ('GoM', 2001), ('GoM', 2002)}: return 'dev'
    if p == 'Dominica' and t != 'sw18_083a': return 'spent'
    return 'B' if p == 'Azores' else 'A'


def inside(name, t, p, y): return side(t, p, y) == name or (p == name and side(t, p, y) == 'A')


def read(clall, tags):
    h = hashlib.sha256()
    with open(clall, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    assert h.hexdigest() == SHA, 'clall.txt differs from the ledger'
    place = {r[1]: (r[2], int(r[3])) for r in csv.reader(open(tags), delimiter=' ') if r[0] != 'tag'}
    S = {t: ([], []) for t in place}
    with open(clall) as f:
        next(f)
        for line in f:
            p = line.split(); t = p[2].strip('"')
            if t not in S: continue
            try: z = float(p[3])
            except ValueError: continue
            if np.isfinite(z): S[t][0].append(float(p[1])); S[t][1].append(z)
    out = {}
    for t, (s, z) in S.items():
        s, z = np.array(s), np.array(z); o = np.argsort(s, kind='stable'); s, z = s[o], z[o]
        k = np.r_[True, np.diff(s) > 0]; out[t] = (s[k], z[k])
    return place, out


def slope(u, z): return np.polyfit(u, z, 1)[0]


def dives(t, s, z, win=WIN, late=LATE):
    """Eligible dives of one tag in order. Everything but y is known at u = win."""
    cut = np.r_[0, np.where(np.diff(s) >= GAP)[0] + 1, len(s)]; out = []
    for a, b in zip(cut[:-1], cut[1:]):
        u, d = s[a:b] - s[a], z[a:b]; g, e = np.diff(u), u[1:]
        ok = (g >= LOW) & (g <= HIGH) & (e <= win); lt = ok & (e > late); w = u <= win; l = w & (u >= late)
        if ok.sum() < MIN_ALL or lt.sum() < MIN_LATE or l.sum() < MIN_LATE: continue
        v2 = slope(u[l], d[l])
        if v2 < DOWN: continue
        r = dict(tag=t, date=re.sub('[a-z]+$', '', t), z0=d[0], zw=d[w][-1], v=slope(u[w], d[w]), v2=v2,
                 beat=float(np.median(g[lt])), y=float(d.max()), last=b == len(s))
        if out:
            m = {c: float(np.mean([q[c] for q in out])) for c in ('y', 'z0', 'zw', 'v', 'v2', 'beat')}
            r.update({'d_' + c: r[c] - m[c] for c in ('z0', 'zw', 'v', 'v2', 'beat')}, prev=out[-1]['y'], mprev=m['y'],
                     stale=out[-1]['beat'], dy=r['y'] - m['y'], d_prev=out[-1]['y'] - m['y'])
        out.append(r)
    return out


def rows(place, S, name, **kw):
    return [r for t in sorted(place) if inside(name, t, *place[t]) for r in dives(t, *S[t], **kw) if 'prev' in r]


def mat(R, cols): return np.array([[1.] + [r[c] for c in cols] for r in R])
def col(R, c): return np.array([r[c] for r in R])


def fit(R, cols, y='dy'):
    d = col(R, 'date'); w = np.array([(d == q).sum() ** -.25 for q in d])       # weight 1/sqrt(n) on squares
    return np.linalg.lstsq(mat(R, cols) * w[:, None], col(R, y) * w, rcond=None)[0]


def gain(R, p0, p1, y='dy', seed=1):
    y, d = col(R, y), col(R, 'date'); e0, e1 = (y - p0) ** 2, (y - p1) ** 2; D = sorted(set(d))
    T = np.array([[(e0 - e1)[d == q].sum(), e0[d == q].sum()] for q in D])
    i = np.random.default_rng(seed).integers(0, len(D), (10000, len(D))); b = T[i].sum(1)
    return dict(dives=len(R), dates=len(D), rmse0=e0.mean() ** .5, rmse1=e1.mean() ** .5, gain=100 * T[:, 0].sum() / T[:, 1].sum(),
                ci=[float(q) for q in np.quantile(100 * b[:, 0] / b[:, 1], [.025, .975])], dates_better=int((T[:, 0] > 0).sum()),
                mae0=np.abs(y - p0).mean(), mae1=np.abs(y - p1).mean())


def within(R, x='beat', cols=INNER, seed=1):
    """Slope of depth on beat inside each tag, one-sided p from flipping whole dates."""
    t = col(R, 'tag'); R = [r for r, k in zip(R, t) if (t == k).sum() > 1]
    t, d = col(R, 'tag'), col(R, 'date'); A = np.column_stack([col(R, c) for c in cols + [x, 'y']]).astype(float)
    for q in set(t): A[t == q] -= A[t == q].mean(0)
    B = A[:, :-2]; rx, ry = (A[:, j] - B @ np.linalg.lstsq(B, A[:, j], rcond=None)[0] for j in (-2, -1))
    if len(R) - len(set(t)) <= B.shape[1]: return dict(dives=len(R), dates=len(set(d)), slope=np.nan, p=np.nan)  # too few dives: the known values fit them exactly
    D = sorted(set(d)); s = np.array([(rx * ry)[d == q].sum() for q in D]); n = len(D)
    if n <= 16: F = 1 - 2 * ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1)
    else: F = np.random.default_rng(seed).choice([-1, 1], (100000, n))
    p = ((F @ s) >= s.sum() * (1 - 1e-12)).mean() if s.sum() > 0 else ((F @ s) >= s.sum()).mean()
    return dict(dives=len(R), dates=n, slope=s.sum() / (rx @ rx), r=np.corrcoef(rx, ry)[0, 1], p=float(p), dates_positive=int((s > 0).sum()))


def show(k, q): print('  %-34s' % k, ' '.join('%s=%s' % (a, ('%.4g' % b if not isinstance(b, list) else '[' + ', '.join('%.3g' % c for c in b) + ']')) for a, b in q.items()))


def lodo(R, cols, y='dy'):
    d = col(R, 'date'); p = np.zeros(len(R))
    for q in set(d): p[d == q] = mat([r for r in R if r['date'] == q], cols) @ fit([r for r in R if r['date'] != q], cols, y)
    return p


if __name__ == '__main__':
    clall, tags, mode = sys.argv[1:4]; place, S = read(clall, tags)
    if mode == 'count':
        for n in SIDES + SEAS:
            R = rows(place, S, n); T = sorted({r['tag'] for r in R})
            print(n, 'dives', len(R), 'dates', len({r['date'] for r in R}), 'tags', len(T), ' '.join(T))
    if mode == 'dev':
        R = rows(place, S, 'dev'); show('leave one date out', gain(R, lodo(R, BASE), lodo(R, BASE + ['d_beat']))); show('within whale', within(R))
        M = json.load(open(os.path.join(HERE, 'model.json')))
        for k, c in (('base', BASE), ('beat', BASE + ['d_beat'])):
            b = fit(R, c); print(k, 'refit', b.tolist(), 'largest difference from model.json %.1g' % np.abs(b - np.array(M[k])).max())
    if mode == 'score':
        M = json.load(open(os.path.join(HERE, 'model.json'))); b0, b1 = np.array(M['base']), np.array(M['beat'])
        for n in SIDES[1:] + SEAS:
            R = rows(place, S, n); print(n)
            show('frozen forecast', gain(R, mat(R, BASE) @ b0, mat(R, BASE + ['d_beat']) @ b1)); show('within whale', within(R))
