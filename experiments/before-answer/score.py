"""Reconstruct earlier matches, then reveal pressure crossings and competing starts."""

import csv
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parents[1]
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
SKIP = {"114a", "078c", "091a", "133a", "133b"}
SHIFT = {"119b", "061b", "078a", "090b", "091b", "100b"}


def inputs(root):
    paths = {"deployments.csv": WEAR}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        if line.endswith(
            (
                "S01/sperm-whale-dialogues.csv",
                "S19A/dswp-2014-2016-retagged-maor-2025.csv",
            )
        ):
            digest, name = line.split()
            paths[name] = digest
    for line in (HERE / "translator/sensors.sha256").read_text().splitlines():
        digest, name = line.split()
        if name[5:9] not in SKIP:
            paths["S06/" + name] = digest
    assert len(paths) == 21
    for name, digest in paths.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    print("verified", len(paths))
    wear, roles, calls = {}, defaultdict(set), defaultdict(list)
    for name in paths:
        if not name.endswith(".csv"):
            continue
        with (root / name).open() as f:
            for i, row in enumerate(csv.DictReader(f), 2):
                if name.startswith("S01"):
                    roles[row["REC"][:6], float(row["TsTo"])].add(int(row["Whale"]))
                elif name.startswith("S19A"):
                    calls[row["Tag"][2:]].append((float(row["TsTo"]), i, row))
                else:
                    wear[row["tag"]] = (
                        int(row["on_whale_s"]) + 30,
                        int(row["off_whale_s"]) - 30,
                    )
    print("excluded tags", {tag: len(calls[tag]) for tag in sorted(SKIP)})
    for name in paths:
        if name.startswith("S06"):
            tag = Path(name).name[:9]
            yield (
                tag,
                sorted(calls[tag[5:]]),
                roles,
                wear[tag],
                loadmat(root / name, variable_names=["p", "pitch", "fs"]),
            )


class Point(NamedTuple):
    a: float
    z: float
    v: float
    w: float
    pitch: float
    gap: float
    b: int
    outside: int
    rec: str
    anchor: float

    def scaled(self):
        return (
            self.z / 10,
            self.v / 0.15,
            self.w / 0.15,
            self.pitch / 0.25,
            math.log(self.gap),
            math.log1p(self.b),
            math.log1p(self.outside),
            self.a / 900,
        )


class Result(NamedTuple):
    first: bool
    any_move: bool
    b_first: bool
    reply: bool
    further: int
    pre: bool
    under: bool
    k: float
    wait: float
    missing: bool


class Pair(NamedTuple):
    date: str
    tag: str
    line: int
    verified: bool
    cue: Point
    control: Point
    x: Result
    y: Result


