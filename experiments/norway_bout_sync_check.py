#!/usr/bin/env python3
"""Independent recount of the Norway dive-onset interval synchrony score."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

import numpy as np
import rdata


H148 = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
H160 = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
SETS = [
    ("2005-07-18", "old", [("sw05_199a", "sw05_199b"), ("sw05_199a", "sw05_199c"), ("sw05_199b", "sw05_199c")]),
    ("2017-07-01", "old", [("sw17_182a", "sw17_182b")]),
    ("2017-07-05", "old", [("sw17_186a", "sw17_186b")]),
    ("2019-08-29", "new", [("sw19_241a", "sw19_241b")]),
    ("2019-09-02", "new", [("sw19_244a", "sw19_245a")]),
    ("2019-09-12", "new", [("sw19_255b", "sw19_255c")]),
    ("2019-09-16", "new", [("sw19_259a", "sw19_259b")]),
]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def table_records(p, version):
    d = rdata.read_rda(str(p))
    tab = d["mtab"]
    if version == "new":
        mask = d["fitBool_baseline"].astype(bool)
        tab = tab.loc[mask]
        time_name, who_name = "datetime", "ind"
    else:
        tab = tab.loc[tab.Session == "Baseline"]
        time_name, who_name = "Start_UTC", "Tag_ID"
    result = {}
    for row in tab.itertuples(index=False):
        who = getattr(row, who_name)
        time = float(getattr(row, time_name))
        depth = float(row.depth_first)
        minute = int(time // 60.0)
        result.setdefault(who, {})[minute] = (time, depth)
    return result


def shared_runs(left, right):
    grid = sorted(m for m in left.keys() & right.keys()
                  if np.isfinite(left[m][1]) and np.isfinite(right[m][1]))
    out, current = [], []
    for minute in grid:
        if current and minute != current[-1] + 1:
            if len(current) >= 60:
                out.append(current)
            current = []
        current.append(minute)
    if len(current) >= 60:
        out.append(current)
    return out


def boundaries(values, times):
    # Independent direct scan of each possible onset.
    hits = []
    for now in range(10, len(values) - 19):
        if values[now - 1] < 20 and min(values[now:now + 10]) >= 20:
            hits.append((times[now - 1], times[now]))
    return hits


def one_to_one(a, b):
    # Earliest-ending interval greedy matching; each whale's bouts are ordered.
    ix = iy = n = 0
    while ix < len(a) and iy < len(b):
        if min(a[ix][1], b[iy][1]) > max(a[ix][0], b[iy][0]):
            ix += 1
            iy += 1
            n += 1
        elif a[ix][1] <= b[iy][0]:
            ix += 1
        else:
            iy += 1
    return n


def ratio(m, na, nb):
    return 2.0 * m / (na + nb) if na + nb else 0.0


def build_pair(version, a, b, records):
    ma, mb = records[a], records[b]
    blocks = []
    for run in shared_runs(ma, mb):
        ta = [ma[k][0] for k in run]
        tb = [mb[k][0] for k in run]
        va = [ma[k][1] for k in run]
        vb = [mb[k][1] for k in run]
        ea, eb = boundaries(va, ta), boundaries(vb, tb)
        options = []
        for minutes in range(11, len(run) - 10):
            shifted = np.roll(np.asarray(vb, dtype=float), minutes).tolist()
            e2 = boundaries(shifted, tb)
            options.append((one_to_one(ea, e2), len(ea), len(e2)))
        blocks.append({"ea": ea, "eb": eb, "options": options})
    if not blocks:
        raise ValueError(f"no eligible shared run: {a}/{b}")
    return blocks


def pair_primary(blocks, picked=None):
    m = x = y = 0
    for k, block in enumerate(blocks):
        if picked is None:
            m += one_to_one(block["ea"], block["eb"])
            x += len(block["ea"])
            y += len(block["eb"])
        else:
            q, xx, yy = block["options"][picked[k]]
            m += q
            x += xx
            y += yy
    return ratio(m, x, y), m, x, y


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--s148m", type=Path, required=True)
    p.add_argument("--s160w", type=Path, required=True)
    p.add_argument("--result", type=Path, required=True)
    args = p.parse_args()
    if digest(args.s148m) != H148 or digest(args.s160w) != H160:
        raise ValueError("input digest mismatch")
    tables = {"old": table_records(args.s148m, "old"),
              "new": table_records(args.s160w, "new")}
    groups = [(date, [build_pair(ver, a, b, tables[ver]) for a, b in pairs])
              for date, ver, pairs in SETS]
    obs, counts = [], []
    for _, pairs in groups:
        vals = [pair_primary(pair) for pair in pairs]
        obs.append(float(np.mean([v[0] for v in vals])))
        counts.append(vals)
    rg = random.Random(35)
    null = np.empty((100_000, len(groups)), dtype=float)
    for rep in range(null.shape[0]):
        for gi, (_, pairs) in enumerate(groups):
            vals = []
            for pair in pairs:
                selectors = [rg.randrange(len(b["options"])) for b in pair]
                vals.append(pair_primary(pair, selectors)[0])
            null[rep, gi] = float(np.mean(vals))
    means = null.mean(axis=0)
    stat = float(np.mean(obs))
    pval = (1 + int(np.sum(null.mean(axis=1) >= stat))) / 100001.0
    stored = json.loads(args.result.read_text(encoding="utf-8"))
    derived = {"mean_observed": stat, "null_mean": float(null.mean()),
               "observed_minus_null": float(np.mean(np.array(obs) - means)),
               "p_one_sided": pval,
               "group_scores": [{"date": SETS[i][0], "score": obs[i],
                                 "null_mean": float(means[i]),
                                 "pairs": counts[i]} for i in range(7)]}
    print(json.dumps(derived, indent=2))
    for key in ("mean_observed", "null_mean", "observed_minus_null", "p_one_sided"):
        if abs(derived[key] - stored[key]) > 1e-12:
            raise AssertionError(f"independent mismatch for {key}: {derived[key]} vs {stored[key]}")
    for i, row in enumerate(derived["group_scores"]):
        if abs(row["score"] - stored["groups"][i]["score"]) > 1e-12:
            raise AssertionError(f"independent group mismatch at {row['date']}")
    print("INDEPENDENT_CHECK_MATCH")


if __name__ == "__main__":
    main()
