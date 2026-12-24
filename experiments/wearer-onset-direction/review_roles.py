"""Guarded T-737 review sensitivity for nine disputed onsets."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import math
from pathlib import Path
import runpy

S = runpy.run_path(str(Path(__file__).with_name("score.py")))
W = S["W"]
TAG = "sw106a"


def select(root):
    with (root / W["S19A"]).open(encoding="utf-8-sig", newline="") as stream:
        return {line for line, row in enumerate(csv.DictReader(stream), 2)
                if row["Tag"] == TAG and row["Focal"] == "1.0"
                and Fraction(row["TsTo"]) > 30_000
                and row["guy_coda_type"] == "1+1+3"}


def guarded(rows, dates, flags):
    intervals, _, ctx, _ = W["build"](rows, dates, flags)
    packed = {(iv["tag"], iv["line"]): (iv["L"], iv["event"], iv["target"]) for iv in intervals}
    tags = {}
    for tag, info in ctx.items():
        group = info["group"]
        tags[tag] = (W["tag_lists"](group, flags),
                     {r["line"]: (a, b) for a, b, members in info["clusters"] for r in members},
                     [(r["start"], r["last"]) for r in group if r["line"] in flags],
                     info["blocks"])
    cases = {}
    for i, risk, elapsed in W["risk_sets"](intervals):
        case = intervals[i]
        hist, bounds, spans, blocks = tags[case["tag"]]
        onsets = hist["ons"]
        if S["eligibility"](case["E"] + elapsed, bounds[case["line"]], spans, blocks, onsets) != "retained":
            continue
        choices = {}
        for j in risk:
            v = intervals[j]
            t = v["E"] + elapsed
            if S["eligibility"](t, bounds[v["line"]], spans, blocks, onsets) == "retained":
                choices[v["line"]] = S["paired"](t, onsets, 0) + W["covariates"](t, hist)[1:]
        cases[case["tag"], case["target"]] = (case["date"], case["line"], choices)
    return packed, cases


def changes(a, b):
    return len(b.keys() - a.keys()), len(a.keys() - b.keys()), sum(a[k] != b[k] for k in a.keys() & b.keys())


def main(root):
    rows = W["load"](root, W["manifest"]())
    disputed = select(root)
    if len(disputed) != 9:
        raise ValueError("Expected nine disputed marks in the pinned S19A file")
    dates = W["tag_dates"](rows)
    flags = W["flag_duplicates"](rows, dates)
    baseline, base_risk = guarded(rows, dates, flags)
    print("Disputed marks:", len(disputed),
          "parent starts:", sum(event and target in disputed for _, event, target in baseline.values()),
          "guarded starts:", sum(target in disputed for _, target in base_risk),
          "origins:", sum(origin in disputed for _, origin in baseline),
          "already flagged:", len(disputed & flags), flush=True)
    reassigned = [dict(r, focal=0) if r["line"] in disputed else r for r in rows]
    removed = [r for r in rows if r["tag"] != TAG]
    scenarios = (
        ("original", baseline, base_risk),
        ("outcomes omitted", baseline, {k: v for k, v in base_risk.items() if k[1] not in disputed}),
        ("censor disputed", *guarded(rows, dates, flags | disputed)),
        ("reassign disputed", *guarded(reassigned, dates, W["flag_duplicates"](reassigned, dates))),
        ("remove sw106a", *guarded(removed, dates, W["flag_duplicates"](removed, dates))),
    )
    print("Changes listed as added, removed, changed common members.")
    for mode, intervals, risk in scenarios:
        design = [(date, Counter(choices.values()), choices[line]) for date, line, choices in risk.values()]
        b_lag, b_lead, *_ = S["fit"](design)
        counts, expected = S["summarize"](design)
        print(mode, "intervals:", len(intervals), "parent starts:", sum(x[1] for x in intervals.values()),
              "guarded starts:", len(risk), "cases:", counts, "expected:", [round(v, 9) for v in expected])
        print("  changed intervals:", changes(baseline, intervals), "changed risk sets:", changes(base_risk, risk),
              "HRs and ratio: %.8f %.8f %.8f" % tuple(map(math.exp, (b_lag, b_lead, b_lag - b_lead))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_root", type=Path)
    main(parser.parse_args().data_root)
