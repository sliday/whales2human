"""Replay paired-quiet-plan.md on three previously studied Dominica dates."""
from collections import Counter, defaultdict
from decimal import Decimal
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
    edge_set = set(edges)
    for x, y in valid:
        if (x, y) not in edge_set:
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
    d = loadmat(path, squeeze_me=True, variable_names=['p', 'A', 'fs'])
    assert d['fs'] == 10 and d['A'].shape == (len(d['p']), 3)
    stop = {'078a': 355700, '090b': 324550}.get(tag)
    return d['A'][:stop].astype(float), d['p'][:stop]


def quiet(data, end, vector=False):
    if end < 49 or end >= len(data):
        return
    window = data[end-49:end+1]
    if not np.isfinite(window).all():
        return
    if vector:
        steps = np.linalg.norm(np.diff(window, axis=0), axis=1)
    else:
        steps = np.abs(np.diff(np.linalg.norm(window, axis=1)))
    return float(steps.mean())


def irregularity(mark):
    # The pinned five-click gaps round-trip through str(float).
    gaps = [Decimal(str(g)) for g in mark.gaps]
    return max(gaps)-min(gaps), sum(gaps)


def regularizes(previous, current):
    old, old_sum = irregularity(previous)
    new, new_sum = irregularity(current)
    return new*old_sum < old*new_sum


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


def history(A, B, s, t, ja, jb, vector):
    return (quiet(A, ja-50, vector), quiet(B, jb-50, vector),
            quiet(A, ja, vector), quiet(B, jb, vector),
            quiet(A, s, vector), quiet(B, t, vector))


def predictions(a, b, regular, rotated):
    m = (a+3*b)/4
    cut = .8*m
    return m, cut if regular else m, b, cut, cut if rotated else m, m if regular else cut


class Row(NamedTuple):
    tag: str
    regular: bool
    start: int | None
    prior: tuple
    history: tuple
    outcome: float
    rotated: bool
    errors: tuple
    burst: tuple
    first: bool
    phase: int | None = None

    @property
    def gain(self):
        return self.errors[0]-self.errors[1]

    @property
    def run(self):
        return self.tag, self.start


def freeze(A, B, depth, pairs, shift, caller, tag, use_b=False, vector=False):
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
        flag_a = regularizes(x, u)
        flag_b = regularizes(y, v)
        if flag_a != flag_b:
            disagreements += 1
            print('disagree', *locator, *prior, int(flag_a), int(flag_b))
        regular = flag_b if use_b else flag_a
        counts[regular, 'eligible_prior'] += 1
        s, t = floor(10*u.end)+shift, floor(10*(v.end+1))+shift
        ja, jb = ceil(10*u.start)-1+shift, ceil(10*v.start)-1+shift
        f = history(A, B, s, t, ja, jb, vector)
        if None in f:
            print('history_loss', *locator, *prior, s, t, ja, jb, int(regular), *f)
            counts[regular, 'history_loss'] += 1
        else:
            kept.append((t, s, locator, prior, ja, jb, f, regular))

    print('priors B total with_prior disagreements', tag, len(pairs),
          counts[True, 'eligible_prior']+counts[False, 'eligible_prior'], disagreements)
    issues = {}
    for i, (t, s, locator, prior, ja, jb, f, regular) in enumerate(kept):
        rotated = kept[i-1][-1]
        a0, b0, _, _, a, b = f
        predicted = predictions(a, b, regular, rotated)
        earlier = predictions(a0, b0, regular, rotated)
        hidden = history(A[:s+1], B[:t+1], s, t, ja, jb, vector)
        assert f == hidden
        assert predicted == predictions(*hidden[-2:], regular, rotated)
        assert earlier == predictions(*hidden[:2], regular, rotated)
        start = run_start(depth, t)
        first = i == 0 or t-kept[i-1][0] >= 50
        if first:
            burst = tag, locator[-1]
        phase = None if start is None else int(np.sign(depth[t]-depth[t-50]))
        detail = (*locator, *prior, s, t, ja, jb, int(regular), int(rotated),
                  burst[1], int(first), start, phase, *f, *predicted, *earlier)
        issues[locator] = (t, regular, burst, first, prior, f, start, rotated,
                           predicted, earlier, phase, detail)
    return issues, counts


def score(B, tag, vector, issues, counts):
    rows = {}
    for locator, issue in issues.items():
        (t, regular, burst, first, prior, f, start, rotated,
         predicted, earlier, phase, detail) = issue
        y = quiet(B, t+50, vector)
        if y is None:
            counts[regular, 'missing'] += 1
            print('missing', *detail)
            continue
        counts[regular, 'scored'] += 1
        e = tuple(abs(y-p) for p in predicted) + tuple(abs(f[3]-p) for p in earlier)
        row = Row(tag, regular, start, prior, f, y, rotated, e, burst, first, phase)
        rows[locator] = row
        print('case', *detail, y, *e, row.gain, e[6]-e[7])
    for regular in (0, 1):
        print('filter', tag, regular, *(counts[regular, k] for k in
              ('eligible_prior', 'history_loss', 'missing', 'scored')))
    return rows


def by_date(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r.tag[:3]].append(r)
    return groups


def weighted(rows, value, equal_cases):
    days = []
    for group in by_date(rows).values():
        bursts = defaultdict(list)
        for r in group:
            bursts[r.burst].append(value(r))
        units = [value(r) for r in group] if equal_cases else [
            np.mean(values, axis=0) for values in bursts.values()]
        days.append(np.mean(units, axis=0))
    return np.mean(days, axis=0)


