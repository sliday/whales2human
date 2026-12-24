"""Replay paired-reversal-plan.md on three previously studied Dominica dates."""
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


def alternation(data, end, half_seconds=False):
    """Normalized contrast between successive changes of block means."""
    if end < 49 or end >= len(data):
        return
    window = data[end-49:end+1]
    if not np.isfinite(window).all():
        return
    means = window.reshape(-1, 5 if half_seconds else 10, 3).mean(axis=1)
    steps = np.diff(means, axis=0)
    u, v = steps[:-1], steps[1:]
    denom = 2*np.sum(u*u + v*v)
    if denom > 0:
        return float(np.sum((u-v)**2)/denom)


def span(mark):
    # All five-click ICIs in the pinned CSV round-trip through str(float).
    return sum(Decimal(str(gap)) for gap in mark.gaps)


def shortened(previous, current):
    return span(previous) - span(current) > Decimal('.004')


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


def history(A, B, s, t, half_seconds):
    values = (alternation(A, s-50, half_seconds), alternation(B, t-50, half_seconds),
              alternation(A, s, half_seconds), alternation(B, t, half_seconds))
    if None not in values:
        return values


def predictions(a, b, shorter, rotated):
    m = (a+3*b)/4
    raised = m + .2*(1-m)
    return m, raised if shorter else m, b, raised, raised if rotated else m, .5


class Row(NamedTuple):
    tag: str
    shorter: bool
    start: int | None
    before: float | None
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


def freeze(A, B, depth, pairs, shift, caller, tag, use_b=False, half_seconds=False):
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
        flag_a = shortened(x, u)
        flag_b = shortened(y, v)
        if flag_a != flag_b:
            disagreements += 1
            print('disagree', *locator, *prior, int(flag_a), int(flag_b))
        shorter = flag_b if use_b else flag_a
        counts[shorter, 'eligible_prior'] += 1
        s, t = floor(10*u.end)+shift, floor(10*(v.end+1))+shift
        f = history(A, B, s, t, half_seconds)
        if f is None:
            print('history_loss', *locator, *prior, s, t, int(shorter))
            counts[shorter, 'history_loss'] += 1
        else:
            kept.append((t, s, locator, prior, v.start, f, shorter))

    print('priors B total with_prior disagreements', tag, len(pairs),
          counts[True, 'eligible_prior']+counts[False, 'eligible_prior'], disagreements)
    issues = {}
    for i, (t, s, locator, prior, onset, f, shorter) in enumerate(kept):
        rotated = kept[i-1][-1]
        a0, b0, a, b = f
        predicted = predictions(a, b, shorter, rotated)
        earlier = predictions(a0, b0, shorter, rotated)
        pre = ceil(10*onset)-1+shift
        before = alternation(B, pre, half_seconds)
        hidden = history(A[:s+1], B[:t+1], s, t, half_seconds)
        assert predicted == predictions(*hidden[2:], shorter, rotated)
        assert earlier == predictions(*hidden[:2], shorter, rotated)
        start = run_start(depth, t)
        first = i == 0 or t-kept[i-1][0] >= 50
        if first:
            burst = tag, locator[-1]
        phase = None if start is None else int(np.sign(depth[t]-depth[t-50]))
        detail = (*locator, *prior, s, t, int(shorter), int(rotated), burst[1], start, phase, pre, before, *f)
        issues[locator] = (t, shorter, burst, first, prior, f, before, start, rotated,
                           predicted, earlier, phase, detail)
    return issues, counts


