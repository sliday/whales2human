"""Usage: python3 -s -E experiments/monterey-rhythm/rhythm.py STEP DATA_DIR [--held-out] (needs numpy and numba)

Are slow clickers (0.8 s or more between clicks) heard in a smaller share of hours by night than by day, within one
visit? DATA_DIR/raw holds the daily detection tables of S470O, plain or gzipped. Trains and clock hours come from
finder.py. Steps:

trains   finds the click trains
noise    reads the level at 1.4 to 4 kHz from the public sound (S470M) for each hour with a train
count    usable visits; no pace is read. With DATA_DIR/visits.csv also the number to expect in the reserved ones
power    sun labels turned at random, a shift planted; then marks lost by night, on real tables
slow     are there steady runs of marks 3.5 to 9 s apart, as in slow clicks?
score    the readings of the plan
test     checks the border at 0.8 s, the limits on time, and that a partial or changed folder of tables is refused

trains stops unless every table of tables.txt on its side of the border is there and unchanged.

Tables after 10 December 2018 are reserved. --held-out opens them (trains, noise, score), once, after the plan is public.
"""
import argparse
import csv
import datetime as dt
import http.client
import time
import urllib.error
import urllib.request
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import finder as mp

LAT, LON = 36.7125, -122.187
SINCE = dt.date(2019, 1, 1).toordinal()*24  # reserved visits that began before this are left out, as in #1651
EARLY = dt.date(2016, 6, 1).toordinal()*24  # the rule was made on visits that begin before this
SLOW = .8                                   # s; the authors of the table call paces above it adult males
NEAR = 14                                   # hours between a night hour and the day hours it is held against
URL = 'https://pacific-sound-16khz.s3.amazonaws.com/{0:%Y/%m}/MARS-{0:%Y%m%d}T000000Z-16kHz.wav'
SEED = 1222


def sun(h):
    """Height of the sun in degrees at hour h (UTC, counted from day 1 of year 1)."""
    d = np.asarray(h, float)/24-dt.date(2000, 1, 1).toordinal()-.5
    g = np.radians(357.529+.98560028*d)
    q = 280.459+.98564736*d
    lam = np.radians(q+1.915*np.sin(g)+.02*np.sin(2*g))
    e = np.radians(23.439)
    ra = np.arctan2(np.cos(e)*np.sin(lam), np.cos(lam))
    dec = np.arcsin(np.sin(e)*np.sin(lam))
    turn = np.radians((18.697374558+24.06570982441908*d) % 24*15+LON)-ra
    lat = np.radians(LAT)
    return np.degrees(np.arcsin(np.sin(lat)*np.sin(dec)+np.cos(lat)*np.cos(dec)*np.cos(turn)))


def side(h):
    """1 by night (sun under -12 degrees), -1 by day (sun up), 0 between."""
    s = sun(h+.5)
    return np.where(s < -12, 1, np.where(s > 0, -1, 0))


