"""T-1972. Check nominal H/D with separate slopes and count polynomials."""
from collections import Counter
import csv
from itertools import groupby
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit


def memory_slopes(train, width, target):
    # Share T-547's eligible training rows. Independently estimate the three
    # raw-unit logit slopes needed to perturb a published one-step forecast.
    counts = Counter(k[:2] for k in train)
    weights = np.array([1/counts[k[:2]] for k in train])
    data = np.array([v[0][:width] for v in train.values()])
    y = np.array([v[target] for v in train.values()])
    mean = np.average(data, axis=0, weights=weights)
    scale = np.average((data-mean)**2, axis=0, weights=weights)**.5
    scale[scale < 1e-10] = 1
    x = np.column_stack([(data-mean)/scale, np.ones(len(y))])

    def objective(w):
        s = x @ w
        loss = weights @ (np.logaddexp(0., s)-y*s) + 5*(w[:-1] @ w[:-1])
        grad = x.T @ (weights*(expit(s)-y)) + 10*np.r_[w[:-1], 0.]
        return loss, grad

    fit = minimize(objective, np.zeros(width+1), method='BFGS', jac=True,
                   options={'gtol': 1e-8})
    assert max(abs(fit.jac)) < 1e-5
    return (fit.x[:-1]/scale)[5:8]


def summarize(past):
    return np.array([past[-1], past[-2], sum(past)])


def replay(rows, past, slopes):
    # Each tuple carries two polynomials. Multiplication by t for a start
    # shifts every coefficient one place. Keep all counts, including k=0.
    mass = {past: np.ones((1, 2))}
    loss = np.zeros(2)
    k = 0
    for i, row in enumerate(rows):
        hq = logit([float(row['H']), float(row['q'])])
        x, y = int(row['X']), int(row['Y'])
        k += y
        prob = {}
        for state in mass:
            h, q = hq + slopes @ (summarize(state)-summarize(past))
            prob[state] = expit([h, h+np.log(1.5)*(x-expit(q))])
        loss -= np.log(prob[past] if y else 1-prob[past])
        past = (*past[1:], y)
        new = {}
        for state, poly in mass.items():
            for bit in (0, 1):
                suffix = (*state[1:], bit)
                if suffix not in new:
                    new[suffix] = np.zeros((i+2, 2))
                new[suffix][bit:bit+i+1] += poly*(prob[state] if bit else 1-prob[state])
        mass = new
    density = sum(mass.values())
    np.testing.assert_allclose(density.sum(axis=0), 1., atol=1e-10, rtol=0)
    return np.r_[loss, loss+np.log(density[k])]


def main(folder, report):
    parent = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'buzz-within/score.py'))
    tags = parent['source']['read'](folder, False)
    train = {k: v for names in parent['EARLY'].values()
             for k, v in parent['trials'](tags, names, 300).items()}
    slopes = np.stack([memory_slopes(train, 8, 2), memory_slopes(train, 17, 1)])
    with report.open(newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['shift'] == '0']
    results = []
    for group, part in groupby(rows, lambda r: r['group']):
        part = list(part)
        loss = np.zeros(4)
        for (b, first), block in groupby(part, lambda r: (r['B'], int(r['first']))):
            tag = tags[b]
            i, = np.flatnonzero(tag.row == first)
            loss += replay(block, tuple(map(int, tag.mark[i-5:i])), slopes)
        results.append(loss/len(part))
        print(group, results[-1])
    h, d, ph, pd = np.mean(results, axis=0)
    print('ordinary / placement / share', h-d, ph-pd, (ph-pd)/(h-d))
    np.testing.assert_allclose([h-d, ph-pd], [.001646239636, .000770480700],
                               rtol=0, atol=1e-8)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
