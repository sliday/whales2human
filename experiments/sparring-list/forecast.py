"""T-678 on one pair of tracks. Times are integer ticks. Losses use fractions."""
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as F
from math import lcm
from typing import NamedTuple


NAMES = ("Ali", "Daren")


class Clock(NamedTuple):
    unit: int          # ticks per millisecond
    end: int           # time span in ticks
    margin: int = 0    # A only, pooled marks must be farther apart than this


def gaps(times, clock):
    ds = [b - a for a, b in zip(times, times[1:])]
    if all(50 * clock.unit <= d <= 600 * clock.unit for d in ds):
        return ds


def predict_next(history, clock, now):
    """Choose the earlier projection. Switch only on a close projected repeat."""
    projection = []
    for past in history:
        if len(past) < 4 or now - past[-1] > 600 * clock.unit:
            return "history"
        ds = gaps(past[-4:], clock)
        if not ds:
            return "history"
        projection.append(past[-1] + sorted(ds)[1])
    last = sorted((t, i) for i, xs in enumerate(history) for t in xs[-3:])[-3:]
    if min(b[0] - a[0] for a, b in zip(last, last[1:])) <= clock.margin:
        return "order"
    diff = projection[0] - projection[1]
    if not diff:
        return "projection"
    base = int(diff > 0)
    if last[-1][1] == last[-2][1] == base and abs(diff) < 50 * clock.unit:
        return base, 1 - base
    return base, base


class Choice(NamedTuple):
    grid: int
    base: int
    cue: int
    truth: int
    ranks: tuple


def next_track(tracks, clock):
    """A. Track changes count before the target is checked and after it qualifies."""
    u = clock.unit
    tally, records = Counter(), []
    switches = attempts = 0
    for j, t in enumerate(range(1500 * u, clock.end - 500 * u + 1, 250 * u)):
        tally["grid"] += 1
        indices = [bisect_right(s, t) for s in tracks]
        history = tuple(s[:i] for s, i in zip(tracks, indices))
        call = predict_next(history, clock, t)
        if isinstance(call, str):
            tally[call] += 1
            continue
        attempts += 1
        switches += call[0] != call[1]
        future = sorted((s[i], k) for k, (s, i) in enumerate(zip(tracks, indices)) if i < len(s))
        if not future or future[0][0] > t + 500 * u:
            tally["censored"] += 1
            continue
        if len(future) == 2 and future[0][0] == future[1][0]:
            tally["tie"] += 1
            continue
        truth = future[0][1]
        ranks = tuple((k, r) for k, i in enumerate(indices) for r in range(i-4, i))
        records.append(Choice(j, *call, truth, ranks + ((truth, indices[truth]),)))
    n = len(records)
    assert tally.total() - tally["grid"] + n == tally["grid"]
    a = sum(r.base == r.truth for r in records)
    b = sum(r.cue == r.truth for r in records)
    changed = sum(r.base != r.cue for r in records)
    support = changed >= 5
    result = dict(n=n, base=a, cue=b, changed=changed, issued=attempts,
                  issued_changes=switches, support=support, gain=F(b-a, n) if n else None,
                  meets=support and 20 * (b-a) >= n)
    return dict(tally), records, result


class Gap(NamedTuple):
    role: int
    j: int
    t: int
    prev: int
    p: F
    y: int

    def saving(self):
        w = min(F(1, 10), 1 - self.p)
        return w * (2 * (self.y - self.p) - w)


def histories(role, xs, clock, last=None):
    """Use all resolved own outcomes, including ones with no recent partner."""
    tally, trials = Counter(), []
    successes = 0
    for j, t in enumerate(xs):
        if j < 4 or t > clock.end - 600 * clock.unit or not (ds := gaps(xs[j-4:j+1], clock)):
            tally["history"] += 1
            continue
        p = F(1 + successes, 2 + len(trials))
        if j + 1 < len(xs):
            y = int(4 * (xs[j+1] - t) > 3 * sum(sorted(ds)[1:3]))
        elif last is not None:
            y = last    # sensitivity on a terminal case only
        else:
            tally["censored"] += 1
            continue
        trials.append(Gap(role, j, t, xs[j-1], p, y))
        successes += y
    return tally, trials


