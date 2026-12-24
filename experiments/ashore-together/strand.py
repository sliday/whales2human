"""When a sperm whale is found ashore, are others found on other beaches within days?

usage: python -I strand.py counts|plan|score DIR   (DIR holds {uk,fr,nl,be,nmnh}-species.csv, see fetch.py)
"counts" and "plan" never use the lag between two real events of one species inside a year.
"""
import csv, collections, re, sys
from datetime import date
import numpy as np

SPECIES = dict(
    sperm=['physeter'], baleen=['minke', 'fin', 'sei', 'humpback'],
    beaked=['ziphius', 'mbidens', 'hyper', 'mmirus', 'meur', 'mdens'], pilot=['pilot'])
NEAR, FAR = 10, 60          # days: near = lag 0..10, reference = lag 11..60
DMIN, DMAX = 50., 300.      # km between two beaches
MERGE_KM, MERGE_D = 30., 7  # one stranding
KNOWN = (1994, 2015)        # winters (July to June) whose series is already in print: 1994/95, 2015/16
JIT = 30                    # days, chance model
SHIFTS = range(1, 9)          # years, for the season correction
SIZE = 0.06                 # further strandings per stranding: a following of this size must be excluded for a no
OTHER = ('Mediterranean', 'US')
ALL = ('EU', 'MED', 'US')


def km(a, b):
    la1, lo1, la2, lo2 = map(np.radians, (a[..., 0], a[..., 1], b[..., 0], b[..., 1]))
    h = np.sin((la1 - la2) / 2)**2 + np.cos(la1) * np.cos(la2) * np.sin((lo1 - lo2) / 2)**2
    return 12742 * np.arcsin(np.sqrt(h))


def region(src, r, la, lo):
    if src == 'nmnh':
        return 'US' if r['countryCode'] == 'US' else None
    if src == 'fr' and 41 < la < 44.2 and 2.5 < lo < 10:
        return 'MED'
    return 'EU' if 42 < la < 62 and -12 < lo < 10 else None


def coast(src, la, lo):
    if src == 'uk':
        return 'Scotland and N England' if la >= 55 else 'S Britain'
    return {'fr': 'France', 'nl': 'Low Countries', 'be': 'Low Countries'}.get(src, 'other')


def load(d, log=False):
    out, lost = [], collections.Counter()
    for src in ('uk', 'fr', 'nl', 'be', 'nmnh'):
        for r in csv.DictReader(open(f'{d}/{src}-species.csv')):
            g = next((g for g, s in SPECIES.items() if r['q'] in s), None)
            if g is None or (src == 'nmnh' and r['countryCode'] != 'US'):
                continue
            if not re.fullmatch(r'\d{4}-\d\d-\d\d(T[\d:.Z+]*)?', r['eventDate']):
                lost[src, g, 'no full date'] += 1; continue
            if not r['decimalLatitude']:
                lost[src, g, 'no position'] += 1; continue
            t = date.fromisoformat(r['eventDate'][:10])
            la, lo = float(r['decimalLatitude']), float(r['decimalLongitude'])
            reg = region(src, r, la, lo)
            if reg is None:
                lost[src, g, 'outside the box'] += 1; continue
            if not (1973 if reg == 'US' else 1970) <= t.year <= 2020:
                lost[src, g, 'outside the years'] += 1; continue
            out.append((reg, g, r['q'], t.toordinal(), la, lo, 'Mediterranean' if reg == 'MED' else 'US' if reg == 'US' else coast(src, la, lo)))
    if log:
        for k, v in sorted(lost.items()): print('  left out', *k, v)
    return out


def events(rows, regs, g):
    """Merge records of one species, joined step by step (<=30 km and <=7 days), into one stranding; keep the first record."""
    ev, multi, sizes = [], 0, collections.Counter()
    for reg in regs:
        for q in SPECIES[g]:
            E = sorted(x[3:] for x in rows if x[0] == reg and x[1] == g and x[2] == q)
            if not E: continue
            D = np.array([e[0] for e in E]); L = np.array([e[1:3] for e in E]); p = list(range(len(E)))
            def f(i):
                while p[i] != i: i = p[i]
                return i
            for i in range(len(E)):
                j = np.arange(i + 1, np.searchsorted(D, D[i] + MERGE_D, 'right'))
                for k in j[km(L[i], L[j]) <= MERGE_KM] if len(j) else []:
                    a, b = f(i), f(k); p[max(a, b)] = min(a, b)
            c = collections.Counter(f(i) for i in range(len(E)))
            for i, n in c.items():
                sizes[n] += 1; ev.append((q,) + E[i])
    return ev, sizes


