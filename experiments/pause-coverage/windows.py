"""Shared observation rules. Run the drivers from a repository checkout, with external inputs."""

import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import combinations, pairwise
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

S = 1_000_000
EARLY = "106a 114b 119a 061b 078a 085a 090a".split()
LATE = "091a 097a 100b 103a 115b 133a 134a".split()
MAIN = EARLY + LATE
ROLES = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
FILES = "6fbcdbfe1206de33110a96be663a8aa88d1ad541a325c8f7a4bfd9b9216c5a42"


def tick(x):
    return round(Decimal(x) * S)


def checked(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong release of {path.name}")
    return path


def table(path, expected):
    with checked(path, expected).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class Call(NamedTuple):
    start: int
    end: int
    line: int
    count: int
    role: int
    bout: int
    gaps: tuple


class Stream(NamedTuple):
    calls: list
    day: object
    wearer: str
    bounds: tuple
    last: int
    pressure: np.ndarray
    rate2: int
    cut: int

    def inside_deep_bounds(self, left, right):
        indices = np.flatnonzero(self.pressure > 20)
        return bool(
            len(indices)
            and left * self.rate2 >= 2 * S * indices[0]
            and right * self.rate2 <= 2 * S * indices[-1]
        )

    def depth(self, t):
        return float(self.pressure[t * self.rate2 // (2 * S)])

    def span(self, left, right):
        i = left * self.rate2 // (2 * S)
        j = -(-right * self.rate2 // (2 * S))
        if left < self.bounds[0] or right > self.bounds[1] or j >= len(self.pressure):
            return None
        return self.pressure[i : j + 1]


def complete(z, cut, left, right):
    return (
        z is not None
        and not left <= cut <= right
        and np.isfinite(z).all()
        and np.max(abs(np.diff(z))) <= 5
    )


def read(repo, data, clicks):
    manifest = checked(repo / "experiments/frame-qc/files.tsv", FILES)
    files = {
        n[5:9]: checked(data / "S06" / n, h)
        for n, h, *_ in csv.reader(manifest.read_text().splitlines(), delimiter="\t")
    }
    bounds = {
        r["tag"][-4:]: (tick(r["on_whale_s"]), tick(r["off_whale_s"]))
        for r in table(data / "deployments.csv", WEAR)
    }
    last = defaultdict(float)
    with checked(clicks, CLICKS).open("rb") as f:
        for line in f:
            if b'"sw' in line:
                _, t, tag, _ = line.split()
                key = tag.strip(b'"')[-4:].decode()
                last[key] = max(last[key], float(t))
    calls, names, matches = defaultdict(list), defaultdict(set), defaultdict(list)
    dates, bad = {}, set()
    for i, r in enumerate(table(data / "roles.csv", ROLES), 2):
        k = r["Tag"][-4:]
        if k == "133b":
            continue
        day = datetime.strptime(r["Date"].replace("מרץ", "03"), "%d-%m-%Y").date()
        if dates.setdefault(k, day) != day:
            raise ValueError("Inconsistent date")
        s, n = tick(r["TsTo"]), int(r["nClicks"])
        role = int(float(r["Focal"]))
        gaps = tuple(Decimal(r[f"ICI{j}"]) for j in range(1, min(n, 41)))
        call = Call(s, s + tick(r["Duration"]), i, n, role, int(r["Bout"]), gaps)
        if role != int(r["Whale"] == "1") or call.end <= s or n < 2:
            raise ValueError(i)
        calls[k].append(call)
        if role:
            names[k].add(r["IDN"])
        if len(gaps) != n - 1 or min(gaps) <= 0:
            bad.add(i)
        elif role:
            matches[day, n].append((k, call))
    for group in matches.values():
        for (a, x), (b, y) in combinations(group, 2):
            if a != b and all(abs(p - q) <= Decimal(".002") for p, q in zip(x.gaps, y.gaps)):
                bad.update((x.line, y.line))
    streams = {}
    for k in sorted(calls):
        mat = loadmat(files[k], squeeze_me=True, variable_names=["fs", "p"])
        (wearer,) = names[k]
        rate = 2 * float(mat["fs"])
        if rate not in (20, 25) or not last[k]:
            raise ValueError(k)
        cut = {"078c": 16346, "091a": 6432}.get(k, -1) * S
        streams[k] = Stream(
            sorted(calls[k]),
            dates[k],
            wearer,
            bounds[k],
            round(last[k] * S),
            mat["p"],
            int(rate),
            cut,
        )
    return streams, bad


def examples(k, stream, bad, counts):
    calls = stream.calls
    holes = [(a.start, b.start) for a, b in pairwise(calls) if b.bout > a.bout + 1]
    if any(a.bout > b.bout for a, b in pairwise(calls)):
        raise ValueError(k)
    suspect = [a for a in calls if a.line in bad]
    for e in sorted({a.end for a in calls}):
        counts["ends"] += 1
        t = e + 5 * S
        if any(a.start <= t and a.end > e for a in calls):
            continue
        counts["gaps"] += 1
        left, right = e - 30 * S, t + 20 * S
        h = [a for a in calls if left <= a.start <= e]
        if len({a.role for a in h}) != 2:
            continue
        counts["both"] += 1
        z = stream.span(left, right)
        if any(lo < right and hi > left for lo, hi in holes):
            counts["hole"] += 1
            continue
        if z is None or right >= stream.last or not complete(z, stream.cut, left, right):
            counts["coverage"] += 1
            continue
        if any(a.start <= right and a.end >= left for a in suspect):
            counts["ambiguous"] += 1
            continue
        counts["kept"] += 1
        timing = [
            len(h),
            sum(a.start >= e - 10 * S for a in h),
            (e - h[0].start) / S,
            (e - h[-2].start) / S,
            np.median([(a.end - a.start) / S for a in h]),
            np.median([a.count for a in h]),
            (h[-1].end - h[-1].start) / S,
            h[-1].count,
        ]
        d, prev, old = [stream.depth(t - j * S) for j in (0, 5, 30)]
        motion = [d, d - prev, d - old, int(d < 2)]
        risk = int(min(d, d + 4 * (d - prev)) < 2)
        history = [h[-1].role]
        for role in (1, 0):
            v = [a for a in h if a.role == role]
            a = v[-1]
            history += [
                len(v),
                sum(c.start >= e - 10 * S for c in v),
                (e - a.start) / S,
                (a.end - a.start) / S,
                a.count,
            ]
        q = any(
            a.role != b.role and min(a.end, b.end) - b.start >= S // 10
            for a, b in combinations(h, 2)
        )
        seen = {a.role for a in calls if t < a.start <= right}
        yield dict(
            tag=k,
            day=stream.day,
            wearer=stream.wearer,
            t=t,
            T=timing,
            M=motion,
            R=[risk],
            H=timing + motion + history,
            q=int(q),
            mask=sum(1 << f for f in seen),
            strict=stream.inside_deep_bounds(left, right),
            any=int(bool(seen)),
            both=int(len(seen) == 2),
            deep=bool(min(z) >= 2),
            line=[a.line for a in h if a.end == e],
        )


def panel(streams, bad, tags):
    counts = Counter()
    rows = [r for k in sorted(tags) for r in examples(k, streams[k], bad, counts)]
    print("coverage", dict(counts))
    return rows
