"""Usage: monterey_pace.py STEP DATA_DIR (needs numpy, scipy and numba)

Is a sperm whale's click pace in one hour closer to the pace heard 2 to 6 hours later than to other visits' pace?
DATA_DIR/raw holds the daily detection tables of S470O, plain or gzipped. trains and gaps stop unless every table of
monterey-pace-tables.txt on their side of the border is there and unchanged. Steps:

trains   finds click trains in every table and in the same number of marks at random times
gaps     drops clicks from found trains, puts them into other days and finds them again
score    the readings of the plan
power    shuffles pace between visits, plants a shared pace and scores again
test     checks that a partial or changed folder of tables is refused, and the limits on time

Tables after 10 December 2018 are skipped unless --held-out is given, which the plan allows once, after publication.
"""
import argparse
import datetime as dt
import gzip
import hashlib
import tempfile
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from numba import njit

TICK = 32000  # the tables give times in whole 1/32000 s; every limit on time is compared in these ticks
LO, HI, TOL, NMIN = 35*TICK//100, 5*TICK//2, 0.15, 20
STEP, BUSY, HALF = 0.05, 1.0, 0.4  # median change of log gap; other marks per second; gaps with a mark halfway
LAST = 20181210  # later tables are held out; the visit from 17 December 2018 runs into 2019
NEAR, FAR = (2, 6), (18, 30)  # clock hours
PAUSE = 3600*TICK  # from the last train of one hour to the first of the other, unless the hours are neighbours
EVEN = 0.005  # s; clicks this close to an even beat over a whole train are a machine's
SEED = 1218


def load(path):
    """Times of the marks in ticks."""
    t = []
    with (gzip.open if str(path).endswith('gz') else open)(path, 'rt') as f:
        next(f)
        for line in f:
            c = line.split('\t')
            if c[1].startswith('Spectrogram'):
                t.append(float(c[3]))
    x = np.array(t)*TICK
    n = np.rint(x).astype(np.int64)
    assert (abs(x-n) < 1e-3).all(), f'{path}: a time is not a whole tick'
    return np.unique(n)


@njit(cache=True)
def chains(t, lo, hi, tol):
    """Best chain ending in each edge: +1 per click, less (change of log gap / tol)^2, in whole millionths."""
    n = len(t)
    first = np.zeros(n+1, np.int64)
    src = []
    k = 0
    a = 0
    for j in range(n):              # edges grouped by their later click
        first[j] = k
        while t[j]-t[a] > hi:
            a += 1
        i = a
        while i < j and t[j]-t[i] >= lo:
            src.append(i)
            k += 1
            i += 1
    first[n] = k
    s = np.array(src, dtype=np.int64)
    score = np.full(k, 1000000, np.int64)
    prev = np.full(k, -1, np.int64)
    for j in range(n):
        for e in range(first[j], first[j+1]):
            i = s[e]
            g = np.log(t[j]-t[i])
            for p in range(first[i], first[i+1]):
                d = (g-np.log(t[i]-t[s[p]]))/tol
                if abs(d) < 1:
                    v = score[p]+1000000-np.int64(np.rint(1e6*d*d))
                    if v > score[e]:
                        score[e] = v
                        prev[e] = p
    return first, s, score, prev


@njit(cache=True)
def trace(order, dst, s, prev, n, nmin):
    """Take chains best first. A click serves one chain."""
    used = np.zeros(n, np.bool_)
    clicks, sizes = [], []
    for e in order:
        if used[dst[e]]:
            continue
        run = [dst[e]]
        x = e
        while x >= 0 and not used[s[x]]:
            run.append(s[x])
            x = prev[x]
        if len(run) >= nmin:
            for c in run:
                used[c] = True
                clicks.append(c)
            sizes.append(len(run))
    return clicks, sizes


