"""T-2126, earlier search intervals and the other track's depth. See plan.md."""

import argparse
import hashlib
import math
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import pairwise, product
from pathlib import Path
from statistics import fmean, linear_regression, median

SEC = 1_000_000
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# T-1229, relative to the first tag.
PAIRS = {
    "2010-08-10": ("pm10_222a", "pm10_222b", 960),
    "2010-08-16": ("pm10_228a", "pm10_228b", 6600),
    "2014-04-29": ("sw14_119a", "sw14_119b", 1870.17),
    "2015-03-02": ("sw15_061b", "sw15_061c", 3833.84),
    "2015-03-19": ("sw15_078a", "sw15_078b", 1224.22),
    "2015-03-31": ("sw15_090a", "sw15_090b", 1449.72),
    "2015-04-01": ("sw15_091a", "sw15_091b", 2011.47),
    "2018-05-20": ("sw18_140a", "sw18_140b", 2093.46),
    "2021-08-03": ("sw21_215a", "sw21_215b", 13570.05),
}


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong SHA-256: {path.name}")


@dataclass(frozen=True)
class Opening:
    start: int
    marks: tuple
    gap: float  # microseconds, possibly half-integral
    movement: float


class Track:
    def __init__(self, tag, rows):
        self.tag = tag
        self.t = sorted(rows)
        self.z = rows
        self.starts = [self.t[0]] + [v for u, v in pairwise(self.t) if v - u >= 300 * SEC]
        self.opens = []
        for start in self.starts:
            marks = tuple(self.t[bisect_left(self.t, start) : bisect_right(self.t, start + 180 * SEC)])
            late = [v for v in marks if v > start + 120 * SEC]
            gaps = [(v, v - u) for u, v in pairwise(marks) if 200_000 <= v - u <= 3 * SEC]
            tail = [g for v, g in gaps if v > start + 120 * SEC]
            if len(gaps) < 30 or len(late) < 10 or len(tail) < 10:
                continue
            speed = linear_regression([(v - start) / SEC for v in late], [rows[v] for v in late]).slope
            if speed >= 0.5:
                self.opens.append(Opening(start, marks, median(tail), rows[late[-1]] + 60 * speed))

    def target(self, opening):
        s = opening.start
        i = bisect_right(self.starts, s)
        end = min(s + 1200 * SEC, self.starts[i]) if i < len(self.starts) else s + 1200 * SEC
        bins = defaultdict(list)
        for v in self.t[bisect_left(self.t, s + 600 * SEC) : bisect_left(self.t, end)]:
            bins[(v - s) // (60 * SEC)].append(self.z[v])
        means = [fmean(b) for b in bins.values() if len(b) >= 10]
        return median(means) if len(means) >= 8 else None


def read(path, extra_tags=()):
    verify(path, SHA)
    tables = {f'"{tag}"'.encode(): {} for x, y, _ in PAIRS.values() for tag in (x, y)}
    tables.update({f'"{tag}"'.encode(): {} for tag in extra_tags})
    invalid, repeats = Counter(), Counter()
    with path.open("rb") as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            if tag not in tables:
                continue
            if b"NA" in (t, z) or not all(map(math.isfinite, (float(t), float(z)))):
                invalid[tag] += 1
                continue
            u = round(Decimal(t.decode()) * SEC)
            if u in tables[tag]:
                repeats[tag] += 1
            else:
                tables[tag][u] = float(z)
    tracks = {}
    print("tag valid_unique invalid repeats episodes openings first_s last_s")
    for key, rows in tables.items():
        tag = key[1:-1].decode()
        tr = tracks[tag] = Track(tag, rows)
        print(
            tag,
            len(rows),
            invalid[key],
            repeats[key],
            len(tr.starts),
            len(tr.opens),
            tr.t[0] // SEC,
            tr.t[-1] // SEC,
        )
    return tracks


def copy_seen(op, other, shift, deadline):
    """A five-click match on the other clock. End of both sequences must be observable."""
    t = other.t
    for i, start in enumerate(op.marks[:-4]):
        lo = bisect_left(t, start + shift - 2_500_000)
        hi = min(len(t) - 4, bisect_right(t, start + shift + 2_500_000))
        for j in range(lo, hi):
            if t[j + 4] <= deadline and all(
                abs(t[j + k + 1] - t[j + k] - (op.marks[i + k + 1] - op.marks[i + k])) <= 2000 for k in range(4)
            ):
                return True
    return False


@dataclass(frozen=True)
class Forecast:
    day: str
    a: str
    b: str
    i: int  # index on A
    j: int  # index on B
    lag: int
    last: float
    own: float
    base: float
    cue: float
    history: int | None  # index of last usable depth on A

    @property
    def prediction(self):
        return self.base + 50 * self.cue


def issue(day, a, b, j, offset, admit=False):
    """offset maps A times to B. No later B target or future control is read here."""
    y = b.opens[j]
    now = y.start + 180 * SEC
    if j == 0:
        return "first_B"
    i = next(
        (
            k
            for k in reversed(range(len(a.opens)))
            if 120 * SEC <= y.start - a.opens[k].start - offset <= 3600 * SEC
        ),
        None,
    )
    if i is None:
        return "no_A"
    if i == 0:
        return "first_A"
    x, p, q = a.opens[i], a.opens[i - 1], b.opens[j - 1]
    if not admit and (
        any(copy_seen(op, b, offset, now) for op in (x, p))
        or any(copy_seen(op, a, -offset, now - offset) for op in (y, q))
    ):
        return "copy"
    if q.start + 1200 * SEC > now or (last := b.target(q)) is None:
        return "no_B_history"
    history, layer = None, last
    for k in range(i, -1, -1):
        if a.opens[k].start + offset + 1200 * SEC <= now - 120 * SEC:
            z = a.target(a.opens[k])
            if z is not None:
                history, layer = k, z
                break
    own = last + 0.25 * (y.movement - q.movement) + 100 * (y.gap - q.gap) / SEC
    base = own + 0.25 * (layer - last) + 0.125 * (x.movement - p.movement)
    return Forecast(
        day, a.tag, b.tag, i, j, y.start - x.start - offset, last, own, base, (x.gap - p.gap) / SEC, history
    )


def forecasts(tracks, stress=0, admit=False):
    result = {}
    for day, (x, y, delta) in PAIRS.items():
        shift = round(SEC * delta) + stress * SEC * (60 if day.startswith("2010") else 15)
        for a, b, offset in ((x, y, -shift), (y, x, shift)):
            for j in range(len(tracks[b].opens)):
                result[b, j] = issue(day, tracks[a], tracks[b], j, offset, admit)
    print(
        "screen",
        stress,
        "admit" if admit else "clean",
        dict(Counter("issued" if isinstance(v, Forecast) else v for v in result.values())),
    )
    return result


@dataclass(frozen=True)
class Trial:
    f: Forecast
    y: float

    def error(self, guess):
        return abs(self.y - guess)

    @property
    def gain(self):
        return self.error(self.f.base) - self.error(self.f.prediction)


def by_day(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row.f.day].append(row)
    return groups


def avg(rows, field):
    return fmean(fmean(field(r) for r in group) for group in by_day(rows).values())


def flips(gains):
    return fmean(
        fmean(g * s for g, s in zip(gains, signs)) >= fmean(gains) - 1e-9
        for signs in product([-1, 1], repeat=len(gains))
    )


def summary(label, rows):
    if not rows:
        print(label, "no rows")
        return
    errors = [
        avg(rows, lambda r, key=key: r.error(getattr(r.f, key))) for key in ("last", "own", "base", "prediction")
    ]
    gains = [fmean(r.gain for r in group) for group in by_day(rows).values()]
    wins = sum(r.gain > 1e-9 for r in rows)
    losses = sum(r.gain < -1e-9 for r in rows)
    print(
        label,
        len(rows),
        len(gains),
        wins,
        len(rows) - wins - losses,
        losses,
        *(f"{e:.6f}" for e in errors),
        f"{fmean(gains):+.6f}",
    )
    return errors, gains


def score(tracks, issued, label, cases=False):
    rows = []
    missing = Counter()
    for f in issued.values():
        if isinstance(f, str):
            continue
        y = tracks[f.b].target(tracks[f.b].opens[f.j])
        if cases:
            print(
                "case",
                f.day,
                f.b,
                f.j + 1,
                f.a,
                f.i + 1,
                f.lag / SEC,
                f.cue,
                f.base,
                f.prediction,
                y,
                Trial(f, y).gain if y is not None else "missing",
            )
        rows.append(Trial(f, y))
        if y is None:
            missing["+" if f.cue > 0 else "-" if f.cue < 0 else "0"] += 1
    print("missing by sign", dict(missing), "A depth fallback", sum(r.f.history is None for r in rows))
    if rows:
        print(
            "gain range with missing",
            *(
                round(avg(rows, lambda r, sign=sign: sign * abs(50 * r.f.cue) if r.y is None else r.gain), 6)
                for sign in (-1, 1)
            ),
        )
    scored = [r for r in rows if r.y is not None]
    summary(label, scored)
    return scored


def controls(rows, tracks):
    old, future, before = [], [], []
    for r in rows:
        f = r.f
        a, b = tracks[f.a].opens, tracks[f.b].opens
        if f.i >= 2:
            old.append((r, (a[f.i - 1].gap - a[f.i - 2].gap) / SEC))
        for k in range(f.i + 1, len(a)):
            if a[k].start > a[f.i].start + f.lag + 180 * SEC:
                future.append((r, (a[k].gap - a[k - 1].gap) / SEC))
                break
        if f.j >= 2 and b[f.j - 1].start + 1200 * SEC < b[f.j].start - f.lag:
            z = tracks[f.b].target(b[f.j - 2])
            if z is not None:
                before.append(Trial(replace(f, base=z), f.last))
    for label, pairs in (("previous", old), ("future", future)):
        common = [r for r, _ in pairs]
        rival = [Trial(replace(r.f, cue=cue), r.y) for r, cue in pairs]
        if common:
            print(
                label,
                "cases dates F actual rival",
                len(common),
                len(by_day(common)),
                *(
                    round(avg(group, lambda r, field=field: r.error(getattr(r.f, field))), 6)
                    for group, field in [(common, "base"), (common, "prediction"), (rival, "prediction")]
                ),
            )
            if label == "previous":
                diffs = [
                    fmean(r.gain for r in g) - fmean(r.gain for r in h)
                    for g, h in zip(by_day(common).values(), by_day(rival).values())
                ]
                print(
                    "actual gain over previous by date", dict(zip(by_day(common), (round(x, 6) for x in diffs)))
                )
    if before:
        print(
            "pre-cue cases dates repeat update",
            len(before),
            len(by_day(before)),
            *(round(avg(before, lambda r, k=k: r.error(getattr(r.f, k))), 6) for k in ("base", "prediction")),
        )


def hindsight(rows):
    """Upper bounds on in-sample gain. L1 optima occur at residuals or zero."""
    days = by_day(rows)
    points = sorted(
        (r.f.cue, r.y - r.f.base, 1 / (len(group) * len(days))) for group in days.values() for r in group
    )
    slopes = {0.0} | {y / x for x, y, _ in points if x * y > 0}
    err, slope = min((math.fsum(w * abs(y - c * x) for x, y, w in points), c) for c in slopes)
    # Dynamic program: cost of ending at each allowed correction, in sorted cue order.
    levels = sorted({0.0} | {y for _, y, _ in points})
    costs = [0.0] * len(levels)
    for x in sorted({x for x, _, _ in points}):
        least = math.inf
        group = [(y, w) for u, y, w in points if u == x]
        for k, c in enumerate(levels):
            least = min(least, costs[k])
            valid = c == 0 or x * c > 0
            costs[k] = least + math.fsum(w * abs(y - c) for y, w in group) if valid else math.inf
    return slope, err, min(costs)


def pressure(folder, tracks, issued, extend=False):
    import numpy as np
    from scipy.io import loadmat

    manifest = Path(__file__).parents[1] / "same-depth" / "inputs.sha256"
    series = {}
    for line in manifest.read_text().splitlines():
        sha, name = line.split()
        tag = Path(name).name[:9]
        if tag not in tracks or (not extend and tag.startswith("sw15_078")):
            continue
        path = folder / Path(name).name
        verify(path, sha)
        data = loadmat(path, variable_names=["fs", "p"])
        if data["fs"].item() != 10:
            raise ValueError(tag)
        p = data["p"].ravel().astype(float)
        t = np.arange(len(p)) * 100_000
        if tag == "sw15_091a":
            t[t > 6432 * SEC] += 11_230_000
        series[tag] = t, p
    if len(series) != (10 if extend else 8):
        raise ValueError("unexpected pressure file count")
    sampled, common, extra = [], [], []
    outside = Counter()
    absent = 0
    for f in issued.values():
        if isinstance(f, str) or f.b not in series:
            continue
        t, p = series[f.b]
        tr = tracks[f.b]
        op = tr.opens[f.j]
        if extend:
            for name, when in [
                ("first", tr.opens[0].start),
                ("previous", tr.opens[f.j - 1].start),
                ("final", op.start + 1200 * SEC - 100_000),
            ]:
                if not t[0] <= when <= t[-1]:
                    outside[name] += 1
        edges = t.searchsorted(op.start + np.arange(10, 21) * 60 * SEC)
        bins = [p[i:j][np.isfinite(p[i:j])] for i, j in pairwise(edges)]
        if min(map(len, bins)) < 590:
            absent += 1
            continue
        direct = Trial(f, median([float(v.mean()) for v in bins]))
        y = tr.target(op)
        if y is None:
            extra.append(direct)
        else:
            sampled.append(Trial(f, y))
            common.append(direct)
    print("pressure missing", absent, "additional outcomes", len(extra))
    if extend:
        print("B outside pressure extent", dict(outside))
        for day, group in by_day(common).items():
            summary("pressure " + day, group)
    summary("clicks-common", sampled)
    summary("pressure-common", common)
    summary("pressure-all", common + extra)
    if common:
        print(
            "target |difference| median max",
            *[round(fn(abs(x.y - y.y) for x, y in zip(sampled, common)), 6) for fn in (median, max)],
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks", type=Path)
    parser.add_argument("--pressure", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    tracks = read(args.clicks)
    issued = forecasts(tracks)
    print("case day B opening A opening lag_s cue_s F updated Y gain (local only)")
    print("summary n dates wins ties misses repeat B_only F updated gain_m")
    rows = score(tracks, issued, "overall", args.cases)
    gains = {}
    for d, group in by_day(rows).items():
        _, g = summary(d, group)
        gains[d] = g[0]
    print("date deletion gains", {d: round(fmean(g for day, g in gains.items() if day != d), 6) for d in gains})
    blocks = defaultdict(list)
    for d, g in gains.items():
        blocks[{"2015-04-01": "2014-04-29", "2015-03-31": "2015-03-19"}.get(d, d)].append(g)
    print(
        "sign tails dates and linked dates", flips(list(gains.values())), flips(list(map(fmean, blocks.values())))
    )
    summary("short", [r for r in rows if r.f.lag <= 1200 * SEC])
    summary("long", [r for r in rows if r.f.lag > 1200 * SEC])
    summary("no 2010", [r for r in rows if not r.f.day.startswith("2010")])
    controls(rows, tracks)
    print("hindsight slope error monotone_error", *hindsight(rows))
    for stress in [-1, 1]:
        other = forecasts(tracks, stress)
        a = {k for k, f in issued.items() if isinstance(f, Forecast)}
        b = {k for k, f in other.items() if isinstance(f, Forecast)}
        print(
            "lost gained changed-A changed-history",
            len(a - b),
            len(b - a),
            sum(issued[k].i != other[k].i for k in a & b),
            sum(issued[k].history != other[k].history for k in a & b),
        )
        score(tracks, other, f"clock {stress:+d}")
    score(tracks, forecasts(tracks, admit=True), "allow copies")
    if args.pressure:
        pressure(args.pressure, tracks, issued)


if __name__ == "__main__":
    main()
