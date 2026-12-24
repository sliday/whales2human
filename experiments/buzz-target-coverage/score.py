"""Count future pressure availability from paired-tag history windows."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from buzz_rdx import read_table

PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
FLAGS = ("BUZZ_pres", "DW_2h", "UPAS_2h", "TS")


def sequences(data):
    tags = {tag for pair in PAIRS.values() for tag in pair}
    result = {}
    for tag in tags:
        rows = np.flatnonzero(data["tag"] == "sw19_" + tag)
        rows = rows[np.argsort(data["datetime"][rows])]
        d = {key: values[rows] for key, values in data.items()}
        if (not len(rows) or not np.all(np.isfinite(d["datetime"]))
                or np.any(np.diff(d["datetime"]) <= 0)):
            raise ValueError("Missing tag or invalid timestamps")
        d["history"] = ((d["baseline"] == 1) & np.isfinite(d["depth_first"])
                        & np.isfinite(d["fluken"]) & (d["fluken"] >= 0))
        for name in FLAGS:
            d["history"] &= np.isin(d[name], [0, 1])
        d["step"] = np.abs(np.diff(d["datetime"]) - 60) <= .001
        result[tag] = d
    return result


def block(d, i):
    return (4 <= i < len(d["row"]) and d["history"][i - 4:i + 1].all()
            and d["step"][i - 4:i].all())


def pressure(d, left, target):
    if not 0 <= left < len(d["step"]) or not d["step"][left]:
        return "gap"
    if d["baseline"][target] != 1:
        return "mask"
    if not np.isfinite(d["depth_first"][target]):
        return "depth"
    return "available"


def select(series, offset):
    counts = defaultdict(Counter)
    records = []
    for pair, tags in PAIRS.items():
        for bt, at in (tags, tags[::-1]):
            b, a = series[bt], series[at]
            a_times = a["datetime"] + offset
            b_depth, a_depth = b["depth_first"], a["depth_first"]
            gates = counts[pair, bt]
            for i, t in enumerate(b["datetime"]):
                gates["candidates"] += 1
                if not block(b, i):
                    gates["B history"] += 1
                    continue
                s = bisect_right(a_times, t - 120) - 1
                if s < 0 or a_times[s] <= t - 180 or not block(a, s + 1):
                    gates["A history"] += 1
                    continue
                delta = a_depth[s + 1] - b_depth[i]
                if min(b_depth[i], a_depth[s + 1]) < 100 or abs(delta) < 50:
                    gates["depth"] += 1
                    continue
                gates["opportunities"] += 1
                cell = (bt, int(t // 1800), int(b_depth[i] // 100),
                        int(np.sign(b_depth[i] - b_depth[i - 1])),
                        int(np.sign(a_depth[s + 1] - a_depth[s])), int(np.sign(delta)))
                future = pressure(b, i, i + 1)
                earlier = pressure(b, i - 5, i - 5)
                strict = future == "available" and b["history"][i + 1]
                moved = (int(np.sign(delta) * (b_depth[i + 1] - b_depth[i]) >= 20)
                         if future == "available" else None)
                records.append(dict(offset=offset, pair=pair, tag=bt, b_id=int(b["row"][i]),
                                    a_id=int(a["row"][s]), cue=int(a["BUZZ_pres"][s]),
                                    cell=cell, future=future, earlier=earlier,
                                    strict=int(strict), moved=moved))
    return records, counts


def availability(rows, column):
    return sum(row[column] == "available" for row in rows)


def weighted(rows):
    cells = defaultdict(lambda: ([], []))
    for row in rows:
        cells[row["cell"]][row["cue"]].append(row)
    weight = 0
    totals = np.zeros(2)
    retained = np.zeros(2, dtype=int)
    for zero, buzz in cells.values():
        w = min(len(zero), len(buzz))
        if not w:
            continue
        weight += w
        retained += [len(zero), len(buzz)]
        for i, column in enumerate(("future", "earlier")):
            totals[i] += w * (availability(buzz, column) / len(buzz)
                              - availability(zero, column) / len(zero))
    return weight, totals / weight if weight else None, retained.tolist()


def pp(value):
    return "NA" if value is None else f"{value * 100:+.4f}"


def describe(rows):
    data = []
    for cue in (0, 1):
        group = [row for row in rows if row["cue"] == cue]
        n = len(group)
        past = availability(group, "earlier")
        good = availability(group, "future")
        strict = sum(row["strict"] for row in group)
        hits = sum(row["moved"] == 1 for row in group)
        failures = Counter(row["future"] for row in group if row["future"] != "available")
        print(f"   cue {cue}: {good}/{n} strict={strict} pre={past} hits={hits} missing={dict(failures)}")
        data.append((n, good, hits))
    (n0, g0, h0), (n1, g1, h1) = data
    complete = h1 / g1 - h0 / g0 if g0 and g1 else None
    if n0 and n1:
        lo = h1 / n1 - (h0 + n0 - g0) / n0
        hi = (h1 + n1 - g1) / n1 - h0 / n0
        print(f"   movement pp complete={pp(complete)} bounds=[{pp(lo)}, {pp(hi)}] width={pp(hi - lo)}")


def report(records, counts, offset):
    print(f"Offset {offset:+d} s")
    supported = {}
    for pair, tags in PAIRS.items():
        rows = [r for r in records if r["pair"] == pair]
        for tag in tags:
            print(f"  {tag} gates {dict(counts[pair, tag])}")
            describe([r for r in rows if r["tag"] == tag])
        print(f"  Pair {pair}")
        describe(rows)
        weight, effects, kept = weighted(rows)
        raw = [sum(row["cue"] == cue for row in rows) for cue in (0, 1)]
        print(f"   weight={weight} unmatched={[n - k for n, k in zip(raw, kept)]}"
              f" future/pre pp={list(map(pp, effects)) if effects is not None else 'NA'}")
        if weight >= 20:
            supported[pair] = effects
    print("  Pooled")
    describe(records)
    if len(supported) < 3:
        print("  Standardized comparison lacks pair support")
        return
    print("  Equal-pair future/pre pp:", list(map(pp, np.mean(list(supported.values()), axis=0))))
    print("  Future pp by omitted pair:",
          {pair: pp(np.mean([e[0] for p, e in supported.items() if p != pair]))
           for pair in supported})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("--audit", type=Path, help="optional private source-row crosswalk")
    args = cli.parse_args()
    series = sequences(read_table(args.input))
    audit = []
    for offset in (0, -15, 15):
        records, counts = select(series, offset)
        report(records, counts, offset)
        audit.extend(records)
    if args.audit:
        columns = ("offset", "pair", "tag", "b_id", "a_id", "cue", "cell",
                   "future", "earlier", "strict", "moved")
        with args.audit.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
            writer.writeheader()
            writer.writerows(audit)


if __name__ == "__main__":
    main()
