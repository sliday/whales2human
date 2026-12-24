"""How many new pairs of steps does the frozen two-voice test of joint changes need?
Added after the result. Draws whole two-voice episodes of the twelve other dates, with replacement.

python3 -I experiments/joint_switch_size.py --dialogues CSV [--pairs N ...]
"""
import argparse
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from joint_switch import MIN_CALLS, Steps, load  # noqa: E402


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--dialogues", required=True)
    a.add_argument("--pairs", type=int, nargs="+", default=[60, 150, 300, 600, 1200])
    a.add_argument("--worlds", type=int, default=60)
    a = a.parse_args()
    ep = defaultdict(lambda: defaultdict(list))
    for r in load(a.dialogues):
        if r["date"] != "sw061":
            ep[r["rec"]][r["who"]].append(r)
    pool = []
    for e in ep.values():
        v = [x for x in e.values() if len(x) >= MIN_CALLS]
        if len(v) == 2 and len(e) == 2:
            rows = [dict(r, date="all") for x in v for r in x]
            try:
                pool.append((rows, Steps(rows).pairs.shape[1]))
            except (IndexError, ValueError):        # the two voices never overlap
                pass
    print(f"{len(pool)} episodes with exactly two voices, {sum(n for _, n in pool)} pairs of steps")
    for size in a.pairs:
        for name, keep in (("as strong as seen", 1.), ("half as strong", .5), ("absent", 0.)):
            found = 0
            for w in range(a.worlds):
                rng = np.random.default_rng([size, int(keep * 2), w])
                rows, n = [], 0
                while n < size:
                    e, k = pool[rng.integers(len(pool))]
                    e = [dict(r, rec=f"{len(rows)}") for r in e]
                    if rng.random() >= keep:        # break the link: start one voice's kinds elsewhere
                        two = sorted((r for r in e if r["who"] == e[-1]["who"]), key=lambda r: r["t"])
                        kinds, s = [r["kind"] for r in two], rng.integers(1, len(two))
                        for r, x in zip(two, kinds[s:] + kinds[:s]):
                            r["kind"] = x
                    rows += e
                    n += k
                found += Steps(rows).test([r["kind"] for r in rows], 100, rng)[2][0] < .05
            print(f"{size} pairs, link {name}: found {100 * found / a.worlds:.0f}%", flush=True)


if __name__ == "__main__":
    main()