class Table:
    def __init__(s, ev, drop=KNOWN):
        w = lambda o: date.fromordinal(o).year - (date.fromordinal(o).month < 7)
        ev = [e for e in ev if w(e[1]) not in drop]
        s.q = np.array([e[0] for e in ev]); s.D = np.array([e[1] for e in ev]); s.L = np.array([e[2:4] for e in ev]).reshape(-1, 2)
        s.co = np.array([e[4] for e in ev]); s.n = len(ev); s.pairs(); s.wint = np.array([w(o) for o in s.D])

    def pairs(s):
        i, j = np.triu_indices(s.n, 1)
        ok = s.q[i] == s.q[j]; i, j = i[ok], j[ok]
        d = km(s.L[i], s.L[j]); ok = (d >= DMIN) & (d <= DMAX)
        s.i, s.j = i[ok], j[ok]

    def sub(s, keep):
        t = object.__new__(Table); t.q, t.D, t.L, t.co, t.wint = s.q[keep], s.D[keep], s.L[keep], s.co[keep], s.wint[keep]
        t.n = int(keep.sum()); t.pairs(); return t


def season(T, D):
    """near / reference for pairs one to eight years apart: what season and place alone give"""
    lag = np.abs(D[T.i] - D[T.j]); a = b = 0
    for y in SHIFTS:
        z = np.abs(lag - round(365.25 * y)); a += (z <= NEAR).sum(); b += ((z > NEAR) & (z <= FAR)).sum()
    return (a + .5) / (b + .5), a


def ratio(T, D):
    lag = np.abs(D[T.i] - D[T.j]); a = (lag <= NEAR).sum(); b = ((lag > NEAR) & (lag <= FAR)).sum()
    c, _ = season(T, D)
    return (a + .5) / (b + .5) / c, a, b, c


def extra(T, D):
    """further strandings brought by each stranding: near pairs above the reference, per stranding"""
    _, a, b, c = ratio(T, D)
    return (a - c * b) / T.n


def jitter_p(T, D, rng, n=400):
    """chance model 1: every stranding moved by its own -30..30 days, place kept"""
    a = (np.abs(D[T.i] - D[T.j]) <= NEAR).sum(); z = np.empty(n)
    for k in range(n):
        E = D + rng.integers(-JIT, JIT + 1, len(D)); z[k] = (np.abs(E[T.i] - E[T.j]) <= NEAR).sum()
    return a, z.mean(), (1 + (z >= a).sum()) / (n + 1)


def by_winter(T, D):
    lag = np.abs(D[T.i] - D[T.j]); w = T.wint[T.i]
    n = np.zeros(60); f = np.zeros(60)
    np.add.at(n, w[lag <= NEAR] - 1965, 1); m = (lag > NEAR) & (lag <= FAR); np.add.at(f, w[m] - 1965, 1)
    return n, f


def boot(S, DS, B, DB, rng, n=2000):
    """whole winters drawn again, the same winters for both kinds of whale"""
    ns, fs = by_winter(S, DS); nb, fb = by_winter(B, DB); cs, cb = season(S, DS)[0], season(B, DB)[0]
    use = np.flatnonzero(np.isin(np.arange(60) + 1965, np.r_[S.wint, B.wint])); k = rng.integers(0, len(use), (n, len(use))); k = use[k]
    r = lambda a, b, c: np.log((a[k].sum(1) + .5) / (b[k].sum(1) + .5) / c)
    x = r(ns, fs, cs); y = r(nb, fb, cb)
    ws, wb = (np.bincount(T.wint - 1965, minlength=60) for T in (S, B))
    e = lambda a, b, c, w: (a[k].sum(1) - c * b[k].sum(1)) / np.maximum(w[k].sum(1), 1)
    u = e(ns, fs, cs, ws); v = e(nb, fb, cb, wb); P = lambda z: np.percentile(z, [5, 95])
    return np.exp(P(x)), np.exp(P(y)), np.exp(P(x - y)), P(u), P(v), P(u - v)


