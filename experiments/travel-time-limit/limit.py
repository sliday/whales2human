"""Usage: python3 -I limit.py TRAINS OUT_DIR [--first | --rest] [--procs N]

Sections 6 and 7 of the plan: pushes from moved whales are planted into every track, and the unchanged score of T-1171
tells how many planted sets have a beat as small as the real one. TRAINS is experiments/beat-pace-trains.txt.

--first runs the anchor and the sets without a push (cells 1 to 3 and 21), --rest all other cells. verdict.py must pass
the first part before the second is run. OUT_DIR gets cell-NN.csv with one row per planted set. A run that was stopped
goes on after the last complete row.
"""

import argparse
import csv
import multiprocessing
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat as bt
from receipt import receipt


class Cell(NamedTuple):
    number: int
    sets: int
    size: float  # ms
    delay: float = 0.0  # s; the mean one if mixed
    who: str = "every"  # every, nearest, partner, mixed (own delay for each pair) or wrong (whales heard at move -M)
    source: str = "filled"  # or "clicks": as recorded, so gaps give no push
    receipt: bool = False
    told: str = ""  # score once more, told the "delay" or the "whale"


CELLS = [
    Cell(1, 200, 3, source="clicks"),
    Cell(2, 200, 3.75, source="clicks"),
    Cell(3, 200, 4, source="clicks"),
    Cell(4, 1500, 4.5, 1, receipt=True),
    Cell(5, 400, 4.5, 2, receipt=True),
    Cell(6, 150, 4),
    Cell(7, 600, 4.5, receipt=True),
    Cell(8, 600, 5, receipt=True),
    *(Cell(9 + i, 150, size, 0.5) for i, size in enumerate((4, 5, 6))),
    *(Cell(12 + i, 150, size, 1, receipt=True) for i, size in enumerate((4, 5, 6, 8, 12))),
    *(Cell(17 + i, 150, size, 2, receipt=True) for i, size in enumerate((6, 8, 10))),
    Cell(20, 150, 12, 2, receipt=True, told="delay"),
    Cell(21, 50, 0),
    Cell(22, 50, 12, receipt=True, told="delay"),
    Cell(23, 150, 4, who="nearest", receipt=True),
    Cell(24, 400, 5, who="nearest", receipt=True, told="whale"),
    Cell(25, 50, 8, who="nearest", receipt=True),
    Cell(26, 150, 12, who="nearest", receipt=True),
    *(Cell(27 + i, 50, size, L, who="nearest") for i, (L, size) in enumerate(((1, 5), (1, 8), (2, 5), (2, 8)))),
    *(Cell(31 + i, 50, size, who="partner") for i, size in enumerate((4, 5, 8, 12))),
    *(Cell(35 + i, 50, size, L, who="mixed") for i, (L, size) in enumerate(((1, 4.5), (1, 6), (2, 4.5), (2, 6)))),
    Cell(39, 50, 6, 2, who="wrong"),
    Cell(40, 50, 12, 2, who="wrong"),
    Cell(41, 50, 4.5, 1, source="clicks"),
    Cell(42, 50, 4.5, 2, source="clicks"),
]
FIRST = (1, 2, 3, 21)
KINDS = ("published", "published_nearest", "recomputed", "recomputed_nearest")  # which r, which pair-minutes
PLACES = ("pooled", *bt.DATES)
HEAD = ["set", "move1", "move2", "move3", *(f"{kind}_{place}" for kind in KINDS for place in PLACES)]
HEAD += ["receipt_s", "other_pusher", "told"]


# ---------------------------------------------------------------- who pushes


@njit(cache=True)
def closest(ways, who, b, w, move, eps):
    """The heard whale with the smallest gap that counts in minute w of B, -2 if there is none."""
    gaps = np.array([bt.gap(ways, a, b, w, move) for a in who])
    counts = gaps >= bt.APART - eps
    if not counts.any():
        return -2
    least = gaps[counts].min()
    for h in range(len(who)):
        if counts[h] and gaps[h] <= least + eps:
            return who[h]
    return -2