def match(tag, calls, roles, wear, data, lag, counts):
    day = datetime.strptime(tag[:8], "sw%y_%j").date().isoformat()
    key = tag[5:]
    p, pitch, fs = data["p"].ravel(), data["pitch"].ravel(), data["fs"].item()
    on, off = wear
    times = np.array([a for a, _, _ in calls])
    ends = np.maximum.accumulate([a + float(row["Duration"]) for a, _, row in calls])
    focal = np.array([int(float(row["Focal"])) for _, _, row in calls])
    total = np.r_[0, focal.cumsum()]

    def index(t):
        return math.ceil(round(t * fs, 8))

    def median(x, trace=p):
        i, j = index(x - 1), index(x)
        if i < 0 or j > len(trace) or not np.isfinite(trace[i:j]).all():
            return math.nan
        return float(np.median(trace[i:j]))

    @lru_cache(None)
    def history(a):
        t = a + 1
        if a - 60 < on or t > off:
            return None, "wear"
        lo = times.searchsorted(a)
        if lo and ends[lo - 1] > a - 10:
            return None, "gap"
        u = a - 1 + lag
        water = p[index(u - 10) : index(u)]
        if not np.all((water >= 2) & (water <= 200)):
            return None, "depth"
        z, earlier, old, angle, anchor = (
            median(u),
            median(u - 4),
            median(u - 20),
            median(u, pitch),
            median(t),
        )
        if not all(map(math.isfinite, (z, earlier, old, angle, anchor))):
            return None, "missing"
        start = times.searchsorted(a - 60)
        b = int(total[lo] - total[start])
        g = min(300, a - ends[lo - 1]) if lo else 300
        return Point(
            a,
            z,
            (z - earlier) / 4,
            (z - old) / 20,
            angle,
            g,
            b,
            int(lo - start) - b,
            calls[lo - 1][2]["REC"] if lo else "",
            anchor,
        ), ""

    def select(origin, starts):
        a = origin.a
        best = (math.inf, 0, None)
        for q in range(math.ceil(a - 900), math.floor(a - 45) + 1):
            if starts.searchsorted(q) != starts.searchsorted(q + 1, "right"):
                continue
            c, _ = history(q)
            if (
                not c
                or abs(origin.z - c.z) > 40
                or abs(origin.v - c.v) > 0.5
                or not 0.25 <= origin.gap / c.gap <= 4
            ):
                continue
            cost = sum(abs(x - y) for x, y in zip(origin.scaled(), c.scaled()))
            best = min(best, (cost, -q, c))
        return best[2]

    def outcome(o):
        t = o.a + 1
        left, right = times.searchsorted([t, t + 20], "right")
        future = times[left:right][focal[left:right] == 1]
        r = future[0] if len(future) else math.inf
        bins = [median(t + k + lag) for k in range(1, 21)]
        missing = t + 20 + lag > off or not all(map(math.isfinite, bins))
        k = next((k for k, z in enumerate(bins, 1) if abs(z - o.anchor) >= 3), math.inf)
        pre = any(
            abs(median(o.a - j + lag) - median(o.a - 21 + lag)) >= 3
            for j in range(1, 21)
        )
        under = np.all(p[index(t) : index(t + 20)] >= 2)
        return Result(
            t + k < r,
            k < math.inf,
            bool(r < math.inf and r <= t + k),
            bool(r < math.inf),
            int(right - left - len(future)),
            pre,
            under,
            k,
            r - t,
            missing,
        )

    issued = []
    for a, i, row in calls:
        if float(row["Focal"]) != 0:
            continue
        counts["outside"] += 1
        x, y = float(row["ICI1"]), float(row["ICI2"])
        if min(x, y) <= 0 or x + y > 1:
            counts["prefix"] += 1
        elif times.searchsorted(a + 1, "right") - times.searchsorted(a) != 1:
            counts["other start"] += 1
        elif 1 in roles["sw" + key, a]:
            counts["credit"] += 1
        else:
            o, reason = history(a)
            if not o:
                counts[reason] += 1
                continue
            c = select(o, times)
            if not c:
                counts["no control"] += 1
                continue
            counts["issued"] += 1
            assert c == select(o, times[times <= a + 1])
            issued.append((i, bool(roles["sw" + key, a]), o, c))
    return [
        Pair(day, key, i, verified, o, c, outcome(o), outcome(c))
        for i, verified, o, c in issued
    ]


def by_date(pairs, score):
    groups = defaultdict(list)
    for pair in pairs:
        groups[pair.date].append(score(pair.x) - score(pair.y))
    return np.array([np.mean(groups[d]) for d in sorted(groups)])


def describe(label, pairs, score=lambda o: int(o.first)):
    if not pairs:
        print(label, "empty")
        return
    x = np.array([score(p.x) for p in pairs])
    y = np.array([score(p.y) for p in pairs])
    d = by_date(pairs, score)
    print(
        label,
        len(pairs),
        len(d),
        x.sum(),
        y.sum(),
        "discordant",
        sum(x > y),
        sum(x < y),
        "date delta",
        round(float(d.mean()), 6),
    )


def bounds(pairs, unknown, score):
    def bound(low):
        groups = defaultdict(list)
        for p in pairs:
            x = int(not low) if unknown(p.x) else score(p.x)
            y = int(low) if unknown(p.y) else score(p.y)
            groups[p.date].append(int(x) - int(y))
        return float(np.mean([np.mean(g) for g in groups.values()]))

    return bound(True), bound(False)


