"""Independent forecast, based on T-1219's second clock and motion reader."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial.distance import cdist


def rebuild(api, data, day, b, shift, bias):
    alt = api['other']
    seconds = 10**9
    l, r, delta = api['PAIRS'][day]
    offsets = {day+l: 0, day+r: delta+shift*100}
    a = next(k for k in offsets if k != b)
    u, v = [data[k][0]+offsets[k]*10**7 for k in (a, b)]
    grid = np.arange(max(u[0], v[0])//seconds, min(u[-1], v[-1])//seconds+1)
    mask = ((grid-60)*seconds >= max(u[0], v[0])) & ((grid+20)*seconds <= min(u[-1], v[-1]))
    valid = grid[mask & (alt['triggers'](u, grid-1) != 0)]
    t = np.array([q for q in valid if not alt['common'](u, v, q)])
    A, B = [alt['seconds'](data[k][1], offsets[k], t) for k in (a, b)]
    past = alt['valid'](*A) & alt['valid'](*B)
    past &= (np.maximum(abs(A[1][:, :20]), abs(B[1][:, :20])).max(1) <= 60)
    complete = (abs(B[1][:, 20:35]).max(1) <= 60) & np.isfinite(B[2][:, :35]).all(1)
    ref = np.deg2rad(A[2][:, 10:20])
    if api.get('before'):
        # Independently choose the eligible bin ends by a direct comparison
        # of all twenty right boundaries with the last known detection.
        last = u[np.searchsorted(u, (t-1)*seconds+1)-1]
        edges = (t[:, None]+np.arange(-19, 1))*seconds
        n = (edges <= last[:, None]).sum(1)
        assert np.all(n >= 10)
        ref = np.deg2rad(np.stack([r[j-10:j] for r, j in zip(A[2], n)]))
    x, y = np.cos(ref).mean(1), np.sin(ref).mean(1)
    past &= np.hypot(x, y) >= .8
    theta = np.arctan2(y, x)+np.deg2rad(bias)
    path = np.deg2rad(B[2])
    d = np.degrees(np.arccos(np.cos(path-theta[:, None])))
    direction = np.sign(np.sin(theta-path[:, 19]))
    def leaving(j):
        w, x, y, z = d[:, j-3:j+1].T
        return (w < x) & (x < y) & (y < z) & (z-w >= 2)
    take = past & leaving(19) & (d[:, 19] >= 20) & (d[:, 19] <= 140)
    real = np.full(len(t), 16)
    mirror = real.copy()
    cutoff = np.cos(np.deg2rad(d[:, 19]-15))
    for k in range(15, 0, -1):
        at = path[:, 19+k]
        real[np.cos(at-theta) >= cutoff] = k
        mirror[np.cos(at+theta-2*path[:, 19]) >= cutoff] = k
    outcome = np.where(real == mirror, 2, (real > mirror).astype(int))
    marks = np.searchsorted(v, t*seconds+1)-np.searchsorted(v, (t-10)*seconds+1)
    features = alt['posture'](*B)+[marks/10, d[:, 19]/45, direction,
                                   (d[:, 19]-d[:, 16])/10]+alt['posture'](*A)
    cue, sham = [alt['triggers'](u, t-lag) == 2 for lag in (1, 31)]
    def spaced(clock):
        count, i = 0, 0
        while i < len(clock):
            i = np.searchsorted(clock, clock[i]+20)
            count += 1
        return count
    print('spacing', shift, bias, b, spaced(t[take & cue]), spaced(t[take & cue & complete]))
    take &= complete
    rows = np.stack((t, cue, sham, leaving(14), real, mirror, outcome), axis=1)
    return rows[take], np.stack(features, axis=1)[take]


def votes(test, training):
    mass = np.ones((len(test), 3))
    for x, y in training:
        for i in range(0, len(test), 192):
            matrix = cdist(test[i:i+192], x, 'cityblock')
            limit = np.partition(matrix, 11, axis=1)[:, 11:12]
            ties = matrix == limit
            n = 12-(matrix < limit).sum(1, keepdims=True)
            keep = (matrix < limit) | (ties & (ties.cumsum(1) <= n))
            chosen = y[np.nonzero(keep)[1]].reshape(len(matrix), 12)
            for k in range(3):
                mass[i:i+len(matrix), k] += (chosen == k).sum(1)
    return mass/27


def losses(meta, b, g):
    errors = []
    for probability, col, aim in ((g, 1, 0), (g, None, 0), (b, None, 0),
                                  (g, 1, 1), (g, 2, 0), (g, None, 1)):
        p = probability.copy()
        if col:
            active = meta[:, col] > 0
            p[active] *= .95
            p[active, aim] += .05
        elif aim == 1:
            p[:] = (0, 1, 0)
        errors.append((p*p).sum(1)+1-2*p[np.arange(len(meta)), meta[:, -1]])
    return np.stack(errors, axis=1)


def cut(api, data):
    # A post-score lookahead check on one held-out counterexample.
    tag, q = 'sw15_090a', 27214
    def event():
        rows, design = rebuild(api, data, tag[:-1], tag, 0, 0)
        i, = np.flatnonzero(rows[:, 0] == q)
        return rows[i], design[i]
    original, old = event()
    head = data[tag][1]['head']
    head[q*10:(q+15)*10] = np.angle(np.exp(1j*head[q*10-10:q*10]).mean())
    altered, new = event()
    assert np.array_equal(original[:4], altered[:4]) and np.array_equal(old, new)
    assert original[-1] != altered[-1]
    print('cut', tag, q, original[-1], altered[-1], 'identical predictors')


if __name__ == '__main__':
    methods = runpy.run_path(sys.argv[1])
    folder = Path(sys.argv[2])
    api = runpy.run_path(str(folder/'coda_1219.py'))
    api['other'] = runpy.run_path(str(folder/'coda_1219_check.py'))
    api['before'] = sys.argv[6:] == ['--before']
    data = api['load'](*map(Path, sys.argv[3:6]))
    if sys.argv[6:] == ['--cut']:
        cut(api, data)
    else:
        methods['run'](api, data, rebuild, votes, losses)
