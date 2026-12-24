"""Score the frozen detector-time continuation test."""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from statistics import mean

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from inputs import GROUPS, MARGIN, US, load, pair_views


def anchors(mark):
    count = np.searchsorted(mark.time, 2 * US)
    if count < 7:
        return np.empty((0, 7), dtype=np.int64)
    windows = np.lib.stride_tricks.sliding_window_view(mark.time[:count], 7)
    clips = np.lib.stride_tricks.sliding_window_view(mark.clip[:count], 7)
    gaps = np.diff(windows, axis=1)
    good = (~clips.any(axis=1) & ((gaps >= 12_000) & (gaps <= 200_000)).all(axis=1)
            & (np.ptp(gaps, axis=1) >= 15_000)
            & ((np.abs(np.diff(gaps, axis=1)) >= 5_000).sum(axis=1) >= 2))
    return windows[good]


def match(a, b, aa, bb):
    if not aa.size or not bb.size:
        return {"status": "no anchor"}
    differences = bb[None, :, :] - aa[:, None, :]
    offsets = np.partition(differences, 3, axis=2)[:, :, 3]
    residual = np.abs(differences - offsets[:, :, None])
    maximum = residual.max(axis=2)
    best_max = int(maximum.min())
    if best_max > 2000:
        return {"status": "no anchor"}
    sums = residual.sum(axis=2)
    best_sum = sums[maximum == best_max].min()
    i, j = np.nonzero((maximum == best_max) & (sums == best_sum))
    if np.ptp(offsets[i, j]) > 2000:
        return {"status": "ambiguous anchor"}
    i, j = int(i[0]), int(j[0])
    offset = int(offsets[i, j])
    start = int(aa[i, -1]) + 250_000
    stop = start + 1_250_000
    if stop > a.duration or start + offset < 0 or stop + offset > b.duration:
        return {"status": "window outside mark"}
    ia = np.flatnonzero((a.time >= start) & (a.time < stop) & ~a.clip)
    ib = np.flatnonzero((b.time >= start + offset) & (b.time < stop + offset) & ~b.clip)
    hits = []
    p = q = 0
    while p < ia.size and q < ib.size:
        error = int(b.time[ib[q]] - a.time[ia[p]]) - offset
        if error < -5000:
            q += 1
        elif error > 5000:
            p += 1
        else:
            hits.append((int(ia[p]), int(ib[q])))
            p += 1
            q += 1
    n = len(hits)
    passed = n >= 18 and 100 * n >= 85 * max(ia.size, ib.size)
    result = {"status": "pass" if passed else "continuation failed",
              "matched": n, "counts": [int(ia.size), int(ib.size)],
              "anchor_offset_us": offset, "anchor_max_us": best_max}
    if passed:
        signs = []
        for (i, j), (ii, jj) in zip(hits, hits[1:]):
            if ii == i+1 and jj == j+1:
                left = float(a.level[ii]) - float(a.level[i])
                right = float(b.level[jj]) - float(b.level[j])
                if np.isfinite(left) and np.isfinite(right) and left and right:
                    signs.append((left > 0) == (right > 0))
        result["level_agreement"] = [sum(signs), len(signs)]
        result["local_rows"] = [[i+1, j+1] for i, j in hits]
    return result


def plant(mark, perturb):
    if not perturb:
        return mark
    row = np.arange(1, mark.time.size + 1)
    time = mark.time + 50_000 + ((row % 3) - 1) * 1000
    retain = (row % 10 != 0) & (time < mark.duration)
    return replace(mark, time=time[retain], clip=mark.clip[retain], level=mark.level[retain])


def components(edges):
    groups = []
    for a, b in edges:
        adjacent = [group for group in groups if a in group or b in group]
        groups = [group for group in groups if group not in adjacent]
        groups.append({a, b}.union(*adjacent))
    return sorted(sorted(group) for group in groups)


