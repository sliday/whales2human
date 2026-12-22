"""Counterturn forecast. Reuse verified time and motion readers from T-1219."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat
from scipy.spatial import cKDTree


S = 10**9
MODES = ((0, 0), (-1, 0), (1, 0), (0, -10), (0, 10))


def wrap(angle):
    return (angle+180) % 360 - 180


def magnetic(motion, tags):
    for tag in tags:
        path = motion/(tag+'prh10.mat')
        v = loadmat(path, variable_names=['M', 'Mw'])
        m, w = [np.linalg.norm(v[k], axis=1) for k in ('M', 'Mw')]
        use = np.isfinite(m+w)
        med = np.median(w[use])
        print('field', tag, int(use.sum()), len(w)-int(use.sum()),
              *(f'{x:.6g}' for x in np.percentile(w[use]/med, [1, 50, 99])),
              f'{max(abs(m[use]-w[use])):.6g}')


def spaced_indices(q):
    last = -100
    selected = []
    for i, t in enumerate(q):
        if t-last >= 20:
            selected.append(i)
            last = t
    return selected


def build(api, data, day, b, shift, bias):
    left, right, hundredths = api['PAIRS'][day]
    dt = {day+left: 0, day+right: hundredths*(S//100)+shift*S}
    a, = dt.keys()-{b}
    ta, tb = [data[k][0]+dt[k] for k in (a, b)]
    q = np.arange((max(ta[0], tb[0])+S-1)//S+60, min(ta[-1], tb[-1])//S-19)
    total = len(q)
    q = q[api['signals'](ta, q-1)[0]]
    regular = len(q)
    q = q[[not api['copies'](ta, tb, t) for t in q]]
    track_a = api['bins'](data[a][1], dt[a], q)
    track_b = api['bins'](data[b][1], dt[b], q)
    extra, va = api['history'](track_a)
    own, vb = api['history'](track_b)
    valid = va & vb
    for track in (track_a, track_b):
        valid &= np.max(abs(track[1][:, :20]), axis=1) <= 60
    headings = track_a[2][:, 10:20]
    if api.get('before'):
        mark = ta[ta.searchsorted((q-1)*S, 'right')-1]
        end = 20+mark//S-q
        assert np.all((end >= 10) & (end <= 19))
        headings = np.take_along_axis(track_a[2], end[:, None]+np.arange(-10, 0), axis=1)
    vector = np.exp(1j*np.radians(headings)).mean(1)
    target = np.angle(vector, deg=True)+bias
    h = track_b[2]
    separation = wrap(target[:, None]-h)
    distance = abs(separation)
    final = distance[:, 19]

    def away(i):
        return ((np.diff(distance[:, i-3:i+1]) > 0).all(1) &
                (distance[:, i]-distance[:, i-3] >= 2))

    eligible = valid & (abs(vector) >= .8) & (final >= 20) & (final <= 140) & away(19)
    keep = eligible & (abs(track_b[1][:, 20:35]).max(1) <= 60)
    keep &= np.isfinite(h[:, 20:35]).all(1)
    cue, false = [api['signals'](ta, q-d)[2] for d in (1, 31)]
    print('spacing', shift, bias, b, len(spaced_indices(q[eligible & cue])),
          len(spaced_indices(q[keep & cue])))
    print('flow', shift, bias, b, total, regular, len(q), int(valid.sum()),
          int(eligible.sum()), int(eligible[cue].sum()),
          int(keep.sum()), int(keep[cue].sum()))
    mirror = 2*h[:, 19]-target
    future = h[:, 20:35]

    def crossing(reference):
        hit = abs(wrap(future-reference[:, None])) <= final[:, None]-15
        return np.where(hit.any(1), hit.argmax(1)+1, 16)

    real, reflected = crossing(target), crossing(mirror)
    y = np.select((real < reflected, real > reflected), (0, 1), default=2)
    marks = tb.searchsorted(q*S, 'right')-tb.searchsorted((q-10)*S, 'right')
    x = np.column_stack(own+[marks/10, final/45, np.sign(separation[:, 19]),
                             (final-distance[:, 16])/10]+extra)
    meta = np.column_stack((q, cue, false, away(14), real, reflected, y))
    return meta[keep].astype(int), x[keep]


def predict(test, training):
    counts = np.ones((len(test), 3))
    for x, y in training:
        # Retrieve one extra neighbour to detect ties at the cutoff.
        d, ix = cKDTree(x).query(test, k=13, p=1)
        for i in np.flatnonzero(d[:, 12]-d[:, 11] < 1e-10):
            ix[i] = np.argsort(abs(x-test[i]).sum(1), kind='stable')[:13]
        counts += np.eye(3)[y[ix[:, :12]]].sum(1)
    return counts/counts.sum(1, keepdims=True)


def score(meta, own, shared):
    unit = np.eye(3)
    cue, false = meta[:, 1:3].T
    actual = unit[meta[:, -1]]
    def update(which, target):
        return shared+.05*which[:, None]*(unit[target]-shared)
    forecasts = (update(cue, 0), shared, own, update(cue, 1),
                 update(false, 0), unit[1])
    return np.column_stack([((p-actual)**2).sum(1) for p in forecasts])


def run(api, data, builder, estimator, losses):
    for shift, bias in (MODES[:1] if api.get('before') else MODES):
        groups = {day: [(day+letter, *builder(api, data, day, day+letter, shift, bias))
                         for letter in pair[:2]] for day, pair in api['PAIRS'].items()}
        for day, rows in groups.items():
            train = [(np.vstack([x for _, _, x in sub]),
                      np.concatenate([m[:, -1] for _, m, _ in sub]))
                     for d, sub in groups.items() if d != day]
            for b, meta, x in rows:
                own = estimator(x[:, :7], [(u[:, :7], y) for u, y in train])
                shared = estimator(x, train)
                for r, err in zip(meta, losses(meta, own, shared)):
                    print('case', shift, bias, b, *r, *(f'{v:.9f}' for v in err))


def summary(stream):
    records = {}
    for line in stream:
        fields = line.split()
        if fields and fields[0] == 'case':
            key = tuple(map(int, fields[1:3]))
            records.setdefault(key, []).append((fields[3], list(map(float, fields[4:]))))
    for mode, rows in records.items():
        x = np.array([v for b, v in rows])
        tag = np.array([b for b, v in rows])
        dates = np.array([b[:-1] for b, v in rows])
        q, cue, false, prior, actual, reflected, y = x[:, :7].T
        trigger = cue > 0
        ids = set(zip(tag[trigger], q[trigger]))
        if mode == (0, 0):
            original = ids
        else:
            print('change', *mode, len(original-ids), len(ids-original))
        def show(label, mask):
            if not mask.any():
                print('empty', *mode, label)
                return
            groups = [x[(dates == d) & mask, 7:].mean(0)
                      for d in np.unique(dates[mask])]
            errs = np.mean(groups, axis=0)
            print('score', *mode, label, int(mask.sum()),
                  *np.bincount(y[mask].astype(int), minlength=3),
                  *(f'{v:.8f}' for v in [*errs, *(errs[1:]-errs[0])]))
        show('all', trigger)
        if mode != (0, 0):
            continue
        show('union', trigger | (false > 0))
        show('already', trigger & (prior > 0))
        show('other', trigger & (prior == 0))
        spaced = np.zeros(len(x), bool)
        last = {}
        for i in np.flatnonzero(trigger):
            if q[i]-last.get(tag[i], -100) >= 20:
                spaced[i] = True
                last[tag[i]] = q[i]
        show('spaced', spaced)
        for d in np.unique(dates):
            show(d, trigger & (dates == d))
            show('omit'+d, trigger & (dates != d))
            show('spaced'+d, spaced & (dates == d))
            show('already'+d, trigger & (dates == d) & (prior > 0))
            show('other'+d, trigger & (dates == d) & (prior == 0))
        for b in np.unique(tag):
            show(b, trigger & (tag == b))
        gain = x[:, 8]-x[:, 7]
        for op in (np.argmin, np.argmax):
            i = op(gain)
            print('example', tag[i], *x[i])
        print('win-loss', (gain > 0).sum(), (gain < 0).sum())


if __name__ == '__main__':
    if sys.argv[1:] == ['--summary']:
        summary(sys.stdin)
    else:
        api = runpy.run_path(sys.argv[1])
        api['before'] = sys.argv[5:] == ['--before']
        data = api['load'](*map(Path, sys.argv[2:5]))
        magnetic(Path(sys.argv[4]), data)
        run(api, data, build, predict, score)
