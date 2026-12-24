"""Usage: python3 -I nearest.py TRAINS OUT_DIR (--again | --counts | --decide | --rest) [--procs N]

Plants a push from one whale under each meaning of "the nearest whale" (section 3 of the plan), scores it with the
unchanged beats of travel-time-limit, and counts which clicks the push reached (section 4). TRAINS is
experiments/beat-pace-trains.txt.

--again   cells 23 and 24, meaning A as published, through the new code
--counts  only the shares reached, in the first 50 sets of the published cells 8 and 25 to 34. No beat is worked out
--decide  cells 43 to 46. Only after the freeze
--rest    cells 47 to 65. Only after the freeze

OUT_DIR gets cell-NN.csv with one row per planted set. A run that was stopped goes on after the last complete row.
"""

import argparse
import csv
import os
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
PUBLISHED = next(p / "experiments/travel-time-limit" for p in HERE.parents if (p / "experiments/travel-time-limit").is_dir())
sys.path[:0] = [str(HERE), str(PUBLISHED)]
import beat as bt
import limit
import recheck

Cell = limit.Cell
A, B, C, MUTED = "nearest", "now", "usable", "muted"  # who pushes. "nearest" is the published name of meaning A
QUIET = 0.43  # chance that a minute of B is muted
OLD = {c.number: c for c in limit.CELLS}
AGAIN = [OLD[23], OLD[24]]
COUNTS = [OLD[n]._replace(sets=50, receipt=False) for n in (8, *range(25, 35))]
DECIDE = [
    Cell(43, 600, 4, who=B, receipt=True),
    Cell(44, 1500, 5, who=B, receipt=True, told="half"),
    Cell(45, 1000, 4, who=C, receipt=True),
    Cell(46, 3000, 5, who=C, receipt=True, told="half"),
]
REST = [
    *(Cell(47 + i, n, size, who=B, receipt=True) for i, (size, n) in enumerate(((3, 400), (6, 600), (8, 600), (10, 400), (12, 400)))),
    *(Cell(52 + i, n, size, who=C, receipt=True) for i, (size, n) in enumerate(((3, 400), (4.5, 1500), (6, 600), (8, 400), (12, 400)))),
    *(Cell(57 + i, 300, size, L, who=B) for i, (L, size) in enumerate(((1, 5), (1, 8), (2, 5), (2, 8)))),
    *(Cell(61 + i, 300, size, L, who=C) for i, (L, size) in enumerate(((1, 5), (1, 8), (2, 5), (2, 8)))),
    Cell(65, 400, 5, who=MUTED, receipt=True),
]  # fmt: skip
SHARES = ["minutes", "under_tenth", "unreached", "changes", "reached", "kept", "kept_reached"]
SHARES += ["weight", "weight_reached", "weight_kept_reached"]
HEAD = limit.HEAD + SHARES


# ---------------------------------------------------------------- who can be chosen


@njit(cache=True)
def choosable(clicks, ways, minutes, hear, muted, must_be_usable, move, eps):
    """For every click of B the gap to each whale heard, inf if that whale cannot be chosen in the minute of that click.
    The gaps of click k start at gaps[at[k]]. The minute is that of B's recorded click."""
    t, off = clicks.t, clicks.off
    at, gaps = np.zeros(len(t), np.int64), [0.0 for _ in range(0)]
    for b in range(len(off) - 1):
        last = -1
        for k in range(off[b], off[b + 1]):
            w = int(np.floor((t[k] + eps) / bt.MINUTE))
            if w == last:
                at[k] = at[k - 1]
                continue
            last, at[k] = w, len(gaps)
            counted = -1
            for j in range(minutes.off[b], minutes.off[b + 1]):
                if minutes.w[j] == w:
                    counted = j
            for a in hear.who[hear.off[b] : hear.off[b + 1]]:
                apart = bt.gap(ways, a, b, w, move)
                can = apart >= bt.APART - eps and not muted[k]
                if can and must_be_usable:
                    can = counted >= 0 and len(bt.used(clicks, a, t, minutes, counted, move, eps)) >= bt.ENOUGH
                gaps.append(apart if can else np.inf)
    return at, np.array(gaps)


@njit(cache=True)
def first_of_least(gaps, eps):
    """The first whale within eps of the smallest gap, -1 if nobody can be chosen."""
    least = np.inf
    for g in gaps:
        least = min(least, g)
    for h in range(len(gaps)):
        if gaps[h] < np.inf and gaps[h] <= least + eps:
            return h
    return -1