def level(job):
    """dB in 1.4 to 4 kHz, no absolute scale: quietest fifth of 32 ms frames in 10 s, median of minutes 10, 30, 50."""
    h, out = int(job), []
    url, head = URL.format(dt.date.fromordinal(h//24)), None
    for m in (10, 30, 50):
        try:
            head = head or fetch(url, 0, 4095)
            k, a = head.index(b'fmt ')+8, head.index(b'data')+8
            rate, wide = int.from_bytes(head[k+4:k+8], 'little'), int.from_bytes(head[k+14:k+16], 'little')//8
            assert rate == 16000 and wide in (2, 3), url
            a += (h % 24*3600+m*60)*rate*wide
            raw = np.frombuffer(fetch(url, a, a+10*rate*wide-1), 'u1').reshape(-1, wide)
        except ValueError:  # no sound header
            continue
        except urllib.error.HTTPError as e:  # no file, or it ends early; anything else is a failed download
            if e.code not in (404, 416):
                raise
            continue
        x = np.zeros((len(raw), 4), 'u1')
        x[:, 4-wide:] = raw
        x = x.view('<i4')[:, 0]/2.**31
        if len(x) < 5*rate or np.mean(x == 0) > .1:
            continue
        f = abs(np.fft.rfft(x[:len(x)//512*512].reshape(-1, 512)*np.hanning(512)))**2
        out.append(10*np.log10(np.percentile(f[:, 45:129].mean(1), 20)))  # 45 to 128 of 31.25 Hz
    return np.median(out) if out else np.nan


def fetch(url, a, b):
    ask = urllib.request.Request(url, headers={'Range': f'bytes={a}-{b}'})
    for left in (4, 3, 2, 1, 0):
        try:
            with urllib.request.urlopen(ask, timeout=60) as f:
                return f.read()
        except (OSError, http.client.HTTPException) as e:
            if getattr(e, 'code', 0) in (404, 416) or not left:
                raise
            time.sleep(5)


def rows(data, held, least=0., guard=True):
    """visit, hour, log pace, sun side, noise of the clock hours. least: smallest median change between gaps."""
    z = np.load(data/f"trains{'-held' * held}.npz")
    H = mp.hours(z['real'][z['real'][:, 5] >= least], z['rate'], guard)[0]
    if held:  # tables of 11 to 31 December 2018 were partly read by other work of ours
        H = H[np.array([H[H[:, 0] == v, 1].min() for v in H[:, 0]]) >= SINCE]
    f = data/f"noise{'-held' * held}.npy"
    n = dict(np.load(f)) if f.exists() else {}
    return np.c_[H[:, :3], side(H[:, 1]), [n.get(h, np.nan) for h in H[:, 1]]]


def shifts(H, s=None, noise=None):
    """{visit: its night hours less the day hours near them, in column 2}, with two or more hours of each."""
    s = H[:, 3] if s is None else s
    out = {}
    for v in np.unique(H[:, 0]):
        k = H[:, 0] == v
        a, b = H[k & (s == 1)], H[k & (s == -1)]
        ok = abs(a[:, None, 1]-b[None, :, 1]) <= NEAR
        if noise:
            ok &= abs(a[:, None, 4]-b[None, :, 4]) <= noise
        a, ok = a[ok.any(1)], ok[ok.any(1)]
        if len(a) > 1 and ok.any(0).sum() > 1:
            out[int(v)] = np.mean(a[:, 2]-ok@b[:, 2]/ok.sum(1))
    return out


def is_slow(pace, edge=SLOW):
    """Log pace at or over the border, both in whole microseconds: float rounding cannot move a pace of exactly 0.8 s."""
    return np.rint(np.exp(pace)*1e6) >= round(edge*1e6)


def self_test():
    """Paces on and beside the border, one hour of two trains, and marks whose gap of 0.8 s is not 0.8 as a float."""
    for edge in (.7, .8, .9):
        for x, want in ((edge, 1), (edge-3e-12, 1), (edge+3e-12, 1), (edge-1.5e-5, 0), (edge+1.5e-5, 1)):
            assert is_slow(np.log(x), edge) == want, (edge, x)
    t = np.arange(0, 86400, 97.)+.59034375
    assert ((t+.8)-t < .8).any() and is_slow(np.log((t+.8)-t)).all()
    assert is_slow(np.median(np.log([.64, 1.]))) and not is_slow(np.median(np.log([.64, .9999])))
    print('border self-test passed')


def share(H, edge=SLOW):
    """The same hours with 1 for a slow pace and 0 for a fast one."""
    G = H.copy()
    G[:, 2] = is_slow(H[:, 2], edge)
    return G


def flip(d, n=20000):
    """Two-sided p by random signs, visits as units."""
    s = np.random.default_rng(SEED).choice([-1, 1], (n, len(d)))
    return (1+(abs(s@d) >= abs(d.sum())-1e-12).sum())/(n+1)


def span(d):
    """95% range of the mean, visits drawn again."""
    return np.percentile(np.random.default_rng(SEED).choice(d, (20000, len(d))).mean(1), [2.5, 97.5])


def turned(H, rng):
    """The sun of each visit from another hour of the day."""
    v, i = np.unique(H[:, 0], return_inverse=True)
    return side(H[:, 1]+rng.integers(1, 24, len(v))[i])


def show(name, out):
    d = np.array(list(out.values()))
    if len(d) < 8:
        return print(f'{name}: {len(d)} visits, too few')
    a, b = span(d)
    print(f'{name}: {len(d)} visits, night higher in {(d > 0).sum()}, lower in {(d < 0).sum()}, '
          f'mean {d.mean():+.3f} ({a:+.3f} to {b:+.3f}), median {np.median(d):+.3f}, p {flip(d):.4f}')


def score(H):
    print(f'{len(H)} hours, {len(set(H[:, 0]))} visits, night {(H[:, 3] == 1).sum()}, day {(H[:, 3] == -1).sum()}')
    G = share(H)
    show('MAIN, share of slow hours', shifts(G))
    rng = np.random.default_rng(SEED)
    d = np.mean(list(shifts(G).values()))
    null = np.array([np.mean(list(shifts(G, turned(G, rng)).values())) for _ in range(1000)])
    print(f'sun turned: {np.percentile(null, 2.5):+.3f} to {np.percentile(null, 97.5):+.3f}, '
          f'p {(1+(abs(null) >= abs(d)).sum())/1001:.3f}')
    show('GUARD, noise within 2 dB', shifts(G, noise=2))
    for edge in (.7, .9):
        show(f'slow from {edge} s', shifts(share(H, edge)))
    show('log pace, all hours', shifts(H))
    show('log pace, fast hours only', shifts(H[~is_slow(H[:, 2])]))
    show('log pace, slow hours only', shifts(H[is_slow(H[:, 2])]))
    # Are slow ones heard less by night, or fast ones more? Clock hours of each visit from its first to its last train
    for name, k in (('slow', G[:, 2] == 1), ('fast', G[:, 2] == 0)):
        out = {}
        for v in np.unique(H[:, 0]):
            h = H[H[:, 0] == v, 1]
            e = np.arange(h.min(), h.max()+1)
            t, on = side(e), np.isin(e, H[k & (H[:, 0] == v), 1])
            if min((t == 1).sum(), (t == -1).sum()) > 7:
                out[int(v)] = on[t == 1].mean()-on[t == -1].mean()
        show(f'hours with a {name} pace, share of all hours', out)
    H = H[np.isfinite(H[:, 4])]
    loud = H.copy()
    loud[:, 2] = H[:, 4]
    show('noise, dB', shifts(loud))
    # Described only: pace against noise, both less their visit's mean
    v, i = np.unique(H[:, 0], return_inverse=True)
    x, y = (H[:, c]-(np.bincount(i, H[:, c])/np.bincount(i))[i] for c in (4, 2))
    sxy, sxx = np.bincount(i, x*y), np.bincount(i, x*x)
    k = np.random.default_rng(SEED).integers(len(v), size=(5000, len(v)))
    a, b = np.percentile(sxy[k].sum(1)/sxx[k].sum(1), [2.5, 97.5])
    print(f'described: log pace per dB of noise {sxy.sum()/sxx.sum():+.4f} ({a:+.4f} to {b:+.4f}), {len(v)} visits')


def thin_day(job):
    """Trains of one day after a share of all marks by night is lost."""
    f, q = job
    d, t = mp.date(f), mp.load(f)
    t0 = dt.date(d//10000, d//100 % 100, d % 100).toordinal()
    lost = (side(t0*24+np.minimum(t//(3600*mp.TICK), 23)) == 1) & (np.random.default_rng(d).random(len(t)) < q)
    t = t[~lost]
    r = mp.table(t, mp.trains(t))
    r[:, :2] += t0*86400.
    return r


def slow_day(f):
    """Steady runs of ten or more marks at 3.5 to 9 s, in a day without crowds and in its marks at random times."""
    t = mp.load(f)
    if not 50 < len(t) < 12000:
        return mp.date(f), -1, -1
    out = []
    for u in (t, mp.redraw(t, np.random.default_rng(mp.date(f)), 60.)):
        first, s, sc, prev = mp.chains(u, 7*mp.TICK//2, 9*mp.TICK, .1)
        keep = np.flatnonzero(sc >= 6000000)
        order = keep[np.argsort(-sc[keep], kind='stable')]
        c, z = mp.trace(order, np.repeat(np.arange(len(u)), np.diff(first)), s, prev, len(u), 10)
        runs = np.split(np.array(c, int), np.cumsum(z)[:-1]) if z else []
        out.append(sum(np.median(abs(np.diff(np.log(-np.diff(u[x]))))) < .03 for x in runs))
    return mp.date(f), *out


def slow(data):
    with Pool(3) as p:
        r = np.array(p.map(slow_day, mp.files(data, False), chunksize=5))
    r = r[r[:, 1] >= 0]
    print(f'{len(r)} days: {r[:, 1].sum()} runs, {r[:, 2].sum()} with the marks of each minute at random times')
    for m in range(1, 13):
        print(m, *r[r[:, 0]//100 % 100 == m, 1:].sum(0))


def count(data):
    H = rows(data, False)
    H[:, 2] = 0
    good = shifts(H)
    print(f'{len(H)} hours, {len(set(H[:, 0]))} visits, {len(good)} usable')
    if not (data/'visits.csv').exists():
        return
    day = np.unique(np.array([h//24 for v, h in H[:, :2] if v in good]))
    many = {'open': [], 'reserved': []}
    hit = []
    for r in csv.DictReader((data/'visits.csv').open()):
        a, b = (dt.date.fromisoformat(r[k]).toordinal() for k in ('first', 'last'))
        if r['part'] == 'reserved' and a*24 < SINCE:
            continue
        many[r['part']].append(min(int(r['dates']), 8))
        if r['part'] == 'open':
            hit.append(((day >= a) & (day <= b)).any())
    a, b, hit = np.array(many['open']), np.array(many['reserved']), np.array(hit)
    share = {n: hit[np.digitize(a, [2, 3, 5]) == n].mean() for n in range(4)}
    print(f'{len(a)} open visits by dates, {hit.sum()} usable; share by 1, 2, 3-4, 5+ dates:',
          *(f'{x:.2f}' for x in share.values()))
    print(f'{len(b)} reserved visits, expected usable {sum(share[n] for n in np.digitize(b, [2, 3, 5])):.0f}')


def power(data):
    H = share(rows(data, False))
    rng = np.random.default_rng(SEED)
    pool = np.array([x for _ in range(100) for x in shifts(H, turned(H, rng)).values()])
    print(f'sun turned: spread of one visit {pool.std():.3f}')
    for n in (40, 54, 70):
        s = rng.choice([-1, 1], (1000, n))
        for add in (0, .05, .08, .1, .12, .14, .17, .2):
            p = []
            for _ in range(1000):
                d = rng.choice(pool, n)-add
                p.append((1+(abs(s@d) >= abs(d.sum())-1e-12).sum())/1001)
            print(f'{n} visits, night lower by {add:.2f}: p < .05 in {np.mean(np.array(p) < .05):.2f}, '
                  f'p < .025 in {np.mean(np.array(p) < .025):.2f}')
    days = mp.files(data, False)
    base = shifts(H)
    for q in (0, .05, .1, .15, .2):
        with Pool(3) as p:
            r = np.concatenate(p.map(thin_day, [(f, q) for f in days], chunksize=4))
        G = mp.hours(r, [(h, 1) for h in np.unique(r[:, 0]//3600)])[0]
        at = {h: v for v, h in H[:, :2]}
        G = np.array([(at[h], h, is_slow(m), side(h), 0) for h, m in G[:, 1:3] if h in at])
        d = shifts(G)
        both = [v for v in d if v in base]
        print(f'{q:.0%} of marks lost by night: {(G[:, 3] == 1).sum()} night hours left, {len(both)} visits, '
              f'shift moves by {np.mean([d[v]-base[v] for v in both]):+.3f}', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('step', choices=['trains', 'noise', 'count', 'power', 'slow', 'score', 'test'])
    p.add_argument('data', type=Path)
    p.add_argument('--held-out', action='store_true')
    a = p.parse_args()
    if a.step == 'test':
        self_test()
        raise SystemExit(mp.self_test())
    tail = '-held' * a.held_out
    if a.step == 'trains':
        with Pool(3) as pool:
            z = pool.map(mp.one_day, mp.files(a.data, a.held_out), chunksize=5)
        real, rate = (np.concatenate([x[i] for x in z]) for i in (0, 2))
        np.savez(a.data/f'trains{tail}.npz', real=real, rate=rate)
    elif a.step == 'noise':
        h = rows(a.data, a.held_out)[:, 1]
        with Pool(6) as pool:
            n = pool.map(level, h, chunksize=4)
        np.save(a.data/f'noise{tail}.npy', np.c_[h, n])
        print(len(h), 'hours,', int(np.isnan(n).sum()), 'without sound')
    elif a.step == 'score':
        H = rows(a.data, a.held_out)
        score(H)
        show('GUARD, no trains steadier than 1%', shifts(share(rows(a.data, a.held_out, .01))))
        show('machines left in', shifts(share(rows(a.data, a.held_out, guard=False))))
        r = np.load(a.data/f'trains{tail}.npz')['real']
        m = r[mp.good(r) & mp.machines(r)]
        print(f'{len(m)} trains left out as machines, {is_slow(np.log(m[:, 3])).sum()} of them slow, '
              f'on {len(set(m[:, 0]//86400))} dates')
        if not a.held_out:
            first = np.array([H[H[:, 0] == v, 1].min() for v in H[:, 0]])
            show('visits the first rule was made on', shifts(share(H[first < EARLY])))
            show('later visits', shifts(share(H[first >= EARLY])))
    else:
        {'count': count, 'power': power, 'slow': slow}[a.step](a.data)
