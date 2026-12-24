"""Usage: python3 -I check_real.py old TRAINS CELLS_DIR PUBLISHED_CELLS_DIR
       python3 -I check_real.py pushes TRAINS OUT.csv [--procs N]

The checks on the real tracks before the freeze (section 5 of the plan).

old     cells 23 and 24 from "nearest.py --again" against the published rows: every beat within 1e-6, 98 and 212 missed.
        Then two faults on purpose in the first 5 sets of cell 24, which must not agree.
pushes  R, S and the receipt under all meanings in 40 sets with the seeds of cell 650, which the plan does not use.
        No beat and no missed share is worked out, printed or saved.
"""

import csv
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judge
import nearest
import recheck
from nearest import A, B, C, MUTED, Cell, bt, limit

WANT = {23: 98, 24: 212}
NUMBERS = limit.HEAD[:20]  # the set, its moves and all beats; "told" is compared for cell 24
PUSHES = [Cell(650, 40, size, who=who, receipt=True) for who, size in ((A, 5), (B, 4), (B, 5), (C, 4), (C, 5), (MUTED, 5))]


def old(trains, ours, theirs):
    good, want = True, {}
    for number, misses in WANT.items():
        x, want[number] = judge.table(ours / f"cell-{number}.csv"), judge.published.table(theirs / f"cell-{number}.csv")
        names = NUMBERS + (["told"] if number == 24 else [])
        off = max(np.abs(x[name] - want[number][name]).max() for name in names)
        same = off <= 1e-6 and judge.missed(x) == (misses, len(want[number]["set"]))
        good &= bool(same)
        print(f"cell {number}: {len(x['set'])} sets, largest difference {off:.1e}, missed by both {judge.missed(x)[0]}, "
              f"published {misses}; largest receipt {x['receipt_s'].max():.1e} s, other pushers {x['other_pusher'].sum():.0f}")  # fmt: skip
        print("  " + ", ".join(f"{name} {value:.4f}" for name, value in judge.pooled(x).items()))
    encounters = bt.load(trains)
    books, choose = [recheck.book(e) for e in encounters], nearest.choosable
    cell = limit.CELLS[23]
    assert cell.number == 24
    for name, wrong, chooser in (
        ("push larger by one part in 100,000", cell._replace(size=5.00005), choose),
        ("gaps rounded to 0.1 ms", cell, lambda *x: (lambda at, gaps: (at, np.round(gaps, 1)))(*choose(*x))),
    ):
        nearest.choosable = chooser
        rows = [nearest.one_set(encounters, books, wrong, i) for i in range(5)]
        nearest.choosable = choose
        off = max(abs(row[12] - want[24]["recomputed_pooled"][i]) for i, row in enumerate(rows))
        good &= off > 1e-6
        print(f"{name} (broken on purpose): largest difference {off:.1e}")
    return good


def one(place, i):
    """The receipt and the counts of one set. The beats are never worked out."""
    encounters, books = nearest._JOB["data"]
    cell = PUSHES[place]
    _, pushed, by = nearest.plant(encounters, cell, i)
    counts = nearest.one_set(encounters, books, cell, i, count_only=True)
    return [*counts[:4], *recheck.receipt(books, pushed, by, cell, i), *counts[-10:]]


def pushes(trains, out, procs):
    encounters = bt.load(trains)
    nearest.start(encounters)
    for place in range(len(PUSHES)):
        one(place, 0)  # compile once
    head = ["meaning", "ms", "set", "move1", "move2", "move3", "receipt_s", "other_pusher", *nearest.SHARES]
    good = True
    with limit.workers(procs, nearest.start, encounters) as pool, out.open("w", newline="") as f:
        write = csv.writer(f, lineterminator="\n")
        write.writerow(head)
        for place, cell in enumerate(PUSHES):
            rows = list(pool.map(one, [place] * cell.sets, range(cell.sets)))
            write.writerows([cell.who, cell.size, *row] for row in rows)
            x = np.array(rows, float)
            got = judge.pooled(dict(zip(nearest.SHARES, x[:, 6:].T, strict=True)))
            good &= bool((x[:, 4] <= judge.published.RECEIPT).all() and not x[:, 5].any())
            print(f"{cell.who}, {cell.size:g} ms, {cell.sets} sets: " + ", ".join(f"{k} {v:.4f}" for k, v in got.items())
                  + f"; largest receipt {x[:, 4].max():.1e} s, other pushers {x[:, 5].sum():.0f}", flush=True)  # fmt: skip
    return good


def main():
    part, *rest = sys.argv[1:]
    procs = int(rest.pop(rest.index("--procs") + 1)) if "--procs" in rest else int(os.environ.get("W2H_JOBS", 1))
    paths = [Path(x) for x in rest if x != "--procs"]
    good = old(*paths) if part == "old" else pushes(*paths, procs)
    print("PASS" if good else "FAIL")
    return int(not good)


if __name__ == "__main__":
    sys.exit(main())