def summary(label, rows, equal_cases=False):
    if not rows:
        print(label, 'empty')
        return
    scores = weighted(rows, lambda r: (*r.errors, r.gain, r.errors[6]-r.errors[7]), equal_cases)
    print(label, len(rows), len({r.burst for r in rows}), sum(r.regular for r in rows),
          *(sum(np.sign(r.gain) == sign for r in rows) for sign in (1, 0, -1)),
          *map(float, scores))
    return scores


def phase_check(rows):
    cells = defaultdict(list)
    for r in rows:
        if r.start is not None:
            cells[r.run, r.phase].append(r)
    matched = []
    for key, group in sorted(cells.items()):
        both = len({r.regular for r in group}) == 2
        summary(f'cell {key} both={both}', group)
        if both:
            matched.extend(group)
    dates = by_date(matched)
    print('phase coverage dates', sorted(dates), 'unassigned',
          sum(r.start is None for r in rows), 'single-class',
          sum(map(len, cells.values()))-len(matched))
    for day, group in dates.items():
        summary('phase '+day, group)
    scores = summary('phase union', matched)
    return scores if len(dates) >= 2 else None


def report(rows):
    if not rows:
        print('no scored cases')
        return None, [None]
    overall = summary('overall', rows)
    dates = by_date(rows)
    gains, omissions = [], []
    for day, group in dates.items():
        gains.append(summary(day, group)[-2])
        omissions.append(summary('omit '+day, [r for r in rows if r.tag[:3] != day]))
        for q in (0, 1):
            summary(f'{day} regular={q}', [r for r in group if r.regular == q])
        for tag in sorted({r.tag for r in group}):
            summary(f'B={tag}', [r for r in group if r.tag == tag])
            for q in (0, 1):
                summary(f'{tag} regular={q}', [r for r in group if r.tag == tag and r.regular == q])
    for q in (0, 1):
        summary(f'regular={q}', [r for r in rows if r.regular == q])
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
    omissions.append(summary('equal_cases', rows, True))
    omissions.append(summary('first', [r for r in rows if r.first]))
    omissions.append(phase_check(rows))
    return overall, omissions


def verdict(rows, overall, checks):
    balanced = sum(all(sum(r.regular == q for r in group) >= 5 for q in (0, 1))
                   for group in by_date(rows).values())
    regular_runs = {r.run for r in rows if r.regular and r.start is not None}
    print('balanced dates, assigned regular runs', balanced, len(regular_runs))
    if len({r.burst for r in rows}) < 20 or balanced < 2 or len(regular_runs) < 2:
        return 'insufficient'
    base, cue, b, always, rotation, complement, *_, gain, prior = overall
    if gain <= 0 or cue >= always:
        return 'retire'
    if (gain >= base/20 and cue < min(b, rotation, complement) and gain > prior
            and all(c is not None and c[-2] > 0 for c in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = swing['markers'](root)
    data = {tag: sensors(root, tag) for x, y, _ in PAIRS for tag in (x, y)}
    print('verified ticks', {tag: len(series[0]) for tag, series in data.items()})
    names = ('base', 'cue', 'b', 'always', 'rotation', 'complement')
    models = names + tuple('pre_'+name for name in names)
    errors = tuple('err_'+name for name in models) + ('gain', 'pre_gain')
    print('case A A_line B B_line prior_A prior_B s t jA jB regular rotated',
          'burst_B_line first start phase a0 b0 pre_A pre_B a b',
          *('pred_'+name for name in models), 'y', *errors)
    print('filter B regular eligible_prior history_loss missing scored')
    print('summary N bursts regular W T L', *errors)
    for shift, limit, use_b, vector in [
            (0, .5, 0, 0), (0, .5, 1, 0), (0, .5, 0, 1),
            (-5, .5, 0, 0), (5, .5, 0, 0), (0, .1, 0, 0)]:
        print('scenario shift limit use_b vector', shift, limit, use_b, vector)
        frozen = {}
        for x, y, offset in PAIRS:
            print('tags', x, y)
            matched = links(calls[x], calls[y], offset, limit)
            for a, b in [(x, y), (y, x)]:
                oriented = [(u, v) if a == x else (v, u) for u, v in matched]
                pairs = [(u, v) for u, v in oriented if u.role == 'A']
                frozen[b] = freeze(data[a][0], *data[b], pairs, shift, a, b, use_b, vector)
        print('future hidden check passed')
        eligible = {k for issues, _ in frozen.values() for k in issues}
        rows = {}
        for tag, (issues, counts) in frozen.items():
            rows.update(score(data[tag][0], tag, vector, issues, counts))
        scores, omissions = report(list(rows.values()))
        if (shift, limit, use_b, vector) == (0, .5, 0, 0):
            original = eligible
            nominal, overall, checks = rows, scores, omissions
        else:
            if use_b:
                assert rows.keys() == nominal.keys()
            checks.append(scores)
            print('eligible lost', sorted(original-eligible), 'added', sorted(eligible-original))
            common = sorted(rows.keys() & nominal.keys())
            print('lost', sorted(nominal.keys()-rows.keys()), 'added', sorted(rows.keys()-nominal.keys()))
            changed = [k for k in common if nominal[k] != rows[k]]
            print('changed', len(changed), changed)
            sign_changed_cases = [k for k in common if np.sign(nominal[k].gain) != np.sign(rows[k].gain)]
            if scores is not None and overall is not None:
                print('overall sign changed', bool(np.sign(scores[-2]) != np.sign(overall[-2])))
            print('sign_changed', len(sign_changed_cases), sign_changed_cases)
    print('verdict', verdict(list(nominal.values()), overall, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
