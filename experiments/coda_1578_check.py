"""Second implementation of T-1578. Matrix logarithms and a direct grid scan."""
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import median
import runpy
import sys

import numpy as np
from scipy.spatial import cKDTree

S = 10**9


def axial(m, offset, t, step, sign):
    first = 10*t-offset//10
    if first < 0 or first+80-step >= len(m['head']):
        return
    take = slice(first, first+80, step)
    h, p, r = m['head'][take], sign*m['pitch'][take], m['roll'][take]
    if not np.isfinite(h+p+r).all():
        return
    a, b, c = np.cos([h, p, r])
    u, v, w = np.sin([h, p, r])
    frame = np.array([[a*b, a*v*w-u*c, a*v*c+u*w],
                      [u*b, u*v*w+a*c, u*v*c-a*w],
                      [-v, b*w, b*c]]).transpose(2, 0, 1)
    relative = frame[:-1].transpose(0, 2, 1) @ frame[1:]
    skew = (relative-relative.transpose(0, 2, 1))/2
    sines = skew[:, [2, 0, 1], [1, 2, 0]]
    st = np.linalg.norm(sines, axis=1)
    ct = (np.trace(relative, axis1=1, axis2=2)-1)/2
    assert not ((ct < 0) & (st < 1e-8)).any()
    weight = np.divide(np.arctan2(st, ct), st, out=np.ones_like(st), where=st > 0)
    x = weight @ abs(sines[:, 0])
    y = weight @ np.hypot(sines[:, 1], sines[:, 2])
    return x, y


def construct(api, data, day, b, shift, step, sign, limit):
    check = api['other']
    left, right, origin = api['PAIRS'][day]
    offsets = {day+left: 0, day+right: origin+100*shift}
    a = next(k for k in offsets if k != b)
    u, v = [data[k][0]+offsets[k]*10**7 for k in (a, b)]
    selected, cues, medians = [], [], []
    for t in range(0, u[-1]//S+6, 5):
        if (t-60)*S < max(u[0], v[0]):
            continue
        if any(bisect_right(x, t*S) == bisect_right(x, (t-60)*S) for x in (u, v)):
            continue
        i = bisect_right(u, (t-1)*S)
        if i < 4 or u[i-1] <= (t-3)*S:
            continue
        g = list(np.diff(u[i-4:i]))
        if min(g) < 200000000 or max(g) > 1500000000 or check['common'](u, v, t):
            continue
        selected.append(t)
        cues.append(g[0] < g[1] < g[2])
        medians.append(median(g)/S)
    q = np.array(selected)
    A, B = [check['seconds'](data[k][1], offsets[k], q) for k in (a, b)]
    ready = check['valid'](*A) & check['valid'](*B)
    if limit:
        for series in (A, B):
            ready &= np.max(np.abs(series[1][:, :20]), axis=1) <= limit
    own, shared = [check['posture'](*p) for p in (B, A)]
    info, design = [], []
    for i in np.flatnonzero(ready):
        t = q[i]
        past = [axial(data[k][1], offsets[k], t-8, step, sign) for k in (b, a)]
        if None in past or past[0][0] > past[0][1]:
            continue
        new = axial(data[b][1], offsets[b], t, step, sign)
        if new is None:
            continue
        hit = new[0] > new[1]
        info.append((t, cues[i], np.sign(B[0][i, 19]-B[0][i, 14]), hit))
        f = []
        for cols, seq, (x, y) in zip((own, shared), (v, u), past):
            count = bisect_right(seq, t*S)-bisect_right(seq, (t-10)*S)
            f.extend([col[i] for col in cols]+[count/10, x/(x+y) if x+y else 0, x+y])
        design.append(f+[medians[i]])
    return np.array(info, int), np.array(design)


def rotate(m, step):
    groups = defaultdict(list)
    flags = np.zeros(len(m), bool)
    for i, sign in enumerate(m[:, 2]):
        groups[sign].append(i)
    for ids in groups.values():
        for k, i in enumerate(ids):
            flags[i] = m[ids[(k-step) % len(ids)], 1]
    return flags


def votes(test, training):
    count = np.ones(len(test), int)
    for x, y in training:
        d, j = cKDTree(x).query(test, k=13, p=1)
        for i in np.flatnonzero(d[:, 11] == d[:, 12]):
            j[i] = np.argsort(abs(x-test[i]).sum(1), kind='stable')[:13]
        count += y[j[:, :12]].sum(1)
    return count


def errors(y, shared, own):
    scaled = np.column_stack([19*shared+26, 20*shared, 20*own])
    return (520*y[:, None]-scaled)**2/(520**2)


if __name__ == '__main__':
    methods = runpy.run_path(sys.argv[1])
    folder = Path(sys.argv[2])
    api = runpy.run_path(str(folder/'coda_1219.py'))
    api['other'] = runpy.run_path(str(folder/'coda_1219_check.py'))
    methods['run'](api, api['load'](*map(Path, sys.argv[3:])), construct, votes, rotate, errors)
