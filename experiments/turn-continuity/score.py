"""T-429: distinguish a fresh heading alert from signed continuity."""
import argparse
import csv
import os
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from runpy import run_path
from statistics import mean

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

BASE = run_path(str(Path(__file__).resolve().parents[1] / "incoming" / "score.py"))
TAGS = ("106a", "061b", "078a", "085a", "090b", "097a", "100b", "103a", "115b")
VARIANTS = (("nominal", ".5", "0"), ("guard25", ".25", "0"), ("guard100", "1", "0"),
            ("minus10", ".5", "-.1"), ("plus10", ".5", ".1"))


def wrap(x):
    return (x + 180) % 360 - 180


class Sensors:
    def __init__(self, root, tag):
        self.fs, self.values = BASE["sensors"](root, tag)
        if tag not in BASE["RELEASE"]:
            deep = np.flatnonzero(np.isfinite(self.values[:, 0]) & (self.values[:, 0] > 5))
            self.values = self.values[:deep[-1]+1] if len(deep) else self.values[:0]
        self.head = np.degrees(self.values[:, 1])

    def index(self, time):
        return int(time * self.fs)

    def covered(self, start, end):
        if start < 0 or self.index(end) >= len(self.values):
            return False
        values = self.values[self.index(start):self.index(end)+1, :3]
        return bool(np.isfinite(values).all() and (np.abs(values[:, 2]) <= np.pi / 3).all())

    def steps(self, origin, guard, shift):
        offsets = (-guard-2, -guard-1, -guard, guard, D(3))
        times = [self.index(origin+shift+offset) for offset in offsets]
        angles = self.head[times]
        first, second, bridge, post = wrap(np.diff(angles))
        return first, second, bridge, post

    def prior(self, origin, guard, shift):
        indices = [self.index(origin+shift-guard-lag) for lag in (2, 1, 0)]
        two = wrap(np.diff(self.head[indices]))
        depth, _, pitch, _ = self.values[indices[-1]]
        return float(depth), float(np.degrees(pitch)), *(abs(float(v)) for v in two)

    def plant(self, origin, guard, shift, sign):
        before, after = (self.index(origin+shift+offset) for offset in (guard, D(3)))
        baseline = self.head[after] - self.head[before]
        gain = max(D(0), D(after)/self.fs-origin-D(".5"))
        gain -= max(D(0), D(before)/self.fs-origin-D(".5"))
        return wrap(baseline + sign*6*float(gain))


def labels(first, second, bridge, post):
    if abs(post) < 10:
        return 0, 0, 0, 0
    sign = 1 if post > 0 else -1
    unsigned = abs(first) >= 2 and abs(second) >= 2
    directional = sign*first >= 2 and sign*second >= 2
    return 1, int(unsigned), int(directional), int(directional and sign*bridge >= 1)


def resources(seq, disputed):
    marks, excerpts, counts = [], defaultdict(list), defaultdict(list)
    for row in seq:
        excerpts[row.rec].append(row.t)
        if row.row not in disputed:
            counts[row.rec, row.other].append(row.t)
        mark = row.t
        marks.append((mark, row.row))
        for gap in row.gaps[:max(0, row.n-1)]:
            if gap <= 0:
                break
            mark += gap
            marks.append((mark, row.row))
    marks.sort()
    return marks, excerpts, counts


