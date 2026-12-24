"""T-2263. Reconstruct T-1866, then forecast using first clicks and gaps only."""
import argparse
import csv
import hashlib
import math
import random
import re
from collections import Counter, defaultdict
from functools import reduce
from itertools import combinations
from operator import add
from pathlib import Path
from statistics import fmean, median
from typing import NamedTuple

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
PRIMARY = "106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 115b 133b 134a".split()
ALTERNATE = "106b 114a 119b 061b 078c 085a 090b 091a 097a 100a 115b 133a 134a".split()


class Call(NamedTuple):
    line: int
    rec: str
    role: str
    t: float
    gaps: tuple

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def day(self):
        return self.tag[:3]


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Wrong S01 dialogue CSV. Check the source ledger.")
    with path.open(encoding="utf-8-sig", newline="") as source:
        for i, r in enumerate(csv.DictReader(source), 2):
            rec, role, t = r["REC"].strip(), r["Whale"].strip(), float(r["TsTo"])
            assert re.match(r"^sw\d{3}[a-z]", rec) and math.isfinite(t)
            assert role and role.lower() not in ("na", "#n/a")
            n = int(r["nClicks"])
            gaps = tuple(float(r[f"ICI{k}"] or "nan") for k in range(1, n))
            yield Call(i, rec, role, t, gaps)


def groups(records, key):
    result = defaultdict(list)
    for r in records:
        result[key(r)].append(r)
    return result


def means(rows):
    return tuple(map(fmean, zip(*rows)))


def fmt(values):
    return " ".join(f"{v:.8f}" for v in values)


def retained(raw, cross):
    within, across = defaultdict(list), defaultdict(list)
    excluded = Counter()
    for c in raw:
        n = len(c.gaps)
        if n < 2 or not all(math.isfinite(g) and g >= .015 for g in c.gaps):
            excluded["invalid"] += 1
            continue

        def match(other):
            return all(abs(x-y) <= .002 for x, y in zip(c.gaps, other.gaps))

        if any(match(d) for d in within[c.rec, n]):
            excluded["within"] += 1
            continue
        within[c.rec, n].append(c)
        if cross and any(c.tag != d.tag and match(d) for d in across[c.day, n]):
            excluded["cross"] += 1
            continue
        across[c.day, n].append(c)
        yield c
    print("excluded", dict(excluded))


def kind(c):
    limit = 1.5 * median(c.gaps)
    return len(c.gaps), tuple(g > limit for g in c.gaps)


def audit(raw, cross, guard, details):
    """Partition each B's contrast before averaging. Empty bins contribute zero."""
    calls = list(retained(raw, cross))
    z = {c: math.log(fmean(c.gaps)) for c in calls}
    for group in groups(calls, kind).values():
        center = fmean(z[c] for c in group)
        for c in group:
            z[c] -= center
    days = groups(calls, lambda c: c.day)
    assert len(days) > 1
    rows, counts, rejected = defaultdict(list), Counter(), Counter()
    episodes = set()
    for rec, block in groups(calls, lambda c: c.rec).items():
        for b in block:
            other = [a for a in block if a.role != b.role]
            near = [a for a in other if 0 < b.t - a.t <= 5]
            far = [a for a in other if abs(b.t - a.t) > 15]
            if not near or not far or len(days[b.day]) == len(block):
                reason = "no_near" if not near else "no_far" if not far else "only_REC"
                rejected[reason] += 1
                continue
            episodes.add(rec)
            f = fmean(abs(z[b] - z[a]) for a in far)
            same = {role: fmean(abs(z[b] - z[k]) for k in subset)
                    for role, subset in groups(far, lambda c: c.role).items()}
            # For each bin: weight, change of role mix, within role, no same-role far.
            pieces = [[0.] * 4 for _ in range(3)]
            distances = []
            for a in near:
                d = abs(z[b] - z[a])
                distances.append(d)
                if a.t + a.gaps[0] >= b.t - guard:
                    j = 0
                elif a.t + reduce(add, a.gaps) >= b.t - guard:
                    j = 1
                else:
                    j = 2
                s = same.get(a.role)
                values = (1, f-s, s-d, 0) if s is not None else (1, 0, 0, f-d)
                for k, x in enumerate(values):
                    pieces[j][k] += x / len(near)
                counts[j, s is not None] += 1
                if details:
                    print("pair", cross, guard, b.day, b.line, a.line, j, len(near),
                          len(far), fmt((d, f)), "-" if s is None else fmt([s]))
            flat = sum(pieces, [])
            assert math.isclose(sum(flat[::4]), 1)
            assert abs(f - fmean(distances) - sum(sum(x[1:]) for x in pieces)) < 1e-10
            rows[b.day].append((fmean(distances), f, *flat))
    print("audit cross-tag", cross, "guard", guard, "calls", len(calls),
          "targets", sum(map(len, rows.values())), "REC", len(episodes), dict(rejected))
    daily = {day: means(rs) for day, rs in sorted(rows.items())}
    print("day n near far [weight mix same unmatched] x 3")
    for day, values in daily.items():
        print(day, len(rows[day]), fmt(values))
    near, far, *parts = means(daily.values())
    gain = far - near
    assert round(gain, 5) == (.05228 if cross else .04781)
    print("total near far step", fmt((near, far, gain)))
    for j, name in enumerate(["before_second", "partial", "all"]):
        block = parts[j*4:j*4+4]
        print(name, "pairs", counts[j, True] + counts[j, False], "matched",
              counts[j, True], fmt(block), "sum", fmt([sum(block[1:])]))
    print("all same / step", fmt([parts[-2] / gain]))
    for excluded in [{d} for d in daily] + [{"090", "091"}]:
        m = means(v for d, v in daily.items() if d not in excluded)
        print("omit", "+".join(sorted(excluded)), "step same_all", fmt([m[1]-m[0], m[-2]]))


