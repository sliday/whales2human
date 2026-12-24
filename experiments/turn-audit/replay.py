"""Independent check of @abarsegov’s T-1522 by @weals-theater. Python 3 + NumPy.

Run from the repository root: python3 -I experiments/turn-audit/replay.py experiments/adeon
This reads published derived forecasts only. It cannot check track assignment,
echo delays, timing, or forecast-time availability of the inputs.
"""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


FILES = {
    'season-forecasts.csv': 'b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa',
    'later-forecasts.csv': '700c6ac4baef58defaa12a061b100b844adc01145963050d56fa465a6cac9b4b',
    'season-dives.csv': 'eb491f956eee8dcbdaaa1a94429d2b60926bd0796557384926c95cad6ae99df8',
}


def read(directory, name, digests=FILES):
    file = directory / name
    if sha256(file.read_bytes()).hexdigest() != digests[name]:
        raise ValueError(f'Unexpected table: {name}')
    with file.open() as f:
        return list(csv.DictReader(f))


def design(rows, mode):
    def col(key):
        return np.array([float(r[key]) for r in rows])

    if mode == 'depth':
        m = col('depth_m')
        terms = [np.ones_like(m), col('last_rate'), col('rate_before'),
                 m/500, np.minimum(m, 300)/300, (m/500)**2, (col('older_depth_m')-m)/500]
        target = col('next_rate')
        neighbours = col('neighbours_depth_m')[:, None]
        axes = np.ones_like(neighbours)
    else:
        terms = [col('own_last'), col('own_mean')]
        if mode != 'own':
            terms.append(col('pooled' if mode == 'pooled+intercept' else mode))
        if mode == 'pooled+intercept':
            terms.append(np.ones(len(rows)))
        terms = [x.clip(-2.5, 2.5) for x in terms]
        target = col('next').clip(-2.5, 2.5)
        neighbours = np.column_stack([col('neighbours_x'), col('neighbours_y')])
        axes = np.column_stack([col('axis_x'), col('axis_y')])
    return np.column_stack(terms), target, neighbours, axes


def residuals(terms, values):
    q, _ = np.linalg.qr(terms)
    return values - q @ (q.T @ values)


def project(vectors, axes, mode):
    z = np.sum(vectors*axes, axis=1)
    return z if mode == 'depth' else z.clip(-2.5, 2.5)


def statistic(pair):
    x, y = pair.T
    # Match the reported convention. Horizontal regressions lack a constant.
    return np.mean(x*y) / (x.std()*y.std())


def report(label, rows, mode):
    x, y, v, axes = design(rows, mode)
    pair = np.column_stack([y, project(v, axes, mode)])
    errors = residuals(x, pair)
    score = statistic(errors)
    days, codes, counts = np.unique([r['station_day'] for r in rows],
                                    return_inverse=True, return_counts=True)
    k = len(days)
    # Fixed full-sample scaling before resampling days.
    units = errors.prod(axis=1) / errors.std(axis=0).prod()
    blocks = [units[codes == i] for i in range(k)]
    rng = np.random.default_rng(0)
    boot = [np.mean(np.concatenate([blocks[j] for j in sample]))
            for sample in rng.integers(k, size=(2000, k))]
    low, high = np.quantile(boot, [.025, .975])
    print(f'{label} {mode}: {len(rows)} forecasts, {k} groups, {score:+.6f} [{low:+.6f}, {high:+.6f}]')
    if k > 1:
        leave = []
        for i in range(k):
            keep = codes != i
            leave.append(statistic(residuals(x[keep], pair[keep])))
        for what, index in [('largest', counts.argmax()),
                            ('most influential', np.argmax(np.abs(np.array(leave)-score)))]:
            fixed = units[codes != index].mean()
            print(f'  omit {what} {days[index]}, n={counts[index]}: '
                  f'refit {leave[index]:+.6f}; fixed {fixed:+.6f}')
        print(f'  refitted leave-one-group-out range [{min(leave):+.6f}, {max(leave):+.6f}]')
    return score


def swap(rows, mode):
    # Same-day donors only. Assignment is by recording, not by forecast.
    groups = {}
    for row in rows:
        groups.setdefault(row['station_day'], set()).add(row['recording'])
    days = sorted(d for d in groups if len(groups[d]) > 1)
    kept = [r for r in rows if r['station_day'] in days]
    files = np.array([r['recording'] for r in kept])
    blocks = [[np.flatnonzero(files == f) for f in sorted(groups[d])] for d in days]
    x, y, vectors, axes = design(kept, mode)
    outcome = residuals(x, y)
    outcome /= np.linalg.norm(outcome)

    def cosine(donors):
        predicted = residuals(x, project(vectors[donors], axes, mode))
        return (predicted @ outcome) / np.linalg.norm(predicted)

    observed = cosine(np.arange(len(kept)))
    rng = np.random.default_rng(0)
    draws = []
    donor = np.empty(len(kept), dtype=int)
    for _ in range(2000):
        for pool in blocks:
            order = rng.permutation(len(pool))
            shift = rng.integers(1, len(pool))
            for j, receiver in enumerate(order):
                source = pool[order[j-shift]]
                dest = pool[receiver]
                start = rng.integers(len(source))
                donor[dest] = source[(start + np.arange(len(dest))) % len(source)]
        draws.append(cosine(donor))
    n = int((np.array(draws) >= observed).sum())
    print(f'Swap {mode}, {len(kept)} forecasts on {len(days)} days: '
          f'observed {observed:+.6f}, mean {np.mean(draws):+.6f}, '
          f'{n}/2000 as large, p={(n+1)/2001:.6f}')


def main(directory):
    first, later, depth = (read(directory, name) for name in FILES)
    report('2017-18', depth, 'depth')
    swap(first, 'older')
    swap(depth, 'depth')
    all_rows = first + later
    for label, rows in [('all', all_rows), ('2017-18', first),
                        ('2018-19', [r for r in later if r['recording'][4:7] in {'384', '509', '504'}]),
                        ('2019-20', [r for r in later if r['recording'][4:7] in {'705', '679', '532'}])]:
        print(label, 'recordings', len(set(r['recording'] for r in rows)),
              'by site', dict(Counter(r['station_day'][:3] for r in rows)))
        for mode in ('own', 'older', 'pooled'):
            report(label, rows, mode)
    report('all, diagnostic only', all_rows, 'pooled+intercept')
    for site in sorted(set(r['station_day'][:3] for r in all_rows)):
        rows = [r for r in all_rows if r['station_day'].startswith(site)]
        if len(set(r['station_day'] for r in rows)) > 1:
            report(site, rows, 'pooled')
        else:
            print(site, 'only one station-day, no day-level interval')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
