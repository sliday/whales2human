"""Paired past and future onset exposures at T-737 wearer-start risk times."""
import argparse
from bisect import bisect_left, bisect_right
import csv
from collections import Counter, defaultdict
import math
from pathlib import Path
import runpy
from statistics import mean

ORIGINAL = Path(__file__).resolve().parents[1]
W = runpy.run_path(str(ORIGINAL / "wearer_join.py"))
FIT = runpy.run_path(str(ORIGINAL / "wearer_join_check.py"))["fit"]
SECOND = W["U"]
ISOLATED = "isolated comparisons (post hoc)"
CATEGORIES = ((1, 0), (0, 1), (1, 1), (0, 0))
GUARDS = {
    "tie exclusion only": (),
    "cluster bounds only": ("cluster boundary",),
    "cluster bounds and flags": ("cluster boundary", "flagged span"),
    "guarded": ("cluster boundary", "flagged span", "unknown-end span"),
}


def eligibility(t, bounds, flags, blocks, onsets, guard=GUARDS["guarded"]):
    lower, upper = t - SECOND, t + SECOND
    if "cluster boundary" in guard and (lower < bounds[0] or upper > bounds[1]):
        return "cluster boundary"
    if "flagged span" in guard and any(a <= upper and b >= lower for a, b in flags):
        return "flagged span"
    if "unknown-end span" in guard and any(a <= upper and b > lower for a, b in blocks):
        return "unknown-end span"
    at = bisect_left(onsets, t)
    if at < len(onsets) and onsets[at] == t:
        return "exact tie"
    return "retained"


def paired(t, onsets, inner):
    lag = bisect_left(onsets, t - inner) > bisect_left(onsets, t - SECOND)
    lead = bisect_right(onsets, t + SECOND) > bisect_right(onsets, t + inner)
    return int(lag), int(lead)


def near_wearer_start(t, starts):
    at = bisect_left(starts, t - SECOND)
    return at < len(starts) and starts[at] <= t + SECOND


