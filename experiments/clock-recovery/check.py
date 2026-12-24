"""Reconstruct the clock, the pairs and weighted errors from CSV lines."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path


def peak(rows):
    """Integrate the right slope as each forecast crosses truth and saturates."""
    changes = defaultdict(F)
    slope = F()
    for h, d, y, w in rows:
        if not d:
            continue
        step = abs(d) * w
        wall = 20000 if d > 0 else 600000
        stops = F(h - wall, d)
        if stops <= 0:
            continue
        hits = F(h - y, d)
        if hits > 0:
            slope += step
            changes[hits] -= 2 * step
        else:
            slope -= step
        changes[stops] += step
    position = F()
    level = F()
    best = (F(), F())
    for k in sorted({F(1)} | {x for x in changes if 0 < x < 1}):
        level += (k - position) * slope
        if level > best[0]:
            best = level, k
        position = k
        slope += changes[k]
    return best


sys.path.insert(0, str(Path(__file__).resolve().parent))
import ceiling as c
import recover as r

AM = {"061b", "106a", "114b", "119a", "078a", "085a", "090a"}
PM = {"091b", "097a", "100b", "115b", "133b", "134a"}


@dataclass
class Track:
    line: int
    group: str
    rec: str
    role: int
    clicks: tuple

    @property
    def intervals(self):
        return tuple(b - a for a, b in pairwise(self.clicks))


def read(path):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        src = csv.reader(f)
        head = next(src)
        for i, values in enumerate(src, 2):
            d = dict(zip(head, values, strict=True))
            rec = d["REC"]
            tag = rec[2:6]
            if tag not in AM | PM:
                continue
            ticks = [round(F(d["TsTo"]) * 10**6)]
            for j in range(1, int(d["nClicks"])):
                x = round(F(d.get("ICI" + str(j)) or "0") * 10**6)
                if x < 1:
                    break
                ticks.append(ticks[-1] + x)
            group = {
                "078a": "078+085",
                "085a": "078+085",
                "133b": "133+134",
                "134a": "133+134",
            }.get(tag, tag)
            rows[i] = Track(i, group, rec, int(d["Whale"]), tuple(ticks))
    return rows


def valid(xs):
    return min(xs) >= 20000 and max(xs) <= 600000


def label(row, scene):
    if len(row.clicks) < 4:
        return "missing4"
    if not valid(row.intervals[:3]):
        return "invalid4"
    t, _, a, b = row.clicks[:4]
    visible = [m for m in scene if m.line != row.line and m.clicks[0] <= b]
    if any(m.clicks[0] >= t and m.role == row.role for m in visible):
        return "same"
    starts = [m.clicks[0] for m in visible if m.clicks[0] >= a and m.role != row.role]
    collision = any(
        b - 5000 <= x <= b for m in visible if m.role != row.role for x in m.clicks
    )
    if not starts:
        return "control", collision
    if len(starts) != 1 or min(starts[0] - a, b - starts[0]) <= 5000:
        return "ambiguous"
    return "entry", collision


def estimate(gaps, donors):
    a, b, x = gaps[:3]
    before = sorted([(abs(a - u) + abs(b - v), i, s, t) for i, (u, v, s, t) in donors])
    after = sorted((k + abs(x - s), i, t) for k, i, s, t in before)

    def mid(seq, j):
        return sorted(m[j] for m in seq[:21])[10]

    return mid(before, 2), mid(before, 3), mid(after, 2)


def rematch(rows, clocks):
    other = defaultdict(list)
    options = []
    for i, (arm, *_) in clocks.items():
        if arm == "entry":
            other[rows[i].rec, rows[i].role].append(i)
    for j, (arm, d, *_) in clocks.items():
        if arm != "control" or abs(d) < 5000:
            continue
        z = rows[j]
        for i in other[z.rec, z.role]:
            row = rows[i]
            dd = clocks[i][1]
            v = [
                abs(b - a)
                for a, b in zip(row.intervals[:3], z.intervals[:3], strict=True)
            ]
            if (
                (dd >= 5000 and d > 0 or dd <= -5000 and d < 0)
                and max(v) <= 30000
                and abs(dd - d) <= 15000
            ):
                options.append(
                    (sum(v) + abs(dd - d), abs(row.clicks[0] - z.clicks[0]), i, j)
                )
    out = []
    while options:
        _, _, i, j = min(options)
        out.append((i, j))
        options = [e for e in options if e[2] != i and e[3] != j]
    return out


def reconstruct(rows, calls, earlier):
    bank = {
        i: m.intervals[:4]
        for i, m in rows.items()
        if len(m.clicks) > 4
        and valid(m.intervals[:4])
        and (not earlier or m.rec[2:6] in AM)
    }
    scenes = defaultdict(list)
    clocks = {}
    counts = Counter()
    training = {}
    for row in rows.values():
        if not earlier or row.rec[2:6] in PM:
            scenes[row.rec].append(row)
    for scene in scenes.values():
        group = scene[0].group
        if group not in training:
            training[group] = [
                (i, g) for i, g in bank.items() if rows[i].group != group
            ]
        for row in scene:
            i = row.line
            status = label(row, scene)
            if len(row.clicks) >= 4:
                t = row.clicks[3]
                cropped = [
                    replace(
                        calls[m.line],
                        gaps=tuple(y - x for x, y in pairwise(m.clicks) if y <= t),
                    )
                    for m in scene
                    if m.clicks[0] <= t
                ]
                assert (
                    r.screen(replace(calls[i], gaps=row.intervals[:3]), cropped)
                    == status
                )
            if isinstance(status, str):
                counts[status] += 1
                continue
            if len(training[group]) < 21:
                counts["unsupported"] += 1
                continue
            arm, touch = status
            counts[arm] += 1
            X, Y, H = estimate(row.intervals, training[group])
            D = row.intervals[2] - X
            clocks[i] = (arm, D, Y, H, touch)
    return clocks, counts


def audit(path, earlier=False):
    rows = read(path)
    src = r.load(path)
    calls = {m.i: m for m in src}
    assert len(src) == len(rows) == len(calls) and rows.keys() == calls.keys()
    for i, m in calls.items():
        z = rows[i]
        assert (m.rec, m.role, m.t, m.gaps, m.group) == (
            z.rec,
            z.role,
            z.clicks[0],
            z.intervals,
            z.group,
        )
    clocks, counts = reconstruct(rows, calls, earlier)
    issues, seen = r.build(src, earlier)
    got = {q.c.i: (q.arm, q.d, q.Y, q.H, q.contact) for q in issues}
    assert len(issues) == len(got) and got == clocks and counts == seen
    pairs = rematch(rows, clocks)
    selected = r.pair(issues)
    assert [(u.c.i, v.c.i) for u, v in selected] == pairs
    ys = {
        i: m.intervals[3]
        for i, m in rows.items()
        if len(m.clicks) >= 5 and valid([m.intervals[3]])
    }
    keep = [(i, j) for i, j in pairs if i in ys and j in ys]
    actual = r.complete(selected, {i: r.follow(m) for i, m in calls.items()})[0]
    assert [(u.c.i, v.c.i) for u, v in actual] == keep
    print(
        path.name,
        "transfer" if earlier else "grouped",
        "candidates",
        sum(counts.values()),
        "issued",
        len(issues),
        "paired",
        len(pairs),
        "scored",
        len(keep),
    )
    if not keep:
        return None
    groups = Counter(rows[i].group for i, j in keep)
    armdata = [[], []]
    rates = [F(), F()]
    gains = [F(), F()]
    for pair in keep:
        w = F(1, len(groups) * groups[rows[pair[0]].group])
        for arm, i in enumerate(pair):
            _, d, Y, h, _ = clocks[i]
            y = ys[i]
            armdata[arm].append((h, d, y, w))
            gains[arm] += w * F(
                2 * abs(h - y) - abs(max(40000, min(1200000, 2 * h - d)) - 2 * y), 2000
            )
            rates[arm] += w * (abs(d + y - Y) < abs(d))
    stats = r.contrast(actual, ys)
    for name, val, rate in zip(("entry", "control"), gains, rates, strict=True):
        assert abs(stats[name][0] - stats[name][1] - val) < 1e-9
        print(name, "gain_ms", val, "recovery_rate", rate)
    assert abs(stats["interaction"] - (gains[0] - gains[1])) < 1e-9
    assert abs(stats["recovery"] - (rates[0] - rates[1])) < 1e-9
    data = c.weighted(actual, ys)
    for dual in [False, True]:
        direct = c.best(data, dual)
        cuts = (
            [armdata[0]]
            if not dual
            else [
                [row for row in armdata[0] if (row[1] > 0) == positive]
                for positive in (False, True)
            ]
        )
        mx = sum(peak(subset)[0] for subset in cuts)
        assert mx == direct[0]
        print("slope max E ms", "split" if dual else "common", mx / 1000)
    return len(keep), gains[0], gains[0] - gains[1]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("requires assertions")
    p, q = r.sources(sys.argv[1])
    audit(p)
    audit(q)
    audit(p, True)
    print("recount OK")
