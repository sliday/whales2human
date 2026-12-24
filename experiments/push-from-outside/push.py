"""Does a burst of whistles started by a sonar ping last as long as a burst that dolphins start themselves?

python3 -I push.py CSV_DIR check   made-up cases only, never opens the ten minutes of sonar
python3 -I push.py CSV_DIR score   the planned answer
Needs numpy. CSV_DIR holds the files of data.zip, Casey et al. 2024, doi:10.5061/dryad.d2547d88r.
"""
import csv
import functools
import sys

import numpy as np

print = functools.partial(print, flush=True)
SONAR = '2019_01 2019_07 2019_08 2019_10 2021_08 2021_09 2021_10 2021_11 2021_12 2021_13'.split()
QUIET = '2019_02 2019_04 2019_06 2019_09 2021_01 2021_02 2021_03 2021_04 2021_05'.split()
STEP, PINGS, START = 25, 24, 600
BURST, LATER = (3, 6), (7, 14)          # seconds after the ping starts, both ends included
PAST = ((-5, -1), (-18, -6), (-43, -26))   # seconds 0 to 6 after earlier pings are skipped
LEAST = 100                             # detections in the ten minutes before
T975 = {3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262}


def read(folder, name):
    with open(f'{folder}/CEE{name}_closestBuoyWhistles_1sec_20k.csv') as f:
        rows = list(csv.DictReader(f))
    assert [r['period'] for r in rows] == ['pre'] * 600 + ['cee'] * 600 + ['post'] * 600, name
    return np.array([float(r['numWhistles']) if r['numWhistles'] not in ('', 'NaN') else np.nan for r in rows])


def window(c, t, a, b):
    """Mean of seconds t+a..t+b for every t, from a running sum with a leading zero."""
    lo, hi = t + a, t + b + 1
    ok = (lo >= 0) & (hi < len(c))
    out = np.full(len(t), np.nan)
    out[ok] = (c[hi[ok]] - c[lo[ok]]) / (b - a + 1)
    return out


def pieces(x, t, burst=BURST, later=LATER):
    """Later level, the past, and the burst; a missing second makes the row missing."""
    t = np.asarray(t)
    gap = np.isnan(x)
    c = np.r_[0, np.cumsum(np.where(gap, 0, x))]
    g = np.r_[0, np.cumsum(gap)].astype(float)
    v = np.array([np.where(window(g, t, a, b) == 0, window(c, t, a, b), np.nan) for a, b in (later, *PAST, burst)])
    ok = np.isfinite(v.sum(0))
    return v[0][ok], v[1:-1].T[ok], v[-1][ok]


def fit(rows, y):
    return np.linalg.lstsq(rows, y, rcond=None)[0]


def learn(series, burst=BURST, later=LATER):
    """Slopes shared by all groups, from seconds without sonar, with a level of its own for each group."""
    parts = [pieces(x, np.arange(len(x)), burst, later) for x in series]
    y, p, k = (np.concatenate([part[j] - part[j].mean(0) for part in parts]) for j in range(3))
    return dict(past=fit(p, y), usual=fit(p, k), slope=fit(np.c_[p, k], y)[-1], n=len(y))


def group(x, t, m, burst=BURST, later=LATER):
    """Mean over pings: burst above its forecast, promised rise, rise that came, and the number of pings.

    The group's own level comes from its ten minutes before the first ping."""
    y0, p0, k0 = pieces(x[:START], np.arange(START), burst, later)
    y, p, k = pieces(x, t, burst, later)
    p = p - p0.mean(0)
    extra = (k - k0.mean() - p @ m['usual']).mean()
    return extra, m['slope'] * extra, (y - y0.mean() - p @ m['past']).mean(), len(y)


def tstat(v):
    return v.mean() / (v.std(ddof=1) / np.sqrt(len(v)))


GRID = np.round(np.arange(-5, 5.001, 0.01), 2)


def decide(promised, came):
    """Share of the promised rise that came, its 95% range, and the verdict."""
    crit = T975[len(came) - 1]
    if tstat(promised) <= crit:
        return dict(share=np.nan, low=np.nan, high=np.nan, verdict='undecided: no push')
    d = came[None] - GRID[:, None] * promised[None]
    inside = GRID[np.abs(d.mean(1) / (d.std(1, ddof=1) / np.sqrt(len(came)))) < crit]
    share = came.mean() / promised.mean()
    low, high = (inside.min(), inside.max()) if len(inside) else (share, share)
    if low > 0 and high < 1:
        v = 'part'
    elif low > 0:
        v = 'carries on'
    elif high < 1:
        v = 'dies out'
    else:
        v = 'undecided'
    return dict(share=share, low=low, high=high, verdict=v)


def times(shift=0):
    return START + shift + STEP * np.arange(PINGS)


