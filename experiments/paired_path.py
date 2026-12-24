"""Replay paired-path-plan.md on three previously studied Dominica dates."""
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
    for x, y in valid:
        if (x, y) not in edges:
            print('link_loss', x.line, y.line, 'clock')
    degree = Counter(m for edge in edges for m in edge)
    credited = all(any(m.role == 'A' for m in seq) for seq in (xs, ys))
    out, excluded = [], Counter()
    for x, y in edges:
        if max(degree[x], degree[y]) > 1:
            reason = 'ambiguous'
        elif {x.role, y.role} != {'A', 'B'} or not credited:
            reason = 'roles'
        elif x in disputed or y in disputed:
            reason = 'disputed'
        elif len(x.gaps) != 4:
            reason = 'other clicks'
        else:
            out.append((x, y))
            continue
        excluded[reason] += 1
        print('link_loss', x.line, y.line, reason)
    print('links X Y valid edges exclusions five', len(xs), len(ys), len(valid),
          len(edges), dict(excluded), len(out))
    return out


def sensors(root, tag):
    path = swing['checked'](root, f'S06/sw15_{tag}prh10.mat')
    d = loadmat(path, squeeze_me=True, variable_names=['p', 'pitch', 'head', 'fs'])
    assert d['fs'] == 10 and d['head'].shape == d['pitch'].shape == d['p'].shape
    stop = {'078a': 355700, '090b': 324550}.get(tag)
    angles = np.column_stack((d['head'][:stop], d['pitch'][:stop])).astype(float)
    return angles, d['p'][:stop]


def retracing(data, end):
    if end < 59 or end >= len(data):
        return
    window = data[end-59:end+1]
    if not np.isfinite(window).all():
        return
    h, p = window.T
    vectors = np.column_stack((np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)))
    means = vectors.reshape(6, 10, 3).mean(axis=1)
    lengths = np.linalg.norm(means, axis=1)
    if np.any(lengths < .5):
        return
    unit = means / lengths[:, None]
    # The closing edge gives the endpoint angle.
    dots = (unit * np.roll(unit, -1, axis=0)).sum(axis=1)
    angles = np.degrees(np.arccos(np.clip(dots, -1, 1)))
    travel = angles[:5].sum()
    return float((travel-angles[5])/(travel+5))


def predecessor(pairs, u, v):
    candidates = [(x, y) for x, y in pairs
                  if 0 <= u.start-x.end <= 60 and y.end <= v.start]
    return max(candidates, key=lambda p: (p[0].end, p[0].line, p[1].line), default=None)


def run_start(depth, t):
    i = t
    while i >= 0 and np.isfinite(depth[i]) and depth[i] >= 20:
        i -= 1
    if i >= 0 and np.isfinite(depth[i]) and t-i >= 100:
        return i+1


def history(A, B, s, t):
    values = (retracing(A, s-50), retracing(B, t-50),
              retracing(A, s), retracing(B, t))
    if None not in values:
        return values


def predictions(a, b, stretch, rotated):
    m = (a+3*b)/4
    raised = m+.2*(1-m)
    return m, raised if stretch else m, b, raised, raised if rotated else m


class Row(NamedTuple):
    tag: str
    stretch: bool
    start: int | None
    before: float | None
    prior: tuple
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


