"""Independent W04 stepwise continuation recount using Fraction and all-pairs joins."""
import csv
import sys
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

EXPECTED = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATE_BY_TAG = dict(zip(
    ("sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090a"),
    ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31")))
STAGES = range(4, 8)


def load(p):
    if sha256(p.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("S01 source digest mismatch")
    by_rec = defaultdict(list)
    with p.open(newline="", encoding="utf-8") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            rec = (r.get("REC") or "").strip()
            if rec[:6] not in DATE_BY_TAG:
                continue
            try:
                n = int(r["nClicks"])
                t0 = Fraction(r["TsTo"])
            except (ValueError, KeyError, ZeroDivisionError):
                continue
            if n < 1:
                continue
            times = [t0]
            gaps = []
            for i in range(1, n):
                try:
                    gap = Fraction(r[f"ICI{i}"])
                except (ValueError, KeyError, ZeroDivisionError):
                    gaps.append(None)
                    break
                if gap <= 0:
                    gaps.append(None)
                    break
                gaps.append(gap)
                times.append(times[-1] + gap)
            by_rec[rec].append((line, n, gaps, times))
    return by_rec


def tally(groups):
    eligible = []
    flow = defaultdict(lambda: [0, 0, 0, 0, 0])
    for rec, rows in groups.items():
        day = DATE_BY_TAG[rec[:6]]
        for line, n, gaps, times in rows:
            f = flow[day]
            f[0] += 1
            if n < 4:
                f[1] += 1
                continue
            if len(gaps) < 3 or any(x is None for x in gaps[:3]):
                f[2] += 1
                continue
            a, b, c = gaps[:3]
            if a < Fraction(220, 1000) or b < Fraction(220, 1000) or c < Fraction(15, 1000) or c >= Fraction(160, 1000):
                f[2] += 1
                continue
            prefix = times[:4]
            conflict = False
            for other_line, _, _, other_times in rows:
                if line == other_line:
                    continue
                for x in prefix:
                    for y in other_times:
                        if y <= prefix[-1] and abs(x-y) < Fraction(2, 1000):
                            conflict = True
                            break
                    if conflict:
                        break
                if conflict:
                    break
            if conflict:
                f[3] += 1
                continue
            sharp = 6*c < a+b
            eligible.append((day, n, sharp))
            f[4] += 1
    counts = defaultdict(lambda: [0, 0, 0, 0])
    for day, n, sharp in eligible:
        for j in STAGES:
            if n >= j:
                k = counts[(day, j)]
                if sharp:
                    k[0] += 1
                    k[1] += n >= j+1
                else:
                    k[2] += 1
                    k[3] += n >= j+1
    common = sorted({d for d, _ in counts if all(counts[(d,j)][0] and counts[(d,j)][2] for j in STAGES)})
    rds = {d: [counts[(d,j)][1]/counts[(d,j)][0] - counts[(d,j)][3]/counts[(d,j)][2] for j in STAGES] for d in common}
    return eligible, flow, counts, common, rds


def run(path):
    groups = load(Path(path))
    eligible, flow, counts, common, rds = tally(groups)
    print("independent_fraction_recount")
    print("source_rows", sum(x[0] for x in flow.values()), "eligible", len(eligible))
    for day in sorted(flow):
        print("eligibility", day, *flow[day])
    for (day, j), x in sorted(counts.items()):
        print("stage", day, j, *x)
    print("all_date_stage_rd (post-score decomposition) day stage sharp_next sharp_risk mild_next mild_risk rd_or_NA")
    for day in sorted(flow):
        for j in STAGES:
            x = counts.get((day, j), [0, 0, 0, 0])
            value = x[1]/x[0]-x[3]/x[2] if x[0] and x[2] else None
            print("date_stage_rd", day, j, x[1], x[0], x[3], x[2], "NA" if value is None else f"{value:+.9f}")
    print("pooled_stage_rates stage sharp_risk sharp_next mild_risk mild_next")
    for j in STAGES:
        cells=[x for (d,stage),x in counts.items() if stage==j]
        print("pooled",j,sum(x[0] for x in cells),sum(x[1] for x in cells),sum(x[2] for x in cells),sum(x[3] for x in cells))
    print("common_dates", ",".join(common), "n", len(common))
    if common:
        means = [sum(rds[d][i] for d in common)/len(common) for i in range(4)]
        value = means[2] - (means[0]+means[1]+means[3])/3
        print("stage_rd", *(f"{x:+.9f}" for x in means))
        for d in common:
            v=rds[d]
            z=v[2]-(v[0]+v[1]+v[3])/3
            print("date_rd",d,*(f"{x:+.9f}" for x in v),f"L={z:+.9f}")
        print(f"L_rd_6to7_minus_other_mean={value:+.9f}")
        for drop in common:
            rem = [d for d in common if d != drop]
            if rem:
                m = [sum(rds[d][i] for d in rem)/len(rem) for i in range(4)]
                z = m[2] - (m[0]+m[1]+m[3])/3
                print("drop", drop, f"L={z:+.9f}", f"rd6to7={m[2]:+.9f}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -I experiments/w04_step_hazard_check.py S01/sperm-whale-dialogues.csv")
    run(sys.argv[1])
