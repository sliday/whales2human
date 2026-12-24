"""T-1600. Predict held-out click coincidences across independent arrays."""
import csv
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
EPS = 1e-10
GRID = np.arange(-2000, 2001)
COLUMNS = 'tracks384 tracks705 eligible links repeats anchors linked hits other'.split()


def windows(folder, name, offset):
    with np.load(folder/(Path(name).stem+'.npz'), allow_pickle=False) as data:
        t = data['times']-offset
        labels = data['labels']
    result = []
    for start in range(0, 150, 15):
        included = (t >= start) & (t < start+15)
        result.append({label: t[included & (labels == label)]-start
                       for label in np.unique(labels[included])})
    return result


def best_match(train, b):
    # For each anchor mark, count at most one hit per lag and target track.
    best = None
    for label, marks in b.items():
        score = np.zeros(len(GRID), int)
        for t in train:
            delta = marks-t
            ok = np.abs(delta) <= 2.005+EPS
            if not ok.any():
                continue
            lo = np.ceil((delta[ok]-.005-EPS)*1000).astype(int)
            hi = np.floor((delta[ok]+.005+EPS)*1000).astype(int)
            hits = np.zeros(len(GRID), bool)
            for x, y in zip(lo, hi):
                hits[max(0, x+2000):min(4001, y+2001)] = True
            score += hits
        n = score.max()
        if n < 4 or n*10 < len(train)*7:
            continue
        tied = GRID[score == n]
        lag = tied[np.argmin(abs(tied))]
        item = (-n, abs(lag), lag, label)
        if best is None or item < best:
            best = item
    return best


def count(times, marks):
    return int(np.any(abs(times[:, None]-marks[None, :]) <= .010+EPS, axis=1).sum())


def evaluate(a, b, test_start):
    total = np.zeros(len(COLUMNS), int)
    total[:2] = len(a), len(b)
    used = set()
    for marks in a.values():
        train = marks[(marks >= 2) & (marks < 7)]
        if len(train) < 5:
            continue
        test = marks[(marks >= test_start) & (marks < 13)]
        total[2] += 1
        total[5] += len(test)
        choice = best_match(train, b)
        if choice is None:
            continue
        _, _, lag, label = choice
        target = test+lag/1000
        other = np.array([t for key, times in b.items() if key != label for t in times])
        total[3] += 1
        total[4] += label in used
        used.add(label)
        total[6:] += [len(test), count(target, b[label]), count(target, other)]
    return total


def selection(transfer):
    seen = set()
    extra = '--extra' in sys.argv
    manifest = 'id-twoarrays-extra.csv' if extra else 'id-twoarrays.csv'
    with (HERE/manifest).open() as f:
        for r in csv.DictReader(f):
            day = r['first'].split('.')[1][:8]
            if transfer and not extra and day not in seen:
                seen.add(day)
                continue
            yield r, int(r['offset']) - (51 if transfer else 0)


def pairs(folder, test_start, transfer=False):
    for r, offset in selection(transfer):
        assert 0 < offset < 540 and float(r['seconds']) >= 150
        a = windows(folder, r['first'], 0)
        b = windows(folder, r['second'], offset)
        scores = np.stack([sum(evaluate(a[i], b[(i+s) % 10], test_start) for i in range(10))
                           for s in range(10)])
        yield r['first'].split('.')[1], scores


def report(rows):
    daily = defaultdict(list)
    print('subset shift', *COLUMNS)
    for name, scores in rows:
        daily[name[:8]].append(scores)
        print(name, 0, *scores[0])
    effects = {}
    totals = []
    for day, files in daily.items():
        s = sum(files)
        totals.append(s)
        for shift, r in enumerate(s):
            print(day, shift, *r)
        assert np.all(s[:, 5] == s[0, 5])
        if s[0, 5]:
            effects[day] = s[:, 7]/s[:, 5]
    for shift, r in enumerate(sum(totals)):
        print('pooled', shift, *r)
    supported = sum(s[0, 6] >= 20 for s in totals)
    print('supported dates', supported)
    for omit in ['none', *effects]:
        retained = [v for k, v in effects.items() if k != omit]
        if retained:
            rates = np.mean(retained, axis=0)
            print('omit', omit, rates[0], rates[1:].mean(), rates[0]-rates[1:].mean())


if __name__ == '__main__':
    report(pairs(Path(sys.argv[1]), 11.02 if '--guard' in sys.argv else 8, '--transfer' in sys.argv))