def trains(t, nmin=12):
    """List of index arrays, one per train, in time order."""
    if len(t) < nmin:
        return []
    first, s, score, prev = chains(t, LO, HI, TOL)
    dst = np.repeat(np.arange(len(t)), np.diff(first))
    keep = np.flatnonzero(score >= nmin*500000)
    if not len(keep):
        return []
    order = keep[np.argsort(-score[keep], kind='stable')]
    c, z = trace(order, dst, s, prev, len(t), nmin)
    out = [np.array(x[::-1]) for x in np.split(np.array(c, int), np.cumsum(z)[:-1])] if z else []
    return sorted(out, key=lambda x: t[x[0]])


def table(t, runs):
    """start, end, clicks, median gap, spread of log gap, median step of log gap, other marks per s, gaps with a mark
    halfway (a train of every second click has them where the skipped clicks survive), s off an even beat."""
    rows = []
    for x in runs:
        g = np.diff(t[x])
        l = np.log(g)
        span = (t[x[-1]]-t[x[0]])/TICK
        mid = t[x[:-1]]+t[x[1:]]  # twice the middle, so that it is whole
        k = np.clip(np.searchsorted(2*t, mid), 1, len(t)-1)
        beat = np.arange(len(x))
        own = (t[x]-t[x[0]])/TICK
        off = own-np.polyval(np.polyfit(beat, own, 1), beat)
        half = 20*np.minimum(abs(2*t[k]-mid), abs(2*t[k-1]-mid)) < 3*g
        rows.append((t[x[0]]/TICK, t[x[-1]]/TICK, len(x), np.median(g)/TICK, l.std(), np.median(abs(np.diff(l))),
                     (x[-1]-x[0]+1-len(x))/span, half.mean(), off.std()))
    return np.array(rows).reshape(-1, 9)


def redraw(t, rng, block=10.):
    """As many marks per 10 s, at random times."""
    b = t//int(block*TICK)
    u = np.sort(((b+rng.random(len(t)))*block*TICK).astype(np.int64))
    return u[np.r_[True, np.diff(u) > .0325*TICK]] if len(u) else u


def good(r):
    return (r[:, 2] >= NMIN) & (r[:, 5] < STEP) & (r[:, 6] < BUSY) & (r[:, 7] < HALF)