@njit(cache=True)
def nearest_whales(t, off, ways, hear, move, eps):
    """Who pushes at each click of B: the nearest whale of the minute in which B clicked by its recorded times."""
    by = np.full(len(t), -2)
    for b in range(len(off) - 1):
        who, last = hear.who[hear.off[b] : hear.off[b + 1]], -1
        for k in range(off[b], off[b + 1]):
            w = int(np.floor((t[k] + eps) / bt.MINUTE))
            by[k] = by[k - 1] if w == last else (closest(ways, who, b, w, move, eps) if len(who) else -2)
            last = w
    return by


@njit(cache=True)
def partners(off, ways, minutes, hear, move, eps):
    """Who pushes at each click of B: the whale with a gap that counts in the most counted minutes of the recorded B."""
    by = np.full(off[-1], -2)
    for b in range(len(off) - 1):
        most = 0
        for a in hear.who[hear.off[b] : hear.off[b + 1]]:
            n = 0
            for j in range(minutes.off[b], minutes.off[b + 1]):
                n += bt.gap(ways, a, b, minutes.w[j], move) >= bt.APART - eps
            if n > most:
                most = n
                by[off[b] : off[b + 1]] = a
    return by


# ---------------------------------------------------------------- one planted set


@njit(cache=True)
def rebuild(t, off, source, hear, waves, late, by, size, move, eps):
    """Every track click by click. late: one delay per heard whale. by: who pushes at each click, -1 for all heard."""
    new = t.copy()
    for b in range(len(off) - 1):
        moved = 0.0  # s_k minus the recorded time
        for k in range(off[b], off[b + 1] - 1):
            s, total = new[k], 0.0
            for h in range(hear.off[b], hear.off[b + 1]):
                a = hear.who[h]
                if by[k] == -1 or by[k] == a:
                    p = bt.phase(source, a, s - bt.BIN * move - late[h], eps)
                    if not np.isnan(p):
                        total += np.cos(p + waves[h, 0] + waves[h, 1] * s)
            moved += size / 1000 * total
            new[k + 1] = t[k + 1] + moved
    return new


def draw_moves(rng):
    return [int(rng.integers(12, 61) * rng.choice([-1, 1])) for _ in bt.DATES]


def draw_waves(rng, hear, delay, mixed):
    """For each track and whale heard: phase, slide in radians per second, and delay."""
    waves, late = [], []
    for n in np.diff(hear.off):
        waves.append(2 * np.pi * rng.uniform((0, -0.2 / 60), (1, 0.2 / 60), (n, 2)))
        late.append(rng.uniform(0, 2 * delay, n) if mixed else np.full(n, float(delay)))
    return np.concatenate(waves), np.concatenate(late)


def seed(cell, i):
    return 1_000_000_000 + 10_000_000 * cell.number + i


def plant(encounters, cell, i):
    """The moves, and for each encounter the pushed clicks and who pushed at each."""
    rng = np.random.default_rng(seed(cell, i))
    moves, pushed, pushers = draw_moves(rng), [], []
    for e, move in zip(encounters, moves, strict=True):
        from_move = -move if cell.who == "wrong" else move
        hear, (t, off, _) = bt.heard(e, from_move), e.clicks
        waves, late = draw_waves(rng, hear, cell.delay, cell.who == "mixed")
        by = np.full(len(t), -1)
        if cell.who == "nearest":
            by = nearest_whales(t, off, e.ways, hear, move, bt.EPS)
        elif cell.who == "partner":
            by = partners(off, e.ways, e.minutes, hear, move, bt.EPS)
        source = getattr(e, cell.source)
        pushed.append(rebuild(t, off, source, hear, waves, late, by, cell.size, from_move, bt.EPS))
        pushers.append(by)
    return moves, pushed, pushers


def score(encounters, moves, pushed, told=-1.0, eps=bt.EPS):
    """The rows of every encounter, and r from the pushed tracks."""
    tables, rs = [], []
    for e, move, t in zip(encounters, moves, pushed, strict=True):
        minutes = bt.minutes_of(t, e.clicks.off, eps)
        tables.append(bt.score(e.clicks, e.ways, bt.heard(e, move, eps), t, minutes, move, eps, e.filled, told))
        rs.append(bt.memory(minutes))
    return tables, rs