def sensitivity(d, signs):
    # For a positive mean the upper tail counts subsets whose sum is <=0.
    # A shift adds the same amount to every nonempty subset mean.
    draws = np.random.default_rng(1493).choice([-1, 1], (2000, len(d))) * (d - d.mean())
    limit = int(len(signs) * 0.025)
    if limit == 0:
        print("too few dates for .05")
        return
    subsets = (signs[1:] + 1) / 2
    means = subsets / subsets.sum(axis=1, keepdims=True)
    threshold = -np.partition(draws @ means.T, limit - 1, axis=1)[:, limit - 1]
    for size in np.arange(21) / 20:
        rate = np.mean((size > threshold + 1e-12) & (draws.mean(axis=1) + size > 0))
        print("shift", round(float(size), 2), rate)
        if rate >= 0.8:
            return


def report(rows):
    def show(o):
        return f"{o.k}/{o.wait:.4f}" if not o.missing else "missing"

    for p in rows:
        print("pair", p.tag, p.line, p.control.a, show(p.x), show(p.y))
    print(
        "missing",
        sum(p.x.missing for p in rows),
        sum(p.y.missing for p in rows),
        "bounds",
        bounds(rows, lambda o: o.missing, lambda o: o.first),
    )
    rows = [p for p in rows if not p.x.missing and not p.y.missing]
    print("unique controls", len({(p.tag, p.control.a) for p in rows}))
    for field in Point._fields[:-2]:
        x = np.array([getattr(p.cue, field) for p in rows])
        y = np.array([getattr(p.control, field) for p in rows])
        print(
            "balance",
            field,
            *(round(float(v), 4) for v in (x.mean(), y.mean(), np.abs(x - y).mean())),
        )
    for date in sorted({p.date for p in rows}):
        day = [p for p in rows if p.date == date]
        describe(date, day)
        print(
            "  total, B first, neither, reply, pre",
            [
                (
                    sum(o.any_move for o in arm),
                    sum(o.b_first for o in arm),
                    sum(not (o.first or o.b_first) for o in arm),
                    sum(o.reply for o in arm),
                    sum(o.pre for o in arm),
                )
                for arm in zip(*[(p.x, p.y) for p in day])
            ],
        )
    for name in Result._fields[:7]:
        describe(name, rows, lambda o, field=name: int(getattr(o, field)))
    describe("no further A", rows, lambda o: int(not o.further))
    describe("neither", rows, lambda o: int(not (o.first or o.b_first)))
    describe("margin", rows, lambda o: int(o.k + 2 < o.wait))
    print(
        "without replies bounds",
        bounds(rows, lambda o: o.b_first, lambda o: o.any_move),
    )
    for label, subset in (
        ("no pre", [p for p in rows if not (p.x.pre or p.y.pre)]),
        ("no B", [p for p in rows if not (p.x.reply or p.y.reply)]),
        ("under", [p for p in rows if p.x.under and p.y.under]),
        ("no A", [p for p in rows if not (p.x.further or p.y.further)]),
        ("same REC", [p for p in rows if p.cue.rec and p.cue.rec == p.control.rec]),
        ("S01", [p for p in rows if p.verified]),
        ("stable", [p for p in rows if p.tag not in SHIFT]),
    ):
        describe(label, subset)
    d = by_date(rows, lambda o: int(o.first))
    signs = np.array(list(itertools.product([-1, 1], repeat=len(d))))
    print("flip p", np.mean(np.abs(signs @ d / len(d)) >= abs(d.mean()) - 1e-12))
    deleted = (d.sum() - d) / (len(d) - 1)
    print("drop range", deleted.min(), deleted.max())
    for day, delta in zip(sorted({p.date for p in rows}), deleted):
        print("omit", day, round(float(delta), 6))
    sensitivity(d, signs)


