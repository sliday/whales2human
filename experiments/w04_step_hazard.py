"""W04 discrete continuation transitions from the click-four risk set."""
import csv
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = {"sw106a":"2014-04-16", "sw114b":"2014-04-24", "sw119b":"2014-04-29", "sw061b":"2015-03-02", "sw078a":"2015-03-19", "sw085a":"2015-03-26", "sw090a":"2015-03-31"}
STAGES = (4, 5, 6, 7)
EPS = Decimal("0.002")


def load(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("S01 source digest mismatch")
    rows = []
    with path.open(newline="", encoding="utf-8") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            rec = (r.get("REC") or "").strip()
            if rec[:6] not in TAGS:
                continue
            try:
                n = int(r["nClicks"])
                onset = Decimal(r["TsTo"])
            except (ValueError, InvalidOperation, KeyError):
                continue
            if n < 1 or not onset.is_finite():
                continue
            marks = [onset]
            gaps = []
            for i in range(1, n):
                try:
                    gap = Decimal(r[f"ICI{i}"])
                except (InvalidOperation, KeyError):
                    gaps.append(None)
                    break
                if not gap.is_finite() or gap <= 0:
                    gaps.append(None)
                    break
                gaps.append(gap)
                marks.append(marks[-1] + gap)
            rows.append({"line":line,"rec":rec,"day":TAGS[rec[:6]],"n":n,"gaps":gaps,"marks":marks})
    return rows


def screen(rows):
    by_rec = defaultdict(list)
    for r in rows:
        by_rec[r["rec"]].append(r)
    flow = defaultdict(lambda: [0, 0, 0, 0, 0])
    kept = []
    for r in rows:
        day, n = r["day"], r["n"]
        f = flow[day]
        f[0] += 1
        if n < 4:
            f[1] += 1
            continue
        if len(r["gaps"]) < 3 or any(x is None for x in r["gaps"][:3]):
            f[2] += 1
            continue
        a, b, c = r["gaps"][:3]
        if a < Decimal("0.220") or b < Decimal("0.220") or not Decimal("0.015") <= c < Decimal("0.160"):
            f[2] += 1
            continue
        prefix = r["marks"][:4]
        if any(abs(x-y) < EPS for other in by_rec[r["rec"]] if other["line"] != r["line"] for x in prefix for y in other["marks"] if y <= prefix[-1]):
            f[3] += 1
            continue
        r["sharp"] = 6*c < a+b
        kept.append(r)
        f[4] += 1
    return kept, flow


def analyze(rows):
    cells = defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        for j in STAGES:
            if r["n"] >= j:
                x = cells[(r["day"], j)]
                q = 0 if r["sharp"] else 2
                x[q] += 1
                x[q+1] += r["n"] >= j+1
    common = sorted(d for d in {d for d, _ in cells} if all(cells[(d,j)][0] and cells[(d,j)][2] for j in STAGES))
    rds = {d:[cells[(d,j)][1]/cells[(d,j)][0]-cells[(d,j)][3]/cells[(d,j)][2] for j in STAGES] for d in common}
    means = [sum(rds[d][i] for d in common)/len(common) for i in range(4)] if common else None
    lval = means[2]-(means[0]+means[1]+means[3])/3 if means else None
    return cells, common, rds, means, lval


def main(path):
    rows, flow = screen(load(Path(path)))
    cells, common, rds, means, lval = analyze(rows)
    print("W04 stepwise continuation contrast; reused exploratory S01 dates")
    print("eligibility day source_rows under4 gate_fail competing eligible")
    for d in sorted(flow):
        print("eligibility",d,*flow[d])
    print("stage_counts day stage sharp_risk sharp_next mild_risk mild_next")
    for (d,j),x in sorted(cells.items()):
        print("stage",d,j,*x)
    print("all_date_stage_rd (post-score decomposition) day stage sharp_next sharp_risk mild_next mild_risk rd_or_NA")
    for d in sorted(flow):
        for j in STAGES:
            x=cells.get((d,j),[0,0,0,0])
            value=(x[1]/x[0]-x[3]/x[2]) if x[0] and x[2] else None
            print("date_stage_rd",d,j,x[1],x[0],x[3],x[2],"NA" if value is None else f"{value:+.9f}")
    print("pooled_stage_rates stage sharp_risk sharp_next mild_risk mild_next")
    for j in STAGES:
        all_cells=[x for (d,stage),x in cells.items() if stage==j]
        print("pooled",j,sum(x[0] for x in all_cells),sum(x[1] for x in all_cells),sum(x[2] for x in all_cells),sum(x[3] for x in all_cells))
    print("common_dates",",".join(common),"n",len(common))
    if means is None:
        print("verdict=UNRESOLVED insufficient common-date denominators")
        return
    print("stage_rd_4to5_5to6_6to7_7to8",*(f"{x:+.9f}" for x in means))
    for d in common:
        vals=rds[d]
        value=vals[2]-(vals[0]+vals[1]+vals[3])/3
        print("date_rd",d,*(f"{x:+.9f}" for x in vals),f"L={value:+.9f}")
    print(f"L_6to7_minus_other_mean={lval:+.9f}")
    for drop in common:
        ds=[d for d in common if d!=drop]
        if not ds: continue
        m=[sum(rds[d][i] for d in ds)/len(ds) for i in range(4)]
        v=m[2]-(m[0]+m[1]+m[3])/3
        print("drop",drop,f"L={v:+.9f}",f"rd6to7={m[2]:+.9f}")
    if len(common)<4:
        print("verdict=UNRESOLVED fewer than four common dates")
    elif lval>0 and means[2]>0 and all(means[2]>means[i] for i in (0,1,3)):
        stable=True
        for drop in common:
            ds=[d for d in common if d!=drop]
            if not ds: continue
            m=[sum(rds[d][i] for d in ds)/len(ds) for i in range(4)]
            if not (m[2]-(m[0]+m[1]+m[3])/3>0 and m[2]>max(m[i] for i in (0,1,3))): stable=False
        print("verdict="+("LOCALIZED pattern survives date deletions (descriptive only)" if stable else "LOCALIZED pooled pattern; deletion ordering unstable"))
    else:
        print("verdict=NO localized 6-to-7 concentration under frozen contrast")


if __name__ == "__main__":
    if len(sys.argv)!=2: raise SystemExit("usage: python -I experiments/w04_step_hazard.py S01/sperm-whale-dialogues.csv")
    main(sys.argv[1])