def select(A, B, depth, pairs, shift, caller, tag, use_b=False):
    kept, counts = [], Counter()
    disagreements = 0
    for u, v in sorted(pairs, key=lambda pair: (floor(10*(pair[1].end+1)), pair[1].line)):
        locator = caller, u.line, tag, v.line
        previous = predecessor(pairs, u, v)
        if previous is None:
            print('no_prior', *locator)
            continue
        x, y = previous
        prior = x.line, y.line
        flag_a = sum(u.gaps) > sum(x.gaps)
        flag_b = sum(v.gaps) > sum(y.gaps)
        if flag_a != flag_b:
            disagreements += 1
            print('disagree', *locator, *prior, int(flag_a), int(flag_b))
        stretch = flag_b if use_b else flag_a
        counts[stretch, 'eligible_prior'] += 1
        s, t = floor(10*u.end)+shift, floor(10*(v.end+1))+shift
        f = history(A, B, s, t)
        assert f == history(A[:s+1], B[:t+1], s, t)
        if f is None:
            reason = 'history_loss'
        elif kept and t-kept[-1][0] < 50:
            reason = 'spacing_loss'
        else:
            kept.append((t, s, locator, prior, v.start, f, stretch))
            continue
        print(reason, *locator, *prior, s, t, int(stretch), f)
        counts[stretch, reason] += 1

    print('priors B total with_prior disagreements', tag, len(pairs),
          counts[True, 'eligible_prior']+counts[False, 'eligible_prior'], disagreements)
    rows = {}
    for i, (t, s, locator, prior, onset, f, stretch) in enumerate(kept):
        rotated = kept[i-1][-1]
        a0, b0, a, b = f
        predicted = predictions(a, b, stretch, rotated)
        earlier = predictions(a0, b0, stretch, rotated)
        pre = ceil(10*onset)-1+shift
        before = retracing(B, pre)
        start = run_start(depth, t)
        y = retracing(B, t+50)
        detail = (*locator, *prior, s, t, int(stretch), int(rotated), start, pre, before, *f)
        if y is None:
            counts[stretch, 'missing'] += 1
            print('missing', *detail)
            continue
        counts[stretch, 'scored'] += 1
        e = tuple(abs(y-p) for p in predicted) + tuple(abs(b-p) for p in earlier)
        row = Row(tag, stretch, start, before, prior, f, y, rotated, e)
        rows[locator] = row
        print('case', *detail, y, *e, row.gain, e[5]-e[6])
    for stretch in (0, 1):
        print('filter', tag, stretch, *(counts[stretch, k] for k in
              ('eligible_prior', 'history_loss', 'spacing_loss', 'missing', 'scored')))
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
    print(label, len(rows), sum(r.stretch for r in rows),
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
        for q in (0, 1):
            summary(f'{day} stretch={q}', [r for r in group if r.stretch == q])
        for tag in sorted({r.tag for r in group}):
            summary(f'B={tag}', [r for r in group if r.tag == tag])
            for q in (0, 1):
                summary(f'{tag} stretch={q}', [r for r in group if r.tag == tag and r.stretch == q])
    for q in (0, 1):
        summary(f'stretch={q}', [r for r in rows if r.stretch == q])
    flips = [sum(s*g for s, g in zip(signs, gains))
             for signs in product((-1, 1), repeat=len(gains))]
    tail = sum(x >= sum(gains) for x in flips)
    print('tail', tail, len(flips), tail/len(flips))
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
    balanced = sum(all(sum(r.stretch == q for r in group) >= 5 for q in (0, 1))
                   for group in by_date(rows).values())
    stretch_runs = {r.run for r in rows if r.stretch and r.start is not None}
    print('balanced dates, assigned stretch runs', balanced, len(stretch_runs))
    if len(rows) < 20 or balanced < 2 or len(stretch_runs) < 2:
        return 'insufficient'
    _, cue, persistence, always, rotation, *_, gain, prior = overall
    if gain <= 0 or cue >= always:
        return 'retire'
    if (gain >= .01 and cue < min(persistence, rotation) and gain > prior
            and all(c is not None and c[-2] > 0 for c in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = swing['markers'](root)
    data = {tag: sensors(root, tag) for x, y, _ in PAIRS for tag in (x, y)}
    print('verified ticks', {tag: len(series[0]) for tag, series in data.items()})
    cols = 'base cue persistence always rotated_error prior_base prior_cue prior_b prior_always prior_rotated gain prior_gain'
    print('case A A_line B B_line prior_A prior_B s t stretch rotated start pre_tick before a0 b0 a b y', cols)
    print('filter B stretch eligible_prior history_loss spacing_loss missing scored')
    print('summary N stretch W T L', cols, 'before_N before_mean')
    for shift, limit, use_b in [(0, .5, 0), (0, .5, 1), (-5, .5, 0), (5, .5, 0), (0, .1, 0)]:
        print('scenario shift limit use_b', shift, limit, use_b)
        rows = {}
        for x, y, offset in PAIRS:
            print('tags', x, y)
            matched = links(calls[x], calls[y], offset, limit)
            for a, b in [(x, y), (y, x)]:
                oriented = [(u, v) if a == x else (v, u) for u, v in matched]
                pairs = [(u, v) for u, v in oriented if u.role == 'A']
                rows.update(select(data[a][0], *data[b], pairs, shift, a, b, use_b))
        print('future hidden check passed')
        scores, omissions = report(list(rows.values()))
        if (shift, limit, use_b) == (0, .5, 0):
            nominal, overall, checks = rows, scores, omissions
        else:
            if use_b:
                assert rows.keys() == nominal.keys()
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
