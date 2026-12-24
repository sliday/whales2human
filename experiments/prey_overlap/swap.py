"""Post-primary challenge: intact profiles of the same whales in other runs."""
import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import study as s


def block(a, b):
    x, f, dx = a
    y, h, dy = b
    k = (abs(x[:, None] - y) <= 100).astype(float)
    p = s.profiles(k, f, h)
    return np.array([p[4], s.weights(f, dx) @ k @ s.weights(h, dy), p[0], p[5]])


def all_shifts(aa, bb):
    n = len(aa)
    assert n == len(bb) and n >= 2
    matrix = np.array([[block(a, b) for b in bb] for a in aa])
    i = np.arange(n)
    return np.stack([matrix[i, (i+j) % n].mean(axis=0) for j in range(n)])


def series(t, i, n):
    z = t.depth[i:i+n+1]
    return (z[1:]+z[:-1])/2, t.marks[i:i+n], np.diff(z)


def compare(tracks):
    a, b = tracks.values()
    aa, bb = [], []
    for i, j, n in s.join(a, b, 0)[0]:
        x, y = series(a, i, n), series(b, j, n)
        p, q = x[1].sum(), y[1].sum()
        if min(p, n-p, q, n-q) >= 2:
            aa.append(x)
            bb.append(y)
    assert len(aa) >= 3  # two distinct circular neighbors
    return all_shifts(aa, bb)


def report(groups):
    offsets = {g: compare(tracks) for g, tracks in groups.items()}
    effects = {}
    print('Panel', *groups, '| columns S phase P11 P11-all')
    for g, x in offsets.items():
        other = x[1:].mean(axis=0)
        neighbors = (x[1]+x[-1])/2
        effects[g] = np.stack([x[0], other, x[0]-other, x[0]-neighbors])
        print(g, 'S by offset (0 first)', s.fmt(x[:, 0]))
        print(g, 'same/other/D/neighborD', ' | '.join(map(s.fmt, effects[g])))
    same, control, diff, neighbor = s.avg(effects)
    print('same/other/D/neighborD', ' | '.join(map(s.fmt, [same, control, diff, neighbor])))
    for g in groups:
        print('omit', g, 'D/neighborD', ' | '.join(map(s.fmt, s.avg(effects, g)[2:])))
    ref = np.mean(list(product(*(x[:, 0] for x in offsets.values()))), axis=1)
    assert abs(ref[0]-same[0]) < 1e-12
    count = np.count_nonzero(ref >= same[0]-1e-12)
    tail = count/len(ref)
    print(f'exact cyclic tail {count}/{len(ref)} = {tail:.7f}')
    if '241' in groups:
        distinct = (effects['241'][2, 0] > 0 and sum(x[2, 0] > 0 for x in effects.values()) >= 3
                    and all(s.avg(effects, g)[2, 0] > 0 for g in groups)
                    and diff[1] > 0 and neighbor[0] > 0 and tail <= .05)
        print('contemporary specificity', bool(distinct))


if __name__ == '__main__':
    data = {g: pair for _, g, pair in s.landing.records(Path(sys.argv[1]))}
    for names in [('241', '244', '255', '259'), ('199', '182', '186')]:
        report({g: data[g] for g in names})
