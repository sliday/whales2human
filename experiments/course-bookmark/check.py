"""Recount matched returns using the fixed T-2368 cohort and the complete annotation table."""
from collections import defaultdict
from itertools import product
from pathlib import Path
import sys
import csv

import numpy as np
from scipy.io import loadmat
from social import audit, pose

LIMITS = dict(sw061b=26830, sw078a=35600, sw085a=34260,
              sw090b=32485, sw106a=30655, sw119a=33470)


def get_state(data, t, cutoff):
    if t + 120 >= cutoff:
        return None
    h = pose(data, t, -1, 1)
    prev = pose(data, t, -6, -1)
    end = pose(data, t, 110, 120)
    if not np.isfinite([h, prev, end]).all():
        return None
    def diff(x):
        return abs(np.angle(np.exp(1j * (x-h)), deg=True))
    middle = [pose(data, t, s, s+5) for s in range(10, 60, 10)]
    peak = max((diff(m) for m in middle if np.isfinite(m)), default=0)
    if peak < 45:
        return None
    i, j = np.floor((t + np.array([-1, 1])) * data['fs']).astype(int)
    return np.array([np.median(data['p'][i:j]), peak, diff(prev), t]), diff(end)


def pairs(folder):
    events = defaultdict(list)
    with (folder / 'retagged.csv').open(newline='', encoding='utf-8') as stream:
        for record in csv.DictReader(stream):
            events[record['Tag']].append(float(record['TsTo']))
    cohort, _ = audit(folder)
    for tag, part in cohort.groupby('Tag'):
        file, = folder.glob(f'sw??_{tag[2:]}prh*.mat')
        data = loadmat(file, squeeze_me=True, variable_names=['head', 'p', 'pitch', 'fs'])
        all_times = np.asarray(events[tag])
        limit = LIMITS.get(tag, np.inf)
        focal = {}
        for t in sorted(part.TsTo):
            state = get_state(data, t, limit)
            if state is not None:
                focal[t] = state
        grid = set()
        for t in focal:
            left = max(1, int(np.ceil((t - 1800) / 10)))
            right = int(np.floor((t + 1800) / 10))
            grid.update(range(10*left, 10*right + 1, 10))
        pool = {}
        for t in grid:
            if min(abs(all_times - t)) >= 10:
                state = get_state(data, t, limit)
                if state is not None:
                    pool[t] = state
        results, used = [], []
        for t, (v, err) in focal.items():
            possible = []
            for u, (w, _) in pool.items():
                distance = abs(v-w) / [30, 30, 45, 1800]
                if abs(t-u) >= 130 and max(distance) <= 1:
                    possible.append((sum(distance), u))
            if possible:
                _, other = min(possible)
                _, control = pool.pop(other)
                keep = all(abs(a-b) >= 130 for a in used for b in (t, other))
                if keep:
                    used.extend((t, other))
                results.append((tag, err, control, keep))
        print(tag, 'eligible, pairs, retained:', len(focal), len(results), len(used)//2)
        yield from results


def report(rows):
    by_tag = defaultdict(list)
    signs = np.array([[a <= 15, b <= 15, a, b] for tag, a, b, keep in rows])
    print('pairs, returned, controls returned:', len(rows), signs[:, :2].sum(axis=0))
    for (tag, *_), metric in zip(rows, signs):
        by_tag[tag].append(metric[::2] - metric[1::2])
    by_day = defaultdict(list)
    for tag, outcomes in by_tag.items():
        by_day[tag[:-1]].append(np.mean(outcomes, axis=0))
    delta = np.stack([np.mean(values, axis=0) for values in by_day.values()])
    print('dates', list(by_day), 'rate and absolute error differences', delta)
    print('mean differences', delta.mean(axis=0))
    null = np.array(list(product([-1, 1], repeat=len(delta)))) @ delta[:, 0] / len(delta)
    print('date p', np.mean(null >= delta[:, 0].mean()-1e-12))


if __name__ == '__main__':
    matched = list(pairs(Path(sys.argv[1])))
    report(matched)
    report([r for r in matched if r[-1]])
