"""Replay the registered active-versus-silent onset comparison."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import hashlib
import math
import os
from pathlib import Path
import random
import runpy

for name in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[name] = '1'
import numpy as np

SHA256 = '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'
ACTIVE = {'CAS', 'MPAS', 'HPAS'}
PASSES = ACTIVE | {'NS'}
INTERFERENCE = PASSES | {'CAS2'}
MINUTE = 60


def read_release(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError('S148M SHA-256 mismatch')
    reader = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'continuous_pos_control.py'))
    objects = reader['_read_rdata'](path)
    return tuple(reader['_unpack_df'](objects[name]) for name in ('etab', 'mtab'))


def columns(table, *fields):
    return zip(*(table[field] for field in fields), strict=True)


def parse(table, fields):
    records = defaultdict(list)
    for tag, *row in columns(table, 'Tag_ID', *fields):
        if tag.startswith(('sw16_', 'sw17_')):
            records[tag].append(tuple(row))
    return records


def example(rows, t):
    try:
        history = [rows[t + MINUTE * offset] for offset in (-4, -3, -2)]
        first, second, end = [rows[t + MINUTE * offset] for offset in (0, 1, 2)]
    except KeyError:
        return None
    depths = [item[0] for item in history]
    strokes = [item[1] for item in history]
    if not all(value is not None and math.isfinite(value) and value >= 0 for value in
               (*depths, *strokes, first[0], end[0], first[1], second[1])):
        return None
    x = (depths[-1], depths[1] - depths[0], depths[2] - depths[1],
         sum(strokes) / 3, strokes[2] - strokes[0])
    y = ((first[1] + second[1]) / 2, end[0] - first[0])
    return x, y


def baseline(rows, cutoff):
    training = []
    for t in sorted(rows):
        if t + 3 * MINUTE > cutoff:
            break
        if not all(rows.get(t + MINUTE * k, (None, None, None))[2] == 'Baseline'
                   for k in range(-4, 3)):
            continue
        item = example(rows, t)
        if item is not None:
            training.append(item)
    if len(training) < 30:
        return None, len(training)
    x, y = map(np.asarray, zip(*training, strict=True))
    mean = x.mean(axis=0)
    sd = x.std(axis=0)
    keep = np.ptp(x, axis=0) != 0
    mean[~keep] = x[0, ~keep]
    z = (x[:, keep] - mean[keep]) / sd[keep]
    center = y.mean(axis=0)
    ridge = np.linalg.solve(z.T @ z + 10 * np.eye(z.shape[1]), z.T @ (y - center))
    return (mean, sd, keep, center, ridge), len(training)


def overlaps(start, end, other_start, other_end):
    return max(start, other_start) < min(end, other_end)


def window(rows, times, label, start, end, intervals):
    index = bisect_left(times, start)
    if index == len(times):
        return 'clock', None
    t = times[index]
    if not (0 <= t - start < MINUTE and t + 2 * MINUTE <= end):
        return 'clock', None
    if any(t + MINUTE * k not in rows for k in range(-8, 3)):
        return 'minute coverage', None
    if any(rows[t + MINUTE * k][2] != label for k in (0, 1)):
        return 'response label', None
    # Past features and lead outcomes must precede any active or silent pass.
    guards = [(-8, -5), (-4, -1)]
    if t - 2 * MINUTE > start or any(
        overlaps(t + lo * MINUTE, t + hi * MINUTE, u, v)
        for lo, hi in guards for u, v in intervals
    ):
        return 'prior exposure', None
    examples = [example(rows, anchor) for anchor in (t, t - 4 * MINUTE)]
    if any(item is None for item in examples):
        return 'sensor coverage', None
    return None, examples


def score(etab, mtab):
    sessions = parse(etab, ('Session', 'Start_UTC', 'End_UTC', 'Focal'))
    minutes = parse(mtab, ('Start_UTC', 'depth_first', 'fl_rate', 'Session'))
    spans = {tag: (min(times), max(times) + MINUTE) for tag, rows in minutes.items()
             if (times := [row[0] for row in rows])}
    exclusions = {}
    accepted = {}
    counts = Counter()
    training_counts = {}
    for tag, source_rows in sorted(sessions.items()):
        if tag not in minutes:
            continue
        rows = {}
        repeats = set()
        for t, *data in minutes[tag]:
            if t in rows:
                repeats.add(t)
            rows[t] = tuple(data)
        for t in repeats:
            rows.pop(t)
        times = sorted(rows)
        focal = [(label, u, v) for label, u, v, flag in source_rows
                 if flag is True and label in INTERFERENCE]
        if not focal:
            continue
        model, training_counts[tag] = baseline(rows, min(u for _, u, _ in focal))
        for label in sorted(PASSES):
            options = sorted((u, v) for mode, u, v in focal if mode == label)
            if not options:
                continue
            key = tag, label
            counts['candidate'] += 1
            start, end = options[0]
            other = [(u, v) for mode, u, v in focal if mode in PASSES]
            other.remove((start, end))
            if (len(options) > 1 and options[1][0] == start) or end <= start or any(
                overlaps(start, end, u, v) for u, v in other
            ):
                exclusions[key] = 'ambiguous session'
                continue
            reason, pair = window(rows, times, label, start, end, [(u, v) for _, u, v in focal])
            if reason is not None:
                exclusions[key] = reason
                continue
            if model is None:
                exclusions[key] = 'baseline support'
                continue
            mean, sd, keep, center, ridge = model
            x, y = map(np.asarray, zip(*pair, strict=True))
            z = (x[:, keep] - mean[keep]) / sd[keep]
            if np.any(x[:, ~keep] != mean[~keep]) or np.any(np.abs(z) > 4):
                exclusions[key] = 'history overlap'
                continue
            accepted[key] = (start, x, y - (center + z @ ridge))
    return spans, accepted, exclusions, counts['candidate'], training_counts


def group_tags(spans):
    groups = []
    for tag, (start, end) in sorted(spans.items()):
        # The last bin uses the date of its start, not an unrecorded next day.
        days = range(int(start // 86400), int((end - MINUTE) // 86400) + 1)
        neighbors = []
        for index, group in enumerate(groups):
            for other in group:
                u, v = spans[other]
                same_date = days.start <= (v - MINUTE) // 86400 and u // 86400 < days.stop
                known_pair = tag[:-1] == other[:-1] and tag[:-1] in ('sw17_182', 'sw17_186')
                if overlaps(start, end, u, v) or same_date or known_pair:
                    neighbors.append(index)
                    break
        merged = {tag}
        for index in reversed(neighbors):
            merged.update(groups.pop(index))
        groups.append(merged)
    return sorted(tuple(sorted(group)) for group in groups)


def contrast(spans, accepted, modes=ACTIVE):
    tag_results = {}
    for tag in sorted(spans):
        ns = accepted.get((tag, 'NS'))
        signal = [accepted[tag, mode] for mode in sorted(modes) if (tag, mode) in accepted]
        if ns is not None and signal:
            tag_results[tag] = (len(signal), all(s[0] > ns[0] for s in signal),
                                np.mean([s[2] for s in signal], axis=0) - ns[2])
    effects = {}
    for group in group_tags(spans):
        present = [tag_results[tag][2] for tag in group if tag in tag_results]
        if present:
            effects[group] = np.mean(present, axis=0)
    return tag_results, effects


def summaries(effects):
    values = np.asarray(list(effects.values()))
    rng = random.Random(100)
    n = len(values)
    indices = [[rng.randrange(n) for _ in range(n)] for _ in range(10_000)]
    interval = np.quantile(values[indices].mean(axis=1), (.025, .975), axis=0)
    looc = np.asarray([(values.sum(axis=0) - value) / (n - 1) for value in values]) if n > 1 else None
    return values.mean(axis=0), interval, looc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mtab', type=Path)
    args = parser.parse_args()
    spans, accepted, excluded, count, training = score(*read_release(args.mtab))
    tags, effects = contrast(spans, accepted)
    print(f'Candidate {count}; accepted {len(accepted)}; excluded {len(excluded)}; '
          f'paired tags {len(tags)}; groups {len(effects)}')
    for tag in training:
        print('Reference', tag, training[tag])
    for key, reason in sorted(excluded.items()):
        print('Excluded', *key, reason)
    for (tag, mode), (_, x, residuals) in sorted(accepted.items()):
        print('Accepted', tag, mode, 'prior', *np.round(x[0], 3),
              'stroke residual onset/lead', *np.round(residuals[:, 0], 6))
    for tag, (n, ns_first, effect) in tags.items():
        print('Pair', tag, n, 'NS first', ns_first, *np.round(effect.ravel(), 6))
    if not effects:
        print('Inconclusive coverage')
        return
    for group, effect in effects.items():
        print('Group', ' '.join(group), *np.round(effect.ravel(), 6))
    for mode in sorted(ACTIVE):
        _, strata = contrast(spans, accepted, {mode})
        if strata:
            print('Mode', mode, len(strata), *np.round(np.mean(list(strata.values()), axis=0).ravel(), 6))
    summaries_by_class = []
    for group in effects:
        matched = []
        for tag in group:
            if tag in tags:
                active = [accepted[tag, mode] for mode in sorted(ACTIVE) if (tag, mode) in accepted]
                ns = accepted[tag, 'NS']
                matched.append((np.mean([p[1][0] for p in active], axis=0), ns[1][0]))
        summaries_by_class.append(np.mean(matched, axis=0))
    for label, history in zip(('Active', 'Silent'), np.mean(summaries_by_class, axis=0), strict=True):
        print(label, 'equal-encounter prior features', *np.round(history, 6))
    effect, interval, looc = summaries(effects)
    treated = sum(pair[0] for pair in tags.values())
    print('Paired active passes', treated, 'paired silent passes', len(tags),
          'NS earlier than all paired active passes', sum(pair[1] for pair in tags.values()))
    print('Mean onset stroke/depth, lead stroke/depth', *np.round(effect.ravel(), 6))
    print('95% lower', *np.round(interval[0].ravel(), 6))
    print('95% upper', *np.round(interval[1].ravel(), 6))
    if looc is not None:
        print('Onset stroke leave-one-out range', looc[:, 0, 0].min(), looc[:, 0, 0].max())
    if len(effects) < 6:
        print('Inconclusive coverage')
    elif (effect[0, 0] <= -1 and interval[1, 0, 0] < 0 and np.all(looc[:, 0, 0] < 0)
          and abs(effect[1, 0]) < abs(effect[0, 0]) / 2):
        print('Early stroke reduction meets the registered criteria')
    else:
        print('Early stroke reduction unsupported')


if __name__ == '__main__':
    main()
