"""Checks chosen AFTER the score. python3 -I after.py TABLE REPORT_DIR [n]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from follow import *

day, S, H, pos = load(sys.argv[1], sys.argv[2], True); V = Survey(day, pos); n = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
real = V.link(S); z1, z2, z3 = V.simple(S)
print('1. Other ways to measure the day link')
h = np.minimum(V.gap, 60)
def fit(shape, kernels, v=V.v):
    c = [np.ones_like(h)] + [np.broadcast_to(np.exp(-V.d / k), h.shape) for k in kernels] + [shape]
    return v, np.linalg.pinv(np.stack([q[v] for q in c], 1))[-1]
sh = {'0.5^days as planned': .5 ** h / .5, '0.8^days': .8 ** h / .8, '0.8^days, lost after 4 or more': np.where(h > 3, 0, .8 ** h / .8), 'only 1 day': (h == 1) * 1., '1 or 2 days': (h < 3) * 1.}
for nm, q in sh.items(): print(f'   {nm:32s}', ' '.join(f'{V.link(S, fit(q, k)):6.3f}' for k in ((40, 120), (60,), (30, 60, 150))), '  (distance curves 40+120, 60, 30+60+150 km)')
print(f'   neighbours only, 1 day minus 3 or more: {z1 - z3:.3f}; 87-86, long gap without a port: {V.products(S)[V.v[:, V.near][:, 21], np.where(V.near)[0][21]].mean():.2f}')

print('2. Parts of the survey (day link; mean product 1 day apart)')
for nm, k in (('1998-2006', slice(0, 9)), ('2007-2015', slice(9, 18)), ('2016-2025', slice(18, 27))):
    v = np.zeros_like(V.v); v[k] = V.v[k]; print(f'   {nm}  {V.link(S, V.solver(v)):6.3f}  {V.products(S)[v & V.near & (V.gap == 1)].mean():.3f}')
for c, nm in enumerate(('108-97', '96-89', '88-82', '81-76')):
    v = V.v & V.near & (V.gap == 1) & (SECTION[V.i] == c) & (SECTION[V.j] == c); print(f'   stations {nm:7s}         {V.products(S)[v].mean():.3f} ({int(v.sum())} pairs)')
k = YEARS.index(2007)
print('   2007, the year of the two tagged followers, whales by day from 8 July:', ' '.join(f"{dt.date.fromordinal(int(day[k, i])):%d%b}:{ST[i]}{'+' if S[k, i] else '-'}" for i in V.order[k]))

print('3. Station by station with place and year in a logistic model: extra odds after whales yesterday')
rows = [(k, i, j) for k in range(len(YEARS)) for i, j in zip(V.order[k], V.order[k][1:]) if abs(i - j) == 1]
def logit(rows, S):
    y = np.array([S[k, j] for k, i, j in rows]); X = np.zeros((len(rows), len(YEARS) + len(ST) + 2))
    for r, (k, i, j) in enumerate(rows):
        g = abs(day[k, j] - day[k, i]); X[r, k] = 1; X[r, len(YEARS) + j] = 1; X[r, -2] = S[k, i]; X[r, -1] = S[k, i] * (g == 1)
    b = np.zeros(X.shape[1]); L = np.full(len(b), .3); L[-2:] = 1e-3
    for _ in range(60):
        p = 1 / (1 + np.exp(-X @ b)); A = (X * (p * (1 - p))[:, None]).T @ X + np.diag(L); b = b + np.linalg.solve(A, X.T @ (y - p) - L * b)
    return b[-2:], np.sqrt(np.diag(np.linalg.inv(A)))[-2:]
b, e = logit(rows, S); print(f'   any gap: log odds {b[0]:.2f} (se {e[0]:.2f}); more if only 1 day passed: {b[1]:.2f} (se {e[1]:.2f}); {len(rows)} steps')

print(f'4. How much following could still hide? Made-up surveys, {n} a line. Real: day link {real:.3f}, mean product 1 day apart {z1:.3f}')
print('   world'.ljust(52), 'mean 1 day | share of surveys with day link as low | with 1-day likeness as low | both')
sys.stdout.flush()
W = [('no following, roam 60 km', {}), ('no following, groups of 3', dict(group=3))]
W += [(f'{int(100 * a)}% of whales, .9 a day, lost in port', dict(f=.9, who=a, port=0)) for a in (.05, .1, .15, .2, .3, .4)]
W += [(f'{int(100 * a)}% of whales, .9 a day, kept in port', dict(f=.9, who=a)) for a in (.1, .2, .3, .4)]
W += [(f'every whale, {a} a day', dict(f=a)) for a in (.1, .2, .3, .4, .5)]
W += [('30%, .9, port, a sixth of whale days missed', dict(f=.9, who=.3, port=0, spell=1e-9))]
keep = {}
for nm, w in W:
    sea = Sea(V, S, np.random.default_rng(hash_('after ' + nm))); s = sea.tune(**w); q = []
    for _ in range(n): X = sea.survey(s, **w); q.append((V.link(X), V.simple(X)[0]))
    if nm.startswith('30% of whales, .9 a day, lost') or nm.startswith('no following, roam'): keep[nm] = [V.link(sea.survey(s, **w), V.drops()[1][3]) for _ in range(n)]
    q = np.array(q); a = q[:, 0] <= real; c = q[:, 1] <= z1
    print(f'   {nm:48s} {q[:, 1].mean():.2f} | {a.mean():.3f} | {c.mean():.3f} | {(a & c).mean():.3f}', flush=True)
r = V.link(S, V.drops()[1][3]); print(f'5. Without stations 81-76 the day link is {r:.3f}. Share of made-up surveys as low:', '; '.join(f'{k} {np.mean(np.array(q) <= r):.3f} (mean {np.mean(q):.2f}, sd {np.std(q):.2f})' for k, q in keep.items()))
