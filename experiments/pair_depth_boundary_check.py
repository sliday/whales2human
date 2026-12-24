"""Independent arithmetic check of pair_depth_boundary.py output."""
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


MEASURES = ("gap_change", "a_contribution", "b_contribution")
FIELDS = tuple(f"{prefix}_{metric}" for prefix in ("unclipped", "clipped") for metric in MEASURES)


def describe(rows):
    columns = list(zip(*rows))
    signs = [(sum(x > 1e-12 for x in column),
              sum(abs(x) <= 1e-12 for x in column),
              sum(x < -1e-12 for x in column)) for column in columns]
    return signs, tuple(mean(column) for column in columns)


def column_means(rows):
    return tuple(mean(column) for column in zip(*rows))


def rounded(values):
    return " ".join(f"{x:+.6f}" for x in values)


def summarize(dates, grid):
    print("review summary order: raw gap/A/B, floored gap/A/B")
    for day, rows in sorted(dates.items()):
        signs, means = describe(rows)
        print(day, "n", len(rows), "signs (+,0,−)", signs, "means m", rounded(means))
        value_ranges = [tuple(means[k] for k in (0, 3))
                        for means in (column_means(values) for values in grid[day].values())]
        print(day, "shared-offset gap-mean range m",
              rounded([x for column in zip(*value_ranges) for x in (min(column), max(column))]))
        columns = tuple(zip(*(row for values in grid[day].values() for row in values)))
        print(day, "individual gap range m",
              rounded([x for k in (0, 3) for x in (min(columns[k]), max(columns[k]))]))
    nominal = {day: column_means(rows) for day, rows in dates.items()}
    all_rows = [row for rows in dates.values() for row in rows]
    print("pooled nominal signs", describe(all_rows)[0])
    print("equal-date means m", rounded(column_means(nominal.values())))
    for day in sorted(nominal):
        print("omit", day, "equal-date means m",
              rounded(column_means([means for date, means in nominal.items() if date != day])),
              "pair-pooled means m",
              rounded(column_means([row for date, rows in dates.items() if date != day for row in rows])))


