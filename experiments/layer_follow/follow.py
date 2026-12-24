"""Can a partner's completed change improve a forecast for the next deep excursion?"""

import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np
import rdata

PIN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = (("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b"))
M = 600


class Track(NamedTuple):
    t: np.ndarray
    row: np.ndarray
    z: np.ndarray
    m: np.ndarray

    def prefix(self, i):
        return Track(self.t[: i + 1], self.row[: i + 1], self.z[: i + 1], self.m[:i])


def read(path):
    if sha256(Path(path).read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong input")
    o = rdata.read_rda(path)
    m = o["mtab"].copy()
    m["ok"] = o["fitBool_baseline"]
    tracks = {}
    for tags in PAIRS:
        for tag in tags:
            f = m[m.ind == "sw19_" + tag].sort_values("datetime")
            ok = f.ok.to_numpy(bool, na_value=False)
            utc, z, b = (
                f[["datetime", "depth_first", "BUZZ_pres"]]
                .to_numpy(float, na_value=np.nan)
                .T
            )
            t = np.rint(utc * 10).astype(int)
            assert max(abs(t - utc * 10)) < 1e-4 and np.all(np.diff(t) == M)
            tracks[tag] = Track(
                t,
                f.index.to_numpy(int),
                np.where(ok, z, np.nan),
                np.where(ok & np.isfinite(b), b > 0, np.nan),
            )
    return tracks


class Dive(NamedTuple):
    i: int
    j: int
    layer: float
    motion: float


def starts(a):
    return np.flatnonzero((a.z[:-1] < 100) & (a.z[1:] >= 100)) + 1


def finish(a, i):
    for j in range(i + 1, min(len(a.z), i + 121)):
        if not np.isfinite(a.z[j]) or not np.isfinite(a.m[j - 1]):
            return "gap"
        if a.z[j] < 100:
            mid = (a.z[i : j - 1] + a.z[i + 1 : j]) / 2
            hunt = mid[a.m[i : j - 1] > 0]
            if not len(hunt):
                return "no-mark"
            return Dive(i, j, float(np.median(hunt)), float(np.median(mid)))
    return "censored"


def complete(a):
    return [d for i in starts(a) if isinstance(d := finish(a, i), Dive)]


def changed(p, q, h):
    return min(abs(q - p), abs(q - h)) >= 200 and (q - p) * (q - h) > 0


class Offer(NamedTuple):
    old: Dive
    new: Dive
    own: Dive
    trigger: bool


def clean(t, i, j):
    return np.isfinite(t.z[i : j + 1]).all() and np.isfinite(t.m[i:j]).all()


def issue(b, a, i, cache=None):
    t = b.t[i]
    j = np.searchsorted(a.t, t - M, side="right") - 1
    if j < 0 or t - a.t[j] >= 2 * M:
        return "clock"
    bb, aa = cache if cache is not None else (complete(b), complete(a))
    own = [r for r in bb if r.j < i]
    partner = [r for r in aa if r.j <= j]
    if not own:
        return "own-history"
    if len(partner) < 2:
        return "source-history"
    p, q = partner[-2:]
    h = own[-1]
    if max(t - b.t[h.j], t - a.t[q.j], a.t[q.j] - a.t[p.j]) > 90 * M:
        return "old"
    if not clean(a, p.i, j) or not clean(b, h.i, i):
        return "history-gap"
    return Offer(p, q, h, changed(p.layer, q.layer, h.layer))


def future(a, aa, end):
    start = np.searchsorted(a.t, end, side="right") - 1
    if start < 0:
        return None
    for r in aa:
        if a.t[r.i] > end:
            if a.t[r.i] - end <= 90 * M and clean(a, start, r.i):
                return r.layer
            return None
    return None


class Row(NamedTuple):
    group: str
    receiver: str
    b_id: int
    a_id: int
    t: int
    p: float
    q: float
    h: float
    motion: float
    y: float | str
    late: float | None
    triggered: bool
    first: bool

    @property
    def key(self):
        return self.group, self.receiver, self.b_id, self.a_id

    def errors(self, decoy=False):
        targets = [self.h, self.motion, self.p, self.q]
        if decoy:
            targets.append(self.late)
        return np.abs(self.y - (self.h + np.array(targets)) / 2)


def mean_errors(rows, decoy=False):
    if not rows:
        return np.full(4 + int(decoy), np.nan)
    buckets = defaultdict(list)
    groups = defaultdict(list)
    for r in rows:
        buckets[r.group, r.receiver].append(r.errors(decoy))
    for (g, _), values in buckets.items():
        groups[g].append(np.mean(values, axis=0))
    return np.mean([np.mean(v, axis=0) for v in groups.values()], axis=0)


def collect(group, receiver, b, a):
    counts = Counter()
    out = []
    seen = set()
    bb = complete(b)
    aa = complete(a)
    for i in starts(b):
        k = np.searchsorted(a.t, b.t[i] - M, side="right") - 1
        z = issue(b, a, i, (bb, aa))
        assert z == issue(b.prefix(i), a.prefix(k), i)
        if isinstance(z, str):
            counts[z] += 1
            continue
        p, q, h, on = z
        first = q.i not in seen
        if on:
            seen.add(q.i)
        y = finish(b, i)
        target = y if isinstance(y, str) else y.layer
        late = None if isinstance(y, str) else future(a, aa, b.t[y.j])
        counts[("on-" if on else "off-") + (y if isinstance(y, str) else "score")] += 1
        out.append(
            Row(
                group,
                receiver,
                b.row[i],
                a.row[q.i],
                b.t[i],
                p.layer,
                q.layer,
                h.layer,
                q.motion,
                target,
                late,
                on,
                first,
            )
        )
    assert sum(counts.values()) == len(starts(b))
    return out, counts


def show(label, rows, late=False):
    err = mean_errors(rows, late)
    gains = [r.errors()[0] - r.errors()[3] for r in rows]
    counts = [
        sum(x > 0 for x in gains),
        sum(x == 0 for x in gains),
        sum(x < 0 for x in gains),
        sum(abs(r.q - r.y) <= 100 for r in rows),
        sum((r.y - r.h) * np.sign(r.q - r.p) >= 200 for r in rows),
    ]
    print(label, len(rows), *(f"{m:.3f}" for m in [*err, err[0] - err[3]]), *counts)
    return err


def gain(rows):
    h, _, _, f = mean_errors(rows)
    return h - f


def assess(rows, shifted, focal, pairs=PAIRS):
    name = "241" if focal else "panel"
    by = Counter(r.group for r in rows)
    enough = (
        len(rows) >= 4 and len({r.receiver for r in rows}) == 2
        if focal
        else len(rows) >= 10 and sum(v >= 2 for v in by.values()) >= 3
    )
    h, c, o, f = show(name, rows)
    first = [r for r in rows if r.first]
    show(name + "-first", first)
    other = [r for r in rows if r.late is not None]
    common = show(name + "-future", other, True)
    if focal:
        tests = [gain([r for r in rows if r.receiver == tag]) for tag in PAIRS[0]]
    else:
        tests = []
        for x, _ in pairs:
            cut = [r for r in rows if r.group != x[:3]]
            show("without-" + x[:3], cut)
            tests.append(gain(cut))
    robust = all(z > 0 for z in [*tests, gain(first), *(gain(s) for s in shifted)])
    passes = h - f >= 10 and f < min(c, o) and robust
    future_ok = bool(rows and 2 * len(other) >= len(rows) and common[3] < common[4])
    print(
        name,
        "inconclusive" if not enough else "pass" if passes else "fail",
        "future-condition",
        future_ok,
    )


def panel(tracks, shift, pairs=PAIRS):
    allrows = []
    for x, y in pairs:
        a = tracks[x]
        b = tracks[y]._replace(t=tracks[y].t + 10 * shift)
        for tag, btag, atag in [(x, a, b), (y, b, a)]:
            rows, counts = collect(x[:3], tag, btag, atag)
            if shift == 0:
                print(
                    "receiver",
                    tag,
                    "crossings",
                    sum(counts.values()),
                    *(f"{k}={v}" for k, v in sorted(counts.items())),
                )
                for r in rows:
                    if r.triggered:
                        when = datetime.fromtimestamp(r.t / 10, UTC).strftime(
                            "%m-%d/%H:%M"
                        )
                        print(
                            "trigger",
                            tag,
                            when,
                            r.b_id,
                            r.a_id,
                            *(f"{u:.2f}" for u in [r.p, r.q, r.h, r.motion]),
                            r.y if isinstance(r.y, str) else f"{r.y:.2f}",
                            int(r.first),
                        )
            allrows.extend(rows)
    assert len({r.key for r in allrows}) == len(allrows)
    return allrows


def main(path):
    data = read(path)
    scored = []
    print("trigger: receiver UTC(floor) B-row A-row P Q H motion Y first")
    print("score: n MAE(H C O F [future]) H-F wins ties losses within100 follows200")
    for shift in [0, -20, 20]:
        print("clock shift seconds", shift)
        allrows = panel(data, shift)
        on = [r for r in allrows if r.triggered and not isinstance(r.y, str)]
        off = [r for r in allrows if not r.triggered and not isinstance(r.y, str)]
        for grp in ["241", "panel"]:
            a = [
                r for r in allrows if r.triggered and (grp == "panel" or r.group == grp)
            ]
            b = [r for r in off if grp == "panel" or r.group == grp]
            print(
                grp,
                "issued distinct-Q",
                len(a),
                sum(r.first for r in a),
                "background shifts/total",
                sum(abs(r.y - r.h) >= 200 for r in b),
                len(b),
            )
        for x, y in PAIRS:
            pair = [r for r in on if r.group == x[:3]]
            for tag in [x, y]:
                show(tag, [r for r in pair if r.receiver == tag])
            show(x[:3], pair)
        show("panel", on)
        if shift:
            print("retained", len({r.key for r in on} & {r.key for r in scored[0]}))
        scored.append(on)
    focal = [[r for r in tab if r.group == "241"] for tab in scored]
    assess(focal[0], focal[1:], True)
    assess(scored[0], scored[1:], False)


if __name__ == "__main__":
    main(sys.argv[1])
