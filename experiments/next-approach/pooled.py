"""What the rule says when small logs arrive one after another and are put together. Made-up logs only. See plan.md.

  python3 -I pooled.py [--runs 500]

Three logs of the size of the thesis log arrive in random order. They differ in how often approaches begin. The first is
scored alone, then the first two together, then all three. Films and days of different logs are never mixed up.
"""

import argparse
import multiprocessing as mp
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from next_approach import CASES, LOGS, begins, both, fitted, judge, simulate

PER_SECOND = (0.005, 0.0105, 0.02)  # approaches begin in about 5, 10 and 18% of 10-second windows


def job(task):
    seed, sizes, case = task
    rng = np.random.default_rng(seed)
    days, placed, noted, said = [], [], [], []
    for log in rng.permutation(len(PER_SECOND)):
        length, day, nearing, touching, coda = simulate(rng, rate=PER_SECOND[log], **sizes[log], **case)
        first, second = both(length, nearing | touching, begins(nearing), coda, np.zeros_like(coda))
        days.append(day + 1000 * log)
        placed.append(first)
        noted.append(second)
        said.append(judge(*(np.concatenate(x) for x in (days, placed, noted)), rng, 400)[0])
    return [*(s == "yes" for s in said), "yes" in said, said[-1] == "no"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=500)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    print(f"{'truth':46s} yes: first log  first two  all three  at any step | no: all three")
    with mp.get_context("fork").Pool(a.procs) as pool:
        for name, case in CASES:
            sizes = [fitted(LOGS[0][1], case, rate, 1) for rate in PER_SECOND]
            one, two, three, ever, no = np.mean(pool.map(job, [(i, sizes, case) for i in range(a.runs)], 4), 0)
            print(f"{name:46s}{one:15.0%} {two:10.0%} {three:10.0%} {ever:12.0%} |{no:14.0%}", flush=True)


if __name__ == "__main__":
    main()
