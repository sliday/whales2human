#!/usr/bin/env python3
"""Independent source-level recount of the T-51 shared-opportunity audit."""
import argparse
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SEC = 1_000_000_000
MS = 1_000_000
PREFIX_DATE = {"sw106a": "2014-04-16", "sw114a": "2014-04-24",
               "sw119a": "2014-04-29", "sw061b": "2015-03-02",
               "sw078a": "2015-03-19", "sw085a": "2015-03-26",
               "sw090a": "2015-03-31"}


def ns(value):
    d = Decimal(value) * SEC
    if not d.is_finite() or d != int(d):
        raise ValueError(value)
    return int(d)


def parse(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise SystemExit("S01 hash mismatch")
    recs = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            prefix = r["REC"][:6]
            if prefix not in PREFIX_DATE:
                continue
            count, label, start = int(r["nClicks"]), int(r["Whale"]), ns(r["TsTo"])
            gaps = tuple(ns(r[f"ICI{k}"]) for k in range(1, count))
            if count < 1 or label < 1 or any(g <= 0 for g in gaps):
                raise ValueError(f"invalid call at input line {line}")
            clicks = [start]
            for gap in gaps:
                clicks.append(clicks[-1] + gap)
            recs[r["REC"]].append((line, label, start, tuple(gaps), tuple(clicks)))
    return recs


def eligible(rec, calls):
    calls.sort(key=lambda x: (x[2], x[0]))
    all_clicks = [(time, row) for row, _, _, _, xs in calls for time in xs]
    starts = [x[2] for x in calls]
    start_count = defaultdict(int)
    for t in starts:
        start_count[t] += 1

    def contested(call, until):
        _, _, start, _, _ = call
        lo, hi = start - 2 * MS, min(start + 2 * MS, until)
        return any(lo <= t <= hi and row != call[0] for t, row in all_clicks)

    scored = []
    for j in range(1, len(calls) - 1):
        a, b, c = calls[j - 1], calls[j], calls[j + 1]
        lag = b[2] - a[2]
        decision = b[2] + SEC
        pair = {a[1], b[1]}
        hist_start = a[2] - 30 * SEC
        first = next((k for k, x in enumerate(calls) if x[2] >= hist_start), len(calls))
        hist = calls[first:j - 1]
        outs = [x for x in hist if x[1] not in pair]
        if start_count[a[2]] > 1 or start_count[b[2]] > 1:
            continue
        if a[1] == b[1] or lag > 1500 * MS or not outs:
            continue
        if c[2] <= decision or contested(a, decision) or contested(b, decision):
            continue
        if (len(a[4]) >= 5 and len(b[4]) >= 5 and a[4][4] <= decision and b[4][4] <= decision and
                all(abs(x - y) <= 2 * MS for x, y in zip(a[3][:4], b[3][:4]))):
            continue
        if c[2] > b[2] + 5 * SEC or contested(c, c[2] + 2 * MS):
            continue
        latest_prior_end = max(x[4][-1] for x in calls[:j + 1])
        if c[2] <= latest_prior_end:
            continue
        history_rows = {x[0] for x in hist}
        scored.append({"rec": rec, "rows": {a[0], b[0], c[0]} | history_rows,
                       "a": a[0], "b": b[0], "c": c[0], "close": int(lag <= 250 * MS),
                       "outside": int(c[1] not in pair), "b_start": b[2]})
    return scored


def partition(nodes):
    parent = list(range(len(nodes)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, x in enumerate(nodes):
        for j in range(i):
            y = nodes[j]
            if x["rec"] != y["rec"]:
                continue
            iw = (x["b_start"] + SEC, x["b_start"] + 5 * SEC)
            jw = (y["b_start"] + SEC, y["b_start"] + 5 * SEC)
            if x["rows"].isdisjoint(y["rows"]) and max(iw[0], jw[0]) > min(iw[1], jw[1]):
                continue
            a, b = find(i), find(j)
            if a != b:
                parent[b] = a
    out = defaultdict(list)
    for i, x in enumerate(nodes):
        out[find(i)].append(x)
    return list(out.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    p = ap.parse_args()
    recs = parse(p.csv)
    for prefix in PREFIX_DATE:
        if not any(r.startswith(prefix) for r in recs):
            raise SystemExit(f"missing date prefix {prefix}")
    date_recs = {d: [r for r in recs if r.startswith(pref)]
                 for pref, d in PREFIX_DATE.items()}
    nodes = [x for rec in sorted(recs) if rec[:6] in PREFIX_DATE
             for x in eligible(rec, recs[rec])]
    groups = partition(nodes)
    mixed = []
    for g in groups:
        close = [x for x in g if x["close"]]
        far = [x for x in g if not x["close"]]
        if close and far:
            mixed.append((g, close, far))
    counts = {k: sum(x["outside"] for x in nodes if x["close"] == k) for k in (0, 1)}
    denoms = {k: sum(x["close"] == k for x in nodes) for k in (0, 1)}
    diffs = [sum(x["outside"] for x in c) / len(c) - sum(x["outside"] for x in f) / len(f)
             for _, c, f in mixed]
    mean = sum(diffs) / len(diffs) if diffs else float("nan")
    loo = [sum(d for i, d in enumerate(diffs) if i != j) / (len(diffs) - 1)
           for j in range(len(diffs))] if len(diffs) > 1 else []
    cm = sum(len(c) for _, c, _ in mixed)
    fm = sum(len(f) for _, _, f in mixed)
    print("actual REC counts by date", "; ".join(f"{d}={len(rs)}" for d, rs in sorted(date_recs.items())))
    print("nodes", len(nodes), "components", len(groups), "mixed", len(mixed),
          "mixed close", cm, "mixed farther", fm)
    print(f"pooled close {counts[1]}/{denoms[1]}; farther {counts[0]}/{denoms[0]}; "
          f"risk difference {counts[1]/denoms[1]-counts[0]/denoms[0]:+.9f}")
    print(f"equal-component mean {mean:+.9f}")
    ordered = sorted(diffs)
    print(f"median component difference {ordered[len(ordered)//2]:+.9f}")
    print("components with multiple outcomes", sum(len(g) > 1 for g in groups))
    outlier = [(g, d) for (g, _, _), d in zip(mixed, diffs)
               if d == 1.0 and sum(x["close"] for x in g) == 1 and sum(not x["close"] for x in g) == 1]
    kept = [d for (g, d) in zip([x[0] for x in mixed], diffs) if all(g is not h for h, _ in outlier)]
    print(f"remove two +100 pp 1-vs-1 components ({len(outlier)}): equal mean {sum(kept)/len(kept):+.9f}")
    by_date = defaultdict(list)
    for (g, _, _), d in zip(mixed, diffs):
        by_date[PREFIX_DATE[g[0]["rec"][:6]]].append(d)
    print("component mean by date", "; ".join(
        f"{d}: {len(v)} components, {sum(v)/len(v):+.9f}"
        for d, v in sorted(by_date.items())))
    other = [x for d, vals in by_date.items() if d != "2015-03-02" for x in vals]
    print(f"other six components: {len(other)}, mean {sum(other)/len(other):+.9f}")
    wsum = sum(len(c) * len(f) / (len(c) + len(f)) for _, c, f in mixed)
    wdiff = sum((len(c) * len(f) / (len(c) + len(f))) * d
                for (_, c, f), d in zip(mixed, diffs))
    print(f"Mantel-Haenszel size-weighted within-component RD {wdiff/wsum:+.9f}")
    print("leave-one-component-out", ",".join(f"{x:+.9f}" for x in loo))
    print("support floor", "PASS" if len(mixed) >= 4 and cm >= 30 and fm >= 30 else "FAIL")
    print("component delta vector", ",".join(f"{x:+.9f}" for x in diffs))


if __name__ == "__main__":
    main()
