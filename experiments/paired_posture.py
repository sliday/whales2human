"""Replay paired-posture-plan.md on three previously studied Dominica dates."""
from collections import Counter, defaultdict
from itertools import product
from math import acos, ceil, degrees, floor
from pathlib import Path
import runpy
import sys
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

swing = runpy.run_path(str(Path(__file__).with_name('paired_swing.py')))
PAIRS = [(x[3:], y[3:], d) for x, y, d in swing['PAIRS'][1:4]]


def links(xs, ys, offset, limit):
    valid = [(x, y) for x in xs for y in ys
             if swing['same'](x, y) and min(x.gaps+y.gaps) > 0]
    disputed = {m for x, y in valid if x.role == y.role == 'A' for m in (x, y)}
    edges = [(x, y) for x, y in valid
             if max(abs(y.start-x.start-offset), abs(y.end-x.end-offset)) <= limit]
    degree = Counter(m for edge in edges for m in edge)
    credited = all(any(m.role == 'A' for m in seq) for seq in (xs, ys))
    out, excluded = [], Counter()
    for x, y in edges:
        if max(degree[x], degree[y]) > 1:
            excluded['ambiguous'] += 1
        elif {x.role, y.role} != {'A', 'B'} or not credited:
            excluded['roles'] += 1
        elif x in disputed or y in disputed:
            excluded['disputed'] += 1
        elif len(x.gaps) != 4:
            excluded['other clicks'] += 1
        else:
            out.append((x, y))
    print('links X Y valid edges exclusions five', len(xs), len(ys), len(valid),
          len(edges), dict(excluded), len(out))
    return out


def sensors(root, tag):
    path = swing['checked'](root, f'S06/sw15_{tag}prh10.mat')
    d = loadmat(path, squeeze_me=True, variable_names=['p', 'pitch', 'roll', 'fs'])
    assert d['fs'] == 10
    stop = {'078a': 355700, '090b': 324550}.get(tag)
    return np.column_stack([d[k] for k in ('p', 'pitch', 'roll')])[:stop].astype(float)


def block(data, end):
    if end < 9 or end >= len(data):
        return
    window = data[end-9:end+1]
    if not np.isfinite(window).all():
        return
    _, p, r = window.T
    v = np.array([np.sin(p), np.cos(p)*np.sin(r), np.cos(p)*np.cos(r)]).mean(axis=1)
    length = np.linalg.norm(v)
    if length >= .5:
        return v/length


def angle(a, b):
    return degrees(acos(np.clip(a @ b, -1, 1)))


def history(data, end):
    if end < 109 or end >= len(data) or not np.isfinite(data[end-109:end+1]).all():
        return
    vectors = [block(data, i) for i in (end-100, end-50, end)]
    if all(v is not None for v in vectors):
        return vectors


def run_start(depth, t):
    i = t
    while i >= 0 and np.isfinite(depth[i]) and depth[i] >= 20:
        i -= 1
    if i >= 0 and np.isfinite(depth[i]) and t-i >= 100:
        return i+1


def forecast(A, B, s, t):
    a, b = history(A, s), history(B, t)
    if a and b:
        d5, d0 = angle(a[2], b[1]), angle(a[2], b[2])
        m = .8*d0 + .2*d5
        prior = .8*angle(a[1], b[1]) + .2*angle(a[1], b[0])
        return tuple(a[2]), d5, d0, m, prior, angle(a[1], b[2])


def diagnostic(A, B, u, v, shift):
    a = block(A, ceil(10*u.start)-1+shift)
    b = block(B, ceil(10*v.start)-1+shift)
    if a is not None and b is not None:
        return angle(a, b)


class Row(NamedTuple):
    tag: str
    slow: bool
    start: int | None
    before: float | None
    errors: tuple

    @property
    def gain(self):
        return self.errors[0]-self.errors[1]

    @property
    def run(self):
        return self.tag, self.start


def errors(m, d0, y, prior, earlier, slow, rotated):
    predictions = (m, .8*m if slow else m, d0, .8*m, .8*m if rotated else m)
    return tuple(abs(y-p) for p in predictions) + (
        abs(earlier-prior), abs(earlier-(.8*prior if slow else prior)))


def select(A, B, pairs, shift, tag):
    kept, counts = [], Counter()
    for u, v in sorted(pairs, key=lambda pair: (floor(10*(pair[1].end+1)), pair[1].line)):
        slow = u.gaps[1] > u.gaps[0]
        counts[slow, 'five'] += 1
        s, t = floor(10*u.end)+shift, floor(10*(v.end+1))+shift
        f = forecast(A, B, s, t)
        assert f == forecast(A[:s+1], B[:t+1], s, t)
        if f is None:
            counts[slow, 'history_loss'] += 1
        elif kept and t-kept[-1][0] < 50:
            counts[slow, 'spacing_loss'] += 1
        else:
            kept.append((t, u, v, f, slow))

    rows = {}
    for i, (t, u, v, f, slow) in enumerate(kept):
        rotated = kept[i-1][-1]
        future = block(B, t+50)
        if future is None or not np.isfinite(B[t+1:t+51]).all():
            counts[slow, 'missing'] += 1
            print('missing', tag, u.line, v.line, slow, rotated)
            continue
        counts[slow, 'scored'] += 1
        a, d5, d0, m, prior, earlier = f
        y = angle(np.array(a), future)
        e = errors(m, d0, y, prior, earlier, slow, rotated)
        row = Row(tag, slow, run_start(B[:, 0], t), diagnostic(A, B, u, v, shift), e)
        rows[u.line, v.line] = row
        print('case', tag, u.line, v.line, t, int(slow), int(rotated), row.start,
              row.before, d5, d0, y, *e, row.gain)
    for slow in (0, 1):
        print('filter', tag, slow, *(counts[slow, k] for k in
              ('five', 'history_loss', 'spacing_loss', 'missing', 'scored')))
    return rows