def muted_clicks(e, rng):
    """The clicks of B in muted minutes: one draw for each minute from B's first recorded click to its last."""
    out = []
    for lo, hi in zip(e.clicks.off, e.clicks.off[1:], strict=False):
        w = np.floor((e.clicks.t[lo:hi] + bt.EPS) / bt.MINUTE).astype(int)
        out.append((rng.random(w[-1] - w[0] + 1) < QUIET)[w - w[0]])
    return np.concatenate(out)


# ---------------------------------------------------------------- one planted set


@njit(cache=True)
def rebuild(t, off, source, hear, waves, late, at, gaps, clicking_now, size, move, eps):
    """limit.rebuild for one pusher, which is chosen on the way. clicking_now (meaning B): only whales with a phase at this
    very moment can be chosen. Returns the pushed clicks and the whale chosen at each, -2 for nobody."""
    new, by = t.copy(), np.full(len(t), -2)
    for b in range(len(off) - 1):
        moved, first, n = 0.0, hear.off[b], hear.off[b + 1] - hear.off[b]  # moved: s_k minus the recorded time
        for k in range(off[b], off[b + 1] - 1):
            s, mine = new[k], gaps[at[k] : at[k] + n].copy()
            if clicking_now:
                for h in range(n):
                    if mine[h] < np.inf and np.isnan(bt.phase(source, hear.who[first + h], s - bt.BIN * move - late[first + h], eps)):
                        mine[h] = np.inf
            h = first_of_least(mine, eps)
            if h >= 0:
                h += first
                by[k] = hear.who[h]
                p = bt.phase(source, by[k], s - bt.BIN * move - late[h], eps)
                if not np.isnan(p):
                    moved += size / 1000 * np.cos(p + waves[h, 0] + waves[h, 1] * s)
            new[k + 1] = t[k + 1] + moved
    return new, by


def mute_seed(cell, i):
    return 2_000_000_000 + 10_000_000 * cell.number + i


def plant(encounters, cell, i):
    """The moves, and for each encounter the pushed clicks and who was chosen at each."""
    if cell.who not in (A, B, C, MUTED):
        return limit.plant(encounters, cell, i)
    rng, second_rng = np.random.default_rng(limit.seed(cell, i)), np.random.default_rng(mute_seed(cell, i))
    moves, pushed, pushers = limit.draw_moves(rng), [], []
    for e, move in zip(encounters, moves, strict=True):
        hear, (t, off, _) = bt.heard(e, move), e.clicks
        waves, late = limit.draw_waves(rng, hear, cell.delay, False)
        muted = muted_clicks(e, second_rng) if cell.who == MUTED else np.zeros(len(t), bool)
        at, gaps = choosable(e.clicks, e.ways, e.minutes, hear, muted, cell.who in (C, MUTED), move, bt.EPS)
        new, by = rebuild(t, off, e.filled, hear, waves, late, at, gaps, cell.who == B, cell.size, move, bt.EPS)
        pushed.append(new)
        pushers.append(by)
    return moves, pushed, pushers


# ---------------------------------------------------------------- which clicks the push reached


@njit(cache=True)
def pushes(source, whales, by, t, clicks, delay, move, eps):
    """At how many of these clicks did one of these whales push? by: who was chosen at each click, -1 for everybody."""
    n = 0
    for k in clicks:
        for a in whales:
            if (by[k] == -1 or by[k] == a) and not np.isnan(bt.phase(source, a, t[k] - bt.BIN * move - delay, eps)):
                n += 1
                break
    return n


@njit(cache=True)
def minute_of(minutes, b, w):
    for j in range(minutes.off[b], minutes.off[b + 1]):
        if minutes.w[j] == w:
            return j
    return -1


@njit(cache=True)
def shares(clicks, source, hear, minutes, rows, t, by, delay, move, eps):
    """The sums of SHARES for one encounter. rows: those of the nearest-only beat, one for each minute of B."""
    out = np.zeros(10)
    for row in rows:
        b, w, a, weight = int(row[0]), int(row[1]), int(row[2]), row[6]
        j = minute_of(minutes, b, w)
        changes = minutes.k[minutes.lo[j] : minutes.hi[j]]
        kept = minutes.k[bt.used(clicks, a, t, minutes, j, move, eps)]
        reached = pushes(source, hear.who[hear.off[b] : hear.off[b + 1]], by, t, changes, delay, move, eps)
        mine = pushes(source, np.array([a]), by, t, kept, delay, move, eps)
        out += np.array([1, 10 * reached < len(changes), reached == 0, len(changes), reached, len(kept), mine,
                         weight, weight * reached / len(changes), weight * mine / len(kept)])  # fmt: skip
    return out


