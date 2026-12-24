"""Chronological profile contrasts from the pinned S01 catalogue. See plan.md."""

import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations, islice, product
from math import log
from pathlib import Path
from statistics import mean

DIGEST = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def read(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Expected S01 at 7228c8e")
    names = defaultdict(set)
    pool = []
    audit = Counter()
    for r in islice(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 4930):
        audit["rows"] += 1
        day = datetime.strptime(r["Date"], "%d/%m/%Y").date().isoformat()
        unit, who = r["Unit"], r["IDN"]
        if not (unit and who.isdigit() and len(who) == 4 and int(r["nClicks"]) == 5):
            audit["not_five_or_missing_id_unit"] += 1
            continue
        gaps = tuple(round(float(r[f"ICI{k}"]) * 1e9) for k in range(1, 5))
        if min(gaps) <= 0:
            audit["invalid"] += 1
            continue
        names[day, gaps].add(who)
        pool.append((day, unit, who, gaps, r["CodaType"], int(r["codaNUM2018"])))
    grouped = defaultdict(dict)
    for day, unit, who, gaps, kind, num in pool:
        if len(names[day, gaps]) != 1:
            audit["ambiguous"] += 1
        elif kind != "5R1":
            audit["other_type"] += 1
        else:
            d = grouped[day, unit, who]
            if gaps in d:
                audit["duplicate"] += 1
            d[gaps] = min(num, d.get(gaps, num))
    days = defaultdict(dict)
    for (day, unit, who), calls in grouped.items():
        days[day, unit][who] = {
            n: tuple(log(x / sum(g)) for x in g) + (log(sum(g) / 1e9),) for g, n in calls.items()
        }
        audit["retained"] += len(calls)
    return days, audit


def difference(x, y):
    return tuple(a - b for a, b in zip(x, y, strict=True))


def sign(x):
    return int(x > 1e-12) - int(x < -1e-12)


def vote(delta, axis):
    return sign(sum(x * y for x, y in zip(delta[:4], axis[:4])))


def axis(b, c, drop=None):
    def profile(history):
        values = [x for day, calls in history.items() if day != drop for x in calls.values()]
        if len(values) >= 3:
            return tuple(map(mean, zip(*values)))

    x, y = profile(b), profile(c)
    return difference(x, y) if x and y else None


def reference_axes(left, right):
    """Histories must contain only earlier dates, with IDs fixed independently."""
    return {
        "full": axis(left, right),
        **{k: axis(left, right, k) for k in sorted(left.keys() | right.keys())},
    }


def decide(current, previous, axes):
    """Positive favors B, negative favors C. Abstain on any missing or unstable vote."""
    delta = difference(current, previous)
    votes = {k: vote(delta, v) for k, v in axes.items() if v is not None}
    values = set(votes.values())
    stable = len(votes) == len(axes) and len(values) == 1 and 0 not in values
    return (votes["full"] if stable else None), votes


def challenge(calls, axes):
    counts = Counter()
    example = None
    # Merge calls whenever their comparison has no strict flip.
    components = {i: i for i in calls}
    for i, j in combinations(sorted(calls), 2):
        choice, scores = decide(calls[i], calls[j], axes)
        flips = [k for k, s in scores.items() if s * scores["full"] < 0]
        if not flips and components[i] != components[j]:
            old, new = components[j], components[i]
            components = {k: new if v == old else v for k, v in components.items()}
        if flips and not example:
            example = {"ids": [i, j], "full": scores["full"], "reversed_by": flips}
        lost = len(scores) < len(axes)
        tie = 0 in scores.values()
        counts.update(
            total=1,
            lost=int(lost),
            tie=int(tie),
            flip=int(bool(flips)),
            robust=int(choice is not None),
        )
    counts["union_bound"] = len(set(components.values())) - 1
    return dict(counts, example=example, rate=counts["robust"] / counts["total"])


def average(rows, metric):
    groups = defaultdict(list)
    for r in rows:
        groups[r["day"]].append(r[metric])
    return mean(map(mean, groups.values())) if groups else None


def calibrate(deltas, v):
    return mean((1 + vote(d, v)) / 2 for d in deltas)


def score(days, audit):
    past = defaultdict(dict)
    pairs, triples = [], []
    used = set()
    for (day, unit), today in sorted(days.items()):
        for b, c in combinations(sorted(today), 2):
            audit["pair_days"] += 1
            left, right = past[unit, b], past[unit, c]
            axes = reference_axes(left, right)
            full = axes["full"]
            if not full:
                audit["lack_history"] += 1
                continue
            base = {"day": day, "unit": unit, "pair": [b, c]}
            keys = list(product(today[b], today[c]))
            used.update(today[b])
            used.update(today[c])
            ds = [difference(today[b][i], today[c][j]) for i, j in keys]
            pairs.append(
                dict(
                    base,
                    n=len(ds),
                    history=[sum(map(len, h.values())) for h in (left, right)],
                    n_calls=[len(today[b]), len(today[c])],
                    shape=calibrate(ds, full),
                    swapped=calibrate(ds, tuple(-x for x in full)),
                    duration=mean((1 + sign(d[-1] * full[-1])) / 2 for d in ds),
                    misses=[ids for ids, d in zip(keys, ds) if vote(d, full) <= 0],
                    deletions={
                        k: calibrate(ds, v) if v else None for k, v in axes.items() if k != "full"
                    },
                )
            )
            for a, calls in sorted(today.items()):
                if a not in (b, c) and len(calls) >= 2:
                    triples.append(dict(base, a=a, **challenge(calls, axes)))
        for who, calls in today.items():
            past[unit, who][day] = calls
    audit["unique_test_calls"] = len(used)

    def summary(rows):
        return {k: average(rows, k) for k in ("shape", "duration", "swapped")}

    return {
        "audit": audit,
        "pairs": pairs,
        "triples": triples,
        "overall": summary(pairs),
        "drop_day": {
            d: summary([r for r in pairs if r["day"] != d])
            for d in sorted({r["day"] for r in pairs})
        },
        "drop_id": {
            i: summary([r for r in pairs if i not in r["pair"]])
            for i in sorted({i for r in pairs for i in r["pair"]})
        },
        "robustness": average(triples, "rate"),
    }


if __name__ == "__main__":
    print(json.dumps(score(*read(sys.argv[1])), indent=2))
