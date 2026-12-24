#!/usr/bin/env python3
"""Compare crop-weighted and unique-start recall on the T-296 sw143a exports."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).parent / "phasehunter-coda"
SPECS = {
    "v3": ("seed137_per_window_disjoint_sw143a.json", "bb2698721e3af5fe7b25a5b64c2acdf8cb73839872645abdea2f66538970811e"),
    "v4": ("v4_seed137_per_window_disjoint_sw143a.json", "d5779855db72e222c2da071fe54394932f867eed9330492f36a61bce47c72506"),
}
ID_RE = re.compile(r"_c(\d{3})_")
MATCH_S = 0.045
CLUSTER_S = 0.001
MIN_START_GAP_S = 0.090


def match_events(pred: list[float], truth: list[float]) -> set[int]:
    """Existing T-296 greedy nearest one-to-one match, returning truth indexes."""
    used: set[int] = set()
    for p in sorted(pred):
        candidates = [(abs(p - t), j) for j, t in enumerate(truth)
                      if j not in used and abs(p - t) <= MATCH_S]
        if candidates:
            _, j = min(candidates)
            used.add(j)
    return used


def clusters(rows: list[dict]) -> tuple[dict[str, list[float]], dict[str, set[int]]]:
    by_stem: dict[str, list[float]] = defaultdict(list)
    anchors: dict[str, set[int]] = defaultdict(set)
    for w in rows:
        m = ID_RE.search(w["win_id"])
        if not m:
            raise ValueError(f"bad window id: {w['win_id']}")
        stem = w["stem"]
        anchors[stem].add(int(m.group(1)))
        by_stem[stem].extend(float(w["t0_s"]) + float(x) for x in w["truth_starts_s"])
    out: dict[str, list[float]] = {}
    for stem, times in by_stem.items():
        groups: list[list[float]] = []
        for t in sorted(times):
            if not groups or t - groups[-1][0] > CLUSTER_S:
                groups.append([t])
            else:
                groups[-1].append(t)
        out[stem] = [statistics.median(g) for g in groups]
        if anchors[stem] != set(range(len(groups))):
            raise ValueError(f"focal anchors do not match reference clusters in {stem}")
    return out, anchors


def load(version: str) -> list[dict]:
    name, expected = SPECS[version]
    path = BASE / name
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {digest}")
    rows = json.loads(path.read_text(encoding="utf-8"))
    required = {"win_id", "stem", "t0_s", "truth_starts_s", "pred_starts_s"}
    if len(rows) != 172 or any(not required <= w.keys() for w in rows):
        raise ValueError(f"unexpected rows/schema in {path.name}")
    return rows


def score(rows: list[dict]) -> dict:
    cs, anchors = clusters(rows)
    # Exclude every truth event within 90 ms of another event in the same file.
    eligible: dict[str, set[int]] = {}
    for stem, ts in cs.items():
        eligible[stem] = {i for i, t in enumerate(ts)
                          if all(i == j or abs(t - u) >= MIN_START_GAP_S
                                 for j, u in enumerate(ts))}
    hit_events: dict[str, set[int]] = defaultdict(set)
    event_occurrences: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    event_occurrence_hits: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    occ_total = occ_hit = 0
    per_stem: dict[str, dict[str, int]] = {
        stem: {"events": len(eligible[stem]), "excluded_close": len(cs[stem]) - len(eligible[stem]),
               "event_hit": 0, "occurrences": 0, "occurrence_hit": 0}
        for stem in cs
    }
    for w in rows:
        stem = w["stem"]
        truths = [float(w["t0_s"]) + float(x) for x in w["truth_starts_s"]]
        preds = [float(w["t0_s"]) + float(x) for x in w["pred_starts_s"]]
        matched = match_events(preds, truths)
        mapped: list[int] = []
        for t in truths:
            ds = [abs(t - c) for c in cs[stem]]
            i = min(range(len(ds)), key=ds.__getitem__)
            if ds[i] > CLUSTER_S:
                raise ValueError(f"reference did not map to cluster: {w['win_id']} {t}")
            mapped.append(i)
        for j, event_i in enumerate(mapped):
            if event_i not in eligible[stem]:
                continue
            per_stem[stem]["occurrences"] += 1
            occ_total += 1
            event_occurrences[stem][event_i] += 1
            if j in matched:
                hit_events[stem].add(event_i)
                event_occurrence_hits[stem][event_i] += 1
                per_stem[stem]["occurrence_hit"] += 1
                occ_hit += 1
    event_total = sum(len(x) for x in eligible.values())
    event_hit = sum(len(hit_events[s] & eligible[s]) for s in eligible)
    event_fractions = [event_occurrence_hits[s][i] / event_occurrences[s][i]
                       for s in eligible for i in eligible[s]]
    equal_start_fraction = sum(event_fractions) / event_total if event_total else None
    all_hit = sum(event_occurrence_hits[s][i] == event_occurrences[s][i]
                  for s in eligible for i in eligible[s])
    mixed = sum(0 < event_occurrence_hits[s][i] < event_occurrences[s][i]
                for s in eligible for i in eligible[s])
    all_miss = event_total - all_hit - mixed
    for stem in cs:
        per_stem[stem]["event_hit"] = len(hit_events[stem] & eligible[stem])
    omission = {}
    for stem in cs:
        et = event_total - len(eligible[stem])
        eh = event_hit - len(hit_events[stem] & eligible[stem])
        ot = occ_total - per_stem[stem]["occurrences"]
        oh = occ_hit - per_stem[stem]["occurrence_hit"]
        omission[stem] = {
            "unique_recall": eh / et if et else None,
            "occurrence_recall": oh / ot if ot else None,
            "difference_pp": 100 * (eh / et - oh / ot) if et and ot else None,
        }
    return {
        "rows": len(rows),
        "truth_occurrences": sum(len(w["truth_starts_s"]) for w in rows),
        "distinct_starts": sum(map(len, cs.values())),
        "eligible_starts": event_total,
        "close_excluded": sum(len(cs[s]) - len(eligible[s]) for s in cs),
        "unique_recall": event_hit / event_total if event_total else None,
        "unique_hit": event_hit,
        "occurrence_recall": occ_hit / occ_total if occ_total else None,
        "equal_start_mean_fraction_hit": equal_start_fraction,
        "all_occurrences_hit_starts": all_hit,
        "mixed_hit_miss_starts": mixed,
        "all_occurrences_missed_starts": all_miss,
        "occurrence_hit": occ_hit,
        "occurrences": occ_total,
        "recall_difference_pp": 100 * (event_hit / event_total - occ_hit / occ_total)
        if event_total and occ_total else None,
        "decomposition_pp": {
            "equal_start_fraction_minus_occurrence_recall": 100 * (equal_start_fraction - occ_hit / occ_total)
            if event_total and occ_total else None,
            "any_hit_minus_equal_start_fraction": 100 * (event_hit / event_total - equal_start_fraction)
            if event_total and occ_total else None,
        },
        "per_stem": per_stem,
        "omit_one_stem": omission,
        "missed_by_stem": {s: len(eligible[s] - hit_events[s]) for s in cs},
        "missed_anchor_ids": {
            s: [f"c{i:03d}" for i in sorted(eligible[s] - hit_events[s])]
            for s in cs
        },
        "focal_counts": {s: len(anchors[s]) for s in anchors},
    }


def self_test() -> None:
    assert match_events([0.000, 0.001], [0.000, 0.002]) == {0, 1}
    # Duplicate crop hit counts once as an event and twice as occurrences.
    synthetic = [
        {"win_id": "a_c000_r0", "stem": "a", "t0_s": 0.0,
         "truth_starts_s": [1.0], "pred_starts_s": [1.0]},
        {"win_id": "a_c000_r1", "stem": "a", "t0_s": 0.5,
         "truth_starts_s": [0.5], "pred_starts_s": []},
    ]
    r = score(synthetic)
    assert (r["unique_hit"], r["eligible_starts"], r["occurrence_hit"], r["occurrences"]) == (1, 1, 1, 2)
    assert (r["equal_start_mean_fraction_hit"], r["mixed_hit_miss_starts"]) == (0.5, 1)
    # A single prediction cannot create two independent hits inside 90 ms.
    close = [
        {"win_id": "b_c000_r0", "stem": "b", "t0_s": 0.0,
         "truth_starts_s": [1.0, 1.08], "pred_starts_s": [1.04]},
        {"win_id": "b_c001_r0", "stem": "b", "t0_s": 0.0,
         "truth_starts_s": [1.08], "pred_starts_s": []},
    ]
    assert score(close)["eligible_starts"] == 0
    print("self-test: ok")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    reports = {v: score(load(v)) for v in SPECS}
    for version, report in reports.items():
        print(version, json.dumps(report, sort_keys=True))
    d = abs(reports["v3"]["recall_difference_pp"])
    print("verdict", "sensitivity >= 5 pp" if d >= 5 else "difference < 5 pp")


if __name__ == "__main__":
    main()