def audit(root, rows):
    """Post hoc cross-view diagnostic on fully marked windows."""
    with (root / "S19A/dswp-2014-2016-retagged-maor-2025.csv").open() as f:
        calls = {
            i: (
                r["Tag"][2:],
                float(r["TsTo"]),
                r["Focal"] == "1.0",
                int(r["nClicks"]),
                tuple(float(r[f"ICI{k}"]) for k in range(1, 41)),
            )
            for i, r in enumerate(csv.DictReader(f), 2)
        }

    def alike(i, j):
        a, b = calls[i], calls[j]
        return a[3] == b[3] and all(abs(x - y) < 0.002 for x, y in zip(a[4], b[4]))

    repeated = set()
    double = set()
    for arm in ("cue", "control"):
        windows = [(p.tag, getattr(p, arm).a) for p in rows]
        print(
            arm,
            "earlier mark within minute",
            sum(getattr(p, arm).b + getattr(p, arm).outside > 0 for p in rows),
            "no subsequent mark",
            sum(
                not (o.further or o.reply)
                for o in [p.x if arm == "cue" else p.y for p in rows]
            ),
        )
        print(
            arm,
            "overlapping pairs",
            sum(
                k == j and abs(a - b) < 20
                for (k, a), (j, b) in itertools.combinations(windows, 2)
            ),
        )
        for p in rows:
            a = getattr(p, arm).a
            for i, (tag, s, b, _, _) in calls.items():
                if tag != p.tag or not a <= s <= a + 21:
                    continue
                for j, (other, u, b2, _, _) in calls.items():
                    if other == tag or other[:3] != tag[:3] or not alike(i, j):
                        continue
                    if b and b2:
                        print("double", arm, p.line, i, j)
                        double.add(p.line)
                    if i == p.line and any(q.line == j for q in rows) and i < j:
                        repeated.update([i, j])
                        others = [
                            (m, v - u) for m, (t, v, *_) in calls.items() if t == other
                        ]
                        for delta in (0, 30):
                            nearby = [
                                (n, m)
                                for n, (t, r, *_) in calls.items()
                                if t == tag and s < r <= s + 21
                                for m, delay in others
                                if abs(delay - (r - s) - delta) <= 0.1 and alike(n, m)
                            ]
                            print("shared", i, j, round(s - u, 5), delta, nearby)
    print(
        "cue/control overlaps",
        sum(
            p.tag == q.tag and abs(p.cue.a - q.control.a) < 20
            for p in rows
            for q in rows
        ),
    )
    clean = [p for p in rows if p.line not in double]
    describe("omit double", clean)
    describe("any without double", clean, lambda o: int(o.any_move))
    unique = [p for p in rows if p.line not in repeated]
    describe("omit repeated", unique)
    describe("any without repeated", unique, lambda o: int(o.any_move))
    describe("prior without repeated", unique, lambda o: int(o.pre))
    print("without repeats and without March 31")
    describe("first", [p for p in unique if p.tag[:3] != "090"])
    describe(
        "any", [p for p in unique if p.tag[:3] != "090"], lambda o: int(o.any_move)
    )


def main(root):
    panels = {lag: [] for lag in (0, -0.5, 0.5)}
    counts = {lag: Counter() for lag in panels}
    for tag, calls, roles, wear, data in inputs(root):
        for lag, rows in panels.items():
            found = match(tag, calls, roles, wear, data, lag, counts[lag])
            rows.extend(found)
            if not lag:
                print(tag, wear, len(calls), len(found))
    for lag, rows in panels.items():
        print(lag, counts[lag])
        if not lag:
            report(rows)
            audit(root, rows)
        else:
            describe("lag", [p for p in rows if not (p.x.missing or p.y.missing)])
            old = {p.line: p.control.a for p in panels[0]}
            new = {p.line: p.control.a for p in rows}
            print(
                "lost",
                sorted(old.keys() - new.keys()),
                "added",
                sorted(new.keys() - old.keys()),
                "rematched",
                sorted(i for i in old.keys() & new.keys() if old[i] != new[i]),
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
