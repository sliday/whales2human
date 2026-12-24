"""Recount T-1512 listing sensitivity on four spent dates. See plan.md."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
from itertools import product
import json
from math import ceil, floor, isfinite
from pathlib import Path
from statistics import mean, median

from scipy.io import loadmat


PAIRS = [
    ("2014-04-29", "sw119a", "sw119b", 1870.2),
    ("2015-03-19", "sw078a", "sw078c", 2466.8),
    ("2015-03-31", "sw090a", "sw090b", 1449.7),
    ("2015-04-01", "sw091a", "sw091b", 2000.2),
]
FILES = "14_119a 14_119b 15_078a 15_078c 15_090a 15_090b 15_091a 15_091b".split()
SHIFTS = (-10, -5, 0, 5, 10)
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Coda:
    line: int
    start: float
    gaps: tuple
    focal: float

    @property
    def end(self):
        return self.start + sum(self.gaps)


def fingerprint(x, y):
    return len(x.gaps) == len(y.gaps) and all(
        abs(a - b) <= .002 for a, b in zip(x.gaps, y.gaps)
    )


def numeric(value):
    try:
        return float(value)
    except ValueError:
        return float("nan")


def inputs(path, directory):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S19A version")
    pins = Path(__file__).resolve().parents[1] / "after-tagging" / "inputs.sha256"
    hashes = {Path(name).name: digest for digest, name in
              (line.split() for line in pins.read_text().splitlines() if line.strip())}
    rows = defaultdict(list)
    exclusions = defaultdict(Counter)
    depths = {}
    for suffix in FILES:
        tag = "sw" + suffix.split("_")[1]
        name = f"sw{suffix}prh10.mat"
        source = directory / name
        if hashlib.sha256(source.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected S06 version: {name}")
        mat = loadmat(source, variable_names=["fs", "p"])
        fs, p = float(mat["fs"].item()), mat["p"].ravel()
        worn = (p > 20).nonzero()[0]
        depths[tag] = (fs, p, int(worn[0]), int(worn[-1]))

    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, raw in enumerate(csv.DictReader(handle), 2):
            tag = raw["Tag"]
            if tag not in depths:
                continue
            t, n, focal = (numeric(raw[key]) for key in ("TsTo", "nClicks", "Focal"))
            if focal == 1:
                exclusions[tag]["raw_focal"] += 1
            elif focal != 0:
                exclusions[tag]["invalid_focal"] += 1
            if not (t >= 0 and isfinite(t) and n.is_integer() and 4 <= n <= 41):
                exclusions[tag]["invalid_row" if focal == 1 else "invalid_other"] += 1
                continue
            gaps = tuple(numeric(raw[f"ICI{i}"]) for i in range(1, int(n)))
            if any(not isfinite(gap) or gap <= 0 for gap in gaps):
                exclusions[tag]["invalid_row" if focal == 1 else "invalid_other"] += 1
                continue
            rows[tag].append(Coda(line, t, gaps, focal))
    return rows, depths, exclusions


def without_duplicates(rows):
    removed = set()
    for i, x in enumerate(rows):
        for y in rows[i+1:]:
            if abs(x.start - y.start) <= .010 and fingerprint(x, y):
                removed.update((x.line, y.line))
    return [x for x in rows if x.line not in removed], removed


def unique(links):
    first, second = (Counter(link[i].line for link in links) for i in (0, 1))
    return [link for link in links if first[link[0].line] == second[link[1].line] == 1]


def clock(links):
    links = unique(links)
    bands = [(lag, [link for link in links if abs(link[2] - lag) <= .100])
             for _, _, lag in links]
    bands.sort(key=lambda band: (-len(band[1]), band[0]))
    if not bands:
        return None, set()
    center, winning = bands[0]
    if len(winning) < 5 or any(
        len(band) == len(winning) and abs(center - other) > .200 for other, band in bands
    ):
        return None, set()
    return median(link[2] for link in winning), {x.line for x, _, _ in winning}


def physically(depth, start, end, receiver):
    fs, pressure, first, last = depth
    pad = 1 if receiver else 0
    left, right = floor(fs * (start - pad)), ceil(fs * (end + pad))
    if left < first or right > last:
        return False
    if not receiver:
        return True
    window = pressure[left:right + 1]
    return bool(((window >= 2) & (window <= 200)).all())


def listings(shapes, lags, shift):
    links = [(x, y, lag) for x, y, lag in shapes
             if lags[y.line] is not None and abs(lag - lags[y.line] - shift) <= 1]
    good = {y.line: x for x, y, _ in unique(links)}
    any_match = {y.line for _, y, _ in links}
    status = {line: "ambiguity" for line in any_match}
    status.update((line, "hit") for line, x in good.items() if x.focal == 0)
    focal_conflicts = {y.line for x, y, _ in links if x.focal == 1}
    return status, focal_conflicts


def coverage(receivers, projected, gap):
    previous, later = set(), set()
    for receiver in receivers:
        dt = receiver.start - projected
        if -60 <= dt <= 0 and (gap == 0 or dt < -gap):
            previous.add(receiver.line)
        if 0 <= dt <= 60 and (gap == 0 or dt > gap):
            later.add(receiver.line)
    return bool(previous and later and len(previous | later) > 1)


def evaluate(raw_a, raw_b, depth_a, depth_b, prior):
    a, _ = without_duplicates(raw_a)
    b, dup = without_duplicates(raw_b)
    shapes = [(x, y, x.start - y.start) for x in a for y in b if fingerprint(x, y)]
    anchors = [link for link in shapes if abs(link[2] - prior) <= 1]
    pooled, pooled_ids = clock(anchors)
    trained = {}
    clean_lags = {}
    for y in b:
        cell = 120 * floor(y.start / 120)
        if cell not in trained:
            links = [(x, z, lag) for x, z, lag in anchors if x.focal == 1 and z.focal == 0
                     and not cell - 2 <= z.start <= cell + 122
                     and not cell - 4 <= x.start - prior <= cell + 124]
            offset, _ = clock(links)
            trained[cell] = offset, {x.line for x, _, _ in links}
        clean_lags[y.line] = trained[cell][0]
    clean = {shift: listings(shapes, clean_lags, shift) for shift in SHIFTS}
    pooled_status, _ = listings(shapes, dict.fromkeys(clean_lags, pooled), 0)
    recorded = {y.line: {"excluded": "duplicate"} for y in raw_b if y.line in dup and y.focal == 1}
    for y in b:
        if y.focal != 1:
            continue
        lag = clean_lags[y.line]
        sender = physically(depth_b, y.start, y.end, False)
        row = {"sender": sender, "clean_lag": lag, "pooled_lag": pooled}
        row["clean_depth"] = lag is not None and physically(depth_a, y.start + lag, y.end + lag, True)
        row["pooled_depth"] = pooled is not None and physically(depth_a, y.start + pooled, y.end + pooled, True)
        recorded[y.line] = row
        if not (sender and row["clean_depth"]):
            continue
        projected = y.start + lag
        used = trained[120 * floor(y.start / 120)][1]
        witnesses = [x for x in a if x.line in pooled_ids and x.line not in used]
        wearers = [x for x in a if x.focal == 1 and x.line not in used]
        row.update(
            pooled_gate=coverage(witnesses, projected, 0),
            shadow_gate=coverage(witnesses, projected, 2),
            separate_gate=coverage(wearers, projected, 2),
            pooled_result=pooled_status.get(y.line, "unlisted"),
            clean_result=clean[0][0].get(y.line, "unlisted"),
            overlap=("uncertain" if y.line in clean[0][1] else
                     "yes" if any(x.focal == 1 and x.start < y.end + lag and
                                  x.end > projected for x in a) else "no"),
            shifts={shift: clean[shift][0].get(y.line, "unlisted")
                    for shift in SHIFTS if physically(depth_a, projected + shift, y.end + lag + shift, True)},
        )
    return recorded


def counts(rows, key):
    c = Counter(row[key] for row in rows)
    return [c[name] for name in ("hit", "ambiguity", "unlisted")]


def summarize(rows):
    known = [row for row in rows.values() if "sender" in row]
    physical = [row for row in known if row.get("clean_result")]
    common = [row for row in physical if row["pooled_depth"]]
    gates = {gate: [row for row in common if row[gate + "_gate"]]
             for gate in ("pooled", "shadow", "separate")}
    return {
        "known": len(known),
        "duplicate": len(rows) - len(known),
        "sender_out": sum(not r["sender"] for r in known),
        "clock_missing": sum(r["clean_lag"] is None for r in known),
        "pooled_clock_missing": sum(r["pooled_lag"] is None for r in known),
        "clean_depth_out_with_clock": sum(r["sender"] and r["clean_lag"] is not None and
                                          not r["clean_depth"] for r in known),
        "clock_range": sorted({r["clean_lag"] for r in known if r["clean_lag"] is not None}),
        "all_clean": counts(physical, "clean_result"),
        "common": counts(common, "clean_result"),
        "gates": {name: counts(selected, "clean_result") for name, selected in gates.items()},
        "pooled_clock": counts(gates["pooled"], "pooled_result"),
        "cross": {f"{i}{j}": counts([r for r in common if
                  (r["pooled_gate"], r["separate_gate"]) == (i, j)], "clean_result")
                  for i, j in product((0, 1), repeat=2)},
        "overlap": {gate: {kind: counts([r for r in selected if r["overlap"] == kind], "clean_result")
                          for kind in ("yes", "no", "uncertain")} for gate, selected in gates.items()},
        "placebo": {shift: {
            gate: [sum(r["shifts"][shift] == "hit" for r in selected if shift in r["shifts"]),
                   sum(r["clean_result"] == "hit" for r in selected if shift in r["shifts"]),
                   sum(shift in r["shifts"] for r in selected)]
            for gate, selected in {"common": common, **gates}.items()
        } for shift in SHIFTS if shift},
    }


def conclusion(summaries):
    differences, lowers, uppers = {}, [], []
    for day, s in summaries.items():
        a, b = (s["gates"][key] for key in ("pooled", "separate"))
        if min(sum(a), sum(b)) >= 5:
            differences[day] = a[0] / sum(a) - b[0] / sum(b)
            lowers.append(a[0] / sum(a) - (b[0] + b[1]) / sum(b))
            uppers.append((a[0] + a[1]) / sum(a) - b[0] / sum(b))
    result = {"differences": differences, "verdict": "insufficient dates"}
    if differences:
        values = list(differences.values())
        draws = sorted(mean(draw) for draw in product(values, repeat=len(values)))
        quantiles = []
        for q in (.025, .975):
            i = (len(draws) - 1) * q
            quantiles.append(draws[floor(i)] + (i - floor(i)) * (draws[ceil(i)] - draws[floor(i)]))
        result.update(mean=mean(values), interval=quantiles, bounds=[mean(lowers), mean(uppers)],
                      leave_one={day: mean(value for k, value in differences.items() if k != day)
                                 for day in differences} if len(values) > 1 else {})
    placebo_flag = False
    for shift in (-10, -5, 5, 10):
        for gate in ("common", "pooled", "shadow", "separate"):
            hits, real, n = (sum(s["placebo"][shift][gate][i] for s in summaries.values()) for i in range(3))
            placebo_flag |= n > 0 and hits / n >= real / n - .10
    result["placebo_flag"] = placebo_flag
    if len(differences) >= 3:
        if not any(sum(s["cross"]["01"]) + sum(s["cross"]["10"]) for s in summaries.values()):
            result["verdict"] = "no eligibility disagreements"
        elif placebo_flag:
            result["verdict"] = "timing specificity failed"
        elif (result["mean"] >= .10 and min(result["leave_one"].values()) > 0
              and result["interval"][0] > 0 and result["bounds"][0] > 0):
            result["verdict"] = "increase of at least 10 points"
        elif min(result["interval"] + result["bounds"]) > -.10 and max(result["interval"] + result["bounds"]) < .10:
            result["verdict"] = "stable within 10 points"
        else:
            result["verdict"] = "inconclusive"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("s06", type=Path)
    parser.add_argument("--private-details", type=Path)
    args = parser.parse_args()
    rows, depths, exclusions = inputs(args.retagged, args.s06)
    result, details = {}, {}
    for reverse in (False, True):
        label = "reverse" if reverse else "primary"
        summaries = {}
        for day, a, b, lag in PAIRS:
            if reverse:
                a, b, lag = b, a, -lag
            records = evaluate(rows[a], rows[b], depths[a], depths[b], lag)
            details[f"{a}/{b}"] = records
            summaries[day] = summarize(records) | {"input": dict(exclusions[b])}
        result[label] = {"dates": summaries, "decision": conclusion(summaries)}
    if args.private_details:
        args.private_details.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