def test_boundaries():
    s = SECOND
    assert near_wearer_start(0, [-s]) and near_wearer_start(0, [s])
    assert not near_wearer_start(0, [-s - 1, s + 1])
    assert paired(0, [-s, s], 0) == (1, 1)
    assert paired(0, [-s - 1, 0, s + 1], 0) == (0, 0)
    assert paired(0, [-s // 5, s // 5], s // 5) == (0, 0)
    assert eligibility(0, [-s, s], [], [], []) == "retained"
    assert eligibility(0, [-s + 1, s], [], [], []) == "cluster boundary"
    assert eligibility(0, [-s, s], [(-2 * s, -s)], [], []) == "flagged span"
    assert eligibility(0, [-s, s], [], [(-2 * s, -s)], []) == "retained"
    assert eligibility(0, [-s, s], [], [(s, 2 * s)], []) == "unknown-end span"
    assert eligibility(0, [-s, s], [], [], [0]) == "exact tie"


def tag_data(ctx, flagged):
    data = {}
    for tag, info in ctx.items():
        group = info["group"]
        histories = W["tag_lists"](group, flagged)
        ref = W["wearer_ipi_ref"](group, flagged)
        wear_clicks = sorted(c for r in group if r["focal"] == 1 for c in r["clicks"])
        other = [r for r in group if r["focal"] == 0]
        filtered = sorted(r["start"] for r in other
                          if not W["shared_click"](r, wear_clicks)
                          and (ref is None or r["ipi"] is None
                               or abs(ref - r["ipi"]) > W["IPI_BAND"]))
        clusters = {r["line"]: (a, b) for a, b, rows in info["clusters"] for r in rows}
        flags = [(r["start"], r["last"]) for r in group if r["line"] in flagged]
        data[tag] = histories, filtered, clusters, flags, info["blocks"], other
    return data


def designs(intervals, tags, locator_path, wearer_starts):
    modes = (*GUARDS, "same cluster", "source screen", "0.2–1 s", ISOLATED)
    output = {mode: [] for mode in modes}
    case_reasons = Counter()
    control_reasons = Counter()
    pointers = []
    for event, risk, elapsed in W["risk_sets"](intervals):
        case = intervals[event]
        hist, filtered, clusters, flags, blocks, other = tags[case["tag"]]
        unfiltered = hist["ons"]
        case_bounds = clusters[case["line"]]
        case_t = case["E"] + elapsed
        case_reason = eligibility(case_t, case_bounds, flags, blocks, unfiltered)
        case_reasons[case_reason] += 1
        if case_reason != "retained":
            pointers.append([case["date"], case["tag"], case["line"], case["target"], case_reason, "", ""])
        counts = {mode: Counter() for mode in output}
        values = {}
        for j in risk:
            interval = intervals[j]
            t = interval["E"] + elapsed
            bounds = clusters[interval["line"]]
            reason = eligibility(t, bounds, flags, blocks, unfiltered)
            if j != event and case_reason == "retained":
                control_reasons[reason] += 1
            base = W["covariates"](t, hist)[1:]
            raw = paired(t, unfiltered, 0) + base
            x = {mode: raw for mode, guard in GUARDS.items()
                 if eligibility(t, bounds, flags, blocks, unfiltered, guard) == "retained"}
            if "guarded" in x:
                x["source screen"] = paired(t, filtered, 0) + base
                x["0.2–1 s"] = paired(t, unfiltered, SECOND // 5) + base
                if j == event or not near_wearer_start(t, wearer_starts[case["tag"]]):
                    x[ISOLATED] = raw
                if bounds == case_bounds:
                    x["same cluster"] = raw
            for mode, row in x.items():
                counts[mode][row] += 1
            if j == event:
                values = x
        for mode, value in values.items():
            output[mode].append((case["date"], counts[mode], value))
        if case_reason != "retained":
            continue
        prior = [(case_t - r["start"], r["line"]) for r in other
                 if 0 < case_t - r["start"] <= SECOND]
        future = [(r["start"] - case_t, r["line"]) for r in other
                  if 0 < r["start"] - case_t <= SECOND]
        pointers.append([case["date"], case["tag"], case["line"], case["target"],
                         "retained", min(prior)[1] if prior else "", min(future)[1] if future else ""])
    if locator_path is not None:
        with locator_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("date", "tag", "origin", "wearer", "status", "lag", "lead"))
            writer.writerows(pointers)
    print("case screen:", dict(case_reasons))
    print("control screen (uses among surviving cases):", dict(control_reasons))
    return output


def summarize(design):
    counts = Counter(case[:2] for _, _, case in design)
    expected = Counter()
    for _, risk, _ in design:
        total = sum(risk.values())
        for row, weight in risk.items():
            expected[row[:2]] += weight / total
    return [counts[key] for key in CATEGORIES], [expected[key] for key in CATEGORIES]


def fit(design):
    return FIT([(case, list(risk.items())) for _, risk, case in design], 6)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_root", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    test_boundaries()
    if args.data_root is None:
        print("Boundary checks passed.")
        return
    rows = W["load"](args.data_root, W["manifest"]())
    dates = W["tag_dates"](rows)
    flags = W["flag_duplicates"](rows, dates)
    intervals, reasons, ctx, censored = W["build"](rows, dates, flags)
    print(f"Parent intervals {len(intervals)}, starts {sum(v['event'] for v in intervals)}, "
          f"flagged rows {len(flags)}, censored by flags {censored}, origins {dict(reasons)}")
    wearer_starts = {tag: sorted(r["start"] for r in info["group"] if r["focal"] == 1)
                     for tag, info in ctx.items()}
    by_mode = designs(intervals, tag_data(ctx, flags), args.cases, wearer_starts)
    primary = by_mode["guarded"]
    by_date = defaultdict(list)
    for row in primary:
        by_date[row[0]].append(row)
    for date, rows in sorted(by_date.items()):
        counts, expectations = summarize(rows)
        singleton = sum(sum(risk.values()) == 1 for _, risk, _ in rows)
        print(date, counts, [round(e, 9) for e in expectations], "singletons", singleton)
    counts, _ = summarize(primary)
    enough = (len(by_date) >= 5 and min(counts[:2]) >= 15
              and all(sum(any(row[2][:2] == key for row in rows) for rows in by_date.values()) >= 3
                      for key in CATEGORIES[:2]))
    verdict = "evidence gap"
    for mode, design in by_mode.items():
        observed, expected = summarize(design)
        beta = fit(design)
        contrast = beta[0] - beta[1]
        n_sets = sum(sum(risk.values()) > 1 for _, risk, _ in design)
        print(mode, observed, [round(e, 9) for e in expected], "nonsingleton", n_sets,
              "lag HR %.8f, lead HR %.8f, ratio %.8f" % tuple(map(math.exp, (*beta[:2], contrast))))
        if mode in ("guarded", ISOLATED):
            print("risk uses including cases:", sum(sum(risk.values()) for _, risk, _ in design))
            deletes = {}
            for date in sorted(by_date):
                reduced = fit([row for row in design if row[0] != date])
                deletes[date] = reduced[0] - reduced[1]
            if enough:
                center = mean(deletes.values())
                se = math.sqrt((len(deletes) - 1) / len(deletes)
                               * sum((value - center) ** 2 for value in deletes.values()))
                lower, upper = contrast - 1.96 * se, contrast + 1.96 * se
                dominant = min(by_date, key=lambda d: (-len(by_date[d]), d))
                print(f"{mode} delete-date ratios:", {d: round(math.exp(v), 8) for d, v in deletes.items()})
                print("%s 95%% jackknife ratio [%.8f, %.8f], dominant %s" % (
                    mode, math.exp(lower), math.exp(upper), dominant))
                if mode == ISOLATED:
                    continue
                if upper <= 0:
                    verdict = "fails, evidence against lag dominance"
                elif contrast <= 0 or deletes[dominant] <= 0:
                    verdict = "fails directional check"
                elif beta[0] > 0 and lower > 0:
                    verdict = "directional asymmetry survives"
                else:
                    verdict = "unresolved"
    print("Verdict:", verdict)


if __name__ == "__main__":
    main()
