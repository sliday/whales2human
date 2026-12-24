"""All possible A issue times and upper bounds for additive B forecasts."""
from bisect import bisect_left
from collections import Counter
from fractions import Fraction as F
from typing import NamedTuple

from forecast import histories, predict_next


class Interval(NamedTuple):
    left: int
    right: int
    inclusive: bool
    change: int    # gain in correct choices at each issue time in the interval


def opportunities(tracks, clock):
    u, end, _ = clock
    events = sorted({0} | set(tracks[0]) | set(tracks[1]))
    cells, counts = [], Counter()
    for t, s in zip(events, events[1:]):
        left = max(t, 1500*u, s-500*u)
        if left >= s or left > end-500*u:
            continue
        past = tuple(xs[:bisect_left(xs, s)] for xs in tracks)
        call = predict_next(past, clock, left)
        if isinstance(call, str) or all(s in xs for xs in tracks):
            continue
        # The forecast holds until a history expires, the horizon ends or the next mark.
        right = min(s, end-500*u, *(xs[-1] + 600*u for xs in past))
        assert right >= left
        base, cue = call
        truth = int(s in tracks[1])
        change = int(cue == truth) - int(base == truth)
        cells.append(Interval(left, right, right != s, change))
        counts["valid"] += 1
        counts["switch_targets"] += bool(change)
        i = int(past[0][-1] < past[1][-1])
        x, y = past[i], past[1-i]
        if x[-2] > y[-1]:
            counts["double"] += 1
            diff = recent_median(y) - recent_median(x)
            counts["faster_by_gap"] += diff > x[-1] - x[-2]
            counts["without_50"] += diff > x[-1] - y[-1]
            assert bool(change) == (0 < diff - x[-1] + y[-1] < 50*u)
        else:
            assert not change
    keys = ("valid", "double", "faster_by_gap", "without_50", "switch_targets")
    return cells, {k: counts[k] for k in keys}


def recent_median(xs):
    return sorted(b-a for a, b in zip(xs[-4:], xs[-3:]))[1]


def count(cells, u, phase):
    grid = (1500 + phase) * u
    step = 250*u
    n = switches = change = 0
    for left, right, closed, diff in cells:
        first = -((grid-left) // step)
        last = (right-grid) // step if closed else -((grid-right) // step)-1
        m = max(0, last-first+1)
        n += m
        switches += m * abs(diff)
        change += m * diff
    return n, switches, F(change, n) if n else None


def phase_report(scenes, check, targets=False):
    """Use endpoints and intervals. Do not export the phases of individual marks."""
    cuts = {F(0), F(250)}
    for cells, u in scenes:
        cuts.update(F(t % (250*u), u) for x in cells for t in (x.left, x.right))
    cuts = sorted(cuts)
    phases = [f for a,b in zip(cuts,cuts[1:]) for f in (a,(a+b)/2)]
    sweep = [[count(c, u, f) for c, u in scenes] for f in phases]
    stats = []
    for i, ref in enumerate(check):
        assert sweep[0][i] == (ref["n"], ref["changed"], ref["gain"])
        counts = [row[i][1] for row in sweep]
        best = max((row[i][2] for row in sweep if row[i][1] >= 5), default=None)
        cells, u = scenes[i]
        choice = dict(min_changes=min(counts), max_changes=max(counts), best_gain=best)
        if targets:
            distinct = [sum(bool(count([cell], u, phase)[1]) for cell in cells if cell.change)
                        for phase, row in zip(phases, sweep)
                        if row[i][1] >= 5 and row[i][2] == best]
            choice["distinct_at_best"] = (min(distinct), max(distinct)) if distinct else None
        stats.append(choice)
    passed = any(all(c >= 5 and g >= F(1, 20) for _, c, g in row) for row in sweep)
    return dict(scenes=stats, common_pass=passed)


def fixed(near):
    """Maximize the exact sum with the original starting probabilities."""
    cuts = sorted({F(0), F(1)} | {1-tr.p for tr in near})
    choices = set(cuts)
    for low, high in zip(cuts, cuts[1:]):
        active = [tr.y-tr.p for tr in near if 1-tr.p >= high]
        if active:
            choices.add(min(high, max(low, sum(active)/len(active))))

    def saved(a):
        total = F(0)
        for tr in near:
            w = min(a, 1-tr.p)
            total += w * (2*(tr.y-tr.p) - w)
        return total

    value, a = max((saved(x), -x) for x in choices)
    return value, -a


def ceilings(records, tracks, clock):
    """Best common increase. Also allow arbitrary starting probabilities up to each cap."""
    if not records:
        return {}
    history = [histories(i, xs, clock)[1] for i, xs in enumerate(tracks)]
    near = [tr for tr, label, _ in records if label == "near"]
    caps = []
    for tr in near:
        y = sum(prev.y for prev in history[tr.role] if prev.j < tr.j)
        caps.append(F(1+y, 2+y))
    largest = max(caps, default=F(0))
    n, N, L = len(records), len(near), sum(tr.y for tr in near)
    value, a = fixed(near)
    result = dict(fixed=value/n, a=a, common_cap=largest, bounds={})
    w = F(1, 10)
    for u in (F(9, 10), F(19, 20), F(99, 100), F(1), largest):
        tenth = L*w*(2-w) - (N-L)*min(w*w, 1-u*u)
        best = max(F(L*L, N), L - (N-L)*(1-u*u)) if N else F(0)
        result["bounds"][str(u)] = dict(tenth=tenth/n, best=best/n,
                                         fails_tenth=200*tenth < n, fails_best=200*best < n)
    return result
