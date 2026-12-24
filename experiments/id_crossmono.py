"""One query train, one unlabelled receiving stream, one unknown lag."""
from pathlib import Path
import csv
import sys
import numpy as np

LAGS = np.arange(-2000, 2001)
EPS = 1e-10
METHODS = ['ch2', 'ch1', 'pooled', 'reverse']


def search(q, peaks, tolerance=.005):
    if not len(peaks):
        return np.array([])
    proposed = q[:, None] + LAGS/1000
    j = np.searchsorted(peaks, proposed)
    left = peaks[np.maximum(0, j-1)]
    right = peaks[np.minimum(len(peaks)-1, j)]
    distance = np.minimum(abs(left-proposed), abs(right-proposed))
    matches = distance <= tolerance+EPS
    votes = matches.sum(axis=0)
    top = votes.max()
    winners = np.flatnonzero(votes == top)
    i = winners[np.argmin(abs(LAGS[winners]))]
    runner = votes[abs(LAGS-LAGS[i]) > 20].max()
    if top < 4 or 10*top < 7*len(q) or top-runner < 2:
        return np.array([])
    choose_left = abs(left[:, i]-proposed[:, i]) <= abs(right[:, i]-proposed[:, i])+EPS
    picks = np.where(choose_left, left[:, i], right[:, i])
    return np.unique(picks[matches[:, i]])


def evaluate(picks, target, others):
    pos = hits = other = 0
    for p in picks:
        while pos < len(target) and target[pos] < p-.001-EPS:
            pos += 1
        if pos < len(target) and abs(target[pos]-p) <= .001+EPS:
            hits += 1
            pos += 1
        elif (abs(others-p) <= .001+EPS).any():
            other += 1
    return [int(len(picks)>0), len(picks), hits, other, len(target),
            int(hits >= 4 and 5*hits >= 4*len(picks))]


def cut(t, j, lo, hi):
    relative = t-20*j
    return relative[(relative >= lo) & (relative < hi)]


def collect(src, study, tracks, folder, sparse=False, tol=.005):
    with (study/'id-relink.csv').open() as f:
        selected = [r for r in csv.DictReader(f) if r['state']=='intact']
    with (src/'id-twoarrays.csv').open() as f:
        for record in csv.DictReader(f):
            stamp = record['first'].split('.')[1]
            rows = [r for r in selected if r['file']==stamp]
            if not rows:
                continue
            offset = int(record['offset'])-51
            with np.load(tracks/(Path(record['first']).stem+'.npz')) as file:
                x, a = file['times'], file['labels']
            with np.load(tracks/(Path(record['second']).stem+'.npz')) as file:
                y, b = file['times']-offset, file['labels']
            with np.load(folder/(stamp+'.npz')) as file:
                streams = {k:file[k]-offset for k in ('ch1', 'ch2')}
                if sparse:
                    streams['ch2'] = file['sparse']-offset
            streams['pooled'] = y
            for r in rows:
                j, ka, kb = [int(r[k]) for k in ('window', 'a', 'b')]
                q = cut(x[a == ka], j, 11.02, 16)
                target = cut(y[b == kb], j, 9.01, 19)
                others = cut(y[b != kb], j, 9.01, 19)
                assert len(q) == int(r['n']) and len(target) >= 3
                output = []
                for key in METHODS:
                    peaks = cut(streams['ch2' if key == 'reverse' else key], j, 9.01, 19)
                    train = q[0]+q[-1]-q[::-1] if key == 'reverse' else q
                    output.append(evaluate(search(train, peaks, tol), target, others))
                    if key == 'ch2':
                        available = evaluate(peaks, target, others)[2]
                shifted = [len(search(q, cut(streams['ch2'], k, 9.01, 19), tol)) > 0
                           for k in range(9) if j != k]
                yield r, np.array(output), sum(shifted), available


def report(tag, rows):
    counts = sum(r[1] for r in rows)
    for name, row in zip(METHODS, counts):
        print(tag, name, len(rows), *row)
    print(tag, 'shifted', sum(r[2] for r in rows), 8*len(rows))


if __name__ == '__main__':
    rows = list(collect(*map(Path, sys.argv[1:])))
    print('sample method queries issued picks correct other target recovered')
    for sample in ['transfer', 'screen']:
        group = [r for r in rows if r[0]['sample'] == sample]
        report(sample, group)
        report('first', [r for r in group if int(r[0]['first'])])
        for day in sorted({r[0]['day'] for r in group}):
            report(day, [r for r in group if r[0]['day'] == day])
            rest = [r[1] for r in group if r[0]['day'] != day]
            if rest:
                total = sum(rest)
                print('omit', day, (total[0,-1]-total[-1,-1])/len(rest))
