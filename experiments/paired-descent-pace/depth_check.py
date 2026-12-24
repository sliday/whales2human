"""T-2126, post-score audit of the hunting depth adjustment. See depth-audit.md."""

import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from statistics import fmean, median

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import movement as m
import score as s

U = s.SEC


def benefit(row):
    p, y, _ = row
    return abs(p.own - y) - abs(p.h - y)


def compare(label, rows):
    if not rows:
        print(label, 0)
        return
    group = m.by_day(rows)
    costs = [m.mean(rows, lambda r, k=k: abs(getattr(r[0], k) - r[1])) for k in ("own", "h", "full")]
    print(label, len(rows), len(group), *(round(x, 6) for x in costs), round(m.mean(rows, benefit), 6))


def alternatives(p, tracks, *, before_cue=False):
    # B's start on A's clock. Midpoint differences equal start differences.
    all_values = []
    for f in p.legs:
        a = tracks[f.a]
        if f.history is None:
            return None, None, None
        at = a.opens[f.i].start + f.lag
        # The original comparison withholds the hunt supplying H, even when that predates the cue.
        stop = f.i if before_cue else f.history
        before = [(x.start, a.target(x)) for x in a.opens[:stop] if x.start + 1140 * U <= at]
        after = [(x.start, a.target(x)) for x in a.opens if x.start > at + 1200 * U]
        lo, old = next(((t, y) for t, y in reversed(before) if y is not None), (None, None))
        hi, future = next(((t, y) for t, y in after if y is not None), (None, None))
        smooth = None if old is None or future is None else old + (future - old) * (at - lo) / (hi - lo)
        all_values.append((old, future, smooth))
    return tuple(None if None in col else p.own + (fmean(col) - p.prior) / 4 for col in zip(*all_values))


def drift(tracks, rows):
    blocks = defaultdict(list)
    for p, y, _ in rows:
        old, future, smooth = alternatives(p, tracks)
        alternate = alternatives(p, tracks, before_cue=True)[0]
        for label, rival in [("earlier", old), ("before cue", alternate), ("later", future), ("smooth", smooth)]:
            if rival is not None:
                blocks[label].append((p, y, rival))
        if future is None:
            blocks["no later comparison"].append((p, y, p.own))
        if smooth is not None and p.depth * (smooth - p.own) < 0:
            blocks["smooth conflict"].append((p, y, smooth))
    print("depth comparisons, n dates H rival")
    for label, group in blocks.items():
        print(
            label,
            len(group),
            len(m.by_day(group)),
            round(m.mean(group, lambda r: abs(r[0].h - r[1])), 6),
            round(m.mean(group, lambda r: abs(r[2] - r[1])), 6),
        )


def supporting(a, b):
    """Reconstruct T-1284's densest lag interval. Return starts of the supporting patterns."""
    from scipy.spatial import cKDTree

    def patterns(track):
        gaps = np.lib.stride_tricks.sliding_window_view(np.diff(track.t), 5)
        indices = np.flatnonzero(
            (gaps.min(axis=1) > 150000) & (gaps.max(axis=1) < 3000000) & (np.ptp(gaps, axis=1) > 20000)
        )
        return indices, cKDTree(gaps[indices])

    left, x = patterns(a)
    right, y = patterns(b)
    pairs = x.query_ball_tree(y, 1500, p=np.inf)
    candidates = sorted((a.t[i] - b.t[right[j]], i, right[j]) for i, choices in zip(left, pairs) for j in choices)
    delays = [d for d, _, _ in candidates]
    sizes = [bisect_right(delays, d + 1500000) - k for k, d in enumerate(delays)]
    start = sizes.index(max(sizes))
    return [(i, j) for _, i, j in candidates[start : start + max(sizes)]]


def check_train(a, b, f, starts):
    pairs = {(i + k, j + k) for i, j in starts for k in range(6)}
    shift = b.opens[f.j].start - f.lag - a.opens[f.i].start
    lag = [(b.t[j] - a.t[i] - shift) / U for i, j in sorted(pairs)]
    travel = [abs(a.z[a.t[i]] - b.z[b.t[j]]) / 1600 for i, j in sorted(pairs)]
    print(
        "history hit",
        f.day,
        f.a,
        f.history + 1,
        "B",
        f.b,
        f.j + 1,
        "starts and marks",
        len(starts),
        len(pairs),
        "B before opening",
        min(b.t[j] for _, j in pairs) < b.opens[f.j].start,
    )
    print(
        "lag range, deficits A to B and B to A, ms",
        *(
            round(v * 1000, 3)
            for v in (
                min(lag),
                max(lag),
                *(max(0, max(t - d * sign for t, d in zip(travel, lag))) for sign in [1, -1]),
            )
        ),
    )
    if f.day == "2003-09-10":
        chosen = supporting(a, b) if f.a < f.b else [(j, i) for i, j in supporting(b, a)]
        remaining = sum(not any(abs(i - x) < 6 or abs(j - y) < 6 for x, y in starts) for i, j in chosen)
        print("clock starts, identical, left without overlap", len(chosen), len(set(chosen) & starts), remaining)