def analyze(buzzes, minutes, shift):
    lookup = {mark.key: mark for rows in buzzes.values() for mark in rows}
    opening = {key: anchors(mark) for key, mark in lookup.items()}
    counts = {key: mark.count for key, mark in lookup.items()}
    @lru_cache(maxsize=None)
    def predict(a, b):
        return match(lookup[a], lookup[b], opening[a], opening[b])

    outcomes = defaultdict(list)
    for date, _, _, left, right in pair_views(buzzes, minutes, shift):
        for a in left:
            for b in right:
                if abs(b.start + shift * US - a.start) > MARGIN:
                    continue
                replacements = []
                if counts[b.key] > 0:
                    replacements = [c for c in right
                                    if abs(c.start + shift * US - a.start) > MARGIN
                                    and abs(c.start - b.start) <= 1800 * US
                                    and 4 * b.duration <= 5 * c.duration and 4 * c.duration <= 5 * b.duration
                                    and 4 * counts[b.key] <= 5 * counts[c.key]
                                    and 4 * counts[c.key] <= 5 * counts[b.key]]
                replacements.sort(key=lambda c: (abs(c.start-b.start), c.start, c.key))
                outcomes[date].append({
                    "a": a.key, "b": b.key, "real": predict(a.key, b.key),
                    "control": [(c.key, predict(a.key, c.key)) for c in replacements[:3]],
                })

    summaries = {}
    for date, _, _, _ in GROUPS:
        rows = outcomes[date]
        by_anchor = defaultdict(list)
        controls, cohort, real_passes, plausible = Counter(), Counter(), [], []
        for row in rows:
            real = row["real"]["status"]
            cohort[real] += 1
            if real == "pass":
                real_passes.append((row["a"], row["b"]))
            if row["control"]:
                control = [x["status"] for _, x in row["control"]]
                controls.update(control)
                by_anchor[row["a"]].append((real == "pass", mean(c == "pass" for c in control)))
                if real == "pass":
                    plausible.append((row["a"], row["b"]))

        exact = perturbed = 0
        if shift == 0:
            for key in sorted(by_anchor):
                source = lookup[key]
                exact += match(source, source, opening[key], opening[key])["status"] == "pass"
                altered = plant(source, True)
                perturbed += match(source, altered, opening[key], anchors(altered))["status"] == "pass"
        a_rates = [tuple(map(mean, zip(*values))) for values in by_anchor.values()]
        real_rate, control_rate = map(mean, zip(*a_rates)) if a_rates else (None, None)
        summaries[date] = {
            "real": dict(cohort), "control": dict(controls),
            "comparable_pairs": sum(map(len, by_anchor.values())),
            "comparable_a": len(by_anchor), "components": components(real_passes),
            "comparable_components": components(plausible),
            "real_rate": real_rate, "control_rate": control_rate,
            "exact": exact, "perturbed": perturbed,
        }
    return summaries, outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    buzzes, minutes = load(args.inputs)
    all_results = {}
    all_rows = {}
    for shift in (0, -30, 30):
        summaries, rows = analyze(buzzes, minutes, shift)
        all_results[shift] = summaries
        all_rows[shift] = rows
    primary = all_results[0]
    rates = {d: s["real_rate"] - s["control_rate"] for d, s in primary.items()
             if s["real_rate"] is not None}
    eligible = sum(s["comparable_a"] for s in primary.values())
    recovered = sum(s["perturbed"] for s in primary.values())
    candidate = (sum(s["comparable_a"] >= 10 for s in primary.values()) >= 2
                 and eligible > 0 and 5 * recovered >= 4 * eligible
                 and sum(bool(s["comparable_components"]) for s in primary.values()) >= 2
                 and not any(s["control"].get("pass", 0) for s in primary.values()))
    for shift, summaries in all_results.items():
        print("shift", shift)
        for date, fields in summaries.items():
            print(date, json.dumps(fields, sort_keys=True))
    leave_out = {d: mean(x for day, x in rates.items() if day != d) for d in rates if len(rates) > 1}
    print("equal-date contrast", mean(rates.values()) if rates else None, "leave-one-out", leave_out)
    print("perturbed recovery", recovered, "/", eligible, "candidate", candidate)
    if args.details:
        args.details.write_bytes((json.dumps({"summary": all_results, "rows": all_rows},
                                            sort_keys=True, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