def by_date(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r.tag[:3]].append(r)
    return groups


def summary(label, rows):
    if not rows:
        print(label, 'empty')
        return
    groups = by_date(rows)
    means = [np.mean([(*r.errors, r.gain, r.errors[5]-r.errors[6]) for r in group], axis=0)
             for group in groups.values()]
    scores = np.mean(means, axis=0)
    before = [[r.before for r in group if r.before is not None] for group in groups.values()]
    observed = [np.mean(g) for g in before if g]
    print(label, len(rows), sum(r.slow for r in rows),
          *(sum(np.sign(r.gain) == sign for r in rows) for sign in (1, 0, -1)),
          *scores.round(9), sum(map(len, before)), np.mean(observed) if observed else None)
    return scores


def report(rows):
    overall = summary('overall', rows)
    dates = by_date(rows)
    gains, omissions = [], []
    for day, group in dates.items():
        gains.append(summary(day, group)[7])
        omissions.append(summary('omit '+day, [r for r in rows if r.tag[:3] != day]))
        for tag in sorted({r.tag for r in group}):
            for q in (0, 1):
                summary(f'{tag} slow={q}', [r for r in group if r.tag == tag and r.slow == q])
    for q in (0, 1):
        summary(f'slow={q}', [r for r in rows if r.slow == q])
    flips = [sum(s*g for s, g in zip(signs, gains))
             for signs in product((-1, 1), repeat=len(gains))]
    print('tail', sum(x >= sum(gains) for x in flips), len(flips))
    runs = defaultdict(list)
    for r in rows:
        runs[r.run].append(r)
    for key, group in runs.items():
        summary(f'run {key}', group)
    assigned = [key for key in runs if key[1] is not None]
    if assigned:
        biggest = min(assigned, key=lambda k: (-len(runs[k]), k))
        omissions.append(summary(f'drop {biggest}', [r for r in rows if r.run != biggest]))
    return overall, omissions


def verdict(rows, overall, checks):
    balanced = sum(all(sum(r.slow == q for r in group) >= 5 for q in (0, 1))
                   for group in by_date(rows).values())
    slow_runs = {r.run for r in rows if r.slow and r.start is not None}
    print('balanced dates, assigned slow runs', balanced, len(slow_runs))
    if len(rows) < 20 or balanced < 2 or len(slow_runs) < 2:
        return 'insufficient'
    _, cue, persistence, always, rotation, _, _, gain, prior = overall
    if gain <= 0 or cue >= always:
        return 'retire'
    if (gain >= 1 and cue < min(persistence, rotation) and gain > prior
            and all(c is not None and c[7] > 0 for c in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = swing['markers'](root)
    data = {tag: sensors(root, tag) for x, y, _ in PAIRS for tag in (x, y)}
    print('verified ticks', {tag: len(series) for tag, series in data.items()})
    cols = 'base cue persistence always rotated prior_base prior_cue gain'
    print('case B A_line B_line issue slow rotated start before d-5 d0 d+5', cols)
    print('filter B slow five history_loss spacing_loss missing scored')
    print('summary N slow W T L', cols, 'prior_gain before_N before_mean')
    for shift, limit in [(0, .5), (-5, .5), (5, .5), (0, .1)]:
        print('scenario', shift, limit)
        rows = {}
        for x, y, offset in PAIRS:
            print('tags', x, y)
            matched = links(calls[x], calls[y], offset, limit)
            for a, b in [(x, y), (y, x)]:
                oriented = [(u, v) if a == x else (v, u) for u, v in matched]
                pairs = [(u, v) for u, v in oriented if u.role == 'A']
                rows.update(select(data[a], data[b], pairs, shift, b))
        print('future hidden check passed')
        scores, omissions = report(list(rows.values()))
        if (shift, limit) == (0, .5):
            nominal, overall, checks = rows, scores, omissions
        else:
            checks.append(scores)
            common = sorted(rows.keys() & nominal.keys())
            print('lost', sorted(nominal.keys()-rows.keys()), 'added', sorted(rows.keys()-nominal.keys()))
            print('changed', [k for k in common if nominal[k] != rows[k]])
            print('reversed', [k for k in common if nominal[k].gain*rows[k].gain < 0])
    print('verdict', verdict(list(nominal.values()), overall, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
