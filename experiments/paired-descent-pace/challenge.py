"""Post-score challenges, not a new evaluation set. See challenge.md."""

import sys
from bisect import bisect_left
from collections import Counter
from dataclasses import replace
from math import fsum
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s


def curve(train):
    """Weighted isotonic L1 corrections. Solve outwards from zero on each side."""
    fit = {0.0: 0.0}
    days = s.by_day(train)
    for sign in (1, -1):
        points = [
            (sign * r.f.cue, sign * (r.y - r.f.base), 1 / (len(days) * len(group)))
            for group in days.values()
            for r in group
            if sign * r.f.cue > 0
        ]
        levels = sorted({0.0} | {z for _, z, _ in points if z > 0})
        keys = sorted({x for x, _, _ in points})
        # Pair each cost with its corrections in reverse order to break ties.
        states = [(0.0, ()) for _ in levels]
        for x in keys:
            least = states[0]
            group = [(z, w) for u, z, w in points if x == u]
            for k, c in enumerate(levels):
                least = min(least, states[k])
                cost = fsum(w * abs(z - c) for z, w in group)
                states[k] = (least[0] + cost, (c,) + least[1])
        for x, value in zip(reversed(keys), min(states)[1]):
            fit[sign * x] = sign * value

    def predict(x):
        keys = sorted(fit)
        i = bisect_left(keys, x)
        if not 0 < i < len(keys):
            return fit[keys[-1 if i else 0]]
        lo, hi = keys[i - 1 : i + 1]
        return fit[lo] + (fit[hi] - fit[lo]) * (x - lo) / (hi - lo)

    return predict


def withhold(rows):
    def region(d):
        return "Azores" if d[:4] in ("2010", "2021") else "Dominica"

    def block(d):
        return {"2015-04-01": "2014-04-29", "2015-03-31": "2015-03-19"}.get(d, d)

    for split in (block, region):
        line, curve_rows = [], []
        for key in sorted({split(r.f.day) for r in rows}):
            train = [r for r in rows if split(r.f.day) != key]
            slope, _, best = s.hindsight(train)
            fit = curve(train)
            assert abs(s.avg(train, lambda r, fit=fit: r.error(r.f.base + fit(r.f.cue))) - best) < 1e-8
            for r in rows:
                if split(r.f.day) == key:
                    line.append(replace(r, f=replace(r.f, cue=slope * r.f.cue / 50)))
                    curve_rows.append(replace(r, f=replace(r.f, cue=fit(r.f.cue) / 50)))
        s.summary(split.__name__ + " line", line)
        s.summary(split.__name__ + " curve", curve_rows)
        for d, group in s.by_day(curve_rows).items():
            print(split.__name__, d, "curve gain", round(fmean(r.gain for r in group), 6))


def inspect(tracks, issued):
    print("date episodes openings candidates copy flags (A, prior A, B, prior B) scored unique-A")
    for day, (x, y, delta) in s.PAIRS.items():
        flags = Counter()
        count, sources = 0, set()
        for f in issued.values():
            if isinstance(f, str) or f.day != day:
                continue
            count += 1
            a, b = tracks[f.a], tracks[f.b]
            offset = round(delta * s.SEC) * (1 if f.a == y else -1)
            cut = b.opens[f.j].start + 180 * s.SEC
            for k in [0, 1]:
                if s.copy_seen(a.opens[f.i - k], b, offset, cut):
                    flags["a" + str(k)] += 1
                if s.copy_seen(b.opens[f.j - k], a, -offset, cut - offset):
                    flags["b" + str(k)] += 1
            if isinstance(s.issue(day, a, b, f.j, offset), s.Forecast):
                sources.add((f.a, f.i))
                flags["kept"] += 1
        print(
            day,
            sum(len(tracks[t].starts) for t in [x, y]),
            sum(len(tracks[t].opens) for t in [x, y]),
            count,
            count - flags["kept"],
            [flags[k] for k in ["a0", "a1", "b0", "b1"]],
            flags["kept"],
            len(sources),
        )


