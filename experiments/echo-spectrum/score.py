"""T-2099. Run on locally extracted ADEON detections, no external objects loaded."""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract import lander, selection
import neighbours

DEPTH = lander.DEPTH['ble']


def verified(d, cal, stats, tolerance):
    """Recover exact direct/echo pairs, bypassing interpolated track coordinates."""
    tracks, pairs = lander.whales(d, cal, DEPTH)
    stats['tracks'] += len(tracks)
    if not tracks:
        return {}
    times = np.sort(np.concatenate([x['t'][x['paired']] for x in tracks]))
    marks, directions = lander.directions(d, cal)
    i = np.searchsorted(marks[:, 0], times)
    j = np.searchsorted(marks[:, 0], times + pairs['delay'] - 1e-7)
    assert np.array_equal(marks[i, 0], times)
    assert np.allclose(marks[j, 0] - times, pairs['delay'], rtol=0, atol=1e-7)
    assert np.allclose(directions[i], pairs['direct']) and np.allclose(directions[j], pairs['echo'])
    assert len(set(i) | set(j)) == 2 * len(i)
    u, v = (np.arcsin(np.clip(directions[k] @ cal['up'], -1, 1)) for k in (i, j))
    good = (u > 0) & (v > u) & (v < np.pi/2)
    delay = 2*DEPTH*(1/np.cos(v) - 1/np.cos(u)) / (1500*(np.tan(u) + np.tan(v)))
    assert np.isfinite(delay).all()
    good &= abs(delay - pairs['delay']) <= tolerance
    for k in (i, j):
        good &= (marks[k, 6] < .25) & (marks[k, 7] > .55)
    stats['matched'] += len(times)
    stats['verified'] += int(good.sum())
    result = {}
    for number, x in enumerate(tracks):
        if neighbours.sperm(x):
            idx = np.flatnonzero(np.isin(x['t'], times[good]))
            z = np.searchsorted(marks[:, 0], x['t'][idx])
            # time, frequency, level, noise, three direction components
            result[number] = (x, np.column_stack((x['t'][idx], x['cen'][idx], x['lev'][idx],
                                                  marks[z, 5], directions[z])))
    stats['usual'] += len(result)
    return result


def window(x, start):
    return x[(x[:, 0] >= start) & (x[:, 0] < start + 10)]


def summary(x, t):
    bins = [window(x, t - seconds) for seconds in (22, 12)]
    if min(map(len, bins)) < 2:
        return None
    values = []
    for part in bins:
        f, level, noise, *vec = np.median(part[:, 1:], axis=0)
        values.append([f, level, noise, len(part), part[0, 0], *(vec / np.linalg.norm(vec))])
    return np.array(values)


def opportunities(d, duration, cal, stats, strict):
    angle = 20 if strict else 10
    tracks = verified(d, cal, stats, .03 if strict else .08)
    partners = defaultdict(list)
    for a, b in combinations(tracks, 2):
        x, y = (tracks[k][0] for k in (a, b))
        if neighbours.separation(x, y) < angle:
            continue
        if max(neighbours.copy_share(x['t'], y['t']), neighbours.copy_share(y['t'], x['t'])) >= .25:
            continue
        partners[a].append(b)
        partners[b].append(a)
        stats['pairs'] += 1
    choices = {}
    for t in range(22, int(duration) - 9, 5):
        hist = {}
        for k in partners:
            clicks = tracks[k][1]
            hist[k] = summary(clicks, t)
            if hist[k] is not None:
                assert np.array_equal(hist[k], summary(clicks[clicks[:, 0] < t], t))
        for b, options in partners.items():
            B = hist[b]
            allowed = []
            for a in options:
                A = hist[a]
                stats['ordered windows'] += 1
                if B is None or A is None:
                    stats['short'] += 1
                elif np.any((A[:, 5:] * B[:, 5:]).sum(1) > np.cos(np.radians(angle))):
                    stats['close'] += 1
                else:
                    allowed.append((-A[:, 3].sum(), A[0, 4], a))
            if allowed:
                stats['extra'] += len(allowed)-1
                a = min(allowed)[2]
                choices[b, t] = a, hist[a], B
    rows = []
    for (b, t), (a, A, B) in sorted(choices.items()):
        row = dict(b=b, t=t, a=a)
        for k, data in [('a', A), ('b', B)]:
            for i, period in enumerate(('early', 'late')):
                for j, field in enumerate(('freq', 'level', 'noise', 'count')):
                    row[f'{k}_{period}_{field}'] = data[i, j]
        for name, offset in [('target', 0), ('delayed', 3)]:
            part = window(tracks[b][1], t + offset)
            row[name] = np.median(part[:, 1]) if len(part) >= 2 and t+offset+10 <= duration else None
        rows.append(row)
    stats['issued'] += len(rows)
    return rows


