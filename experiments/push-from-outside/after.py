"""Checks chosen AFTER the score. python3 -I after.py CSV_DIR   (run from any folder; needs push.py beside it)"""
import functools
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location('push', pathlib.Path(__file__).with_name('push.py'))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
print = functools.partial(print, flush=True)

raw = {n: P.read(sys.argv[1], n) for n in P.SONAR + P.QUIET}
sd = {n: np.nanstd(x[:600]) for n, x in raw.items() if np.nansum(x[:600]) >= P.LEAST}
S = {n: raw[n] / sd[n] for n in P.SONAR if n in sd}
C = {n: raw[n] / sd[n] for n in P.QUIET if n in sd}
quiet = [x[:600] for x in S.values()] + list(C.values())
m = P.learn(quiet)

print('1. FIRST PING, group by group')
for n, x in S.items():
    e, p, c, _ = P.group(x, [600], m)
    print(f'   {n}: five seconds before {np.nanmean(x[595:600]) * sd[n]:.1f} whistles/s, seconds 3-6 {np.nanmean(x[603:607]) * sd[n]:.1f}, '
          f'7-14 {np.nanmean(x[607:615]) * sd[n]:.1f}, 15-24 {np.nanmean(x[615:625]) * sd[n]:.1f} | SD units: burst {e:+.2f}, promised {p:+.2f}, came {c:+.2f}')

print('2. NATURAL BURSTS AS LARGE: seconds without sonar whose burst is within 0.5 SD of the first-ping burst, own group before the ping, then all')
rng = np.random.default_rng(3)
def every(x):
    t = np.arange(43, len(x) - 15)
    y, p, k = P.pieces(x, t)
    y0, p0, k0 = P.pieces(x[:600], np.arange(600))
    return k - k0.mean() - (p - p0.mean(0)) @ m['usual'], y - y0.mean() - (p - p0.mean(0)) @ m['past']
pool = [every(x) for x in quiet]
e1 = np.array([P.group(x, [600], m)[0] for x in S.values()]); c1 = np.array([P.group(x, [600], m)[2] for x in S.values()])
alle, allc = (np.concatenate([q[j] for q in pool]) for j in (0, 1))
draw = np.array([[rng.choice(allc[np.abs(alle - e) < 0.5]) for e in e1] for _ in range(4000)])
print(f'   came after the first ping {c1.mean():+.2f}; after natural bursts of the same size {draw.mean():+.2f} (95% of sets of eight {np.percentile(draw.mean(1), 2.5):+.2f} to {np.percentile(draw.mean(1), 97.5):+.2f}), as low {np.mean(draw.mean(1) <= c1.mean()):.3f}')
null = np.array([rng.choice(allc[np.abs(alle) < 0.5], 8).mean() for _ in range(4000)])
print(f'   after no burst at all {null.mean():+.2f} (95% {np.percentile(null, 2.5):+.2f} to {np.percentile(null, 97.5):+.2f}), as high {np.mean(null >= c1.mean()):.3f}')
print('   natural bursts as large:', [int((np.abs(alle - e) < 0.5).sum()) for e in e1])

print('3. INSIDE THE CYCLE: subtract the mean over all 25 shifts of the schedule, which removes slow drift')
def inside(x):
    v = np.array([P.group(x, P.times(s)[:23], m)[1:3] for s in range(25)])
    return v[0] - v.mean(0)
def line(label, xs):
    v = np.array([inside(x) for x in xs]); r = P.decide(v[:, 0], v[:, 1])
    print(f'   {label}: promised {v[:, 0].mean():+.3f}, came {v[:, 1].mean():+.3f} (t {P.tstat(v[:, 1]):+.2f}), share {r["share"]:+.2f} ({r["low"]:+.2f} to {r["high"]:+.2f}): {r["verdict"]}')
line('sonar', S.values()); line('no sound', C.values())
_, h = P.echo(quiet)
long = [q for q in quiet if len(q) > 600]
rng = np.random.default_rng(5)
for size in (0.25, 0.36):
    for keep in (0.0, 1.0):
        got = {}; sh = []
        for _ in range(100):
            v = np.array([inside(x) for x in P.kicked(rng, long, h, size, keep)])
            r = P.decide(v[:, 0], v[:, 1]); got[r['verdict']] = got.get(r['verdict'], 0) + 1; sh.append(r['share'])
        print(f'   made-up, burst {size}, kept {keep}: middle share {np.nanmedian(sh):+.2f}', got)

print('4. HOW FAST: first ping and later pings apart, level minus five seconds before, mean over groups (groups above zero of 8)')
for label, ts in (('first ping', P.times()[:1]), ('pings 2-24', P.times()[1:])):
    prof = np.array([np.nanmean([x[t:t + 25] - x[t - 5:t].mean() for t in ts if np.isfinite(x[t - 5:t + 25]).all()], 0) for x in S.values()])
    print('  ', label, ' '.join(f'{s}:{prof[:, s].mean():+.2f}({int((prof[:, s] > 0).sum())})' for s in range(25)))

print('5. FIRST PING, how much hangs on one group and on the seconds next to the burst')
for later in ((7, 14), (10, 17), (15, 22)):
    mm = P.learn(quiet, P.BURST, later)
    z = {n: P.group(x, [600], mm, P.BURST, later) for n, x in S.items()}
    for label, names in (('all 8', list(z)), ('without 2019_01', [n for n in z if n != '2019_01'])):
        p, c = np.array([z[n][1] for n in names]), np.array([z[n][2] for n in names])
        r = P.decide(p, c)
        print(f'   later {later}, {label}: promised {p.mean():+.2f}, came {c.mean():+.2f} (middle {np.median(c):+.2f}, above zero {int((c > 0).sum())}), '
              f'share {r["share"]:+.2f} ({r["low"]:+.2f} to {r["high"]:+.2f}): {r["verdict"]}')
print('6. FIRST PING, seconds 0-7, t over groups:', end=' ')
prof = np.array([x[600:608] - x[595:600].mean() for x in S.values()])
print(' '.join(f'{s}:{P.tstat(prof[:, s]):+.1f}' for s in range(8)))
prof = np.array([x[600:608] - x[595:600].mean() for x in C.values()])
print('   the same second in experiments without sound, mean (groups above zero):', ' '.join(f'{s}:{prof[:, s].mean():+.2f}({int((prof[:, s] > 0).sum())})' for s in range(8)))