def rule(S, DS, B, DB, rng, nojit=400, nb=1000, full=False):
    rs, a, b, c = ratio(S, DS); rb = ratio(B, DB)[0]
    _, ex, p = jitter_p(S, DS, rng, nojit); ci_s, ci_b, ci_d, f_s, f_b, f_d = boot(S, DS, B, DB, rng, nb)
    r = dict(near=a, far=b, chance=ex, p=p, Rs=rs, Rb=rb, D=rs / rb, ci_s=ci_s, ci_b=ci_b, ci_d=ci_d, fs=extra(S, DS), fb=extra(B, DB), f_s=f_s, f_b=f_b, f_d=f_d, loo=[])
    eu = ~np.isin(S.co, OTHER); parts = []
    for name, keep in (('north-west Europe', eu), ('Mediterranean and US', ~eu)):
        if keep.sum() > 9: q = ratio(S.sub(keep), DS[keep]); parts.append((name, int(keep.sum()), q[1], q[2], q[0]))
    r['parts'] = parts
    yes = p <= .05 and ci_d[0] > 1 and f_d[0] > 0 and all(q[4] > 1 for q in parts)
    if yes or full:
        lag = np.abs(DS[S.i] - DS[S.j]) <= NEAR
        if lag.any():
            w = collections.Counter(S.wint[S.i][lag]).most_common(1)[0]
            cc = collections.Counter(np.r_[S.co[S.i][lag], S.co[S.j][lag]]).most_common(1)[0]
            for name, keep in ((f'winter {w[0]}/{w[0]+1}', S.wint != w[0]), (cc[0], S.co != cc[0])):
                T = S.sub(keep); ra = ratio(T, DS[keep]); _, e2, p2 = jitter_p(T, DS[keep], rng, nojit)
                r['loo'].append((name, T.n, ra[1], e2, p2, ra[0] / rb)); yes &= bool(p2 <= .10 and ra[0] / rb > 1.1)
    r['yes'] = bool(yes); r['no'] = bool(not yes and f_s[1] < SIZE)
    return r


