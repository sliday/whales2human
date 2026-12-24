"""Recompute paired BLE orders under the frozen within-half exchange."""
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from id_delayplacebo import inputs

N = 9999
EPS = 1e-12


def orders(x, half, labels, keys):
    a, b = [np.median(x[:, (half == 1) & (labels == g)], axis=1)[:, None] for g in (0, 1)]
    u, v = x[:, keys[:, 0]], x[:, keys[:, 1]]
    delta = (abs(u-b)-abs(u-a)) + (abs(v-a)-abs(v-b))
    return np.where((abs(a-b) <= EPS) | (abs(delta) <= EPS), 1, 2*(delta > 0))


def summary(title, matrices):
    scale = math.lcm(*(x.shape[1] for x in matrices))
    total = sum(x.sum(axis=1)*(scale//x.shape[1]) for x in matrices)
    value = total / (2*scale*len(matrices))
    observed, null = value[0], value[1:]
    matrix = np.hstack(matrices)[1:]
    print(title, *(round(float(q), 6) for q in (
        observed, null.mean(), np.quantile(null, .95, method='higher'),
        (1+sum(null >= observed))/(1+N))), len(np.unique(total[1:])),
        len(np.unique(matrix, axis=0)), (np.ptp(matrix, axis=0) > 0).sum())


def details(title, scores, integers):
    for base in (1, 2):
        subset = scores[:, integers == base]
        print(title, 'ties' if base == 1 else 'wins', 'observed_WLT',
              *(sum(subset[0] == k) for k in (2, 0, 1)), 'null_mean_WLT',
              *(round(float((subset[1:] == k).sum()/N), 4) for k in (2, 0, 1)))


separate = sys.argv[-1] == "--separate"
if separate:
    sys.argv.pop()
panels = {}
print('group observed_gain null_mean_gain q95_gain upper_tail distinct_scores distinct_vectors variable_pairs')
for panel, name, matches, keys, lag, offsets, half, labels, strata in inputs():
    rng = np.random.Generator(np.random.PCG64([2326, int(name[8:16])] if separate else 2326))
    x = np.tile(lag+offsets, (N+1, 1))
    for ix in strata:
        x[1:, ix] = rng.permuted(x[1:, ix], axis=1)
    scores = orders(x, half, labels, keys)
    integers = orders(lag[None, :], half, labels, keys)[0]
    for key, got in [('integer', integers), ('refined', scores[0])]:
        if not np.array_equal(got, [2*float(p[key]) for p in matches]):
            raise ValueError((name, key))
    date = name[8:16]
    panels.setdefault(panel, {})[date] = (scores, integers)
    summary(date, [scores-integers])
    details(date, scores, integers)

for panel, data in panels.items():
    matrices = {d: s-i for d, (s, i) in data.items()}
    summary(panel, list(matrices.values()))
    details(panel, np.hstack([s for s, _ in data.values()]), np.hstack([i for _, i in data.values()]))
    for omitted in matrices:
        summary('omit_'+omitted, [v for k, v in matrices.items() if k != omitted])