def main(root):
    root = Path(root)
    expected = {
        "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        "S06/sw14_119aprh10.mat": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
        "S06/sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
        "S06/sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
        "S06/sw15_078cprh10.mat": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
        "S06/sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
        "S06/sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    }
    for rel, digest in expected.items():
        assert hashlib.sha256((root / rel).read_bytes()).hexdigest() == digest, rel
    source = {}
    with (root / "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
        for lineno, row in enumerate(csv.DictReader(f), 2):
            source[lineno] = row
    tags = {p.name[5:9]: loadmat(p, squeeze_me=True, variable_names=["p"])["p"]
            for p in (root / "S06").glob("*.mat")}
    out = root / "pair-depth-boundary"
    pairs = read_csv(out / "pairs.csv")
    bracket = read_csv(out / "bracketing.csv")
    assert len(pairs) == 127 and len(bracket) == 3175
    floor_flips, grid_flips = [], []
    sign_sets = {}
    floor_config_flips = [0, 0, 0]
    nominal_by_date = defaultdict(list)
    grid_by_date = defaultdict(lambda: defaultdict(list))
    pivotal_b_shares = []
    expected_offsets = set(product(range(-2, 3), repeat=2))
    for pair in pairs:
        a, b = source[int(pair["a_row"])], source[int(pair["b_row"])]
        expected_tags = (a["REC"][2:6], b["REC"][2:6])
        assert expected_tags == (pair["a_tag"], pair["b_tag"])
        idxs = []
        for row in (a, b):
            ticks = round(Decimal(row["TsTo"]) * 10_000_000)
            idxs.append(ticks // 1_000_000 + 20)
        raw = []
        for tag, idx in zip(expected_tags, idxs):
            p = tags[tag]
            raw.append((float(np.median(p[idx-9:idx+1])),
                        float(np.median(p[idx+41:idx+51]))))
        a0, a1 = raw[0]
        b0, b1 = raw[1]
        gu = abs(a0-b0) - abs(a1-b1)
        z = tuple(max(0, v) for v in (a0,b0,a1,b1))
        gc = abs(z[0]-z[1]) - abs(z[2]-z[3])
        ca = 0.5*((abs(z[0]-z[1])-abs(z[2]-z[1]))+
                  (abs(z[0]-z[3])-abs(z[2]-z[3])))
        cb = 0.5*((abs(z[0]-z[1])-abs(z[0]-z[3]))+
                  (abs(z[2]-z[1])-abs(z[2]-z[3])))
        assert abs(gu-float(pair["unclipped_gap_change"])) < 1e-12
        assert abs(gc-float(pair["clipped_gap_change"])) < 1e-12
        assert abs(ca-float(pair["clipped_a_contribution"])) < 1e-12
        assert abs(cb-float(pair["clipped_b_contribution"])) < 1e-12
        assert abs(float(pair["unclipped_a_contribution"]) +
                   float(pair["unclipped_b_contribution"]) - gu) < 1e-10
        assert abs(float(pair["clipped_a_contribution"]) +
                   float(pair["clipped_b_contribution"]) - gc) < 1e-10
        if (gu > 1e-12) - (gu < -1e-12) != (gc > 1e-12) - (gc < -1e-12):
            floor_flips.append((pair["date"], pair["a_row"], pair["b_row"], gu, gc, raw))
        keys = (pair["a_row"], pair["b_row"])
        values = [r for r in bracket if (r["a_row"], r["b_row"]) == keys]
        assert len(values) == 25
        assert {(int(r["a_offset_samples"]), int(r["b_offset_samples"])) for r in values} == expected_offsets
        signs = [set() for _ in range(6)]
        for r in values:
            da, db = int(r["a_offset_samples"]), int(r["b_offset_samples"])
            a0 = float(np.median(tags[expected_tags[0]][idxs[0]+da-9:idxs[0]+da+1]))
            a1 = float(np.median(tags[expected_tags[0]][idxs[0]+da+41:idxs[0]+da+51]))
            b0 = float(np.median(tags[expected_tags[1]][idxs[1]+db-9:idxs[1]+db+1]))
            b1 = float(np.median(tags[expected_tags[1]][idxs[1]+db+41:idxs[1]+db+51]))
            raw_v = (a0,b0,a1,b1)
            clipped_v = tuple(max(0.0,v) for v in raw_v)
            recomputed = []
            for prefix, v in (("unclipped", raw_v), ("clipped", clipped_v)):
                x0,y0,x1,y1=v
                gap=abs(x0-y0)-abs(x1-y1)
                ca=.5*((abs(x0-y0)-abs(x1-y0))+(abs(x0-y1)-abs(x1-y1)))
                cb=.5*((abs(x0-y0)-abs(x0-y1))+(abs(x1-y0)-abs(x1-y1)))
                assert abs(gap-float(r[prefix+"_gap_change"])) < 1e-12
                assert abs(ca-float(r[prefix+"_a_contribution"])) < 1e-12
                assert abs(cb-float(r[prefix+"_b_contribution"])) < 1e-12
                assert abs(ca+cb-gap) < 1e-10
                recomputed.extend((gap, ca, cb))
            grid_by_date[pair["date"]][da, db].append(tuple(recomputed))
            if keys == ("2151", "2436"):
                pivotal_b_shares.append((recomputed[2], recomputed[5]))
            if (da, db) == (0, 0):
                assert all(abs(value - float(pair[field])) < 1e-12 for value, field in zip(recomputed, FIELDS))
                nominal_by_date[pair["date"]].append(tuple(recomputed))
            raw_vals=[float(r[k]) for k in ("unclipped_gap_change","unclipped_a_contribution","unclipped_b_contribution")]
            clip_vals=[float(r[k]) for k in ("clipped_gap_change","clipped_a_contribution","clipped_b_contribution")]
            for j,(u,f) in enumerate(zip(raw_vals,clip_vals)):
                signs[j].add((u>1e-12)-(u< -1e-12))
                signs[j+3].add((f>1e-12)-(f< -1e-12))
                floor_config_flips[j] += ((u>1e-12)-(u< -1e-12)) != ((f>1e-12)-(f< -1e-12))
        sign_sets[keys]=signs
        if len(signs[0]) > 1 or len(signs[3]) > 1:
            grid_flips.append((pair["date"], *keys))
    print("independent primary check: 127/127 gap changes matched to <1e-12 m")
    print("floor sign flips:", floor_flips)
    print("gap sign noninvariant pairs (raw/floored):",
          sum(len(v[0])>1 for v in sign_sets.values()),sum(len(v[3])>1 for v in sign_sets.values()))
    print("A-share sign noninvariant pairs (raw/floored):",
          sum(len(v[1])>1 for v in sign_sets.values()),sum(len(v[4])>1 for v in sign_sets.values()))
    print("B-share sign noninvariant pairs (raw/floored):",
          sum(len(v[2])>1 for v in sign_sets.values()),sum(len(v[5])>1 for v in sign_sets.values()))
    print("floor-induced offset sign flips by gap/A/B:", floor_config_flips)
    for ids in (("2151","2436"),("1350","1501")):
        vals=[r for r in bracket if (r["a_row"],r["b_row"])==ids]
        print("example", ids,
              "raw gap min/max", min(float(r["unclipped_gap_change"]) for r in vals), max(float(r["unclipped_gap_change"]) for r in vals),
              "raw positive", sum(float(r["unclipped_gap_change"])>1e-12 for r in vals),
              "floored positive", sum(float(r["clipped_gap_change"])>1e-12 for r in vals),
              "B raw/floored signs", sorted(sign_sets[ids][2]), sorted(sign_sets[ids][5]))

    summarize(nominal_by_date, grid_by_date)
    raw, floored = zip(*pivotal_b_shares)
    assert len(raw) == 25 and all(x < -1e-12 for x in raw)
    assert sum(abs(x) <= 1e-12 for x in floored) == 5 and all(x <= 1e-12 for x in floored)
    print("2151/2436 B-share raw/floored min/max m", rounded((min(raw), max(raw), min(floored), max(floored))))


if __name__ == "__main__":
    import sys
    main(sys.argv[1])