# ---------- made-up tables ----------
def shuffle_years(T, rng):
    """keep place, day of the year, and how many strandings each coast had in each year; break the link of day and year"""
    D = T.D.copy(); dt = [date.fromordinal(o) for o in T.D]; y = np.array([t.year for t in dt])
    for co in set(T.co):
        for dec in set(y // 10):
            k = np.flatnonzero((T.co == co) & (y // 10 == dec)); yy = rng.permutation(y[k])
            for a, b in zip(k, yy):
                D[a] = date(int(b), 1, 1).toordinal() + min(dt[a].timetuple().tm_yday, 365) - 1
    return D


def follow(T, D, f, rng):
    n = T.n; lead = np.flatnonzero(rng.random(n) < f); free = np.setdiff1d(np.arange(n), lead); rng.shuffle(free)
    taken = np.zeros(n, bool)
    for a in lead:
        d = km(T.L[a][None], T.L[free]); c = free[(~taken[free]) & (d >= DMIN) & (d <= DMAX) & (T.q[free] == T.q[a])]
        if len(c): D[c[0]] = D[a] + rng.integers(1, NEAR + 1); taken[c[0]] = True   # replaced, so that the table keeps its size


def make(S, B, rng, f=0., storm_s=0., storm_b=0., pulse=0., fb=0.):
    """f: every stranding brings another one of the kind within 1..10 days, 50..300 km away, with this chance"""
    DS, DB = shuffle_years(S, rng), shuffle_years(B, rng)
    if storm_s or storm_b:   # 4 storms a winter; a share of the strandings moves to 0..3 days after the nearest one
        st = np.sort(np.concatenate([date(y, 10, 1).toordinal() + rng.integers(0, 182, 4) for y in range(1969, 2021)]))
        for D, q in ((DS, storm_s), (DB, storm_b)):
            near = st[np.abs(st[None] - D[:, None]).argmin(1)]; hit = (rng.random(len(D)) < q) & (np.abs(near - D) <= 45)
            D[hit] = near[hit] + rng.integers(0, 4, hit.sum())
    if pulse:                # a share gathers around one day a winter, spread 20 days: weeks of common trouble, no following
        w = np.array([date.fromordinal(int(o)).year for o in DS]); ctr = {y: date(int(y), 1, 1).toordinal() + rng.integers(0, 90) for y in set(w)}
        hit = rng.random(len(DS)) < pulse; DS[hit] = [ctr[y] + int(rng.normal(0, 20)) for y in w[hit]]
    if f: follow(S, DS, f, rng)
    if fb: follow(B, DB, fb, rng)
    return DS, DB


def counts(d):
    rows = load(d, True)
    for regs in (('EU',), ('MED', 'US'), ALL):
        for g in SPECIES:
            ev, sz = events(rows, regs, g)
            if not ev: continue
            T = Table(ev); c, a = season(T, T.D)
            print('+'.join(regs), g, 'records', sum(k * v for k, v in sz.items()), 'strandings', len(ev), 'of several records', sum(v for k, v in sz.items() if k > 1),
                  '| without the two known winters', T.n, '| pairs 50-300 km', len(T.i), '| near pairs expected from other years %.1f' % (a / 2 / len(SHIFTS)), '| season factor %.3f (flat 0.210)' % c)
            print('   by decade', sorted(collections.Counter((date.fromordinal(o).year // 10) * 10 for o in T.D).items()), dict(collections.Counter(T.co)))


def plan(d, n=600, regs=ALL, seed=1):
    rows = load(d); S = Table(events(rows, regs, 'sperm')[0]); B = Table(events(rows, regs, 'baleen')[0]); rng = np.random.default_rng(seed)
    for name, k in (('no link', {}), ('no link, shared storms take 50% of both', dict(storm_s=.5, storm_b=.5)), ('f = 0.04', dict(f=.04)), ('f = 0.06', dict(f=.06)), ('f = 0.06 with shared storms', dict(f=.06, storm_s=.5, storm_b=.5)), ('f = 0.08', dict(f=.08)),
                    ('f = 0.10', dict(f=.10)),
                    ('ARTEFACT both kinds alike, f = 0.10 (carcass ashore twice)', dict(f=.10, fb=.10)), ('ARTEFACT storms take 50% of sperm whales only', dict(storm_s=.5)),
                    ('ARTEFACT 30% within weeks of common trouble (sd 20 days)', dict(pulse=.3))):
        y = no = 0; R = []
        for _ in range(n):
            DS, DB = make(S, B, rng, **k); r = rule(S, DS, B, DB, rng, 200, 400); y += r['yes']; no += r['no']; R.append((r['fs'], r['fb'], r['Rs'], r['D'], r['near'], r['chance'], r['p'] <= .05))
        R = np.array(R); print('%-62s yes %.3f  no %.3f  undecided %.3f | median extra sperm %.3f, baleen %.3f, R_sperm %.2f, R_sperm/R_baleen %.2f, near %.0f, chance %.1f; first condition alone %.3f' % (name, y / n, no / n, 1 - (y + no) / n, *np.median(R[:, :6], 0), R[:, 6].mean()), flush=True)


def score(d, regs=ALL, drop=KNOWN, seed=7):
    rows = load(d); rng = np.random.default_rng(seed); T = {g: Table(events(rows, regs, g)[0], drop) for g in SPECIES}; S, B = T['sperm'], T['baleen']
    r = rule(S, S.D, B, B.D, rng, 5000, 5000, True)
    print('+'.join(regs), 'left out winters', drop, 'strandings', {g: t.n for g, t in T.items()})
    print('  sperm near %d, chance %.1f, p %.4f; reference %d; R %.2f (%.2f-%.2f); baleen R %.2f (%.2f-%.2f); ratio %.2f (%.2f-%.2f)' % (r['near'], r['chance'], r['p'], r['far'], r['Rs'], *r['ci_s'], r['Rb'], *r['ci_b'], r['D'], *r['ci_d']))
    print('  extra strandings per stranding: sperm %.3f (%.3f to %.3f), baleen %.3f (%.3f to %.3f), difference %.3f (%.3f to %.3f)' % (r['fs'], *r['f_s'], r['fb'], *r['f_b'], r['fs'] - r['fb'], *r['f_d']))
    for x in r['loo']: print('  without %s: n %d, near %d, chance %.1f, p %.4f, ratio to baleen %.2f' % x)
    for x in r['parts']: print('  %s alone: n %d, near %d, reference %d, R %.2f' % x)
    print('  VERDICT', 'YES' if r['yes'] else 'NO' if r['no'] else 'UNDECIDED')
    for g, t in T.items():
        q = ratio(t, t.D); a, e, p = jitter_p(t, t.D, rng, 1000); print('  %-7s n %d near %d chance %.1f p %.4f reference %d season factor %.3f R %.2f extra %.3f' % (g, t.n, a, e, p, q[2], q[3], q[0], extra(t, t.D)))


if __name__ == '__main__':
    mode, d = sys.argv[1:3]
    if mode == 'counts': counts(d)
    if mode == 'plan':
        plan(d)
    if mode == 'score':
        score(d); score(d, drop=())