def classify(trial, partner, clock):
    """Only partner marks strictly before t. Take the earlier one in a tie."""
    n = bisect_left(partner, trial.t)
    if not n or trial.t - partner[n-1] > 600 * clock.unit:
        return "no recent", None
    k = bisect_left(partner, trial.prev, 0, n)
    if k == n or (k and trial.prev - partner[k-1] <= partner[k] - trial.prev):
        k -= 1
    distance = abs(partner[k] - trial.prev)
    if distance <= 40 * clock.unit:
        return "near", k
    if distance >= 80 * clock.unit:
        return "far", k
    return "middle", k


def shifts(xs, low, high, step_span=None):
    """Keep zero as observed, including any mark at the right endpoint."""
    yield xs
    period = high - low
    length = period if step_span is None else step_span
    step = length // 100 if length % 100 == 0 else F(length, 100)
    for k in range(1, 100):
        delta = (k * step) % period
        cut = bisect_left(xs, high - delta)
        yield (tuple(x + delta - period for x in xs[cut:]) +
               tuple(x + delta for x in xs[:cut]))


def long_gap(tracks, clock, active=False, originally_scored=False, last=(None, None), full_step=False):
    """B. Re-evaluate proximity on every rotation using the original own histories."""
    lo, hi = 0, clock.end
    if active:
        lo, hi = min(xs[0] for xs in tracks), max(xs[-1] for xs in tracks)
    counts, rows, classes = [], [], {}
    totals = [F(0)] * 100
    loss = F(0)
    for role, xs in enumerate(tracks):
        partner = tracks[1-role]
        missed, trials = histories(role, xs, clock, last[role])
        totals_by_class = {k: dict(n=0, positive=0) for k in ("near", "far", "middle", "no recent")}
        eligible = []
        for trial in trials:
            label, rank = classify(trial, partner, clock)
            totals_by_class[label]["n"] += 1
            totals_by_class[label]["positive"] += trial.y
            if label in ("near", "far"):
                loss += (trial.y - trial.p)**2
                rows.append((trial, label, rank))
                eligible.append(trial)
        assert missed.total() + len(trials) == len(xs)
        counts.append(dict(missed | Counter({k: t["n"] for k, t in totals_by_class.items()})))
        classes[NAMES[role]] = totals_by_class
        if originally_scored:   # alternate reading only
            trials = eligible
        # Multiply by one common denominator before the 100 sums.
        costs = [tr.saving() for tr in trials]
        den = lcm(*(w.denominator for w in costs))
        scaled = [int(w * den) for w in costs]
        for k, z in enumerate(shifts(partner, lo, hi, clock.end if full_step else None)):
            s = sum(w for tr, w in zip(trials, scaled) if classify(tr, z, clock)[0] == "near")
            totals[k] += F(s, den)
    n = len(rows)
    near = [tr for tr, label, _ in rows if label == "near"]
    assert sum((tr.saving() for tr in near), F(0)) == totals[0]
    beat = sum(totals[0] - v > F(1, 10**12) for v in totals[1:])
    support = min(len(near), n-len(near)) >= 5
    result = dict(n=n, near=len(near), far=n-len(near), near_long=sum(t.y for t in near),
                  far_long=sum(t.y for t, lab, _ in rows if lab == "far"),
                  base=loss/n if n else None, cue=(loss-totals[0])/n if n else None,
                  gain=totals[0]/n if n else None, beat=beat, support=support,
                  meets=support and 200 * totals[0] >= n and beat >= 95)
    return counts, rows, classes, result
