"""Independent standard-library forecast and group recount from the issued histories."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
import sys


def distance(x, y):
    total = 0
    for p in ('early', 'late'):
        for track, field, scale in [('b', 'freq', 5), ('b', 'noise', 1/3),
                                    ('b', 'count', .2), ('a', 'count', .2),
                                    ('a', 'level', .2), ('b', 'level', .2)]:
            name = f'{track}_{p}_{field}'
            total += abs(x[name] - y[name]) * scale
    return total


def recount(path):
    with path.open() as f:
        data = [{k: float(v) for k, v in row.items() if v} for row in csv.DictReader(f)]
    train = [x for x in data if x['day'] < 20200601 and 'target' in x]
    test = [x for x in data if x['day'] >= 20200601]
    recent = {(x['day'], x['a'], x['b']): x for x in test}
    scores = defaultdict(list)
    for x in test:
        key = x['day'], x['a'], x['b']
        prev = recent[key]
        recent[key] = x
        donors = sorted(train, key=lambda y: (distance(x, y), y['day'], y['b'], y['t']))[:25]
        base = x['b_late_freq'] + median(y['target'] - y['b_late_freq'] for y in donors)
        estimates = [x['b_late_freq'], base]
        for partner in (x, prev):
            estimates.append(base + .15*(partner['a_late_freq'] - partner['a_early_freq']))
        for field, value in zip(('repeat', 'history', 'cue', 'rotation'), estimates):
            assert abs(value - x[field]) < 1e-9
        if 'target' in x:
            day = int(x['day']) % 10000
            group = next(start for start, end in [(607,609), (612,612), (615,616), (621,621),
                                                 (626,626), (703,704), (706,706)] if start <= day <= end)
            scores[group].append([abs(p-x['target'])*1000 for p in estimates])
    print(len(train), len(test), sum(map(len, scores.values())), len(scores))
    print(*(round(mean(mean(row[i] for row in rows) for rows in scores.values()), 4) for i in range(4)))


if __name__ == '__main__':
    recount(Path(sys.argv[1]) / 'cases.csv')