# ---------- made-up cases ----------
LAGS = ((1, 1), (2, 2), (3, 4), (5, 8), (9, 16), (17, 32), (33, 60))


def echo(series, n=700):
    """What one extra whistle would add later if whistles alone carried the level on (fit of each second on the last 60)."""
    xs, ys = [], []
    for x in series:
        x = x - np.nanmean(x)
        r = np.array([[x[t - b:t - a + 1].mean() for a, b in LAGS] for t in range(60, len(x))])
        ok = np.isfinite(r.sum(1) + x[60:])
        xs.append(r[ok])
        ys.append(x[60:][ok])
    c = fit(np.concatenate(xs), np.concatenate(ys))
    h = np.zeros(n + 60)
    h[60] = 1
    for t in range(61, n + 60):
        h[t] = sum(w * h[t - b:t - a + 1].mean() for w, (a, b) in zip(c, LAGS))
    return c, h[60:]


def kicked(rng, quiet, h, size, keep, early=0.0, deaf=False, slip=0):
    """Eight stretches of real counts without sound, laid out like an experiment, with a burst after each made-up ping."""
    out = []
    for _ in range(8):
        x = quiet[rng.integers(len(quiet))]
        a = rng.integers(0, len(x) - 1200 + 1)
        s = size * rng.choice([0, 0.5, 1, 1.5, 2])
        push = np.zeros(1210)
        for t in times(slip):
            push[t + 3:t + 7] += s * rng.gamma(1.0, 1.0)
        y = x[a:a + 1200] + ((1 - keep) * push + keep * np.convolve(push, h)[:1210])[:1200]
        for t in times():
            if deaf:
                y[t:t + 3] = 0
            y[t:t + 3] += early
        out.append(y)
    return out


def grown(rng, kind, n, burst):
    """Counts from nothing: 'calls' = each whistle draws others; 'mood' = a hidden level drives all of them."""
    x = np.zeros(n)
    fast = slow = 0.0
    a, b = rng.normal(), rng.normal()
    pings = set()
    for t in times():
        pings.update(range(t + 1, t + 7))
    for t in range(n):
        push = burst if (n > 700 and t in pings) else 0.0
        if kind == 'calls':
            rate = 0.35 + 0.35 * fast + 0.055 * slow
        else:
            a = 0.60 * a + 0.80 * rng.normal()
            b = 0.96 * b + 0.28 * rng.normal()
            rate = max(0.0, 3.5 + 1.6 * a + 2.2 * b)
        x[t] = rng.poisson(min(rate + push, 200))
        fast = 0.45 * fast + x[t]
        slow = 0.95 * slow + 0.25 * x[t]
    return x


def rates(cases, m):
    names = ['carries on', 'part', 'dies out', 'undecided', 'undecided: no push']
    got, shares = dict.fromkeys(names, 0), []
    for xs in cases:
        z = np.array([group(x, times(), m) for x in xs])
        r = decide(z[:, 1], z[:, 2])
        got[r['verdict']] += 1
        shares.append(r['share'])
    n = sum(got.values())
    s = np.array(shares)
    mid = np.nanmedian(s) if np.isfinite(s).any() else np.nan
    return '  '.join(f'{k} {got[k] / n:.3f}' for k in names) + f'  middle share {mid:+.2f}'


def check(quiet, everyone, m, runs=400):
    rng = np.random.default_rng(20261224)
    c, h = echo(everyone)
    print('one extra whistle adds later, seconds 1, 3, 7, 14, 25:', np.round(h[[1, 3, 7, 14, 25]], 3), 'sum of weights', c.sum().round(2))
    for size in (0.0, 0.25, 0.36, 0.5, 0.75):
        for keep in (0.0, 0.5, 1.0):
            print(f'real quiet counts, burst {size:.2f} SD, kept {keep:.1f}:',
                  rates((kicked(rng, quiet, h, size, keep) for _ in range(runs)), m))
            if size == 0:
                break
    for label, kw in (('false whistles in seconds 0-2, +2 SD', dict(early=2.0)),
                      ('no whistle heard in seconds 0-2', dict(deaf=True)),
                      ('ping clock 2 s late', dict(slip=2)), ('ping clock 2 s early', dict(slip=-2))):
        for keep in (0.0, 1.0):
            print(f'{label}, burst 0.50 SD, kept {keep:.1f}:',
                  rates((kicked(rng, quiet, h, 0.5, keep, **kw) for _ in range(runs)), m))
    print('false whistles in seconds 0-2 and no burst at all:',
          rates((kicked(rng, quiet, h, 0.0, 0.0, early=2.0) for _ in range(runs)), m))
    for kind in ('calls', 'mood'):
        free = [grown(rng, kind, 700, 0)[100:] for _ in range(40)]
        k = learn(free)
        y = np.concatenate([f - f.mean() for f in free])
        ac = [np.mean([np.mean((f[:-j] - f.mean()) * (f[j:] - f.mean())) / f.var() for f in free]) for j in (1, 5, 10)]
        print(f'grown from "{kind}": mean {np.mean([f.mean() for f in free]):.1f} SD {y.std():.1f}, likeness at 1, 5, 10 s',
              np.round(ac, 2), f'slope {k["slope"]:.2f}')
        print('   verdicts:', rates(([grown(rng, kind, 1200, 2.0) for _ in range(8)] for _ in range(200)), k))