def release_check(tracks, batch):
    # T-1953 tag-off audit, seconds on S06 pressure. Convert 091a to click time.
    ends = {
        "sw14_119a": 33440,
        "sw14_119b": 31580,
        "sw15_061b": 26800,
        "sw15_061c": 21860,
        "sw15_078a": 35570,
        "sw15_090b": 32480,
        "sw15_091a": 31520 + 11.23,
        "sw15_091b": 29540,
    }
    support = Counter()
    margins = []
    kept = batch.copy()
    for f in batch.values():
        if isinstance(f, str):
            continue
        a, b = tracks[f.a].opens, tracks[f.b].opens
        last_a = a[f.i].start / s.SEC + 180
        if f.history is not None:
            last_a = max(last_a, a[f.history].start / s.SEC + 1200)
        limits = {f.a: last_a, f.b: b[f.j].start / s.SEC + 1200}
        known = [ends[tag] - t for tag, t in limits.items() if tag in ends]
        support[len(known)] += 1
        if known:
            margins.append(min(known))
            if min(known) <= 30:
                print(
                    "release concern",
                    f.b,
                    f.j + 1,
                    [tag for tag in limits if tag in ends and ends[tag] - limits[tag] <= 30],
                )
                del kept[f.b, f.j]
    print(
        "release estimates per case",
        dict(support),
        "minimum margin s",
        round(min(margins), 2),
        "at cut / within 30 s",
        sum(x <= 0 for x in margins),
        sum(x <= 30 for x in margins),
    )
    return kept


def main():
    tracks = s.read(Path(sys.argv[1]))
    primary = s.forecasts(tracks)
    full = s.forecasts(tracks, admit=True)
    inspect(tracks, full)
    rows = s.score(tracks, primary, "original")
    print(
        "delta sign, baseline underestimates, update helps",
        dict(
            Counter(
                ("+" if r.f.cue > 0 else "-" if r.f.cue < 0 else "0", r.y > r.f.base, r.gain > 0) for r in rows
            )
        ),
    )
    withhold(rows)
    short = [r for r in rows if r.f.lag <= 1200 * s.SEC]
    for day, day_rows in s.by_day(short).items():
        s.summary("short " + day, day_rows)
    s.controls(short, tracks)
    print("short pooled gain", fmean(r.gain for r in short))
    print(
        "short date deletions",
        {day: round(s.avg([r for r in short if r.f.day != day], lambda r: r.gain), 6) for day in s.by_day(short)},
    )

    available = [r for r in rows if r.f.i == r.f.history]
    s.summary("latest Y available", available)
    s.summary("latest Y unavailable", [r for r in rows if r.f.i != r.f.history])
    past = []
    for r in available:
        a = tracks[r.f.a]
        current = a.target(a.opens[r.f.i])
        earlier = [a.target(op) for op in a.opens[: r.f.i]]
        prior = next((y for y in reversed(earlier) if y is not None), r.f.last)
        past.append(replace(r, f=replace(r.f, base=r.f.base + (prior - current) / 4)))
    s.summary("current Y replaced", past)
    alt = [s.forecasts(tracks, stress=k) for k in (-1, 1)]
    stable = [
        r
        for r in rows
        if all(
            isinstance(f, s.Forecast) and (f.i, f.history) == (r.f.i, r.f.history)
            for f in [m[r.f.b, r.f.j] for m in alt]
        )
    ]
    s.summary("stable clocks", stable)
    for stress, batch in zip((-1, 1), alt):
        s.score(tracks, release_check(tracks, batch), f"clock {stress:+d} minus release concerns")
    for batch in (primary, full):
        kept = release_check(tracks, batch)
        s.pressure(Path(sys.argv[2]), tracks, batch, extend=True)
        if len(kept) < len(batch):
            s.score(tracks, kept, "allow copies minus release concerns")
            s.pressure(Path(sys.argv[2]), tracks, kept, extend=True)


if __name__ == "__main__":
    main()
