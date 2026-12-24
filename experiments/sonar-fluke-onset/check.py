"""Independently reconstruct the onset contrasts from the pinned R tables."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import os
from pathlib import Path
import random
import runpy
from statistics import mean, pstdev
import sys

for name in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[name] = '1'
import numpy as np


class Unavailable(ValueError):
    pass


def records(data, names):
    for row in zip(*(data[name] for name in names.split()), strict=True):
        if row[0][:5] in ('sw16_', 'sw17_'):
            yield row


def observation(block):
    """Seven rows starting four minutes before the scored anchor."""
    p, q, r, _, x, y, z = block
    depth = (p[2], q[2], r[2], x[2], z[2])
    stroke = (p[3], q[3], r[3], x[3], y[3])
    if any(v is None or not np.isfinite(v) or v < 0 for v in (*depth, *stroke)):
        raise Unavailable
    earlier = [r[2], q[2] - p[2], r[2] - q[2], mean(stroke[:3]), r[3] - p[3]]
    later = [mean(stroke[-2:]), z[2] - x[2]]
    return earlier, later


def complete(block):
    ts = [row[1] for row in block]
    return all(v - u == 60 for u, v in zip(ts, ts[1:]))


def residual(training, example):
    x, y = zip(*training, strict=True)
    event, observed = example
    scaled = []
    target = []
    for feature, event_value in zip(zip(*x, strict=True), event, strict=True):
        if len(set(feature)) == 1:
            if event_value != feature[0]:
                raise Unavailable
            continue
        middle, spread = mean(feature), pstdev(feature)
        new_value = (event_value - middle) / spread
        if abs(new_value) > 4:
            raise Unavailable
        target.append(new_value)
        scaled.append([(value - middle) / spread for value in feature])
    fit = np.column_stack([np.ones(len(x)), *scaled])
    terms = len(target) + 1
    penalty = np.diag([0] + [10 ** .5] * (terms - 1))
    solution = np.linalg.lstsq(np.concatenate((fit, penalty)),
                               np.concatenate((y, np.zeros((terms, 2)))), rcond=None)[0]
    return observed - np.array([1, *target]) @ solution


def estimate(mtab, etab):
    ids = sorted({r[0] for r in mtab})
    result = {}
    exclusions = Counter()
    earliest = {}
    for tag in ids:
        all_minutes = sorted((r for r in mtab if r[0] == tag), key=lambda row: row[1])
        keys = Counter(r[1] for r in all_minutes)
        minutes = [r for r in all_minutes if keys[r[1]] == 1]
        bounds = [(kind, start, end) for subject, kind, start, end, target in etab
                  if target and subject == tag and kind in ('CAS', 'CAS2', 'MPAS', 'HPAS', 'NS')]
        if not bounds:
            continue
        eligible_modes = ('CAS', 'MPAS', 'HPAS', 'NS')
        first = min(r[1] for r in bounds)
        training = []
        for k in range(len(minutes) - 6):
            seq = minutes[k:k + 7]
            if seq[-1][1] + 60 <= first and all(r[-1] == 'Baseline' for r in seq) and complete(seq):
                try:
                    training.append(observation(seq))
                except Unavailable:
                    pass
        for kind in eligible_modes:
            matching = sorted(b for b in bounds if b[0] == kind)
            if not matching:
                continue
            chosen = min(matching, key=lambda b: (b[1], b[2]))
            _, start, end = chosen
            others = bounds.copy()
            others.remove(chosen)
            if end <= start or any((mode == kind and u == start) or
                                   (mode in eligible_modes and u < end and v > start)
                                   for mode, u, v in others):
                exclusions['ambiguous session'] += 1
                continue
            i = next((j for j, row in enumerate(minutes) if row[1] >= start), len(minutes))
            if i == len(minutes) or minutes[i][1] >= start + 60 or minutes[i][1] + 120 > end:
                exclusions['clock'] += 1
                continue
            block = minutes[max(0, i - 8):i + 3]
            if len(block) != 11 or i < 8 or not complete(block):
                exclusions['minute coverage'] += 1
                continue
            if [r[-1] for r in block[8:10]] != [kind, kind]:
                exclusions['response label'] += 1
                continue
            guarded = [block[k][1] for k in (0, 1, 2, 4, 5, 6)]
            if block[6][1] > start or any(u < minute + 60 and v > minute
                                          for minute in guarded for _, u, v in bounds):
                exclusions['prior exposure'] += 1
                continue
            try:
                examples = observation(block[4:]), observation(block[:7])
            except Unavailable:
                exclusions['sensor coverage'] += 1
                continue
            if len(training) < 30:
                exclusions['baseline support'] += 1
                continue
            try:
                result[tag, kind] = [residual(training, case) for case in examples]
            except Unavailable:
                exclusions['history overlap'] += 1
                continue
            earliest[tag, kind] = start
    return result, exclusions, earliest


def clusters(mtab):
    limits = defaultdict(list)
    for tag, utc, *_ in mtab:
        limits[tag].append(utc)
    labels = {tag: tag for tag in limits}
    for a, b in combinations(sorted(limits), 2):
        lo = max(min(limits[a]), min(limits[b]))
        hi = min(max(limits[a]), max(limits[b]))
        known_pair = a[:-1] == b[:-1] and a[:-1] in ('sw17_182', 'sw17_186')
        if lo // 86400 <= hi // 86400 or lo < hi + 60 or known_pair:
            target = labels[b]
            for tag in labels:
                if labels[tag] == target:
                    labels[tag] = labels[a]
    return labels


def verify(path):
    if sha256(path.read_bytes()).hexdigest() != '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb':
        raise ValueError('S148M SHA-256 mismatch')
    decoder = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'continuous_pos_control.py'))
    objects = decoder['_read_rdata'](path)
    mtab = list(records(decoder['_unpack_df'](objects['mtab']), 'Tag_ID Start_UTC depth_first fl_rate Session'))
    etab = list(records(decoder['_unpack_df'](objects['etab']), 'Tag_ID Session Start_UTC End_UTC Focal'))
    results, excluded, times = estimate(mtab, etab)
    labels = clusters(mtab)
    grouped = defaultdict(list)
    paired = Counter()
    for tag in sorted(labels):
        active = [values for (candidate, mode), values in results.items() if candidate == tag and mode != 'NS']
        if active and (tag, 'NS') in results:
            grouped[labels[tag]].append(np.mean(active, axis=0) - results[tag, 'NS'])
            paired['active'] += len(active)
            paired['NS'] += 1
            if min(start for (candidate, mode), start in times.items() if candidate == tag and mode != 'NS') > times[tag, 'NS']:
                paired['NS first'] += 1
    group_values = [np.mean(values, axis=0) for _, values in sorted(grouped.items())]
    print(f'{len(results)} passes accepted; exclusions {dict(excluded)}; '
          f'{len(group_values)} paired groups; {dict(paired)}')
    if group_values:
        # Re-sort with the same encounter order and independently calculate bootstrap means.
        effect = np.mean(group_values, axis=0)
        print('Mean onset stroke/depth, lead stroke/depth', *np.round(effect.ravel(), 6))
        rng = random.Random(100)
        resamples = []
        for _ in range(10_000):
            choice = [group_values[rng.randrange(len(group_values))] for _ in group_values]
            resamples.append(np.mean(choice, axis=0))
        ci = np.quantile(resamples, (.025, .975), axis=0)
        print('95% lower', *np.round(ci[0].ravel(), 6))
        print('95% upper', *np.round(ci[1].ravel(), 6))
        expected = [[-.216876, -2.172304], [-.269721, -66.463140]]
        expected_ci = [[[-1.413071, -40.442224], [-1.633949, -140.565018]],
                       [[.712966, 44.611614], [1.132575, 1.085088]]]
        if (len(results) != 25 or len(group_values) != 6 or len(excluded) != 3
                or excluded != {'sensor coverage': 18, 'clock': 1, 'history overlap': 2}
                or paired != {'active': 10, 'NS': 7, 'NS first': 7}
                or not np.allclose(effect, expected, atol=1e-6, rtol=0)
                or not np.allclose(ci, expected_ci, atol=1e-6, rtol=0)):
            raise SystemExit('Independent replay diverged from the report')
    else:
        raise SystemExit('Independent replay found no eligible encounters')


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
