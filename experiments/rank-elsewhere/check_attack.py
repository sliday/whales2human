"""Attacks on T-2593 by the second agent, chosen after its score.   python3 -I check_attack.py DATA CORRECTED-heading-windows.csv MINUTES
Unlike check.py this borrows the author's made-up whales and lander table reader (rank.py, lander.py). Needs NumPy."""
import collections, importlib.util, pathlib, sys
import numpy as np

def load(n):
    s = importlib.util.spec_from_file_location(n, pathlib.Path(__file__).with_name(n + '.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
rank, lander, check = load('rank'), load('lander'), load('check')
rng = np.random.default_rng(7)

print('1. WHAT THE LANDER, COUNTED BY DAYS, WOULD GIVE ON THE TAGS (author: -0.45 becomes -0.30 here, a factor of 0.67)')
r = [x for x in lander.rows(lander.load(sys.argv[2])) if x[1] >= .16]
D = collections.defaultdict(list)
for d, _, z in r: D[d].append(z)
tr = []
for p in ('irvine-goc-gps/gps.csv', 'irvine-gom-2011-2013/Sperm_whales_Gulf_of_Mexico_2011-2013_-_FastLoc_GPS_data.csv'): tr += check.moments(check.load(f'{sys.argv[1]}/{p}', min)[0])
G = [[x[0] for x in d] for d in map(check.daymeans, check.groups(tr)) if d]
n = np.array([len(x) for x in G]); g = np.array([np.mean(x) for x in G]); w = np.sqrt(n)
def boot(g, reps=2000):
    k = rng.integers(len(g), size=(reps, len(g))); return (g[k] * w[k]).sum(1) / w[k].sum(1)
real = (g * w).sum() / w.sum(); T = boot(g, 20000); F = .30 / .45
for name, key in (('all sites', ''), ('main site', 'ble')):
    m = np.array([np.mean(v) for d, v in D.items() if len(v) >= 3 and d.startswith(key)])
    b = m[rng.integers(len(m), size=(20000, len(m)))].mean(1)
    q = np.percentile(F * b - T, [2.5, 97.5])
    print(f'  {name}: lander {m.mean():+.3f} on {len(m)} days, expected on tags {F*m.mean():+.3f} ({np.percentile(F*b,2.5):+.3f} to {np.percentile(F*b,97.5):+.3f}); less the tags {F*m.mean()-real:+.3f} ({q[0]:+.3f} to {q[1]:+.3f})')
    s, yes, no = [], 0, 0
    for _ in range(2000):                                                   # each tag day is a lander day drawn by chance, weakened by the factor
        x = np.array([F * rng.choice(m, k).mean() for k in n]); lo, hi = np.percentile(boot(x, 500), [2.5, 97.5])
        s.append((x * w).sum() / w.sum()); yes += hi < 0; no += hi >= 0 and lo > -.21
    print(f'     tag days drawn from lander days: mean {np.mean(s):+.3f} sd {np.std(s):.3f}; as high as the real tags in {np.mean(np.array(s) >= real):.1%}; interval below 0 in {yes/2000:.0%}, "not as at the lander" in {no/2000:.0%}')

print('2. HOW OFTEN NEARER TO ABEAM')
c = [(sum(np.cos(2 * m['th']) < 0 for m in q), len(q)) for q in check.groups(tr)]
c = np.array(c); k = rng.integers(len(c), size=(20000, len(c))); b = c[k, 0].sum(1) / c[k, 1].sum(1)
print(f'  {c[:,0].sum()} of {c[:,1].sum()} moments = {c[:,0].sum()/c[:,1].sum():.1%} (groups drawn anew {np.percentile(b,2.5):.0%} to {np.percentile(b,97.5):.0%}); mean of moments {np.mean([np.cos(2*m["th"]) for m in tr]):+.3f}')

print('3. THE "NOBODY KEEPS A PLACE" WORLD, 100 trials each. (course wander degrees, speed wander m/s), pull back to the group in hours')
sea, _ = rank.read(sys.argv[1]); rows, grp, day = rank.collect(sea)
for f, keep, course in (((15, .03), 6., 6.), ((15, .03), 24., 6.), ((15, .03), 1e6, 6.), ((15, .03), 1e6, 48.), ((15, .1), 6., 6.), ((15, .1), 1e6, 6.)):
    t = [rank.trial(sea, rows, grp, day, 1000 + i, along=0, across=0, free=f, keep=keep, course=course) for i in range(100)]
    print(f'  {f} pull {keep:g} h, group course lasts {course:g} h: score {np.mean([x[0] for x in t]):+.2f}, side by side {np.mean([x[5]=="SIDE BY SIDE" for x in t]):.0%}, median km {np.mean([x[8] for x in t]):.1f}, moments within reach {np.mean([x[10] for x in t]):.0%}', flush=True)
along = across = 0.; N = 0
for (s, a, b, t0) in rows:
    v = [(rank.at(sea[s][q], [t0 + 3600]) - rank.at(sea[s][q], [t0 - 3600]))[0] / 7.2 for q in (a, b)]
    u = (v[0] + v[1]) / 2; u = u / np.hypot(*u); dv = v[0] - v[1]; along += (dv @ u) ** 2; across += (dv @ [-u[1], u[0]]) ** 2; N += 1
print(f'  real tags: velocity difference of a pair, root mean square along the course {np.sqrt(along/N):.2f}, across {np.sqrt(across/N):.2f} m/s')

print('4. THE HUNTING ROW'); import csv
have = {r[0] for r in csv.reader(open(sys.argv[3]))}
z = [((a in have) + (b in have)) for _, a, b, _ in rows]
print('  seas of the moments with any depth record:', dict(collections.Counter(r[0] for r, k in zip(rows, z) if k)))
print('  moments with a depth record from two, one, no whale:', z.count(2), z.count(1), z.count(0))
