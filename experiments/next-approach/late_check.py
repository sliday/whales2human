"""Which check of a yes catches approaches that were noted late? Made-up logs only. See "Check of a yes" in plan.md.

  python3 -I late_check.py [--runs 500]

Every approach has a true start and a noted one. If the rule says yes, 30 compared approaches are drawn, and a viewer
who hears nothing says when each began. A yes is kept if at most 3 of the 30 are doubtful.

Three wordings were given up. An approach is doubtful if
  over 4    it was noted over 4 seconds late
  4 or up   it was noted 4 seconds late or more
  order     it counted as following a fresh coda, but all its fresh codas came in the second of the turn or later
  off by 1  the same, with a viewer who is up to 1 second off either way
  1 late    the same, with a viewer who always sees the turn begin 1 second too late
Now, as check_yes.py does it, those codas must also not come in the second before the turn. The viewer
  right     is right about every start
  off by 1, 1 late, 2 late, 1 early   as above
  10%, 20%  is right, but cannot see one in ten or one in five begin. These are doubtful too
"""

import argparse
import multiprocessing as mp
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check_yes import ALLOWED, LOOKED_AT, Place, beside, compared, doubtful
from next_approach import LOGS, RATES, begins, both, fitted, judge, simulate

ON_APPROACH = {"closing": 4.0, "broken": 0.25}
CASES = [  # settings of the made-up log, share of approaches that begin in the second of a coda, delays of the notes
    ("no effect, 1 in 6 starts with a coda, noted 3 s late", {}, 0.16, "all 3"),
    ("no effect, 1 in 6 starts with a coda, noted 4 s late", {}, 0.16, "all 4"),
    ("no effect, 1 in 6 starts with a coda, only those 4 s late", {}, 0.16, "those 4"),
    ("no effect, 1 in 6 starts with a coda, 0-4 s late", {}, 0.16, "upto 4"),
    ("no effect, calls x4 on approach, 0-10 s late", ON_APPROACH, 0, "upto 10"),
    ("a coda doubles new approaches, noted exactly", {"effect": 2.0}, 0, "all 0"),
    ("a coda doubles new approaches, 0-4 s late", {"effect": 2.0}, 0, "upto 4"),
    ("a coda triples new approaches, noted exactly", {"effect": 3.0}, 0, "all 0"),
    ("a coda triples new approaches, 0-4 s late", {"effect": 3.0}, 0, "upto 4"),
    ("a coda triples new approaches, noted 4 s late", {"effect": 3.0}, 0, "all 4"),
]
GIVEN_UP = ("over 4", "4 or up", "order", "off by 1", "1 late")
NOW = ("right", "off by 1", "1 late", "2 late", "1 early", "10%", "20%")


def job(task):
    seed, size, case, rate, share, delay = task
    rng, unseen = np.random.default_rng(seed), np.random.default_rng([seed, 1])
    length, day, nearing, touching, coda = simulate(rng, rate=rate, **size, **case)
    films, starts = np.nonzero(begins(nearing))
    with_coda = rng.random(films.size) < share
    coda[films[with_coda], starts[with_coda]] = True
    kind, most = delay.split()
    late = rng.integers(0, int(most) + 1, films.size) if kind == "upto" else np.full(films.size, int(most))
    if kind == "those":
        late[~with_coda] = 0
    true, end = {}, nearing.shape[1]
    for f, r, d in zip(films, starts, late, strict=True):
        n = r
        while n < min(r + d, end) and nearing[f, n]:
            nearing[f, n] = False
            n += 1
        if n < end and nearing[f, n]:
            true[f, n] = r

    log = length, nearing | touching, begins(nearing), coda, np.zeros_like(coda)
    if judge(day, *both(*log), rng, 400)[0] != "yes":
        return [False] * (1 + len(GIVEN_UP) + len(NOW))
    looked = []
    for f, n, _, first in compared(*log):
        r, blur = true[f, n], unseen.random()
        about = r + rng.integers(-1, 2)
        before = n - r > 4, n - r >= 4, *(first is not None and first >= x for x in (r, about, r + 1))
        viewers = r, about, r + 1, r + 2, r - 1, None if blur < 0.1 else r, None if blur < 0.2 else r
        looked.append((*before, *(doubtful(beside(Place("", 0, 0, 0, "", n, first), x)) for x in viewers)))
    return [True, *(rng.permutation(looked)[:LOOKED_AT].sum(0) <= ALLOWED)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=500)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    split = len(GIVEN_UP)
    with mp.get_context("fork").Pool(a.procs) as pool:
        for log_name, log in LOGS:
            for rate, per_second in RATES.items():
                print(f"\n{log_name}; approaches begin in {rate}% of 10-second windows")
                heads = ["".join(f"{c:>9s}" for c in part) for part in (GIVEN_UP, NOW)]
                print(f"{'':58s}yes | yes kept, wordings given up{'':18s}| yes kept by the check now")
                print(f"{'truth':58s}    |{heads[0]} |{heads[1]}")
                for name, case, share, delay in CASES:
                    size = fitted(log, case, per_second, 1)
                    tasks = [(7919 * i + 29, size, case, per_second, share, delay) for i in range(a.runs)]
                    yes, *kept = np.mean(pool.map(job, tasks, chunksize=4), 0)
                    cells = ["".join(f"{k:9.0%}" for k in part) for part in (kept[:split], kept[split:])]
                    print(f"{name:58s}{yes:3.0%} |{cells[0]} |{cells[1]}", flush=True)


if __name__ == "__main__":
    main()