def machines(r):
    """Trains on an even beat, and trains of the same date within 1% of that beat."""
    even = good(r) & (r[:, 8] < EVEN)
    out = even.copy()
    day = r[:, 0]//86400
    for d, g in r[even][:, [0, 3]]:
        out |= (day == d//86400) & (abs(np.log(r[:, 3]/g)) < .01)
    return out


def stepped(t, rng, block=600.):
    """Every 10 min the clock may be off by whole seconds, -3 to 6, as often as the check of the click table found."""
    block = int(block*TICK)
    n = int(t[-1]//block)+1 if len(t) else 0
    off = np.where(rng.random(n) < 60/236, rng.choice([-3, -2, -1, 1, 2, 3, 4, 5, 6], n), 0)
    return np.unique(t+off[t//block]*TICK) if n else t


def date(path):
    return int(Path(path).name.split('-')[1][:8])


def known(path):
    """The name that git gives this content, as in monterey-pace-tables.txt."""
    raw = (gzip.open if path.suffix == '.gz' else open)(path, 'rb').read()
    return hashlib.sha1(b'blob %d\0' % len(raw)+raw).hexdigest()


def files(data, held):
    """The tables of one side of the border, only if every one is there and unchanged."""
    out, bad = [], []
    for line in Path(__file__).with_name('monterey-pace-tables.txt').read_text().splitlines():
        sha, name = line.split()
        if (date(name) > LAST) == held:
            f = next((f for f in (data/'raw'/name, data/'raw'/f'{name}.gz') if f.exists()), None)
            try:
                whole = f is not None and known(f) == sha
            except (OSError, EOFError, zlib.error):
                whole = False
            (out if whole else bad).append(f or data/'raw'/name)
    if bad:
        raise SystemExit(f'{len(bad)} of {len(out)+len(bad)} tables are missing or changed (first: {bad[0].name}); '
                         'fetch them again')
    return out


def self_test():
    """An empty folder, then one with a wrong table, must be refused."""
    with tempfile.TemporaryDirectory() as d:
        (Path(d)/'raw').mkdir()
        for held, n in ((False, 1197), (True, 1443)):
            for wrong in (False, True):
                if wrong:
                    (Path(d)/'raw'/'MARS-20150801T000000Z-16kHz.wav.Table01.txt').write_text('cut off')
                try:
                    files(Path(d), held)
                except SystemExit as e:
                    assert str(e).startswith(f'{n} of {n} tables'), e
                else:
                    raise AssertionError('a partial folder was accepted')
    t = np.sort(np.r_[np.arange(40)*.504, 100+np.cumsum(.504*(1+.02*np.random.default_rng(1).standard_normal(40)))])
    t = np.rint(t/.008).astype(np.int64)*256
    r = table(t, trains(t))
    assert machines(r[:1]).all() and r[1, 8] > EVEN, r
    # A train that ends 30 s into the next hour, then one 59.5 min, one tick under 60 min and 60 min later.
    day = 736000*86400.
    for wait, kept in ((3570, 0), (3600-1/TICK, 0), (3600, 1)):
        r = [(day+3500, day+3630, .5), (day+3630+wait, day+3630+wait+60, .5)]
        r += [(day+d*86400+7300, day+d*86400+7360, .6) for d in (4, 8, 12, 16, 20)]
        r = np.array([(a, b, 30, g, .02, .02, 0, 0, .1) for a, b, g in r])
        H = hours(r, np.array([(x, 10) for x in r[:, 0]//3600]))[0]
        assert len(pairs(H, NEAR)) == kept, wait
        H[2:, 5] = 20                     # exactly twice as many other marks is not like noise
        assert not len(pairs(H, NEAR, marks=True))
        H[2:, 5] = 19
        assert len(pairs(H, NEAR, marks=True)) == kept
    t = np.arange(3590, 3611)*TICK        # one train over a full hour: each mark leaves its own hour
    assert not others(t, [np.arange(21)], [True]).any() and list(others(t, [np.arange(21)], [False])[:2]) == [10, 11]
    print('self-test passed')


def others(t, runs, ok):
    """Marks in each hour of the table that belong to no train that counts."""
    free = np.ones(len(t), bool)
    for x, k in zip(runs, ok):
        free[x] = not k
    return np.bincount(np.minimum(t[free]//(3600*TICK), 23), minlength=24)


def one_day(f):
    d, t = date(f), load(f)
    t0 = dt.date(d//10000, d//100 % 100, d % 100).toordinal()*86400.
    q = redraw(t, np.random.default_rng(d))
    runs = trains(t)
    r = table(t, runs)
    rate = others(t, runs, good(r))
    r[:, :2] += t0
    moved = stepped(t, np.random.default_rng(d))
    s = table(moved, trains(moved))
    s[:, :2] += t0
    return r, table(q, trains(q)), np.c_[t0/3600+np.arange(24), rate], s


def hours(r, rate, guard=True, since=0):
    """One row per clock hour with a train: visit, hour, median log pace, month, hour of day, other marks,
    start of the first train and end of the last in ticks."""
    r = r[good(r) & ~(guard & machines(r))]
    r = r[np.argsort(r[:, 0])]
    day = r[:, 0]//86400
    visit = np.cumsum(np.r_[True, np.diff(day) > 2])
    first = {v: day[visit == v][0] for v in np.unique(visit)}
    keep = np.array([first[v] >= since for v in visit])  # whole visits that began earlier are left out
    r, visit = r[keep], visit[keep]
    h = r[:, 0]//3600
    marks = dict(rate)
    out = []
    for x in np.unique(h):
        k = h == x
        out.append((visit[k][0], x, np.median(np.log(r[k, 3])), dt.date.fromordinal(int(x//24)).month, x % 24,
                    max(marks[x], 1), *np.rint([r[k, 0].min()*TICK, r[k, 1].max()*TICK])))
    return np.array(out), r, visit


def around(a, b, n):
    return np.minimum((a-b) % n, (b-a) % n)


def pairs(H, lags, band=None, marks=False, fold=False):
    """visit, |difference| in the visit, mean |difference| to other visits, first pace, second pace."""
    v, h, m, mon, hod, rate, start, end = H.T
    dist = (lambda x: np.minimum(abs(x), abs(abs(x)-np.log(2)))) if fold else abs
    ok = np.ones(len(H), bool) if band is None else (m > np.log(band[0])) & (m < np.log(band[1]))
    out = []
    for i in np.flatnonzero(ok):
        for j in np.flatnonzero(ok & (v == v[i]) & (h-h[i] >= lags[0]) & (h-h[i] <= lags[1])):
            if lags[0] > 1 and start[j]-end[i] < PAUSE:
                continue
            c = ok & (v != v[i]) & (around(mon, mon[j], 12) <= 1) & (around(hod, hod[j], 24) <= 1)
            if marks:
                c &= (rate < 2*rate[j]) & (rate[j] < 2*rate)
            who = v[c].astype(int)
            if len(set(who)) < 5:
                continue
            w = 1/np.bincount(who)[who]
            out.append((v[i], dist(m[i]-m[j]), np.average(dist(m[i]-m[c]), weights=w), m[i], m[j]))
    return np.array(out).reshape(-1, 5)


def by_visit(P):
    return {int(v): (P[P[:, 0] == v, 2]-P[P[:, 0] == v, 1]).mean() for v in np.unique(P[:, 0])}


def flip(d, n=20000):
    """One-sided p by random signs, visits as units."""
    d = np.asarray(d)
    s = np.random.default_rng(SEED).choice([-1, 1], (n, len(d)))
    return (1+(s@d >= d.sum()-1e-12).sum())/(n+1)


def corr(P):
    n = np.bincount(P[:, 0].astype(int))[P[:, 0].astype(int)]
    c = np.cov(P[:, 3], P[:, 4], aweights=1/n)
    return c[0, 1]/np.sqrt(c[0, 0]*c[1, 1])


def show(name, P):
    d = np.array(list(by_visit(P).values()))
    if len(d) < 5:
        return print(f'{name}: {len(d)} visits, too few')
    print(f'{name}: {len(d)} visits, nearer in {(d > 0).sum()}, gain {d.mean():.3f}, median {np.median(d):.3f}, '
          f'p {flip(d):.5f}, r {corr(P):.2f}')


def decay(H):
    a, b = by_visit(pairs(H, NEAR)), by_visit(pairs(H, FAR))
    return np.array([a[v]-b[v] for v in a if v in b])


def returns(H, apart=.2):
    """Three hours of one visit, 2 to 6 h apart, the middle one unlike the first. Where does the third fall, 0 to 1?"""
    v, h, m = H.T[:3]
    out = []
    for j in range(len(H)):
        for i in np.flatnonzero((v == v[j]) & (h[j]-h >= 2) & (h[j]-h <= 6) & (abs(m-m[j]) > apart)):
            for k in np.flatnonzero((v == v[j]) & (h-h[j] >= 2) & (h-h[j] <= 6)):
                out.append((v[j], (m[k]-m[i])/(m[j]-m[i])))
    return np.array(out).reshape(-1, 2)


def score(H, steady, unguarded, moved):
    print(f'{len(H)} hours with a train, {len(set(H[:, 0]))} visits')
    show('main, 2 to 6 h', pairs(H, NEAR))
    for a in ((1, 1), (7, 12), FAR, (42, 54)):
        show(f'{a[0]} to {a[1]} h', pairs(H, a))
    d = decay(H)
    print(f'decay: {len(d)} visits with both, larger at 2 to 6 h in {(d > 0).sum()}, mean {d.mean():.3f}, '
          f'p {flip(d):.5f}')
    show('others with like noise', pairs(H, NEAR, marks=True))
    show('without trains steadier than 1%', pairs(steady, NEAR))
    show('machines left in', pairs(unguarded, NEAR))
    show('clock steps added', pairs(moved, NEAR))
    show('factor two ignored', pairs(H, NEAR, fold=True))
    show('only 0.45 to 0.75 s', pairs(H, NEAR, band=(.45, .75)))
    show('only 0.75 to 1.15 s', pairs(H, NEAR, band=(.75, 1.15)))
    x = returns(H)
    w = 1/np.bincount(x[:, 0].astype(int))[x[:, 0].astype(int)]
    z = [np.sum(w*((x[:, 1] >= a) & (x[:, 1] < a+.25)))/w.sum() for a in np.arange(-.5, 1.5, .25)]
    print(f'returns: {len(x)} triples, {len(set(x[:, 0]))} visits, share from -0.5 to 1.5 by 0.25:', np.round(z, 2))


def neighbours(r):
    """Trains starting within 2 min after another ends: how often is one twice as slow?"""
    q = [abs(np.log(r[j, 3]/a[3])) for i, a in enumerate(r) for j in range(i+1, min(i+30, len(r)))
         if 0 <= np.rint((r[j, 0]-a[1])*TICK) <= 120*TICK]
    q = np.round(np.exp(np.array(q)), 9)
    n = [int(((q >= a) & (q < round(a+.2, 9))).sum()) for a in (1.5, 1.7, 1.9, 2.1, 2.3)]
    print(f'{len(q)} neighbours; ratio 1.5, 1.7, 1.9, 2.1, 2.3 (+0.2):', n)


def lose(n, how, q, rng):
    """Which clicks survive."""
    if how == 'random':
        return rng.random(n) >= q
    if how == 'runs':             # losses come three in a row on average
        out, on = np.ones(n, bool), True
        for i in range(n):
            on = rng.random() >= q/(1-q)/3 if on else rng.random() < 1/3
            out[i] = on
        return out
    keep = rng.random(n) >= .05   # every second click is weak
    keep[1::2] &= rng.random(len(keep[1::2])) >= q
    return keep


def gap_day(args):
    f, how, q, donors = args
    rng = np.random.default_rng(date(f))
    t = load(f)
    r = table(t, trains(t))
    slots = np.arange(600, 85000, 900)
    for a, b in r[good(r)][:, :2]:
        slots = slots[(slots > b+60) | (slots+400 < a)]
    out, add = [], []
    for s in rng.permutation(slots)[:30]:
        x = donors[rng.integers(len(donors))]
        x = x[x < 300*TICK]
        out.append((s, s+x[-1]/TICK, np.median(np.diff(x))/TICK))
        add.append(s*TICK+x[lose(len(x), how, q, rng)])
    if not add:
        return []
    y = np.unique(np.concatenate([t]+add))
    r = table(y, trains(y))
    r = r[good(r)]
    return [(p, [g[3]/p for g in r if g[0] < b and g[1] > a]) for a, b, p in out]


def gaps(data):
    fs = files(data, False)
    donors = []
    for f in fs[::4]:
        t = load(f)
        runs = trains(t)
        donors += [t[x]-t[x[0]] for x, r in zip(runs, table(t, runs)) if r[2] >= 60 and r[5] < .04 and r[6] < .5]
    days = [f for f in fs[2::4] if 2000 < len(load(f)) < 60000][:40]
    print(f'{len(donors)} donor trains, {len(days)} other days')
    with Pool(3) as p:
        for how, q in [('random', 0.), ('random', .1), ('random', .2), ('random', .3), ('random', .5), ('runs', .2),
                       ('second', .5), ('second', .8), ('second', .95)]:
            z = [x for d in p.map(gap_day, [(f, how, q, donors) for f in days]) for x in d]
            hit = [min(x[1], key=lambda u: abs(np.log(u))) for x in z if x[1]]
            every = np.array([u for x in z for u in x[1]])
            print(f'{how} {q}: {len(z)} planted, found {len(hit)/len(z):.2f}; of {len(every)} trains right pace '
                  f'{np.mean(abs(np.log(every)) < .08):.3f}, doubled {np.mean(abs(np.log(every/2)) < .1):.3f}')


def planted(args):
    """Shuffle pace among hours of the same season and quarter of the day; make a share common to a visit's 8 hours."""
    H, n, share, seed = args
    rng = np.random.default_rng(seed)
    G = H[np.isin(H[:, 0], rng.choice(np.unique(H[:, 0]), n, replace=False))].copy()
    cell = ((G[:, 3]-1)//3)*4+G[:, 4]//6
    for c in np.unique(cell):
        k = np.flatnonzero(cell == c)
        G[k, 2] = G[rng.permutation(k), 2]
    _, b = np.unique(G[:, 0]*1e6+(G[:, 1]+rng.integers(8))//8, return_inverse=True)
    mu, sd = G[:, 2].mean(), G[:, 2].std()
    G[:, 2] = mu+np.sqrt(1-share)*(G[:, 2]-mu)+np.sqrt(share)*sd*rng.standard_normal(b.max()+1)[b]
    d = list(by_visit(pairs(G, NEAR)).values())
    e = decay(G)
    return len(d), flip(d, 2000) < .01, len(e), flip(e, 2000) < .025


def power(H, seeds=100):
    with Pool(3) as p:
        for n in (60, 110):
            for share in (0, .1, .2, .3, .4, .5, .6):
                x = np.array(p.map(planted, [(H, n, share, SEED+s) for s in range(seeds)]), float)
                m = x.mean(0)
                print(f'{n} visits, shared {share}: main passes {m[1]:.2f} ({m[0]:.0f} visits usable), '
                      f'decay {m[3]:.2f} ({m[2]:.0f}), both {(x[:, 1]*x[:, 3]).mean():.2f}', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('step', choices=['trains', 'gaps', 'score', 'power', 'test'])
    p.add_argument('data', type=Path)
    p.add_argument('--held-out', action='store_true')
    a = p.parse_args()
    if a.step == 'test':
        raise SystemExit(self_test())
    store = a.data/('trains-heldout.npz' if a.held_out else 'trains-dev.npz')
    if a.step == 'trains':
        with Pool(3) as pool:
            z = pool.map(one_day, files(a.data, a.held_out), chunksize=5)
        np.savez(store, real=np.concatenate([x[0] for x in z]), null=np.concatenate([x[1] for x in z]),
                 rate=np.concatenate([x[2] for x in z]), steps=np.concatenate([x[3] for x in z]))
    if a.step == 'gaps':
        gaps(a.data)
    if a.step in ('score', 'power'):
        z = np.load(store)
        since = dt.date(2019, 1, 1).toordinal() if a.held_out else 0
        H, r, visit = hours(z['real'], z['rate'], since=since)
        if a.step == 'score':
            print(f"{len(r)} trains kept; {good(z['null']).sum()} from marks at random times")
            neighbours(r)
            keep = z['real'][z['real'][:, 5] >= .01]
            m = z['real'][machines(z['real'])]
            print(f'{good(m).sum()} trains left out as machines, on {len(set(m[good(m), 0]//86400))} dates')
            score(H, hours(keep, z['rate'], since=since)[0], hours(z['real'], z['rate'], False, since)[0],
                  hours(z['steps'], z['rate'], since=since)[0])
        else:
            power(H)
