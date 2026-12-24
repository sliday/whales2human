"""Outcome-blind inventory of prepared paired coda starts. No track export."""
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tracks import paired_prediction

FLAGS = ("attributed", "social", "uncontested", "aligned", "covered")
FIELDS = set(FLAGS) | {"group", "receiver", "source", "t", "uncertainty",
                      "radius", "clicks", "points", "followed"}


def real(x):
    return type(x) in (float, int) and math.isfinite(x)


def validate(row):
    if not isinstance(row, dict) or set(row) != FIELDS:
        raise ValueError
    if any(type(row[k]) is not bool for k in (*FLAGS, "followed")):
        raise ValueError
    if not all(isinstance(row[k], str) and row[k].strip() for k in ("group","receiver")):
        raise ValueError
    if row["source"] is not None and not isinstance(row["source"], str):
        raise ValueError
    if not real(row["t"]) or type(row["clicks"]) is not int or row["clicks"] < 0:
        raise ValueError
    for k in ("radius", "uncertainty"):
        if row[k] is not None and (not real(row[k]) or row[k] < 0):
            raise ValueError
    if row["points"] is not None:
        a = np.array(row["points"], dtype=object)
        if a.shape != (3, 5, 2) or not all(map(real,a.flat)):
            raise ValueError


def classify(r):
    for flag in FLAGS:
        if not r[flag]:
            return flag, None
    if not (r["source"] or "").strip() or r["source"] == r["receiver"]:
        return "identity", None
    if r["clicks"] < 3:
        return "prefix", None
    if r["uncertainty"] is None or r["uncertainty"] > .5:
        return "clock", None
    if r["radius"] is None or r["points"] is None:
        return "position", None
    labels = []
    for points in r["points"]:
        why, pred = paired_prediction(np.array(points, dtype=float), r["clicks"], r["radius"])
        if pred is None:
            return why, None
        labels.append(("left" if pred["side"] > 0 else "right", pred["separating"]))
    if len(set(labels)) != 1:
        return "clock_disagreement", None
    return "qualified", labels[1]


def inventory(rows):
    if not isinstance(rows, list):
        raise ValueError
    for row in rows:
        validate(row)
    def key(r):
        return r["group"], r["receiver"], r["t"]
    multiplicity = Counter(map(key, rows))
    reserved, groups, active = {}, defaultdict(set), Counter()
    ledger = defaultdict(Counter)
    for r in sorted(rows, key=key):
        g, b, t = key(r)
        kind = "dense" if r["clicks"] >= 5 else "sparse" if r["clicks"] >= 3 else "short"
        why, label = classify(r)
        if multiplicity[g,b,t] > 1:
            why = "simultaneous"
        if why == "qualified":
            if t - reserved.get((g,b), -math.inf) < 30:
                why = "spacing"
            else:
                reserved[g,b] = t  # reserve even if subsequent coverage is lost
                if not r["followed"]:
                    why = "censored"
                else:
                    side, opening = label
                    groups[g].add(kind if opening else "other")
                    if kind == "dense" and opening:
                        active[side] += 1
                    why = ("separating_" if opening else "other_") + side
        ledger[kind][why] += 1
    mixed = sum({"dense","sparse"} <= kinds for kinds in groups.values())
    support = len(groups) >= 10 and mixed >= 5 and min(active["left"], active["right"]) >= 10
    return dict(starts=len(rows), counts=dict(ledger), groups_with_coverage=len(groups),
                groups_with_both_separating=mixed, dense_separating_left=active["left"],
                dense_separating_right=active["right"], minimum_counts_only=support)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -IB screen.py PRIVATE_JSON")
    try:
        print(json.dumps(inventory(json.loads(Path(sys.argv[1]).read_text())),
                         sort_keys=True, indent=2))
    except (ValueError, OSError, TypeError, OverflowError, RecursionError):
        raise SystemExit("Invalid input. Check SCREEN.md. No record details shown.") from None