def by_pusher(encounters, moves, tables):
    """Only the rows whose A is the whale that pushed in the minute with that number."""
    out = []
    for e, move, rows in zip(encounters, moves, tables, strict=True):
        hear = bt.heard(e, move)
        keep = [
            closest(e.ways, hear.who[hear.off[b] : hear.off[b + 1]], b, w, move, bt.EPS) == a
            for b, w, a in rows[:, :3].astype(int)
        ]
        out.append(rows[np.array(keep, bool)])
    return out


def one_set(encounters, cell, i):
    """One row of the table: HEAD without the names."""
    moves, pushed, pushers = plant(encounters, cell, i)
    tables, new = score(encounters, moves, pushed)
    old, close = [e.r for e in encounters], [bt.nearest(x) for x in tables]
    row = [i, *moves]
    for x, r in ((tables, old), (close, old), (tables, new), (close, new)):
        row += bt.beats(x, r).tolist()
    row += ["", ""]
    if cell.receipt:
        near = cell.who == "nearest"
        row[-2:] = receipt(encounters, pushed, seed(cell, i), cell.size, cell.delay, near, pushers)
    if cell.told == "delay":
        row.append(bt.beats(*score(encounters, moves, pushed, float(cell.delay)))[0].item())
    elif cell.told == "whale":
        row.append(bt.beats(by_pusher(encounters, moves, tables), new)[0].item())
    else:
        row.append("")
    return row


# ---------------------------------------------------------------- the run

_JOB = {}


def workers(procs, start, *data):
    """New processes, not forked ones: Apple's matrix library crashes in a fork. If one dies, the run stops with an error."""
    return ProcessPoolExecutor(procs, multiprocessing.get_context("spawn"), start, data)


def start(encounters):
    _JOB["encounters"] = encounters


def job(cell, i):
    return one_set(_JOB["encounters"], cell, i)


def done(path):
    """Complete rows that are already there. A half-written last line is cut off."""
    if not path.exists():
        path.write_text(",".join(HEAD) + "\n")
    lines = path.read_text().splitlines(keepends=True)
    if not lines[-1].endswith("\n"):
        lines = lines[:-1]
        path.write_text("".join(lines) or ",".join(HEAD) + "\n")
    return max(len(lines) - 1, 0)


def run(encounters, cells, out, procs):
    out.mkdir(parents=True, exist_ok=True)
    one_set(encounters, Cell(999, 1, 5, who="nearest", receipt=True, told="whale"), 0)  # compile once, not in every worker
    one_set(encounters, Cell(999, 1, 5, 1, who="partner", told="delay"), 0)
    with workers(procs, start, encounters) as pool:
        for cell in cells:
            path, since = out / f"cell-{cell.number:02d}.csv", time.time()
            have = done(path)
            with path.open("a", newline="") as f:
                write = csv.writer(f, lineterminator="\n")
                for row in pool.map(job, [cell] * (cell.sets - have), range(have, cell.sets)):
                    write.writerow(row)
                    f.flush()
            print(f"cell {cell.number}: {cell.sets} sets, {cell.sets - have} new, {time.time() - since:.0f} s", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trains", type=Path)
    ap.add_argument("out", type=Path)
    part = ap.add_mutually_exclusive_group(required=True)
    part.add_argument("--first", action="store_true")
    part.add_argument("--rest", action="store_true")
    ap.add_argument("--procs", type=int, default=int(os.environ.get("W2H_JOBS", 1)))
    args = ap.parse_args()
    cells = [c for c in CELLS if (c.number in FIRST) == args.first]
    if args.rest:
        from verdict import anchor_holds

        if not anchor_holds(args.out):
            raise SystemExit("the anchor or the sets without a push failed: stop (section 8)")
    run(bt.load(args.trains), cells, args.out, args.procs)


if __name__ == "__main__":
    main()
