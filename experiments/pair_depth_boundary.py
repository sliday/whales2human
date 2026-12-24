"""Audit T-49 paired depth changes under its zero floor and sample offsets."""
import argparse
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

INPUTS = {
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "Assayag/roles.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S06/sw14_119aprh10.mat": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "S06/sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "S06/sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "S06/sw15_078cprh10.mat": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "S06/sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "S06/sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
}
TARGET_TAGS = {"119a", "119b", "078a", "078c", "090a", "090b"}


def read_inputs(root, c):
    for rel, digest in INPUTS.items():
        path = root / rel
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch: {rel}")
    sensors = {Path(name).name[5:9]: root / name for name in INPUTS if name.startswith("S06/")}
    calls, labels = defaultdict(list), defaultdict(list)
    with (root / "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row["REC"][2:6]
            if tag in TARGET_TAGS:
                calls[tag].append(c["Call"](tag, line, int(row["Whale"]),
                                              c["ticks"](row["TsTo"]),
                                              c["gaps"](row, int(row["nClicks"]))))
    with (root / "Assayag/roles.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            tag = row["Tag"][2:]
            if tag in calls and int(row["nClicks"]) >= 5:
                labels[tag, c["ticks"](row["TsTo"]), c["gaps"](row, 5)].append(float(row["Focal"]))
    return sensors, calls, labels


def score_pair(pair, traces, shift_a=0, shift_b=0):
    a, b = pair
    values = []
    for call, shift in ((a, shift_a), (b, shift_b)):
        trace = traces[call.tag]
        start = call.t // 1_000_000 + 20 + shift  # 10 Hz index: 1e6 S01 ticks/sample
        now = float(np.median(trace[start - 9:start + 1, 0]))
        later = float(np.median(trace[start + 41:start + 51, 0]))
        values.append((now, later))
    (a0, a1), (b0, b1) = values
    return (a0, b0, a1, b1)


def metrics(v, clip):
    a0, b0, a1, b1 = v
    if clip:
        a0, b0, a1, b1 = (max(0.0, x) for x in (a0, b0, a1, b1))
    gap = abs(a0 - b0) - abs(a1 - b1)
    ca = 0.5 * ((abs(a0 - b0) - abs(a1 - b0)) +
                (abs(a0 - b1) - abs(a1 - b1)))
    cb = 0.5 * ((abs(a0 - b0) - abs(a0 - b1)) +
                (abs(a1 - b0) - abs(a1 - b1)))
    if abs((ca + cb) - gap) > 1e-10:
        raise ArithmeticError("participant decomposition does not sum to gap change")
    return gap, ca, cb


def write_csv(path, rows):
    rows = list(rows)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def sign(x):
    return (x > 1e-12) - (x < -1e-12)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="private directory with pinned S01/S06/Assayag inputs")
    args = parser.parse_args()
    c = run_path(str(Path(__file__).with_name("convergence.py")))
    sensors, calls, labels = read_inputs(args.root, c)
    linked = c["links"](calls)
    traces, kept = c["select"](linked, calls, labels, sensors)
    dest = args.root / "pair-depth-boundary"
    dest.mkdir(exist_ok=True)
    base, grid = [], []
    summary = defaultdict(list)
    bracketing_by_date = defaultdict(list)
    grid_signs = defaultdict(lambda: [set() for _ in range(6)])
    floor_grid_flips = defaultdict(lambda: [0, 0, 0])
    offsets = range(-2, 3)
    for a, b, overlap, agreed in kept:
        pair = (a, b)
        day = c["DAY"][a.tag[:3]]
        v0 = score_pair(pair, traces)
        unc = metrics(v0, False)
        flo = metrics(v0, True)
        base.append({"date": day, "a_row": a.line, "b_row": b.line,
                     "a_tag": a.tag, "b_tag": b.tag, "unclipped_a0": v0[0],
                     "unclipped_b0": v0[1], "unclipped_a1": v0[2],
                     "unclipped_b1": v0[3], "unclipped_gap_change": unc[0],
                     "unclipped_a_contribution": unc[1], "unclipped_b_contribution": unc[2],
                     "clipped_gap_change": flo[0], "clipped_a_contribution": flo[1],
                     "clipped_b_contribution": flo[2], "floor_delta": flo[0] - unc[0],
                     "overlap": overlap, "role_crosscheck_agreed": agreed})
        summary[day].append((unc, flo))
        for da in offsets:
            for db in offsets:
                raw_v = score_pair(pair, traces, da, db)
                unc_val = metrics(raw_v, False)
                val = metrics(raw_v, True)
                grid.append({"date": day, "a_row": a.line, "b_row": b.line,
                             "a_offset_samples": da, "b_offset_samples": db,
                             "unclipped_gap_change": unc_val[0],
                             "unclipped_a_contribution": unc_val[1],
                             "unclipped_b_contribution": unc_val[2],
                             "clipped_gap_change": val[0],
                             "clipped_a_contribution": val[1],
                             "clipped_b_contribution": val[2]})
                bracketing_by_date[day].append(val)
                for j, x in enumerate((*unc_val, *val)):
                    grid_signs[a.line, b.line][j].add(sign(x))
                for j, (u, f) in enumerate(zip(unc_val, val)):
                    floor_grid_flips[a.line, b.line][j] += sign(u) != sign(f)
    if len(base) != 127 or len(grid) != 127 * 25:
        raise ValueError(f"unexpected retained counts: {len(base)} base, {len(grid)} grid")
    write_csv(dest / "pairs.csv", base)
    write_csv(dest / "bracketing.csv", grid)
    print("pairs", len(base), "bracket configs", len(grid))
    for day in sorted(summary):
        vals = summary[day]
        unclipped = [v[0][0] for v in vals]
        clipped = [v[1][0] for v in vals]
        print(day, "n", len(vals), "unclipped_mean", np.mean([v[0][0] for v in vals]),
              "clipped_mean", np.mean([v[1][0] for v in vals]),
              "unclipped_signs", sum(sign(x) > 0 for x in unclipped),
              sum(sign(x) == 0 for x in unclipped), sum(sign(x) < 0 for x in unclipped),
              "clipped_signs", sum(sign(x) > 0 for x in clipped),
              sum(sign(x) == 0 for x in clipped), sum(sign(x) < 0 for x in clipped),
              "floor_sign_flips", sum(sign(v[0][0]) != sign(v[1][0]) for v in vals),
              "bracket_gap_minmax", min(v[0] for v in bracketing_by_date[day]),
              max(v[0] for v in bracketing_by_date[day]),
              "bracket_unclipped_gap_noninvariant", sum(len(grid_signs[(r["a_row"], r["b_row"])][0]) > 1
                                                         for r in base if r["date"] == day),
              "bracket_floored_gap_noninvariant", sum(len(grid_signs[(r["a_row"], r["b_row"])][3]) > 1
                                                       for r in base if r["date"] == day))
    print("equal_date_mean_unclipped", np.mean([np.mean([v[0][0] for v in summary[d]])
                                                   for d in sorted(summary)]),
          "equal_date_mean_clipped", np.mean([np.mean([v[1][0] for v in summary[d]])
                                                 for d in sorted(summary)]))
    for omitted in sorted(summary):
        vals = [v for day, rows in summary.items() if day != omitted for v in rows]
        print("omit", omitted, "n", len(vals), "unclipped_mean", np.mean([v[0][0] for v in vals]),
              "clipped_mean", np.mean([v[1][0] for v in vals]))
    print("overall", "floor_sign_flips", sum(sign(v["unclipped_gap_change"]) !=
                                              sign(v["clipped_gap_change"]) for v in base),
          "unclipped_gap_noninvariant", sum(len(grid_signs[x][0]) > 1 for x in grid_signs),
          "unclipped_a_share_noninvariant", sum(len(grid_signs[x][1]) > 1 for x in grid_signs),
          "unclipped_b_share_noninvariant", sum(len(grid_signs[x][2]) > 1 for x in grid_signs),
          "floored_gap_noninvariant", sum(len(grid_signs[x][3]) > 1 for x in grid_signs),
          "floored_a_share_noninvariant", sum(len(grid_signs[x][4]) > 1 for x in grid_signs),
          "floored_b_share_noninvariant", sum(len(grid_signs[x][5]) > 1 for x in grid_signs),
          "floor_induced_grid_flip_configurations", [sum(v[j] for v in floor_grid_flips.values()) for j in range(3)],
          "floor_induced_grid_flip_pairs", [sum(v[j] > 0 for v in floor_grid_flips.values()) for j in range(3)])
    for rows in (("2151", "2436"), ("1350", "1501")):
        rr = [g for g in grid if (str(g["a_row"]), str(g["b_row"])) == rows]
        print("example", rows, "n", len(rr),
              "unclipped gap range", min(g["unclipped_gap_change"] for g in rr),
              max(g["unclipped_gap_change"] for g in rr),
              "positive unclipped", sum(sign(g["unclipped_gap_change"]) > 0 for g in rr),
              "positive floored", sum(sign(g["clipped_gap_change"]) > 0 for g in rr),
              "unclipped B signs", sorted({sign(g["unclipped_b_contribution"]) for g in rr}),
              "floored B signs", sorted({sign(g["clipped_b_contribution"]) for g in rr}))
    print("derived outputs", dest)


if __name__ == "__main__":
    main()
