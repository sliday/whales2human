"""Usage: python3 -I check_shared.py TRAINS [--procs N]

Section 8, "two programs, different arithmetic": limit.py and second.py on 24 shared seeds in each of the six recounted
cases, with the seeds of cells 960 to 965. Every pooled and nearest-only beat must agree within 1e-6. Prints differences
only, never a beat or a share.
"""

import argparse
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat as bt
import limit
import second

CASES = dict(zip(range(960, 966), (4, 5, 7, 8, 23, 24), strict=True))  # seeds of this cell, rules of that one
SETS = 24
_DATA = {}


def start(trains):
    raw = bt.read(trains)
    _DATA["first"] = bt.load(trains)
    _DATA["second"] = [second.prepare(raw[date]) for date in bt.DATES]


def difference(number, i):
    rules = next(c for c in limit.CELLS if c.number == CASES[number])
    row = dict(zip(limit.HEAD, limit.one_set(_DATA["first"], rules._replace(number=number), i), strict=True))
    seed = 1_000_000_000 + 10_000_000 * number + i
    moves, pooled, near = second.one_set(_DATA["second"], seed, rules.size, rules.delay, rules.who == "nearest")
    same = moves == [row["move1"], row["move2"], row["move3"]]
    return same, abs(pooled - row["recomputed_pooled"]), abs(near - row["recomputed_nearest_pooled"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trains", type=Path)
    ap.add_argument("--procs", type=int, default=int(os.environ.get("W2H_JOBS", 1)))
    args = ap.parse_args()
    start(args.trains)
    difference(964, 0)  # compile once, not in every worker
    worst = 0.0
    with limit.workers(args.procs, start, args.trains) as pool:
        for number, cell in CASES.items():
            same, pooled, near = zip(*pool.map(difference, [number] * SETS, range(SETS)), strict=True)
            both = np.array([pooled, near])
            worst = max(worst, both.max() if all(same) else np.inf)
            print(f"seeds of cell {number}, rules of cell {cell}: {SETS} sets, moves equal {all(same)}, largest difference "
                  f"{both[0].max():.1e} pooled, {both[1].max():.1e} nearest only", flush=True)  # fmt: skip
    print("PASS" if worst <= 1e-6 else "FAIL")
    return int(worst > 1e-6)


if __name__ == "__main__":
    sys.exit(main())