@njit(cache=True)
def mostly_pushed(source, minutes, rows, t, by, delay, move, eps):
    """Which pair-minutes have an A that pushed at more than half of the minute's changes?"""
    out = np.zeros(len(rows), np.bool_)
    for m in range(len(rows)):
        j = minute_of(minutes, int(rows[m, 0]), int(rows[m, 1]))
        changes = minutes.k[minutes.lo[j] : minutes.hi[j]]
        out[m] = 2 * pushes(source, np.array([int(rows[m, 2])]), by, t, changes, delay, move, eps) > len(changes)
    return out


def one_set(encounters, books, cell, i, count_only=False):
    """One row of the table: HEAD without the names. count_only leaves every beat and the receipt blank."""
    moves, pushed, pushers = plant(encounters, cell, i)
    tables, new = limit.score(encounters, moves, pushed)
    close = [bt.nearest(x) for x in tables]
    reached, told = np.zeros(10), []
    for e, move, t, by, rows, near in zip(encounters, moves, pushed, pushers, tables, close, strict=True):
        minutes = bt.minutes_of(t, e.clicks.off)
        reached += shares(e.clicks, e.filled, bt.heard(e, move), minutes, near, t, by, cell.delay, move, bt.EPS)
        if cell.told == "half":
            told.append(rows[mostly_pushed(e.filled, minutes, rows, t, by, cell.delay, move, bt.EPS)])
    counts = [int(x) for x in reached[:7]] + reached[7:].tolist()
    if count_only:
        return [i, *moves] + [""] * (len(limit.HEAD) - 4) + counts
    row, old = [i, *moves], [e.r for e in encounters]
    for x, r in ((tables, old), (close, old), (tables, new), (close, new)):
        row += bt.beats(x, r).tolist()
    row += recheck.receipt(books, pushed, pushers, cell, i) if cell.receipt else ["", ""]
    if cell.told == "whale":  # as published for cell 24
        told = limit.by_pusher(encounters, moves, tables)
    row.append(bt.beats(told, new)[0].item() if told else "")
    return row + counts


# ---------------------------------------------------------------- the run

_JOB = {}


def start(encounters):
    _JOB["data"] = encounters, [recheck.book(e) for e in encounters]


def job(cell, i, count_only):
    return one_set(*_JOB["data"], cell, i, count_only)


def done(path):
    """Complete rows that are already there. A half-written last line is cut off."""
    lines = path.read_text().splitlines(keepends=True) if path.exists() else []
    if lines and not lines[-1].endswith("\n"):
        lines.pop()
    if lines and lines[0] != ",".join(HEAD) + "\n":
        raise SystemExit(f"{path} has other columns")
    path.write_text("".join(lines) or ",".join(HEAD) + "\n")
    return max(len(lines) - 1, 0)


def run(encounters, cells, out, procs, count_only=False):
    out.mkdir(parents=True, exist_ok=True)
    start(encounters)
    for cell in {c.who: c for c in cells}.values():
        job(cell, 0, count_only)  # compile once, not in every worker
    with limit.workers(procs, start, encounters) as pool:
        for cell in cells:
            path, since = out / f"cell-{cell.number:02d}.csv", time.time()
            have = done(path)
            with path.open("a", newline="") as f:
                write = csv.writer(f, lineterminator="\n")
                left = range(have, cell.sets)
                for row in pool.map(job, [cell] * len(left), left, [count_only] * len(left)):
                    write.writerow(row)
                    f.flush()
            print(f"cell {cell.number}: {cell.sets} sets, {len(left)} new, {time.time() - since:.0f} s", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trains", type=Path)
    ap.add_argument("out", type=Path)
    part = ap.add_mutually_exclusive_group(required=True)
    for name, cells in (("again", AGAIN), ("counts", COUNTS), ("decide", DECIDE), ("rest", REST)):
        part.add_argument(f"--{name}", dest="cells", action="store_const", const=cells)
    ap.add_argument("--procs", type=int, default=int(os.environ.get("W2H_JOBS", 1)))
    args = ap.parse_args()
    run(bt.load(args.trains), args.cells, args.out, args.procs, args.cells is COUNTS)


if __name__ == "__main__":
    main()
