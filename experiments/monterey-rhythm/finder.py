"""Click trains in the daily detection tables of S470O, by clock hour.

Fixed copy of the finder of our plan on click pace over hours (#1651, experiments/monterey_pace.py at commit 82e89c204).
Every function is the same line for line, except that files and known name tables.txt, and that self_test leaves out the
hour between trains and "like noise", which only #1651 uses, and adds limits on time. Use that file for new work once merged.
"""
import datetime as dt
import gzip
import hashlib
import tempfile
import zlib
from pathlib import Path

import numpy as np
from numba import njit

TICK = 32000  # the tables give times in whole 1/32000 s; every limit on time is compared in these ticks
LO, HI, TOL, NMIN = 35*TICK//100, 5*TICK//2, 0.15, 20
STEP, BUSY, HALF = 0.05, 1.0, 0.4  # median change of log gap; other marks per second; gaps with a mark halfway
LAST = 20181210  # later tables are held out; the visit from 17 December 2018 runs into 2019
EVEN = 0.005  # s; clicks this close to an even beat over a whole train are a machine's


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
    """The name that git gives this content, as in tables.txt."""
    raw = (gzip.open if path.suffix == '.gz' else open)(path, 'rb').read()
    return hashlib.sha1(b'blob %d\0' % len(raw)+raw).hexdigest()


def files(data, held):
    """The tables of one side of the border, only if every one is there and unchanged."""
    out, bad = [], []
    for line in Path(__file__).with_name('tables.txt').read_text().splitlines():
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
    t = np.arange(3590, 3611)*TICK        # one train over a full hour: each mark leaves its own hour
    assert not others(t, [np.arange(21)], [True]).any() and list(others(t, [np.arange(21)], [False])[:2]) == [10, 11]
    # One tick beside each limit on time, and a mark exactly 7.5% of a gap off the middle.
    for gap, n in ((LO-1, 0), (LO, 1), (HI, 1), (HI+1, 0)):
        assert len(trains(np.arange(12)*gap)) == n, gap
    t = np.arange(20)*32000
    for aside, share in ((2400, 0), (2399, 1)):
        u = np.sort(np.r_[t, t[:-1]+16000+aside])
        assert table(u, [np.searchsorted(u, t)])[0, 7] == share, aside
    print('finder self-test passed')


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
