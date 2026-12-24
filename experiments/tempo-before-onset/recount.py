"""Independent S01 check. Run with the original dialogue CSV as sole argument."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import accumulate, combinations
from math import isfinite, log
from pathlib import Path
from statistics import fmean, median
from typing import NamedTuple


class Mark(NamedTuple):
    rec: str
    role: str
    start: float
    gaps: tuple


def number(text):
    try:
        return float(text)
    except ValueError:
        return float("nan")


def read(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2":
        raise SystemExit("Expected the S01 dialogue CSV")
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            rec, role = row["REC"].strip(), row["Whale"].strip()
            n, t = float(row["nClicks"]), float(row["TsTo"])
            # Validate the pinned inventory before using fixed tag and day slices.
            assert rec.startswith("sw") and rec[2:5].isdigit() and rec[5].isalpha()
            assert role.isdigit() and n.is_integer() and isfinite(t)
            gaps = tuple(number(row[f"ICI{i}"]) for i in range(1, int(n)))
            yield Mark(rec, role, t, gaps)


def group(rows, key):
    cells = defaultdict(list)
    for row in rows:
        cells[key(row)].append(row)
    return cells


def survivors(raw, screen):
    local, kept = defaultdict(list), defaultdict(list)
    for m in raw:
        g = m.gaps
        if len(g) < 2 or not all(isfinite(x) and x >= .015 for x in g):
            continue
        same = local[m.rec, len(g)]
        other = kept[m.rec[:5], len(g)]

        def matches(h):
            return all(abs(x - y) <= .002 for x, y in zip(g, h.gaps))

        if any(matches(h) for h in same):
            continue
        same.append(m)
        if screen and any(m.rec[:6] != h.rec[:6] and matches(h) for h in other):
            continue
        other.append(m)
        yield m


def audit(raw, screen, guard):
    rows = list(survivors(raw, screen))
    # Flag-vector length uniquely encodes the number of clicks.
    kinds = group(rows, lambda m: tuple(x > 1.5 * median(m.gaps) for x in m.gaps))
    z = {}
    for kind in kinds.values():
        tempo = [log(fmean(x.gaps)) for x in kind]
        center = fmean(tempo)
        z.update((x, y - center) for x, y in zip(kind, tempo))

    daily = {}
    for day, calls in sorted(group(rows, lambda m: m.rec[:5]).items()):
        records = group(calls, lambda m: m.rec)
        if len(records) < 2:
            continue
        totals, count, pairs = Counter(), 0, 0
        for rec in records.values():
            for b in rec:
                others = [m for m in rec if m.role != b.role]
                near = [m for m in others if 0 < b.start - m.start <= 5]
                far = [m for m in others if abs(b.start - m.start) > 15]
                if not near or not far:
                    continue
                count += 1
                pairs += len(near)
                dist = {m: abs(z[m] - z[b]) for m in near + far}
                baseline = fmean(dist[m] for m in far)
                partners = group(far, lambda m: m.role)
                for a in near:
                    past = [b.start - (a.start + s) > guard for s in accumulate(a.gaps)]
                    label = "all" if all(past) else "part" if any(past) else "none"
                    w = 1 / len(near)
                    totals[label, "pairs"] += 1
                    totals[label, "weight"] += w
                    if a.role in partners:
                        same = fmean(dist[m] for m in partners[a.role])
                        totals[label, "mix"] += w * (baseline - same)
                        totals[label, "within"] += w * (same - dist[a])
                    else:
                        totals[label, "unmatched"] += w * (baseline - dist[a])
        if count:
            daily[day] = count, pairs, totals
    print("screen", screen, "guard", guard, "calls", len(rows), "targets",
          sum(n for n, _, _ in daily.values()), "pairs", sum(k for _, k, _ in daily.values()))
    print("day targets pairs total all-within")
    for d, (n, k, sums) in daily.items():
        effect = sum(v for (_, col), v in sums.items() if col not in ("pairs", "weight"))
        print(d, n, k, "%.9f %.9f" % (effect / n, sums["all", "within"] / n))
    print("bin pairs weight mix within unmatched")
    total = 0
    for label in ("none", "part", "all"):
        values = [fmean(s[label, col] / n for n, _, s in daily.values())
                  for col in ("weight", "mix", "within", "unmatched")]
        total += sum(values[1:])
        print(label, sum(s[label, "pairs"] for _, _, s in daily.values()),
              *(f"{x:.9f}" for x in values))
    print("contrast %.9f  all-within share %.6f" % (total, values[2] / total))
    assert round(total, 5) == (.05228 if screen else .04781)


def check_weights(samples):
    """Best hindsight gains via a weighted median, independent of the grid search."""
    by_day = group(samples, lambda x: x[0])
    for pos, label in ((3, "fresh"), (4, "older"), (5, "midpoint")):
        points = []
        for rs in by_day.values():
            for row in rs:
                d = row[pos] - row[2]
                if d:
                    points.append(((row[1]-row[2])/d, abs(d)/len(rs)))
        total = sum(mass for x, mass in points)
        left, w = 0, 0
        for x, mass in sorted(points):
            left += mass
            if left >= total/2:
                w = min(1, max(0, x))
                break

        def gain(r):
            return abs(r[1]-r[2]) - abs(r[1] - (1-w)*r[2] - w*r[pos])

        print(label, "maximum reduction", "%.9f" %
              fmean(fmean(map(gain, rs)) for rs in by_day.values()))


def forecast(raw, tags, guard=0, before=False, check=False):
    samples = []
    errors = defaultdict(list)
    for rec, calls in group(raw, lambda m: m.rec).items():
        if rec[2:6] not in tags:
            continue
        counts = Counter(x.start for x in calls)
        recent = defaultdict(list)
        for b in sorted(calls, key=lambda m: m.start):
            own = recent[b.role][-1:]
            others = [v[-1] for r, v in recent.items() if v and r != b.role]
            recent[b.role].append(b)
            if counts[b.start] > 1 or not own or not others:
                continue
            p = own[0]
            n = max(others, key=lambda m: m.start)
            if b.start - n.start > 5 or len(recent[n.role]) < 2:
                continue
            o = recent[n.role][-2]
            hist = p, n, o
            if any(b.start - m.start > 15 or counts[m.start] > 1 for m in hist):
                continue
            if not all(m.gaps and m.gaps[0] >= .015 and
                       b.start - (m.start + m.gaps[0]) > guard for m in hist):
                continue
            clicks = [b.start] + [t for m in hist for t in (m.start, m.start + m.gaps[0])]
            if min(abs(x-y) for x, y in combinations(clicks, 2)) <= .002:
                continue
            if before and p.start + p.gaps[0] >= o.start:
                continue
            last, new, old = (log(m.gaps[0]) for m in hist)
            estimates = (last, (3*last + new)/4, (3*last + old)/4, (6*last + new + old)/8)
            if b.gaps and .015 <= b.gaps[0] <= 1:
                samples.append((rec[:5], log(b.gaps[0]), last, new, old, (new+old)/2))
                errors[rec[:5]].append([abs(log(b.gaps[0])-x) for x in estimates])
    if check:
        check_weights(samples)
    print("day n persistence fresh older midpoint gain")
    means = []
    for d, cases in sorted(errors.items()):
        e = list(map(fmean, zip(*cases)))
        means.append(e + [e[3] - e[1]])
        print(d, len(cases), *(f"{x:.9f}" for x in means[-1]))
    print("equal-day", sum(map(len, errors.values())),
          *(f"{fmean(v):.9f}" for v in zip(*means)))


if __name__ == "__main__":
    data = list(read(Path(sys.argv[1])))
    for dedup in (False, True):
        for margin in (0, .25):
            audit(data, dedup, margin)
    primary = set("106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 115b 133b 134a".split())
    alt = set("106b 114a 119b 061b 078c 085a 090b 091a 097a 100a 115b 133a 134a".split())
    for variant in ("primary", "guard", "alternate", "omit", "before"):
        print(variant)
        tags = {"alternate": alt, "omit": primary - {"090a", "091b"}}.get(variant, primary)
        forecast(data, tags, .25 if variant == "guard" else 0, variant == "before",
                 variant in ("primary", "before"))