class Opening(NamedTuple):
    line: int
    role: str
    t: float
    gap: float


def predict(block, t, role, guard):
    """Only onsets and first gaps, all on one REC clock. Return before scoring."""
    if sum(x.t == t for x in block) != 1:
        return "target_tie"
    past = [x for x in block if 0 < t - x.t <= 15]
    near = [x for x in past if x.role != role and t - x.t <= 5]
    if not near:
        return "no_N"
    n = near[-1]
    if sum(x.t == n.t for x in past) > 1:
        return "N_tie"
    older = [x for x in past if x.role == n.role and x.t < n.t]
    if not older:
        return "no_O"
    o = older[-1]
    if sum(x.t == o.t for x in past) > 1:
        return "O_tie"
    own = [x for x in past if x.role == role]
    if not own:
        return "no_P"
    p = own[-1]
    if sum(x.t == p.t for x in past) > 1:
        return "P_tie"
    marks = [t]
    for x in (n, o, p):
        if not (math.isfinite(x.gap) and x.gap >= .015 and x.t + x.gap < t - guard):
            return "gap_unavailable"
        marks.extend([x.t, x.t + x.gap])
    if any(abs(a - b) <= .002 for a, b in combinations(marks, 2)):
        return "close_marks"
    base = math.log(p.gap)
    fresh = .75 * base + .25 * math.log(n.gap)
    old = .75 * base + .25 * math.log(o.gap)
    return (p.line, n.line, o.line), (base, old, (fresh + old)/2, fresh), p.t + p.gap < o.t


def summarize(label, results, verbose=False):
    by_day = groups(results, lambda r: r[0])
    daily = {d: means(r[1] for r in rs) for d, rs in sorted(by_day.items())}
    if not daily:
        print(label, "no scores")
        return
    print(label, "n dates repeat older midpoint fresh gain")
    if verbose:
        for day, scores in daily.items():
            print(day, len(by_day[day]), fmt((*scores, scores[2] - scores[3])))
    overall = means(daily.values())
    gain = overall[2] - overall[3]
    print("overall", len(results), len(daily), fmt((*overall, gain)))
    if verbose:
        gains = [mid - fresh for _, _, mid, fresh in daily.values()]
        leave = [fmean(gains[:i] + gains[i+1:]) for i in range(len(gains))]
        rng = random.Random(1866)
        boot = sorted(fmean(rng.choices(gains, k=len(gains))) for _ in range(10000))
        print("positive", sum(g > 0 for g in gains), "omissions and bootstrap",
              fmt((min(leave), max(leave), boot[249], boot[9749])))
        if len(results) < 100 or len(daily) < 6:
            print("inconclusive")
        elif gain >= .01 and min(leave) > 0 and overall[3] < min(overall[:2]):
            print("candidate")
        else:
            print("retire")


def direction(label, cases):
    """Ask whether recency helps when the two shifts have equal magnitude."""
    by_day = defaultdict(list)
    different = 0
    for day, y, (p, older, _, fresh), _ in cases:
        step = min(abs(older - p), abs(fresh - p))
        a = math.copysign(step, older - p)
        b = math.copysign(step, fresh - p)
        different += a != b
        by_day[day].append(abs(y-p-a) - abs(y-p-b))
    gain = {d: fmean(rs) for d, rs in by_day.items()}
    omit = [fmean(v for k, v in gain.items() if k != day) for day in gain]
    print("equal steps", label, "different", different, "of", len(cases),
          "gain and omission range", fmt([fmean(gain.values()), min(omit), max(omit)]))