# ---------- the answer ----------
def show(label, xs, t, m, burst=BURST, later=LATER):
    z = np.array([group(x, t, m, burst, later) for x in xs.values()])
    r = decide(z[:, 1], z[:, 2])
    print(f'{label}: groups {len(z)}, pings {int(z[:, 3].sum())}, burst {z[:, 0].mean():+.3f} SD (t {tstat(z[:, 0]):+.2f}), '
          f'promised {z[:, 1].mean():+.3f}, came {z[:, 2].mean():+.3f} (t {tstat(z[:, 2]):+.2f}), '
          f'share {r["share"]:+.2f} ({r["low"]:+.2f} to {r["high"]:+.2f}): {r["verdict"]}')
    return z, r


def score(raw, sd, quiet, m):
    xs = {n: raw[n] / sd[n] for n in SONAR if n in sd}
    print('left out, fewer than', LEAST, 'detections before:', [n for n in SONAR + QUIET if n not in sd])
    print(f'forecast learned on {m["n"]} seconds without sonar, slope of the later level on the burst {m["slope"]:.3f}')
    z, _ = show('PLANNED', xs, times(), m)
    for n, a in zip(xs, z):
        print(f'   {n}: pings {int(a[3])}, burst {a[0]:+.3f}, promised {a[1]:+.3f}, came {a[2]:+.3f}, SD {sd[n]:.2f} whistles/s')
    for n in xs:
        show(f'without {n}', {k: v for k, v in xs.items() if k != n}, times(), m)
    show('first ping only', xs, times()[:1], m)
    show('pings 2 to 24', xs, times()[1:], m)
    for b, l in (((0, 6), (7, 14)), ((3, 6), (10, 17)), ((3, 6), (7, 10)), ((2, 5), (6, 13))):
        show(f'burst {b}, later {l}', xs, times(), learn(quiet, b, l), b, l)
    calm = {n: raw[n] / sd[n] for n in QUIET if n in sd}
    show('experiments with no sound, same schedule', calm, times(), m)
    show('mirror, schedule moved 12 s earlier', xs, times(-12), m)
    show('mirror, schedule moved 12 s later', xs, times(12)[:23], m)
    print('burst at every shift of the schedule, 0 is the true one:')
    b = [np.mean([group(x, times(s)[:23], m)[0] for x in xs.values()]) for s in range(25)]
    print('  ', np.round(b, 3), 'rank of the true one', 1 + sum(v > b[0] for v in b[1:]))
    print('second by second, level minus the five seconds before the ping, SD units, t over groups:')
    for label, g in (('sonar', xs), ('no sound', calm)):
        prof = []
        for x in g.values():
            w = np.array([x[t - 5:t + 25] for t in times() if np.isfinite(x[t - 5:t + 25]).all()])
            prof.append(w[:, 5:].mean(0) - w[:, :5].mean())
        prof = np.array(prof)
        first = [s for s in range(7) if tstat(prof[:, s]) > 3.75]   # 95% two-sided, seven looks, 7 degrees of freedom
        print('   first second clearly above the level before the ping:', label, first[:1] or 'none')
        print('  ', label, ' '.join(f'{s}:{prof[:, s].mean():+.2f}({tstat(prof[:, s]):+.1f})' for s in range(25)))


def main():
    folder, mode = sys.argv[1:3]
    raw = {n: read(folder, n) for n in SONAR + QUIET}
    if mode == 'check':
        for n in SONAR:
            raw[n] = raw[n][:START]
    sd = {n: np.nanstd(x[:START]) for n, x in raw.items() if np.nansum(x[:START]) >= LEAST}
    quiet = [raw[n][:START] / sd[n] if n in SONAR else raw[n] / sd[n] for n in SONAR + QUIET if n in sd]
    m = learn(quiet)
    if mode == 'check':
        print('groups with sonar', [n for n in SONAR if n in sd], 'without', [n for n in QUIET if n in sd])
        print({k: np.round(v, 3) for k, v in m.items()})
        check([q for q in quiet if len(q) > START], quiet, m)
    else:
        score(raw, sd, quiet, m)


if __name__ == '__main__':
    main()
