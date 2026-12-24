#!/usr/bin/env python3
"""Component-level audit of T-51's raw close/far rate contrast."""
import argparse
import csv
import hashlib
import importlib.util
import math
from collections import Counter, defaultdict
from pathlib import Path

_spec = importlib.util.spec_from_file_location("t51", Path(__file__).with_name("thirdvoice.py"))
t51 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t51)

EXPECTED = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
NS = 1_000_000_000


def build(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED:
        raise SystemExit("S01 hash mismatch")
    segments = t51.load(path)
    prefix_by_day = {"2014-04-16": "sw106a", "2014-04-24": "sw114a",
                     "2014-04-29": "sw119a", "2015-03-02": "sw061b",
                     "2015-03-19": "sw078a", "2015-03-26": "sw085a",
                     "2015-03-31": "sw090a"}
    found = {d: sorted(r for r in segments if r.startswith(p))
             for d, p in prefix_by_day.items()}
    bad = {d: vals for d, vals in found.items() if not vals}
    if bad:
        raise SystemExit(f"missing T-51 REC prefixes: {bad}")
    dates = {rec: d for d, recs in found.items() for rec in recs}
    nodes = []
    rec_calls = {}
    counters = Counter()
    for rec in sorted(dates):
        calls = segments[rec]
        rec_calls[rec] = calls
        nodes.extend(t51.scan(rec, calls, counters, False))
    nodes.sort(key=lambda x: (x.rec, x.rows[0], x.rows[1], x.rows[2]))
    return nodes, rec_calls, dates


def components(nodes, rec_calls):
    n = len(nodes)
    parent = list(range(n))

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = root(a), root(b)
        if ra != rb:
            parent[rb] = ra

    rows = []
    windows = []
    for node in nodes:
        calls = rec_calls[node.rec]
        starts = {x.row: x.start for x in calls}
        a_start = starts[node.rows[0]]
        history = {x.row for x in calls if a_start - 30 * NS <= x.start < a_start}
        rows.append(set(node.rows) | history)
        b_start = starts[node.rows[1]]
        windows.append((b_start + NS, b_start + 5 * NS))
    by_rec = defaultdict(list)
    for i, node in enumerate(nodes):
        by_rec[node.rec].append(i)
    for indexes in by_rec.values():
        for pos, i in enumerate(indexes):
            for j in indexes[pos + 1:]:
                share_call = not rows[i].isdisjoint(rows[j])
                overlap_window = max(windows[i][0], windows[j][0]) <= min(windows[i][1], windows[j][1])
                if share_call or overlap_window:
                    union(i, j)
    groups = defaultdict(list)
    for i, node in enumerate(nodes):
        groups[root(i)].append(node)
    return sorted(groups.values(), key=lambda g: (g[0].rec, min(x.rows for x in g)))


def rate(group, close):
    selected = [x for x in group if x.close == close]
    if not selected:
        return None
    return sum(x.outside for x in selected) / len(selected)


def result(nodes, groups):
    mixed = [g for g in groups if {x.close for x in g} == {0, 1}]
    close = [x for x in nodes if x.close == 1]
    far = [x for x in nodes if x.close == 0]
    pooled = (sum(x.outside for x in close) / len(close) -
              sum(x.outside for x in far) / len(far))
    mc = [x for g in mixed for x in g if x.close == 1]
    mf = [x for g in mixed for x in g if x.close == 0]
    equal = [rate(g, 1) - rate(g, 0) for g in mixed]
    mean = sum(equal) / len(equal) if equal else math.nan
    loo = [sum(x for i, x in enumerate(equal) if i != k) / (len(equal) - 1)
           for k in range(len(equal))] if len(equal) > 1 else []
    return mixed, pooled, mean, loo, mc, mf


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", type=Path)
    a = p.parse_args()
    nodes, rec_calls, dates = build(a.csv)
    groups = components(nodes, rec_calls)
    mixed, pooled, mean, loo, mc, mf = result(nodes, groups)
    print("actual REC counts by date", "; ".join(
        f"{d}={sum(v == d for v in dates.values())}" for d in sorted(set(dates.values()))))
    print("nodes", len(nodes), "components", len(groups), "mixed", len(mixed),
          "mixed close", len(mc), "mixed farther", len(mf))
    for i, group in enumerate(groups, 1):
        c = [x for x in group if x.close]
        f = [x for x in group if not x.close]
        if c and f:
            print(f"component {i}: close {sum(x.outside for x in c)}/{len(c)}; "
                  f"farther {sum(x.outside for x in f)}/{len(f)}; "
                  f"difference {rate(group,1)-rate(group,0):+.9f}")
        else:
            print(f"component {i}: non-mixed, close {sum(x.outside for x in c)}/{len(c)}, "
                  f"farther {sum(x.outside for x in f)}/{len(f)}")
    close = [x for x in nodes if x.close]
    far = [x for x in nodes if not x.close]
    print(f"pooled close {sum(x.outside for x in close)}/{len(close)}; "
          f"farther {sum(x.outside for x in far)}/{len(far)}; risk difference {pooled:+.9f}")
    print(f"equal-component mean {mean:+.9f}")
    deltas = [rate(g, 1) - rate(g, 0) for g in mixed]
    ordered = sorted(deltas)
    print(f"median component difference {ordered[len(ordered)//2]:+.9f}")
    print("components with multiple outcomes", sum(len(g) > 1 for g in groups))
    one_each = [g for g, d in zip(mixed, deltas) if d == 1.0 and
                sum(x.close for x in g) == 1 and sum(not x.close for x in g) == 1]
    rest = [d for g, d in zip(mixed, deltas) if g not in one_each]
    print(f"remove two +100 pp 1-vs-1 components ({len(one_each)}): equal mean "
          f"{sum(rest)/len(rest):+.9f}")
    by_date = defaultdict(list)
    for g, d in zip(mixed, deltas):
        by_date[dates[g[0].rec]].append(d)
    print("component mean by date", "; ".join(
        f"{d}: {len(v)} components, {sum(v)/len(v):+.9f}"
        for d, v in sorted(by_date.items())))
    other = [v for d, v in by_date.items() if d != "2015-03-02"]
    other_flat = [x for v in other for x in v]
    print(f"other six components: {len(other_flat)}, mean {sum(other_flat)/len(other_flat):+.9f}")
    wdiff = 0.0
    wsum = 0.0
    for g, d in zip(mixed, deltas):
        nc, nf = sum(x.close for x in g), sum(not x.close for x in g)
        w = nc * nf / (nc + nf)
        wdiff += w * d
        wsum += w
    print(f"Mantel-Haenszel size-weighted within-component RD {wdiff/wsum:+.9f}")
    print("leave-one-component-out", ",".join(f"{x:+.9f}" for x in loo))
    print("support floor", "PASS" if len(mixed) >= 4 and len(mc) >= 30 and len(mf) >= 30 else "FAIL")
    if len(mixed) < 4 or len(mc) < 30 or len(mf) < 30:
        verdict = "inconclusive: insufficient component-level support"
    elif mean <= 0 or any(x <= 0 for x in loo):
        verdict = "component-sensitive"
    else:
        verdict = "directionally retained under this component audit"
    print("verdict", verdict)


if __name__ == "__main__":
    main()
