"""Archive cross-check: differently implemented UTC join, scores and median audit."""

import sys
from collections import Counter
from datetime import datetime
from hashlib import sha256
from math import fsum, isclose, isfinite, nan
from pathlib import Path
from statistics import median
from typing import NamedTuple

import pandas as pd
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import earlier
import follow


class Episode(NamedTuple):
    start: int
    end: int
    layer: float
    motion: float
    marked: list


def near(samples, depth):
    return sum(abs(z - depth) <= 100 for z in samples)


def episodes(grid):
    """Scan the scalar UTC stream once; keep broken and unfinished starts too."""
    out = {}
    start = None
    last_z, last_flag = nan, None
    for t, (_, z, mark) in sorted(grid.items()):
        if last_z < 100 <= z:
            start, depths, marked = t, [], []
            out[start] = "censored"
        elif start is not None:
            if not isfinite(z) or last_flag is None:
                out[start] = "gap"
                start = None
            elif z < 100:
                out[start] = (
                    Episode(start, t, median(marked), median(depths), marked)
                    if marked
                    else "no-mark"
                )
                start = None
            elif t - start == 72000:
                start = None
            else:
                depths.append((last_z + z) / 2)
                if last_flag:
                    marked.append(depths[-1])
        last_z, last_flag = z, mark
    return out


def scalar_input(path, recent, pairs):
    pin = (
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
        if recent
        else "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
    )
    assert sha256(path.read_bytes()).hexdigest() == pin
    obj = rdata.read_rda(path)
    frame = obj["mtab"]
    if recent:
        cols = ["ind", "datetime", "depth_first", "BUZZ_pres"]
        ok = obj["fitBool_baseline"]
    else:
        cols = ["Tag_ID", "Start_UTC", "depth_first", "nBUZZ"]
        ok = frame.Session.eq("Baseline")
    stop = {"182": "2017-07-01T22:18Z", "186": "2017-07-06T04:12Z"}
    names = {
        ("sw19_" if recent else "sw05_" if tag.startswith("199") else "sw17_")
        + tag: tag
        for pair in pairs
        for tag in pair
    }
    grids = {tag: {} for tag in names.values()}
    for (idx, name, time, z, mark), use in zip(
        frame[cols].itertuples(name=None), ok, strict=True
    ):
        if name not in names:
            continue
        tag = names[name]
        t = round(10 * time)
        assert abs(t - 10 * time) < 0.0001 and t not in grids[tag]
        if (
            tag[:3] in stop
            and time + 60 > datetime.fromisoformat(stop[tag[:3]]).timestamp()
        ):
            use = False
        good = not pd.isna(use) and use
        depth = float(z) if good and pd.notna(z) else nan
        flag = bool(mark > 0) if good and pd.notna(mark) and isfinite(mark) else None
        grids[tag][t] = (int(idx), depth, flag)
    for grid in grids.values():
        assert sorted(grid) == list(range(min(grid), max(grid) + 1, 600))
        assert len({x[0] for x in grid.values()}) == len(grid)
    return grids


def intact(grid, lo, hi):
    return all(
        isfinite(grid[t][1]) and (t == hi or grid[t][2] is not None)
        for t in range(lo, hi + 1, 600)
    )


