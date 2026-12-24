#!/usr/bin/env python3
"""Exploratory, minute-resolution Norwegian dive-onset synchrony check."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

import numpy as np
import rdata


S148_SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
S160_SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
GROUPS = [
    ("2005-07-18", "S148M", [("sw05_199a", "sw05_199b"), ("sw05_199a", "sw05_199c"), ("sw05_199b", "sw05_199c")]),
    ("2017-07-01", "S148M", [("sw17_182a", "sw17_182b")]),
    ("2017-07-05", "S148M", [("sw17_186a", "sw17_186b")]),
    ("2019-08-29", "S160W", [("sw19_241a", "sw19_241b")]),
    ("2019-09-02", "S160W", [("sw19_244a", "sw19_245a")]),
    ("2019-09-12", "S160W", [("sw19_255b", "sw19_255c")]),
    ("2019-09-16", "S160W", [("sw19_259a", "sw19_259b")]),
]


def verify(path: Path, expected: str) -> None:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {digest}")


def load_tables(s148_path: Path, s160_path: Path):
    verify(s148_path, S148_SHA)
    verify(s160_path, S160_SHA)
    s148 = rdata.read_rda(str(s148_path))["mtab"]
    s160_obj = rdata.read_rda(str(s160_path))
    s160 = s160_obj["mtab"].copy()
    s160["baseline35"] = s160_obj["fitBool_baseline"].astype(bool)
    return s148, s160


def tag_map(table, source: str, tag: str):
    if source == "S148M":
        rows = table[(table.Tag_ID == tag) & (table.Session == "Baseline")]
        time_col = "Start_UTC"
    else:
        rows = table[(table.ind == tag) & table.baseline35]
        time_col = "datetime"
    out = {}
    for row in rows.itertuples(index=False):
        stamp = float(getattr(row, time_col))
        depth = float(row.depth_first) if np.isfinite(row.depth_first) else float("nan")
        bucket = int(np.floor(stamp / 60.0))
        if bucket in out:
            raise ValueError(f"duplicate UTC minute bucket {bucket} for {tag}")
        out[bucket] = (stamp, depth)
    return out


def common_blocks(map_a, map_b):
    keys = sorted(k for k in map_a.keys() & map_b.keys()
                  if np.isfinite(map_a[k][1]) and np.isfinite(map_b[k][1]))
    blocks = []
    start = 0
    for i in range(1, len(keys) + 1):
        if i == len(keys) or keys[i] != keys[i - 1] + 1:
            run = keys[start:i]
            if len(run) >= 60:
                blocks.append(run)
            start = i
    return blocks


def event_intervals(states, stamps):
    """Return deep-onset brackets, with 10-minute edge guards."""
    events = []
    for i in range(10, len(states) - 19):
        if not states[i - 1] and all(states[i:i + 10]):
            events.append((float(stamps[i - 1]), float(stamps[i])))
    return events


def match_count(events_a, events_b):
    i = j = matches = 0
    while i < len(events_a) and j < len(events_b):
        a0, a1 = events_a[i]
        b0, b1 = events_b[j]
        if max(a0, b0) < min(a1, b1):
            matches += 1
            i += 1
            j += 1
        elif a1 <= b0:
            i += 1
        else:
            j += 1
    return matches


def pair_data(source, tag_a, tag_b, table):
    ma, mb = tag_map(table, source, tag_a), tag_map(table, source, tag_b)
    blocks = common_blocks(ma, mb)
    if not blocks:
        raise ValueError(f"no common baseline block >=60 min for {tag_a}/{tag_b}")
    result = {"source": source, "a": tag_a, "b": tag_b, "blocks": []}
    for buckets in blocks:
        sa = np.array([ma[k][0] for k in buckets], dtype=float)
        sb = np.array([mb[k][0] for k in buckets], dtype=float)
        if (len(sa) > 1 and not np.allclose(np.diff(sa), 60.0, atol=1e-4, rtol=0.0)) or (
                len(sb) > 1 and not np.allclose(np.diff(sb), 60.0, atol=1e-4, rtol=0.0)):
            raise ValueError(f"non-60-second sample step in {tag_a}/{tag_b}")
        da = np.array([ma[k][1] for k in buckets], dtype=float)
        db = np.array([mb[k][1] for k in buckets], dtype=float)
        xa, xb = da >= 20.0, db >= 20.0
        ea, eb = event_intervals(xa, sa), event_intervals(xb, sb)
        choices = list(range(11, len(buckets) - 10))
        if not choices:
            raise ValueError(f"no valid rotations for {tag_a}/{tag_b}")
        rotations = []
        for shift in choices:
            rotated = np.roll(xb, shift)
            ev = event_intervals(rotated, sb)
            rotations.append((match_count(ea, ev), len(ea), len(ev)))
        result["blocks"].append({"buckets": buckets, "sa": sa, "sb": sb,
                                 "ea": ea, "eb": eb, "choices": choices,
                                 "rotations": rotations,
                                 "matches": match_count(ea, eb),
                                 "na": len(ea), "nb": len(eb)})
    return result


def score_pair(pair, selected=None):
    matches = na = nb = 0
    for bi, block in enumerate(pair["blocks"]):
        if selected is None:
            matches += block["matches"]
            na += block["na"]
            nb += block["nb"]
        else:
            m, a, b = block["rotations"][selected[bi]]
            matches += m
            na += a
            nb += b
    return (2.0 * matches / (na + nb) if na + nb else 0.0), matches, na, nb


def lag_score(pair, lag):
    matches = denominator = 0
    for block in pair["blocks"]:
        shifted = [(a + lag, b + lag) for a, b in block["eb"]]
        matches += match_count(block["ea"], shifted)
        denominator += len(block["ea"]) + len(block["eb"])
    return 2.0 * matches / denominator if denominator else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s148m", type=Path, required=True)
    ap.add_argument("--s160w", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("experiments/norway-bout-sync-results.json"))
    args = ap.parse_args()
    s148, s160 = load_tables(args.s148m, args.s160w)
    tables = {"S148M": s148, "S160W": s160}
    groups = [(date, source, [pair_data(source, a, b, tables[source]) for a, b in pairs])
              for date, source, pairs in GROUPS]
    observed, control_minus, control_plus = [], [], []
    for _, _, pairs in groups:
        observed.append(float(np.mean([score_pair(p)[0] for p in pairs])))
        control_minus.append(float(np.mean([lag_score(p, -60.0) for p in pairs])))
        control_plus.append(float(np.mean([lag_score(p, 60.0) for p in pairs])))
    rng = random.Random(35)
    null = np.empty(100_000, dtype=float)
    null_by_group = np.empty((100_000, len(groups)), dtype=float)
    for draw in range(len(null)):
        group_scores = []
        for gi, (_, _, pairs) in enumerate(groups):
            pair_scores = []
            for pair in pairs:
                picks = [rng.randrange(len(block["choices"])) for block in pair["blocks"]]
                pair_scores.append(score_pair(pair, picks)[0])
            group_scores.append(float(np.mean(pair_scores)))
            null_by_group[draw, gi] = group_scores[-1]
        null[draw] = float(np.mean(group_scores))
    obs = float(np.mean(observed))
    null_mean = float(null.mean())
    pval = (1 + int(np.sum(null >= obs))) / 100001.0
    null_group_means = null_by_group.mean(axis=0).tolist()
    deltas = [value - null_group_means[i] for i, value in enumerate(observed)]
    loco = [float(np.mean([observed[j] - null_group_means[j]
                           for j in range(7) if j != i])) for i in range(7)]
    group_rows = []
    for gi, (date, source, pairs) in enumerate(groups):
        pair_rows = []
        for pair in pairs:
            score, matches, na, nb = score_pair(pair)
            pair_rows.append({"a": pair["a"], "b": pair["b"], "score": score,
                              "matches": matches, "n_a": na, "n_b": nb,
                              "blocks": len(pair["blocks"]),
                              "common_minutes": sum(len(b["buckets"]) for b in pair["blocks"])})
        group_rows.append({"date": date, "source": source, "pair_count": len(pairs),
                           "pairs": pair_rows, "score": observed[gi],
                           "null_mean": null_group_means[gi],
                           "delta_from_null_mean": deltas[gi],
                           "lag_minus_60_score": control_minus[gi],
                           "lag_plus_60_score": control_plus[gi]})
    result = {"groups": group_rows, "mean_observed": obs, "null_mean": null_mean,
              "observed_minus_null": float(np.mean(deltas)),
              "null_95pct": float(np.quantile(null, 0.95)), "p_one_sided": pval,
              "positive_groups": sum(x > 0 for x in deltas),
              "leave_one_group_out_effects": loco,
              "lag_control_means": {"minus_60_s": float(np.mean(control_minus)),
                                    "plus_60_s": float(np.mean(control_plus))},
              "null_draws": len(null), "seed": 35}
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in result.items() if k != "groups"}, indent=2))
    for group in group_rows:
        print(group["date"], group["score"], group["delta_from_null_mean"], group["pairs"])


if __name__ == "__main__":
    main()