def select(seq, trace, disputed, guard, shift):
    seq = sorted(seq, key=lambda c: (c.t, c.row))
    starts = [c.t for c in seq]
    marks, excerpts, by_role = resources(seq, disputed)
    mark_times = [p[0] for p in marks]
    counts = Counter()
    ready = D("-Infinity")

    def context(v, rec):
        past = [bisect_left(by_role[rec, other], v-guard) -
                bisect_left(by_role[rec, other], v-3) for other in (False, True)]
        return (*trace.prior(v, guard, shift), *past)

    def hist(v):
        return trace.covered(v+shift-3, v+shift)

    def fup(v):
        return trace.covered(v+shift, v+shift+3)

    for row in seq:
        t, rec = row.t, row.rec
        first, last = excerpts[rec][0], excerpts[rec][-1]
        if not row.other or row.row in disputed:
            counts["focal_or_disputed"] += 1
            continue
        if row.n < 3 or min(row.gaps[:2]) < D(".015") or sum(row.gaps[:2]) > 1:
            counts["prefix"] += 1
            continue
        local = seq[bisect_left(starts, t-D(".1")):bisect_right(starts, t+D(".1"))]
        if any(not p.other and p.n == row.n and
               all(abs(a-b) <= D(".002") for a, b in zip(p.gaps[:p.n-1], row.gaps))
               for p in local):
            counts["duplicate_credit"] += 1
            continue
        lo, hi = bisect_left(mark_times, t-D(".1")), bisect_right(mark_times, t+1)
        if any(i != row.row for _, i in marks[lo:hi]):
            counts["competing_marks"] += 1
            continue
        if t-3 < first or t+3 > last:
            counts["excerpt"] += 1
            continue
        if not hist(t):
            counts["history"] += 1
            continue
        if t < ready:
            counts["spacing"] += 1
            continue
        ready = t+6
        counts["scheduled"] += 1
        if not fup(t):
            counts["call_followup"] += 1
            continue
        base = context(t, rec)
        candidates = []
        for lag in (6, 9, 12, 15, 18, 21, 24):
            u = t-lag
            if u-3 < first or not hist(u):
                continue
            if bisect_left(starts, u-1) != bisect_right(starts, u+1):
                continue
            distance = sum(abs(a-b)/scale for a, b, scale in
                           zip(base, context(u, rec), (10, 10, 5, 5, 1, 1)))
            candidates.append((round(distance, 9), lag))
        if not candidates:
            counts["no_anchor"] += 1
            continue
        distance, lag = min(candidates)
        u = t-lag
        if not fup(u):
            counts["anchor_followup"] += 1
            continue
        target, control = (trace.steps(v, guard, shift) for v in (t, u))
        plants = [trace.plant(u, guard, shift, sign) for sign in (-1, 1)]
        counts["pairs"] += 1
        yield counts, (row.tag, row.row, t, rec, u, distance, *target, *control, *plants)
    yield counts, None


KEYS = ("alert", "unsigned", "directional", "bridge")
HEADER = ("variant", "tag", "row", "t", "rec", "u", "distance", "call_1", "call_2",
          "call_bridge", "call_post", "anchor_1", "anchor_2", "anchor_bridge", "anchor_post",
          "plant_minus", "plant_plus")


def counts_for(rows):
    counts = Counter(pairs=len(rows))
    anchors = Counter(r[5] for r in rows)
    counts["unique_anchors"] = len(anchors)
    counts["max_anchor_multiplicity"] = max(anchors.values(), default=0)
    for r in rows:
        for start, kind in ((7, "call"), (11, "anchor")):
            counts.update(dict(zip((f"{kind}_{k}" for k in KEYS), labels(*r[start:start+4]))))
        if abs(r[14]) >= 10:
            continue
        for sign, post in zip((-1, 1), r[15:]):
            outcome = labels(*r[11:14], post)
            counts.update(dict(zip((f"plant_{k}" for k in KEYS), outcome)))
            orientation = "same" if sign*r[12] > 0 else "opposite" if r[12] else "zero"
            counts[f"plant_{orientation}_hit"] += outcome[0]
            counts[f"plant_{orientation}_dropped"] += outcome[2]
            counts[f"plant_{sign}_hit"] += outcome[0]
            counts[f"plant_{sign}_dropped"] += outcome[2]
    return counts


def summarize(groups):
    by_tag = {tag: counts_for(group) for tag, group in groups.items()}
    for tag, counts in by_tag.items():
        print(tag, dict(counts))
    informative = {tag: c for tag, c in by_tag.items()
                   if c["anchor_alert"] >= 3 and c["plant_alert"] >= 3}

    def decision(tags):
        counts = [informative[tag] for tag in tags]
        if not counts:
            return None
        return tuple(mean(values) for values in zip(*[
            (c["anchor_directional"]/c["anchor_alert"],
             1-c["plant_directional"]/c["plant_alert"],
             (c["plant_unsigned"]-c["plant_directional"])/c["plant_alert"]) for c in counts
        ]))

    support = (len(informative) >= 4 and
               all(sum(c[k] for c in informative.values()) >= 20
                   for k in ("anchor_alert", "plant_alert")))
    metrics = decision(informative)
    omissions = {tag: decision([p for p in informative if p != tag]) for tag in informative}
    print("informative", tuple(informative), "supported", support,
          "suppression, retention, unsigned retention gain", metrics)
    print("omissions", omissions)
    if groups:
        print("largest date by pairs", max(groups, key=lambda tag: len(groups[tag])))
    return metrics, support


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    calls, wearers, disputed = BASE["calls_by_tag"](args.inputs, TAGS)
    results = {name: {} for name, *_ in VARIANTS}
    for tag in TAGS:
        trace = Sensors(args.inputs, tag)
        for name, g, s in VARIANTS:
            group = []
            for counts, row in select(calls[tag], trace, disputed, D(g), D(s)):
                if row:
                    group.append((name, *row))
            print(name, tag, "selection", dict(counts))
            results[name][tag] = group
    with args.out.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(HEADER)
        for name, groups in results.items():
            print(name)
            summarize(groups)
            for group in groups.values():
                writer.writerows(group)


if __name__ == "__main__":
    main()