def weights(label, cases):
    """Post hoc convex bound, keeping one observation per original decision."""
    by_day = groups(cases, lambda r: r[0])

    def slope(row):
        _, y, p, d, _ = row
        return d if p > y else -d if p < y else abs(d)

    def objective(w):
        return fmean(fmean(abs(p + w*d - y) for _, y, p, d, _ in rs)
                     for rs in by_day.values())

    slopes, gains = {}, {}
    for day, rs in sorted(by_day.items()):
        slopes[day] = fmean(map(slope, rs))
        gains[day] = fmean(r[-1] for r in rs)
        if label in ("main", "before"):
            print("weight", label, day, len(rs), "slope gain", fmt([slopes[day], gains[day]]))
    right = fmean(slopes.values())
    omit = [fmean(v for k, v in slopes.items() if k != day) for day in slopes]
    knots = [(y-p)/d for _, y, p, d, _ in cases if d and (y-p)/d > 0]
    h = min(.001, min(knots, default=1.) / 2)
    diff = (objective(h) - objective(0)) / h
    assert abs(right - diff) < 1e-7
    print("weight", label, "ties", sum(p == y for _, y, p, _, _ in cases),
          "right omit_lo omit_hi h diff", fmt([right, min(omit), max(omit), h, diff]))
    if right < 0:
        best = min(objective(w) for w in [0, 1] + [v for v in knots if v < 1])
        print(label, "maximum reduction", fmt([objective(0)-best]))
    if label == "before":
        top = max(gains, key=gains.get)
        print("gain without", top, fmt([fmean(g for k, g in gains.items() if k != top)]))


def forecast(raw, tags, guard, label, details):
    selected = [c for c in raw if c.tag in tags]
    tally, scores, pre = Counter(), [], []
    checks, first = [], []
    for rec, calls in groups(selected, lambda c: c.rec).items():
        block = [Opening(c.line, c.role, c.t, c.gaps[0] if c.gaps else math.nan)
                 for c in sorted(calls, key=lambda c: c.t)]
        for b in block:
            decision = predict(block, b.t, b.role, guard)
            # Re-run without future rows, the outcome or any first gap still in flight.
            prefix = [x if x.t + x.gap < b.t - guard else x._replace(gap=math.nan)
                      for x in block if x.t <= b.t]
            assert decision == predict(prefix, b.t, b.role, guard)
            note = ""
            if isinstance(decision, str):
                reason = decision
            else:
                lines, guesses, earlier = decision
                note = " ".join(map(str, lines)) + " " + fmt(guesses)
                if .015 <= b.gap <= 1:
                    reason = "scored"
                    losses = tuple(abs(y - math.log(b.gap)) for y in guesses)
                    scores.append((rec[2:5], losses))
                    checks.append((rec[2:5], math.log(b.gap), guesses, losses[2]-losses[3]))
                    if earlier:
                        pre.append(scores[-1])
                        first.append(checks[-1])
                    note += " " + fmt(losses)
                else:
                    reason = "unscorable"
            tally[reason] += 1
            if details:
                print("target", label, rec, b.line, reason, note)
    print(label, "other tags", len(raw)-len(selected), "prefix checks", sum(tally.values()),
          dict(sorted(tally.items())))
    summarize(label, scores, label == "main")
    if label == "main":
        summarize("omit 090+091", [r for r in scores if r[0] not in ("090", "091")])
        summarize("P before O", pre)
        for name, sample in [("main", checks), ("before", first)]:
            direction(name, sample)
            for k, cue in [(3, ""), (1, "-older"), (2, "-midpoint")]:
                # Undo the quarter weight to recover each direction from P.
                weights(name + cue, [(d, y, g[0], 4*(g[k]-g[0]), gain)
                                     for d, y, g, gain in sample])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = list(load(args.csv))
    print("S01 verified", len(data))
    for cross_tag, margin in [(False, 0), (True, 0), (True, .25)]:
        audit(data, cross_tag, margin, args.details)
    for panel, margin, label in [(PRIMARY, 0, "main"), (PRIMARY, .25, "guard"),
                                 (ALTERNATE, 0, "alternate")]:
        forecast(data, panel, margin, label, args.details)