def runs(tracks, decisions, rows):
    hits = defaultdict(set)
    counts = Counter()
    usable = 0
    for f in decisions.values():
        if isinstance(f, str) or f.history is None:
            continue
        usable += 1
        a = tracks[f.a]
        start = a.opens[f.history].start
        i = bisect_right(a.starts, start)
        end = start + 1200 * U
        if i < len(a.starts):
            end = min(end, a.starts[i])
        marks = a.t[bisect_left(a.t, start + 600 * U) : bisect_left(a.t, end)]
        for delta in [0, -60, 60]:
            starts = m.matches(a, tracks[f.b], f, delta, marks, indices=True)
            if starts:
                if delta == 0:
                    check_train(a, tracks[f.b], f, starts)
                hits[delta].add((f.b, f.j))
                counts[delta] += 1
    print(
        "history directions",
        usable,
        "matches (directions, targets) at 0 -60 +60",
        [(counts[k], len(hits[k])) for k in (0, -60, 60)],
    )
    compare("exclude history matches", [r for r in rows if (r[0].b, r[0].j) not in hits[0]])


def pressure_files(tracks, folder):
    data = {}
    for manifest in ("same-depth/inputs.sha256", "overlap-turn.sha256"):
        for line in (Path(__file__).parents[1] / manifest).read_text().splitlines():
            sha, name = line.split()
            tag = Path(name).name[:9]
            if tag not in tracks or tag in data or not name.endswith("prh10.mat"):
                continue
            path = folder / Path(name).name
            s.verify(path, sha)
            values = loadmat(path, variable_names=["fs", "p"])
            if values["fs"].item() != 10:
                raise ValueError(tag)
            pressure = values["p"].astype(float).ravel()
            t = np.arange(len(pressure)) * 100000
            if tag == "sw15_091a":
                t[t > 6432 * U] += 11230000
            data[tag] = t, pressure
    if len(data) != 15:
        raise ValueError("Expected 15 pressure files")
    return data


def pressure(tracks, all_rows, sensors):
    common, alternative, extra = [], [], []
    reason = Counter()
    for row in all_rows:
        p, y, _ = row
        if p.b not in sensors:
            reason["no_file"] += 1
            continue
        if any(min(m.margin(tracks, f), default=31) <= 30 for f in p.legs):
            reason["release"] += 1
            continue
        t, depth = sensors[p.b]
        start = tracks[p.b].opens[p.j].start
        slices = np.searchsorted(t, start + np.arange(10, 21) * 60 * U)
        bins = [depth[lo:hi][np.isfinite(depth[lo:hi])] for lo, hi in pairwise(slices)]
        if min(map(len, bins)) < 590:
            reason["short"] += 1
            continue
        target = median([float(v.mean()) for v in bins])
        if y is None:
            extra.append((p, target, None))
        else:
            common.append(row)
            alternative.append((p, target, None))
    print("pressure exclusions", dict(reason), "additional targets", len(extra))
    if common:
        print(
            "target mean absolute difference",
            round(fmean(abs(a[1] - b[1]) for a, b in zip(common, alternative)), 6),
        )
    compare("pressure at clicks", common)
    compare("pressure", alternative)
    compare("pressure including extra", alternative + extra)


def audit(tracks, group, sensors):
    decisions = m.screen(tracks, group)
    all_rows = m.evaluate(tracks, m.combine(tracks, decisions))
    rows = [r for r in all_rows if r[1] is not None]
    print("n dates O H F O-minus-H")
    compare("overall", rows)
    print(
        "limits",
        *(
            round(m.mean(all_rows, lambda r, k=k: benefit(r) if r[1] is not None else k * abs(r[0].depth)), 6)
            for k in (-1, 1)
        ),
    )
    gains = {d: fmean(map(benefit, g)) for d, g in m.by_day(rows).items()}
    print("depth gains by date", {d: round(x, 6) for d, x in gains.items()})
    linked = defaultdict(list)
    for d, x in gains.items():
        linked[m.LINKS.get(d, d)].append(x)
    deleted = [fmean(v for k, v in gains.items() if k != d) for d in gains]
    print(
        "equal-case, min/max deleting, date/linked tails",
        *(
            round(x, 6)
            for x in (
                fmean(map(benefit, rows)),
                min(deleted),
                max(deleted),
                s.flips(list(gains.values())),
                s.flips(list(map(fmean, linked.values()))),
            )
        ),
    )
    print("wins ties losses", dict(Counter(m.signs(benefit(r)) for r in rows)))
    nominal = [r for r in rows if r[0].day.startswith("2010") or (group == m.NEW and r[0].day != "2003-09-10")]
    compare("no shared clock", nominal)

    def assignment(p):
        return p.b, p.j, tuple((f.a, f.i, f.history) for f in p.legs)

    unchanged = {assignment(p) for p, _, _ in rows}
    for stress in [-1, 1, "admit"] if group == m.OLD else [-1, 1, "ward", "admit"]:
        batch = m.screen(tracks, group, admit=True) if stress == "admit" else m.screen(tracks, group, stress)
        pred = m.combine(tracks, batch)
        if stress in (-1, 1):
            unchanged.intersection_update(map(assignment, pred.values()))
            vetoes = Counter(b for (b, _, _), f in batch.items() if f == "copy")
            print("clock", stress, "copy vetoes by B tag", dict(vetoes))
        compare(stress, [r for r in m.evaluate(tracks, pred) if r[1] is not None])
    print("of these, stable at both shifts", sum(assignment(p) in unchanged for p, _, _ in nominal))
    compare("all clocks, unchanged", [r for r in rows if assignment(r[0]) in unchanged])
    drift(tracks, rows)
    runs(tracks, decisions, rows)
    pressure(tracks, all_rows, sensors)


if __name__ == "__main__":
    tracks = m.read(Path(sys.argv[1]))
    sensors = pressure_files(tracks, Path(sys.argv[2]))
    for group in (m.OLD, m.NEW):
        audit(tracks, group, sensors)