def score(B, tag, half_seconds, issues, counts):
    rows = {}
    for locator, issue in issues.items():
        (t, shorter, burst, first, prior, f, before, start, rotated,
         predicted, earlier, phase, detail) = issue
        b = f[-1]
        y = alternation(B, t+50, half_seconds)
        if y is None:
            counts[shorter, 'missing'] += 1
            print('missing', *detail)
            continue
        counts[shorter, 'scored'] += 1
        e = tuple(abs(y-p) for p in predicted) + tuple(abs(b-p) for p in earlier)
        row = Row(tag, shorter, start, before, prior, f, y, rotated, e, burst, first, phase)
        rows[locator] = row
        print('case', *detail, y, *e, row.gain, e[6]-e[7])
    for shorter in (0, 1):
        print('filter', tag, shorter, *(counts[shorter, k] for k in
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
    before = [r for r in rows if r.before is not None]
    print(label, len(rows), len({r.burst for r in rows}), sum(r.shorter for r in rows),
          *(sum(np.sign(r.gain) == sign for r in rows) for sign in (1, 0, -1)),
          *map(float, scores.round(9)), len(before),
          weighted(before, lambda r: r.before, equal_cases) if before else None)
    return scores


def phase_check(rows):
    cells = defaultdict(list)
    for r in rows:
        if r.start is not None:
            cells[r.run, r.phase].append(r)
    matched = []
    for key, group in sorted(cells.items()):
        both = len({r.shorter for r in group}) == 2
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
            summary(f'{day} shorter={q}', [r for r in group if r.shorter == q])
        for tag in sorted({r.tag for r in group}):
            summary(f'B={tag}', [r for r in group if r.tag == tag])
            for q in (0, 1):
                summary(f'{tag} shorter={q}', [r for r in group if r.tag == tag and r.shorter == q])
    for q in (0, 1):
        summary(f'shorter={q}', [r for r in rows if r.shorter == q])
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
    balanced = sum(all(sum(r.shorter == q for r in group) >= 5 for q in (0, 1))
                   for group in by_date(rows).values())
    shorter_runs = {r.run for r in rows if r.shorter and r.start is not None}
    print('balanced dates, assigned shorter runs', balanced, len(shorter_runs))
    if len({r.burst for r in rows}) < 20 or balanced < 2 or len(shorter_runs) < 2:
        return 'insufficient'
    _, cue, b, always, rotation, constant, *_, gain, prior = overall
    if gain <= 0 or cue >= always:
        return 'retire'
    if (gain >= .01 and cue < min(b, rotation, constant) and gain > prior
            and all(c is not None and c[-2] > 0 for c in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = swing['markers'](root)
    data = {tag: sensors(root, tag) for x, y, _ in PAIRS for tag in (x, y)}
    print('verified ticks', {tag: len(series[0]) for tag, series in data.items()})
    cols = 'base cue b always rotated_error half prior_base prior_cue prior_b prior_always prior_rotated prior_half gain prior_gain'
    print('case A A_line B B_line prior_A prior_B s t shorter rotated burst_B_line start phase pre_tick before a0 b0 a b y', cols)
    print('filter B shorter eligible_prior history_loss missing scored')
    print('summary N bursts shorter W T L', cols, 'before_N before_mean')
    for shift, limit, use_b, half_seconds in [
            (0, .5, 0, 0), (0, .5, 1, 0), (0, .5, 0, 1),
            (-5, .5, 0, 0), (5, .5, 0, 0), (0, .1, 0, 0)]:
        print('scenario shift limit use_b half_seconds', shift, limit, use_b, half_seconds)
        frozen = {}
        for x, y, offset in PAIRS:
            print('tags', x, y)
            matched = links(calls[x], calls[y], offset, limit)
            for a, b in [(x, y), (y, x)]:
                oriented = [(u, v) if a == x else (v, u) for u, v in matched]
                pairs = [(u, v) for u, v in oriented if u.role == 'A']
                frozen[b] = freeze(data[a][0], *data[b], pairs, shift, a, b, use_b, half_seconds)
        print('future hidden check passed')
        eligible = {k for issues, _ in frozen.values() for k in issues}
        rows = {}
        for tag, (issues, counts) in frozen.items():
            rows.update(score(data[tag][0], tag, half_seconds, issues, counts))
        scores, omissions = report(list(rows.values()))
        if (shift, limit, use_b, half_seconds) == (0, .5, 0, 0):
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
