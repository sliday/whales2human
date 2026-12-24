"""Replay paired-evenness-plan.md on three previously studied Dominica dates."""
from collections import Counter, defaultdict
from itertools import product
from math import ceil, floor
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
    d = loadmat(path, squeeze_me=True, variable_names=['p', 'A', 'fs'])
    assert d['fs'] == 10 and d['A'].shape == (len(d['p']), 3)
    stop = {'078a': 355700, '090b': 324550}.get(tag)
    return d['A'][:stop].astype(float), d['p'][:stop]


def evenness(data, end):
    if end < 50 or end >= len(data):
        return
    window = data[end-50:end+1]
    if not np.isfinite(window).all():
        return
    lengths = np.linalg.norm(np.diff(window, axis=0), axis=1)
    w = lengths.reshape(5, 10).sum(axis=1)
    denom = w @ w
    if denom > 0:
        return float(w.sum()**2 / denom)


def run_start(depth, t):
    i = t
    while i >= 0 and np.isfinite(depth[i]) and depth[i] >= 20:
        i -= 1
    if i >= 0 and np.isfinite(depth[i]) and t-i >= 100:
        return i+1


def history(A, B, s, t):
    values = (evenness(A, s-50), evenness(B, t-50), evenness(A, s), evenness(B, t))
    if None not in values:
        return values


def predictions(a, b, slow, rotated):
    m = (a+3*b)/4
    close = m+(5-m)/4
    return m, close if slow else m, b, close, close if rotated else m


class Row(NamedTuple):
    tag: str
    slow: bool
    start: int | None
    before: float | None
    history: tuple
    outcome: float
    rotated: bool
    errors: tuple

    @property
    def gain(self):
        return self.errors[0]-self.errors[1]

    @property
    def run(self):
        return self.tag, self.start


def select(A, B, depth, pairs, shift, caller, tag):
    kept, counts = [], Counter()
    for u, v in sorted(pairs, key=lambda pair: (floor(10*(pair[1].end+1)), pair[1].line)):
        slow = u.gaps[1] > u.gaps[0]
        counts[slow, 'five'] += 1
        s, t = floor(10*u.end)+shift, floor(10*(v.end+1))+shift
        f = history(A, B, s, t)
        assert f == history(A[:s+1], B[:t+1], s, t)
        if f is None:
            print('history_loss', caller, u.line, tag, v.line, s, t, int(slow))
            counts[slow, 'history_loss'] += 1
        elif kept and t-kept[-1][0] < 50:
            print('spacing_loss', caller, u.line, tag, v.line, s, t, int(slow))
            counts[slow, 'spacing_loss'] += 1
        else:
            kept.append((t, u, v, f, slow))

    rows = {}
    for i, (t, u, v, f, slow) in enumerate(kept):
        rotated = kept[i-1][-1]
        a0, b0, a, b = f
        predicted = predictions(a, b, slow, rotated)
        earlier = predictions(a0, b0, slow, rotated)
        s = floor(10*u.end)+shift
        pre = ceil(10*v.start)-1+shift
        before = evenness(B, pre)
        start = run_start(depth, t)
        y = evenness(B, t+50)
        locator = caller, u.line, tag, v.line
        detail = (*locator, s, t, int(slow), int(rotated), start, pre, before, *f)
        if y is None:
            counts[slow, 'missing'] += 1
            print('missing', *detail)
            continue
        counts[slow, 'scored'] += 1
        e = tuple(abs(y-p) for p in predicted) + tuple(abs(b-p) for p in earlier)
        row = Row(tag, slow, start, before, f, y, rotated, e)
        rows[locator] = row
        print('case', *detail, y, *e, row.gain, e[5]-e[6])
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
        gains.append(summary(day, group)[-2])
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
    omissions.append(summary('assigned', [r for r in rows if r.start is not None]))
    return overall, omissions


def verdict(rows, overall, checks):
    balanced = sum(all(sum(r.slow == q for r in group) >= 5 for q in (0, 1))
                   for group in by_date(rows).values())
    slow_runs = {r.run for r in rows if r.slow and r.start is not None}
    print('balanced dates, assigned slow runs', balanced, len(slow_runs))
    if len(rows) < 20 or balanced < 2 or len(slow_runs) < 2:
        return 'insufficient'
    _, cue, persistence, always, rotation, *_, gain, prior = overall
    if gain <= 0 or cue >= always:
        return 'retire'
    if (gain >= .05 and cue < min(persistence, rotation) and gain > prior
            and all(c is not None and c[-2] > 0 for c in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = swing['markers'](root)
    data = {tag: sensors(root, tag) for x, y, _ in PAIRS for tag in (x, y)}
    print('verified ticks', {tag: len(series[0]) for tag, series in data.items()})
    cols = 'base cue persistence always rotated_error prior_base prior_cue prior_b prior_always prior_rotated gain prior_gain'
    print('case A A_line B B_line s t slow rotated start pre_tick before a0 b0 a b y', cols)
    print('filter B slow five history_loss spacing_loss missing scored')
    print('summary N slow W T L', cols, 'before_N before_mean')
    for shift, limit in [(0, .5), (-5, .5), (5, .5), (0, .1)]:
        print('scenario', shift, limit)
        rows = {}
        for x, y, offset in PAIRS:
            print('tags', x, y)
            matched = links(calls[x], calls[y], offset, limit)
            for a, b in [(x, y), (y, x)]:
                oriented = [(u, v) if a == x else (v, u) for u, v in matched]
                pairs = [(u, v) for u, v in oriented if u.role == 'A']
                rows.update(select(data[a][0], *data[b], pairs, shift, a, b))
        print('future hidden check passed')
        scores, omissions = report(list(rows.values()))
        if (shift, limit) == (0, .5):
            nominal, overall, checks = rows, scores, omissions
        else:
            checks.append(scores)
            common = sorted(rows.keys() & nominal.keys())
            print('lost', sorted(nominal.keys()-rows.keys()), 'added', sorted(rows.keys()-nominal.keys()))
            changed = [k for k in common if nominal[k] != rows[k]]
            print('changed', len(changed), changed)
            reversed_cases = [k for k in common if nominal[k].gain*rows[k].gain < 0]
            print('reversed', len(reversed_cases), reversed_cases)
    print('verdict', verdict(list(nominal.values()), overall, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
