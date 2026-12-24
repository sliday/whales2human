"""Usage: python3 -I verdict.py KEPT.json CELLS_DIR [--outside FILE] [--recount agrees|unsettled agrees|unsettled]

Sections 6 to 10 of the plan: the table of cells, the limits, the checks and the two verdicts, from what kept.py and
limit.py wrote. --outside holds the outside program's numbers as {"counts": {"filled": [pair-minutes, clicks], "gaps": ..,
"complete": ..}, "relative": {"1": [pooled, 16 July, 18 September, 28 October], "2": [..]}}, the shares for the filled
version at 1 and 2 s. --recount says for each question whether the recount agreed. Without both, the verdicts are
provisional.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import beta

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat as bt
import kept
import limit

REAL = dict(zip(limit.PLACES, (9.1166, 4.0460, 32.7346, 36.8887), strict=True))  # published beats of the real pairs
REAL_NEAREST = 12.1248
LINE = 0.025
ANCHOR = {1: (0.205, 0.10), 2: (0.060, 0.06), 3: (0.025, 0.04)}  # published share, tolerance
NO_PUSH = {"published_pooled": (4.2527, 0.88), "published_nearest_pooled": (6.2437, 1.55)}
RECEIPT, TOLD, KEPT = 1e-7, 0.8, 0.8
RECEIPT_1, RECEIPT_2 = (4, 5, 7, *range(12, 21), 22), (8, 23, 24, 25, 26)
MISSED = (6, 7, 8, *range(23, 35))  # cells for which question 2 counts sets missed by both beats
WAYS = {"every": "every whale", "nearest": "nearest whale", "partner": "fixed partner", "mixed": "mixed delays"}


# ---------------------------------------------------------------- shares


def table(path):
    """One planted set per row, by column; blanks are NaN."""
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    return {name: np.array([float(r[name] or "nan") for r in rows]) for name in limit.HEAD}


def tables(folder, numbers):
    """The cells with these numbers, which must be complete."""
    out = {}
    for c in limit.CELLS:
        if c.number in numbers:
            out[c.number] = table(folder / f"cell-{c.number:02d}.csv")
            if len(out[c.number]["set"]) != c.sets:
                raise SystemExit(f"cell {c.number} is not complete")
    return out


def interval(k, n):
    """Exact (Clopper-Pearson) two-sided 95% interval of a share."""
    low = beta.ppf(0.025, k, n - k + 1) if k else 0.0
    return low, beta.ppf(0.975, k + 1, n - k) if k < n else 1.0


def state(k, n):
    low, high = interval(k, n)
    return "open" if low > LINE else "closed" if high <= LINE else "unclear"


def low_beats(x, which="recomputed"):
    """Sets with a pooled beat at or below the published one."""
    return x[f"{which}_pooled"] <= REAL["pooled"]


def missed(x):
    """Sets missed by both published beats."""
    return low_beats(x) & (x["recomputed_nearest_pooled"] <= REAL_NEAREST)


def limit_words(curve):
    """curve: {size: state}, all sizes of one delay."""
    sizes = sorted(curve)
    opened = [s for s in sizes if curve[s] == "open"]
    closed = [s for i, s in enumerate(sizes) if all(curve[x] == "closed" for x in sizes[i:])]
    words = f"open up to {opened[-1]:g} ms, " if opened else "no size open, "
    return words + (f"closed from {closed[0]:g} ms" if closed else f"no limit found up to {sizes[-1]:g} ms")


# ---------------------------------------------------------------- checks


def within(value, target, tolerance):
    return bool(abs(value - target) <= tolerance + 1e-12)


def first_checks(x):
    """The anchor, and the sets without a push for the pooled and the nearest-only beat."""
    anchor = all(within(low_beats(x[c], "published").mean(), *ANCHOR[c]) for c in ANCHOR)
    pooled, near = (within(x[21][name].mean(), *want) for name, want in NO_PUSH.items())
    return {"anchor": anchor, "no push, pooled": pooled, "no push, nearest only": near}


def anchor_holds(folder):
    """May limit.py --rest start? The nearest-only check stops question 2 alone, in the verdict."""
    x = tables(folder, limit.FIRST)
    got = first_checks(x)
    for c, (want, _) in ANCHOR.items():
        print(f"anchor, cell {c}: {100 * low_beats(x[c], 'published').mean():.1f}%, published {100 * want:.1f}%")
    for name, (want, _) in NO_PUSH.items():
        print(f"no push, {name}: mean {x[21][name].mean():+.4f}, published {want:+.4f}")
    print(got)
    return got["anchor"] and got["no push, pooled"]


def steady_holds(made_up):
    delays = np.array(kept.DELAYS)
    whole, main = np.array(made_up["complete"]["pooled"]), np.array(made_up["filled"]["pooled"])
    return bool((np.abs(whole - 1) <= 0.01).all() and (main[delays <= 2] >= 0.95).all())


def told_holds(told, against):
    return bool(np.median(told) >= TOLD * np.median(against))


def receipt_holds(x, cells):
    return all((x[c]["receipt_s"] <= RECEIPT).all() and (x[c]["other_pusher"] == 0).all() for c in cells)


def wrong_whales_hold(x):
    old, new = (np.median(x[40][f"{r}_pooled"]) - np.median(x[21][f"{r}_pooled"]) for r in ("published", "recomputed"))
    return bool(old < 0 <= new)


def shares_at(version, delay):
    """Relative kept share, pooled and by encounter."""
    i = list(kept.DELAYS).index(delay)
    return [version["pooled"][i], *(version["by_encounter"][d][i] for d in bt.DATES)]


def outside_agrees(ours, outside):
    counts = all([ours[v]["pair_minutes"], ours[v]["clicks"]] == list(outside["counts"][v]) for v in kept.VERSIONS)
    near = all(
        within(a, b, 0.02)
        for delay in (1, 2)
        for a, b in zip(shares_at(ours["filled"], delay), outside["relative"][str(delay)], strict=True)
    )
    return counts and near


# ---------------------------------------------------------------- verdicts (section 10)


def verdict_1(checks, ours, outside, states):
    """ours, outside: {delay: [pooled, by encounter]}; outside may be None. states: of cells 4, 5 and 7."""
    if not all(checks.values()):
        return "no verdict"
    if outside and all(outside[d][0] >= KEPT for d in (1, 2)) or states[4] == states[5] == "closed":
        return "not supported"
    lost = all(share < KEPT for x in (ours, outside or ours) for d in (1, 2) for share in x[d])
    if lost and states[4] == states[5] == "open" and states[7] == "closed":
        return "supported"
    return "inconclusive"


def verdict_2(checks, states):
    """states: of cells 8, 23 and 24, counted by missed sets."""
    if not all(checks.values()):
        return "no verdict"
    if states[24] == "closed":
        return "not supported"
    if states[23] == states[24] == "open" and states[8] == "closed":
        return "supported"
    return "inconclusive"


# ---------------------------------------------------------------- report


def line(k, n):
    low, high = interval(k, n)
    return f"{k} of {n}, {100 * k / n:.1f}% ({100 * low:.1f} to {100 * high:.1f}), {state(k, n)}"


def report(x):
    curves = {}
    for c in limit.CELLS:
        y, n = x[c.number], c.sets
        name = WAYS.get(c.who, "whales heard at move -M") + (", gaps are no push" if c.source == "clicks" else "")
        print(f"cell {c.number}: {c.size:g} ms, {c.delay:g} s, {name}")
        for r in ("recomputed", "published"):
            medians = [np.median(y[f"{r}{which}_pooled"]) for which in ("", "_nearest")]
            print(f"  r {r}: {line(int(low_beats(y, r).sum()), n)}; median beat {medians[0]:+.2f}")
            print(
                f"    nearest only: {line(int((y[f'{r}_nearest_pooled'] <= REAL_NEAREST).sum()), n)}; median {medians[1]:+.2f}"
            )
            if c.number <= 20:
                low = [f"{100 * (y[f'{r}_{d}'] <= REAL[d]).mean():.1f}%" for d in bt.DATES]
                print(f"    at or below that date's own value: {', '.join(low)}")
        if not c.size or c.who == "wrong":
            continue
        key = name, c.delay
        curves.setdefault(("pooled beat", *key), {})[c.size] = state(int(low_beats(y).sum()), n)
        if c.number in MISSED:
            print(f"  missed by both beats: {line(int(missed(y).sum()), n)}")
            curves.setdefault(("missed by both beats", *key), {})[c.size] = state(int(missed(y).sum()), n)
    print("== Limits, r recomputed")
    for (count, name, delay), curve in curves.items():
        print(f"  {count}, {name}, {delay:g} s: {limit_words(curve)}; {dict(sorted(curve.items()))}")
        if (count, name, delay) == ("pooled beat", "every whale", 0):  # is the reference cell 22 part of this curve?
            print(f"    the same without cell 22: {limit_words({s: x for s, x in curve.items() if s != 12})}")


def judge(share, x, other=None, recount=None):
    """Both verdicts, with the checks and the states they rest on. other: the outside program's numbers. recount: "agrees"
    or "unsettled" for each question."""
    first = first_checks(x)
    one = {name: first[name] for name in ("anchor", "no push, pooled")}
    one["made-up whale"] = steady_holds(share["made_up_whale"])
    one["receipt"] = receipt_holds(x, RECEIPT_1)
    one["told the delay"] = told_holds(x[20]["told"], x[22]["told"])
    two = {**first, "receipt": receipt_holds(x, RECEIPT_2)}
    two["told the whale"] = told_holds(x[24]["told"], x[8]["recomputed_pooled"])
    ours, outside = {d: shares_at(share["recorded"]["filled"], d) for d in (1, 2)}, None
    if other:
        one["outside program agrees"] = outside_agrees(share["recorded"], other)
        outside = {d: other["relative"][str(d)] for d in (1, 2)}
    if recount:
        one["recount"], two["recount"] = (word == "agrees" for word in recount)
    states = {c: state(int(low_beats(x[c]).sum()), len(x[c]["set"])) for c in (4, 5, 7)}
    states_2 = {c: state(int(missed(x[c]).sum()), len(x[c]["set"])) for c in (8, 23, 24)}
    return {
        1: (verdict_1(one, ours, outside, states), {"checks": one, "kept": ours, "outside": outside, "cells": states}),
        2: (verdict_2(two, states_2), {"checks": two, "cells": states_2}),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kept", type=Path)
    ap.add_argument("cells", type=Path)
    ap.add_argument("--outside", type=Path)
    ap.add_argument("--recount", nargs=2, choices=("agrees", "unsettled"))
    args = ap.parse_args()
    x = tables(args.cells, range(1, 43))
    other = json.loads(args.outside.read_text()) if args.outside else None
    report(x)
    print(f"== Told the delay: medians {np.median(x[20]['told']):+.2f} and {np.median(x[22]['told']):+.2f}")
    print(f"== Told the whale: medians {np.median(x[24]['told']):+.2f} and {np.median(x[8]['recomputed_pooled']):+.2f}")
    print(f"== Wrong whales (stops nothing): {'passes' if wrong_whales_hold(x) else 'fails, so the cause is not known'}")
    final = {1: args.outside and args.recount, 2: args.recount}
    for question, (word, why) in judge(json.loads(args.kept.read_text()), x, other, args.recount).items():
        print(f"QUESTION {question}: {word}{'' if final[question] else ' (provisional)'}")
        for name, value in why.items():
            print(f"  {name}: {value}")


if __name__ == "__main__":
    main()