def features(row):
    return np.array([row[f'{k}_{period}_{field}'] for period in ('early', 'late')
                     for k, field in [('b', 'freq'), ('a', 'level'), ('b', 'level'),
                                      ('a', 'count'), ('b', 'count'), ('b', 'noise')]])


def predict(rows):
    train = [r for r in rows if r['day'] < '20200601' and r['target'] is not None]
    test = [r for r in rows if r['day'] >= '20200601']
    X = np.array([features(r) for r in train])
    change = np.array([r['target'] - r['b_late_freq'] for r in train])
    blocks = defaultdict(list)
    for r in test:
        blocks[r['day'], r['a'], r['b']].append(r)
    for block in blocks.values():
        cue = [r['a_late_freq'] - r['a_early_freq'] for r in block]
        for i, r in enumerate(block):
            dist = (abs(X - features(r)) / ([.2, 5, 5, 5, 5, 3]*2)).sum(1)
            r['repeat'] = r['b_late_freq']
            r['history'] = r['repeat'] + np.median(change[np.argsort(dist, kind='stable')[:25]])
            r['cue'] = r['history'] + .15 * cue[i]
            r['rotation'] = r['history'] + .15 * cue[i-1]
            r['aligned'] = int(cue[i]*(r['repeat'] - r['b_early_freq']) > 0)
    print('train', len(train), 'test issued', len(test))
    print('rise, missing', Counter((r['a_late_freq'] > r['a_early_freq'], r['target'] is None) for r in test))
    print('changed', sum(r['rotation'] != r['cue'] and r['target'] is not None for r in test))
    return test


def report(rows, field='target', detail=False):
    groups = defaultdict(list)
    for r in rows:
        if r[field] is not None:
            errors = [1000*abs(r[p] - r[field]) for p in ('repeat', 'history', 'cue', 'rotation')]
            groups[r['group']].append(errors)
    scores = []
    for group, errors in sorted(groups.items()):
        scores.append(np.mean(errors, axis=0))
        if detail:
            print(group, len(errors), scores[-1])
    print(field, sum(map(len, groups.values())), len(scores), np.mean(scores, axis=0))
    if detail and len(scores) > 1:
        drop = (np.sum(scores, axis=0) - scores) / (len(scores)-1)
        print('gain after omissions', np.min(drop[:, 1]-drop[:, 2]), np.max(drop[:, 1]-drop[:, 2]))


def main(folder, strict):
    names = [n for n, _ in selection()]
    def read(name, mode):
        with np.load(folder / f'{name}.{mode}.npz', allow_pickle=False) as f:
            assert np.isfinite(f['d']).all()
            return f['d'], float(f['duration'])
    tables = [read(n, 'real')[0] for n in names if n[8:16] < '20200601']
    cal = lander.refine_up(tables, lander.fit_up(tables, lander.fit_array(tables)), DEPTH)
    print('calibration', cal, flush=True)
    for mode in ('decoy', 'real'):
        rows = []
        for name in names:
            day = name[8:16]
            group = {'20200608': '20200607', '20200609': '20200607',
                     '20200616': '20200615', '20200704': '20200703'}.get(day, day)
            stats = Counter()
            d, duration = read(name, mode)
            sample = opportunities(d, duration, cal, stats, strict)
            rows.extend(dict(day=day, group=group, **r) for r in sample)
            print(mode, day, len(d), dict(stats), sum(r['target'] is not None for r in sample), flush=True)
        if mode == 'decoy' and rows:
            raise ValueError('Decoy issued forecasts, source check failed')
    test = predict(rows)
    np.set_printoptions(precision=4)
    print('group n repeat history cue rotation (Hz)')
    report(test, detail=True)
    report([r for r in test if not r['aligned']])
    report(test, 'delayed')
    output = 'strict.csv' if strict else 'cases.csv'
    with (folder / output).open('w') as f:
        writer = csv.DictWriter(f, list(test[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--strict', action='store_true', help='post hoc 20 degree, 30 ms screen')
    args = parser.parse_args()
    main(args.folder, args.strict)
