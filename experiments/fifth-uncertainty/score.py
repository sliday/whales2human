"""T-2367. Test a timing interval for B5 at B4. See plan.md, Python 3.11+."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from functools import cache
from heapq import nsmallest
from math import log
from pathlib import Path
from random import Random
from statistics import fmean, median

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = "106a 114b 119a 061b 078a 085a 090a".split()
SPENT = "091b 097a 100b 115b 133b 134a".split()
S = 10**9
MS = 10**6


@dataclass(frozen=True)
class Call:
    line: int
    role: str
    t: tuple

    def through(self, now):
        return Call(self.line, self.role, tuple(x for x in self.t if x <= now))

    def opening(self):
        return tuple(log((v - u) / S) for u, v in zip(self.t[:3], self.t[1:4]))

    def gap(self):
        return log((self.t[4] - self.t[3]) / S)


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Expected pinned S01 dialogue CSV (SHA-256 mismatch)")
    by_tag = {tag: defaultdict(list) for tag in DEV + SPENT}
    counts = Counter()
    with path.open(newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            rec = r["REC"]
            tag = rec[2:6]
            counts[tag] += 1
            if tag not in by_tag:
                continue
            times = [int(Decimal(r["TsTo"]) * S)]
            for i in range(1, min(5, int(r["nClicks"]))):
                gap = Decimal(r[f"ICI{i}"] or 0)
                if not gap.is_finite() or gap < Decimal(".015"):
                    break
                times.append(times[-1] + int(gap * S))
            by_tag[tag][rec].append(Call(line, r["Whale"].strip(), tuple(times)))
    for groups in by_tag.values():
        for seq in groups.values():
            seq.sort(key=lambda c: (c.t[0], c.line))
    return by_tag, counts


def make_library(data, test):
    bank = [(c.opening(), c.line, c.gap())
            for tag in DEV if tag != test for seq in data[tag].values()
            for c in seq if len(c.t) == 5]
    if len(bank) < 24:
        raise ValueError("Too few training rows")

    @cache
    def predict(x):
        a, b, c = x
        nearest = nsmallest(24, (((u-a)**2 + (v-b)**2 + (w-c)**2, line, y)
                                 for (u, v, w), line, y in bank))
        center = median(y for _, _, y in nearest)
        width = sorted(abs(y-center) for _, _, y in nearest)[19]
        return center, width

    return predict, len(bank)


def miss(call, predict):
    center, width = predict(call.opening())
    return abs(call.gap() - center) > width


def conflict(left, right):
    return any(abs(x-y) <= 2*MS for x in left for y in right)


def decide(seq, j, predict, margin):
    """Only inspect starts up to B1 (including ties) and prefixes up to B4."""
    b = seq[j]
    if len(b.t) < 4:
        return "short_B"
    if not j:
        return "first"
    a = seq[j-1]
    if ((j > 1 and seq[j-2].t[0] == a.t[0]) or a.t[0] == b.t[0]
            or (j+1 < len(seq) and seq[j+1].t[0] == b.t[0])):
        return "ties"
    if not a.role or not b.role or a.role == b.role:
        return "roles"
    if b.t[0] - a.t[0] > 5*S:
        return "distant"
    if len(a.t) < 5 or a.t[4] > b.t[3] - margin*MS:
        return "no_cue"
    if conflict(a.t, b.t[:4]):
        return "conflict"
    recent = [[], []]
    for c in reversed(seq[:j-1]):
        if c.t[0] < a.t[0] - 30*S:
            break
        if len(c.t) == 5 and c.t[4] < a.t[0]:
            recent[c.role == b.role].append(miss(c, predict))
    q, p = (fmean(v) if v else .2 for v in recent)
    center, w = predict(b.opening())
    return center, w * (1 + .25*(p-.2) + .25*(q-.2)), miss(a, predict)


@dataclass
class Pair:
    rec: str
    a: Call
    b: Call
    error: float
    h: float
    warn: bool
    future: bool | None

    def width(self, flag):
        return self.h * (1.4 if flag else .9)

    def loss(self, width):
        return 2*width + 10*max(0, abs(self.error)-width)

    @property
    def base(self):
        return self.loss(self.h)

    @property
    def update(self):
        return self.loss(self.width(self.warn))

    @property
    def group(self):
        return self.rec, self.a.role, self.b.role


def evaluate(groups, predict, margin):
    exclusions = Counter()
    issued, pairs = set(), []
    for rec, seq in groups.items():
        for j, b in enumerate(seq):
            choice = decide(seq, j, predict, margin)
            if isinstance(choice, str):
                exclusions[choice] += 1
                continue
            if margin == 50:
                now = b.t[3]
                prefix = [c.through(now) for c in seq if c.t[0] <= now]
                if decide(prefix, j, predict, margin) != choice:
                    raise AssertionError(f"Future information at line {b.line}")
            center, h, warn = choice
            issued.add(b.line)
            if len(b.t) < 5:
                exclusions[f"no_B5_warn{int(warn)}"] += 1
                continue
            a = seq[j-1]
            f = next((c for c in seq if c.role == a.role
                      and b.t[4] < c.t[0] <= b.t[4]+5*S), None)
            future = miss(f, predict) if f and len(f.t) == 5 else None
            pairs.append(Pair(rec, a, b, b.gap()-center, h, warn, future))
    assert sum(exclusions.values()) + len(pairs) == sum(map(len, groups.values()))
    return pairs, issued, exclusions


def metrics(rows):
    n = len(rows)
    flags = defaultdict(list)
    for r in rows:
        flags[r.group].append(r.warn)
    # Every row sees every flag in its group once across all circular shifts.
    rates = {k: fmean(bits) for k, bits in flags.items()}
    mixed = sum(0 < rates[r.group] < 1 for r in rows)
    rotated = fmean(rates[r.group]*r.loss(1.4*r.h)
                    + (1-rates[r.group])*r.loss(.9*r.h) for r in rows)
    budget = sum(r.h for r in rows)
    factor = sum(r.width(r.warn) for r in rows)/budget if budget else 1
    flat = fmean(r.loss(r.h*factor) for r in rows)
    base, updated = fmean(r.base for r in rows), fmean(r.update for r in rows)
    old = sum(abs(r.error) > r.h for r in rows)
    new = sum(abs(r.error) > r.width(r.warn) for r in rows)
    return dict(n=n, rec=len({r.rec for r in rows}), warn=sum(r.warn for r in rows),
                mixed=mixed, old=old, new=new, base=base, updated=updated,
                gain=base-updated, rotated=rotated, flat=flat,
                cov0=1-old/n, cov1=1-new/n)


def report(title, days, cases):
    print("\n", title)
    main = [day[50][0] for day in days.values()]
    daily = []
    for tag, day in days.items():
        rows, issued, lost = day[50]
        print(tag, "issued", len(issued), "excluded", dict(sorted(lost.items())))
        if not rows:
            continue
        m = metrics(rows)
        daily.append(m)
        print(tag, " ".join(f"{k}={v:.8f}" if isinstance(v, float) else f"{k}={v}"
                            for k, v in m.items()))
        if cases:
            for r in rows:
                print("case", tag, r.a.line, r.b.line, int(r.warn),
                      int(abs(r.error) > r.h), int(abs(r.error) > r.width(r.warn)),
                      f"{r.base:.10f}", f"{r.update:.10f}")
    if not daily:
        raise ValueError("No scores")
    totals = {k: sum(d[k] for d in daily) for k in ("n", "rec", "warn", "mixed", "old", "new")}
    means = {k: fmean(d[k] for d in daily) for k in daily[0] if k not in totals}
    print("Totals", totals, "dates", len(daily), "equal date", means)
    print("Exclusions", dict(sum((day[50][2] for day in days.values()), Counter())))
    all_rows = [r for rows in main for r in rows]
    wins = sum(r.update < r.base for r in all_rows)
    losses = sum(r.update > r.base for r in all_rows)
    print("wins/ties/losses", wins, len(all_rows)-wins-losses, losses)
    # Post hoc reporting only. The decision uses the equal-date score above.
    print("distinct rows in pairs", len({c.line for r in all_rows for c in (r.a, r.b)}))
    print("pair-weighted baseline/update", fmean(r.base for r in all_rows),
          fmean(r.update for r in all_rows))
    print("rescued/new misses", sum(r.h < abs(r.error) <= r.width(r.warn) for r in all_rows),
          sum(r.width(r.warn) < abs(r.error) <= r.h for r in all_rows))
    for flag in (0, 1):
        part = [r for r in all_rows if r.warn == flag]
        print("warning", flag, "n", len(part), "base/update misses",
              sum(abs(r.error) > r.h for r in part),
              sum(abs(r.error) > r.width(r.warn) for r in part))
    gains = [d["gain"] for d in daily]
    rng = Random(743664)
    boot = sorted(fmean(rng.choices(gains, k=len(gains))) for _ in range(10000))
    leave = [fmean(gains[:i]+gains[i+1:]) for i in range(len(gains))] if len(gains)>1 else []
    print("bootstrap", boot[249], boot[9749], "omit each", leave)

    def compare(label, by_day, other=lambda r: r.base):
        kept = [g for g in by_day if g]
        n = sum(map(len, kept))
        if not n:
            print(label, "none")
            return 0, 0
        alt = fmean(fmean(map(other, g)) for g in kept)
        obs = fmean(fmean(r.update for r in g) for g in kept)
        print(label, n, len(kept), "comparison/update/gain", alt, obs, alt-obs)
        return n, alt-obs

    sensitivity = {}
    for margin in (-50, 150):
        stress = [day[margin][0] for day in days.values()]
        print("margin", margin, "issued added/lost, A5 after B4 scored",
              sum(len(day[margin][1]-day[50][1]) for day in days.values()),
              sum(len(day[50][1]-day[margin][1]) for day in days.values()),
              sum(r.a.t[4]>r.b.t[3] for g in stress for r in g))
        _, sensitivity[margin] = compare(str(margin), stress)
    for label, test in [("A5 before B1", lambda r: r.a.t[4]<r.b.t[0]),
                        ("B underway", lambda r: r.a.t[4]>=r.b.t[0]),
                        ("B5 clear", lambda r: not conflict(r.a.t, r.b.t[4:]))]:
        _, sensitivity[label] = compare(label, [list(filter(test, g)) for g in main])
    nf, future = compare("future", [[r for r in g if r.future is not None] for g in main],
                         lambda r: r.loss(r.width(r.future)))
    if (totals["n"] < 50 or len(daily)<4 or totals["warn"]<10 or totals["mixed"]<20):
        return "inconclusive (support)"
    if means["updated"] >= min(means["flat"], means["rotated"]) or means["gain"] < .01*means["base"]:
        return "retire"
    if nf >= 20 and min(boot[249], min(leave), sensitivity[150], sensitivity["B5 clear"], future) > 0:
        return "pass"
    return "inconclusive (guards)"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", type=Path)
    ap.add_argument("--cases", action="store_true", help="include all scored line pairs")
    args = ap.parse_args()
    data, inventory = read(args.csv)
    print("S01", sum(inventory.values()), "rows, by tag", dict(sorted(inventory.items())))
    if args.cases:
        print("case tag A B warning baseline_miss updated_miss baseline_loss updated_loss")
    results = []
    for title, tags in (("development", DEV), ("spent", SPENT)):
        days = {}
        for tag in tags:
            predict, count = make_library(data, tag)
            groups = data[tag]
            print(tag, "REC", len(groups), "starts", inventory[tag], "prefix marks",
                  sum(len(c.t) for seq in groups.values() for c in seq), "training", count)
            days[tag] = {m: evaluate(groups, predict, m) for m in (50, -50, 150)}
        results.append(report(title, days, args.cases))
    print("Panels", results)
    print("Verdict", "retire" if "retire" in results else
          "lead" if results == ["pass", "pass"] else "inconclusive")


if __name__ == "__main__":
    main()