def illustrative(tag, q, y):
    m = q.marked
    order = sorted(m)
    lo, hi = order[(len(m) - 1) // 2], order[len(m) // 2]
    print(
        tag,
        "A marked",
        len(m),
        "near Q",
        near(m, q.layer),
        "near Y",
        near(m, y.layer),
        "B near Y",
        near(y.marked, y.layer),
        "/",
        len(y.marked),
        "min max first last central pair",
        *(f"{z:.2f}" for z in (min(m), max(m), m[0], m[-1], lo, hi)),
    )


def reference(group, tag, b, a, illustrate):
    # Expand A's boundary times into all B issue times in its eligibility interval.
    be, ae = episodes(b), episodes(a)
    aligned = {t: u for u in a for t in be if 600 <= t - u < 1200}
    bdone = [e for e in be.values() if isinstance(e, Episode)]
    adone = [e for e in ae.values() if isinstance(e, Episode)]
    counts, seen, rows = Counter(), set(), []
    for t, outcome in be.items():
        if t not in aligned:
            counts["clock"] += 1
            continue
        u = aligned[t]
        own = [e for e in bdone if e.end < t]
        prior = [e for e in adone if e.end <= u]
        if not own or len(prior) < 2:
            counts["source-history" if own else "own-history"] += 1
            continue
        h, q, p = own[-1], prior[-1], prior[-2]
        if min(h.end, q.end) < t - 54000 or p.end < q.end - 54000:
            counts["old"] += 1
            continue
        if not intact(b, h.start, t) or not intact(a, p.start, u):
            counts["history-gap"] += 1
            continue
        on = (
            q.layer >= max(h.layer, p.layer) + 200
            or q.layer <= min(h.layer, p.layer) - 200
        )
        first = q.start not in seen
        if on:
            seen.add(q.start)
        late = None
        if isinstance(outcome, Episode):
            y = outcome.layer
            if on and illustrate:
                illustrative(tag, q, outcome)
            end = outcome.end
            next_a = next((e for e in adone if end < e.start <= end + 54000), None)
            if next_a:
                anchor = next((v for v in a if 0 <= end - v < 600), None)
                if anchor is not None and intact(a, anchor, next_a.start):
                    late = next_a.layer
        else:
            y = outcome
        counts[("on-" if on else "off-") + (y if isinstance(y, str) else "score")] += 1
        rows.append(
            (
                group,
                tag,
                b[t][0],
                a[q.start][0],
                t,
                p.layer,
                q.layer,
                h.layer,
                q.motion,
                y,
                late,
                on,
                first,
            )
        )
    assert sum(counts.values()) == len(be)
    return rows, counts


def score_check(rows, future=False):
    if not rows:
        assert all(pd.isna(x) for x in follow.mean_errors(rows, future))
        return
    sizes = Counter((r.group, r.receiver) for r in rows)
    tags = Counter(group for group, _ in sizes)
    weights = [
        1 / (len(tags) * tags[r.group] * sizes[r.group, r.receiver]) for r in rows
    ]
    assert isclose(fsum(weights), 1)
    points = []
    for r in rows:
        pred = [r.h, (r.h + r.motion) / 2, (r.h + r.p) / 2, (r.h + r.q) / 2]
        if future:
            pred.append((r.h + r.late) / 2)
        points.append([abs(z - r.y) for z in pred])
    vals = [
        fsum(w * x for w, x in zip(weights, col, strict=True))
        for col in zip(*points, strict=True)
    ]
    assert all(
        abs(x - y) < 1e-8
        for x, y in zip(vals, follow.mean_errors(rows, future), strict=True)
    )
    # A direct weighted median of slopes' breakpoints, not a search over forecasts.
    mass = sorted(
        ((r.y - r.h) / (r.q - r.h), w * abs(r.q - r.h))
        for w, r in zip(weights, rows, strict=True)
    )
    half = fsum(s for _, s in mass) / 2
    total = 0
    for knot, s in mass:
        total += s
        if total >= half:
            break
    w = min(1, max(0, knot))
    best = fsum(abs(k - w) * s for k, s in mass)
    assert abs(best - earlier.best(rows)[0]) < 1e-8


def run(root, recent):
    pairs = (
        (("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b"))
        if recent
        else (("199a", "199b"), ("182a", "182b"), ("186a", "186b"))
    )
    path = root / (
        "S160W/Supplementary_data.Rdata" if recent else "S148M/Manuscript_mtab_etab.Rd"
    )
    assert pairs == (follow.PAIRS if recent else earlier.OLD)
    grid = scalar_input(path, recent, pairs)
    data = follow.read(path) if recent else earlier.archive(root)
    for shift in (0, -20, 20):
        allrows, total = [], Counter()
        for x, z in pairs:
            utc = {x: grid[x], z: {t + 10 * shift: v for t, v in grid[z].items()}}
            tracks = {x: data[x], z: data[z]._replace(t=data[z].t + shift * 10)}
            for b, a in ((x, z), (z, x)):
                ref, c = reference(x[:3], b, utc[b], utc[a], recent and not shift)
                got, d = follow.collect(x[:3], b, tracks[b], tracks[a])
                assert (
                    c == d
                    and len(got) == len(ref)
                    and len({r[:4] for r in ref}) == len(ref)
                )
                assert all(tuple(row) == v for row, v in zip(got, ref, strict=True)), (
                    b,
                    shift,
                )
                total.update(c)
                allrows.extend(got)
        assert len(allrows) == len({r.key for r in allrows})
        rows = [r for r in allrows if r.triggered and not isinstance(r.y, str)]
        for subset in [rows] + [
            [r for r in rows if r.group == x[:3]] for x, _ in pairs
        ]:
            score_check(subset)
            score_check([r for r in subset if r.first])
            score_check([r for r in subset if r.late is not None], True)
        for x, z in pairs:
            score_check([r for r in rows if r.group != x[:3]])
            for tag in (x, z):
                score_check([r for r in rows if r.receiver == tag])
        print(
            "2019" if recent else "earlier",
            shift,
            "crossings",
            sum(total.values()),
            "eligible",
            len(allrows),
            "issued",
            sum(r.triggered for r in allrows),
            "scored",
            len(rows),
            "first scored",
            sum(r.first for r in rows),
            "future",
            sum(r.late is not None for r in rows),
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    for recent in (True, False):
        run(Path(sys.argv[1]), recent)
    print(
        "Exact row and exclusion checks passed. Weighted scores and minima agree within 1e-8 m."
    )
