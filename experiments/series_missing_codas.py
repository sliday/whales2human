"""How much of a planted effect do T-256 and T-268 still find when codas of other voices are missing from the table?

Usage: python3 -I experiments/series_missing_codas.py [CSV] [--worlds 100] [--procs 4]
CSV defaults to $D/S01/sperm-whale-dialogues.csv. Needs NumPy and the scripts beside this file. Prints counts, writes nothing.

No real cue is compared with a real outcome. Tables come from floor_holding_null.py, where no role answers another. Then every chance gets the effect:
  T-256  a role interrupted during its coda waits one more of its last intervals before the next one
  T-268  when a role changes its click count, the next role to reply within 10 s changes its own too
Then 0, 17 or 31% of the codas of every role but "1" are dropped at random. The rates are assumed: the loss in S01 is not known.
"""
import argparse
import importlib
import multiprocessing as mp
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import floor_holding_null as null  # noqa: E402

TESTS, LOSS = {"T-256": "interrupted_yields", "T-268": "switch_contagion"}, (0, .17, .31)


def wait_longer(calls):
    for r in sorted(calls, key=lambda c: c["start"]):
        before = [o["start"] for o in calls if o["role"] == r["role"] and o["start"] < r["start"]]
        cut_in = any(o["role"] != r["role"] and r["start"] < o["start"] <= r["end"] for o in calls)
        if cut_in and before and r["start"] - max(before) <= 60:
            step = r["start"] - max(before)
            for o in calls:
                if o["role"] == r["role"] and o["start"] > r["start"]:
                    o["start"] += step
                    o["end"] += step


def change_too(calls, real, rng):
    last = {}
    for c in calls:
        before, last[c["role"]] = last.get(c["role"]), c
        reply = next((o for o in calls if o["role"] != c["role"] and c["end"] < o["start"] <= c["end"] + 10), None)
        if not before or before["n"] == c["n"] or not reply or reply["role"] not in last:
            continue
        old = last[reply["role"]]["n"]
        other = [o for o in real if o["n"] != old]
        if reply["n"] == old and other:
            new = other[rng.integers(len(other))]
            reply.update(n=new["n"], gaps=new["gaps"], dur=new["dur"], end=reply["start"] + new["dur"])


def one(job):
    test, i = job
    rng, out = np.random.default_rng([null.SEED, i, int(test[2:])]), []
    recs = null.world("reorder", rng)
    for rec, calls in recs.items():
        wait_longer(calls) if test == "T-256" else change_too(calls, null.RECS[rec], rng)
        calls.sort(key=lambda c: (c["start"], c["row"]))
    null.fh = importlib.import_module(TESTS[test])  # the page's own merged scorer
    for share in LOSS:
        left = {r: [c for c in calls if c["role"] == "1" or rng.random() >= share] for r, calls in recs.items()}
        out.append(null.score({r: c for r, c in left.items() if c}, np.random.default_rng([null.SEED, i]))[2])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", type=Path, nargs="?", default=Path(os.environ.get("D", ".")) / "S01/sperm-whale-dialogues.csv")
    ap.add_argument("--worlds", type=int, default=100)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    null.RECS.update({r: c for r, c in null.fh.read(a.csv).items() if c[0]["tag"] in null.fh.DEV})
    print(f"support by the page's rule in {a.worlds} tables with a planted effect\n{'':8}" + "".join(f"{f'{s:.0%} missing':>13}" for s in LOSS))
    with mp.get_context("fork").Pool(a.procs) as pool:
        for test in TESTS:
            rows = np.array(pool.map(one, [(test, i) for i in range(a.worlds)], chunksize=1))
            print(f"{test:8}" + "".join(f"{n:>13}" for n in rows.sum(0)), flush=True)


if __name__ == "__main__":
    main()
