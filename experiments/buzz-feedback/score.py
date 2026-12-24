"""T-1972. Rescore each possible B path with its own five-minute memory."""
import csv
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np


prior = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'buzz-placement/score.py'))
parent = prior['parent']
models = prior['MODELS']
states = np.arange(32)
bits = ((states[:, None] >> np.arange(4, -1, -1)) & 1)
memory = list(zip(bits[:, -1], bits[:, -2], bits.sum(axis=1)))


def transitions(train, data, runs):
    """Last, penultimate and sum are the only B flags entering any fit."""
    rows = {}
    for i, (v, x, y, ar) in enumerate(data.values()):
        for s, m in enumerate(memory):
            rows[i, s] = (v[:5] + m + v[8:], x, y, ar)

    def fitted(columns, target):
        return parent['fit'](train, rows, columns, target).reshape(-1, 32)

    h, c = fitted(8, 2), fitted(17, 2)
    q = prior['logistic'](fitted(17, 1))
    x = np.array([v[1] for v in data.values()])[:, None]
    reverse = np.concatenate([x[u][::-1] for u in runs])
    delta = np.log(1.5)*(x-q)
    return np.stack([h, c, h+delta, c+delta, h+np.log(1.5)*(reverse-q)], axis=2)


def forward(z, start, k):
    """Log probability by number of positive minutes and five-bit suffix."""
    a = np.full((k+1, 32, len(models)), -np.inf)
    a[0, start] = 0
    for row in z:
        # The two incoming states differ only in their oldest flag.
        fail = a - np.logaddexp(0., row)
        hit = a[:-1] - np.logaddexp(0., -row)
        a[:, ::2] = np.logaddexp(fail[:, :16], fail[:, 16:])
        a[1:, 1::2] = np.logaddexp(hit[:, :16], hit[:, 16:])
        a[0, 1::2] = -np.inf
    return -np.logaddexp.reduce(a[k])


def backward(z, start, k):
    """Independent check in probability space. How many hits still needed?"""
    b = np.zeros((32, k+1, len(models)))
    b[:, 0] = 1.
    for p in prior['logistic'](z[::-1]):
        nxt = (states * 2) % 32
        prev = (1-p[:, None])*b[nxt]
        prev[:, 1:] += p[:, None]*b[nxt+1, :-1]
        b = prev
    return -np.log(b[start, k])


def observed(z, start, y):
    history = start
    path = []
    for row, flag in zip(z, y):
        path.append(row[history])
        history = (2*history + flag) % 32
    return np.array(path)


def enumerate_short(z, start, k):
    """Small stretches also admit literal enumeration, without suffix indexing."""
    mass = np.zeros(len(models))
    for path in product((0, 1), repeat=len(z)):
        if sum(path) != k:
            continue
        flags = list(bits[start])
        p = np.ones(len(models))
        for row, flag in zip(z, path):
            idx, = np.flatnonzero((bits == flags[-5:]).all(axis=1))
            p *= 1/(1+np.exp((1-2*flag)*row[idx]))
            flags.append(flag)
        mass += p
    return -np.log(mass)


def pair(tags, train, group, names, shift, reference):
    data, (first, pre) = prior['sample'](tags, names, shift)
    runs = prior['blocks'](first[:, None])
    y = np.array([v[2] for v in data.values()])
    x = np.array([v[1] for v in data.values()])
    z = transitions(train, data, runs)
    keys = list(data)
    expected = []
    for i, (b, br, a) in enumerate(keys):
        row = reference.pop((shift, group, b, br, a))
        assert tuple(int(row[k]) for k in ('a_row', 'first', 'pre', 'X', 'Y')) == (
            data[keys[i]][3], first[i], pre[i], x[i], y[i])
        expected.append([float(row[m]) for m in models])
    if not shift:
        for value in (0, 1):
            selected = x == value
            print('cue, n, pre, target', group, value, selected.sum(),
                  pre[selected].sum(), y[selected].sum())

    ordinary, fixed, placement = np.zeros((3, len(models)))
    mixed = enumerated = 0
    for u in runs:
        b, br, a = keys[u[0]]
        tag = tags[b]
        i, = np.flatnonzero(tag.row == br)
        start = int(tag.mark[i-5:i] @ (2**np.arange(4, -1, -1)))
        k = int(y[u].sum())
        mixed += int(0 < k < len(u))
        path = observed(z[u], start, y[u])
        np.testing.assert_allclose(prior['logistic'](path), np.asarray(expected)[u],
                                   rtol=0, atol=1e-12)
        loss = np.logaddexp(0., (1-2*y[u, None])*path).sum(axis=0)
        old = prior['placement'](path, y[u])
        count = forward(z[u], start, k)
        np.testing.assert_allclose(count, backward(z[u], start, k), rtol=0, atol=1e-9)
        if len(u) <= 10:
            np.testing.assert_allclose(count, enumerate_short(z[u], start, k),
                                       rtol=0, atol=1e-9)
            enumerated += 1
        new = loss-count
        assert np.all(new >= -1e-9)
        if k in (0, len(u)):
            assert max(abs(new)) < 1e-9
        ordinary += loss
        fixed += old
        placement += new
        print('stretch shift group B row n k fixed_gain path_gain',
              shift, group, b, br, len(u), k, old[0]-old[2], new[0]-new[2])
    totals = np.array([ordinary, fixed, placement, ordinary-placement])/len(y)
    print('pair', shift, group, 'n, starts, runs, mixed, enumerated',
          len(y), sum(y), len(runs), mixed, enumerated)
    print('ordinary / fixed / path / count', totals)
    return totals, mixed


def run(folder, report):
    with report.open(newline='') as f:
        reference = {(int(r['shift']), r['group'], r['B'], int(r['b_row']), r['A']): r
                     for r in csv.DictReader(f)}
    tags = prior['source']['read'](folder, False)
    train = {k: v for members in parent['EARLY'].values()
             for k, v in parent['trials'](tags, members, 300).items()}
    print('training rows / B minutes', len(train), len({k[:2] for k in train}))
    print('model order', models)
    checks = []
    for shift in (0, -15, 15):
        values, mixed = zip(*(pair(tags, train, g, names, shift, reference)
                              for g, names in parent['LATE'].items()))
        totals = np.mean(values, axis=0)
        gain = np.array([v[2, 0]-v[2, 2] for v in values])
        print('equal', shift, 'ordinary / fixed / path / count', totals)
        print('gain', shift, gain, gain.mean())
        checks.append(gain.mean())
        if not shift:
            ordinary = totals[0, 0]-totals[0, 2]
            support = sum(mixed) >= 20 and sum(n > 0 for n in mixed) >= 3 and ordinary > 0
            majority = gain.mean() > ordinary/2 and sum(gain > 0) >= 3
            omitted = (gain.sum()-gain)/3
            draws = np.mean(list(product(gain, repeat=4)), axis=1)
            print('omit', omitted, 'resamples', np.quantile(draws, [.025, .975]))
            checks.extend([*omitted, totals[2, 1]-totals[2, 3], totals[2, 4]-totals[2, 2]])
            if support:
                print('fixed and path shares', (totals[1:3, 0]-totals[1:3, 2])/ordinary)
    assert not reference
    print('checks', np.array(checks))
    print('insufficient' if not support else 'retire majority' if not majority else
          'nominal only' if min(checks) <= 0 else 'survives checks on reused encounters')


if __name__ == '__main__':
    np.set_printoptions(precision=9)
    run(*map(Path, sys.argv[1:]))
