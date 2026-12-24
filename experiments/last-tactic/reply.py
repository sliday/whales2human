"""Added after the review of #2660. python3 -I reply.py RELEASE_FOLDER"""
import csv
import os
import runpy
import sys
from multiprocessing import Pool

import numpy as np

g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "last_tactic.py"))
analyse, line, arrays = g["analyse"], g["line"], g["arrays"]


def world(job):
    """B goes with the end, and B itself makes the motion after any buzz `times` as fast. Every end is followed by a rise."""
    times, i = job
    rng = np.random.default_rng([2660, i])
    unit, last, y, x, xx = g["invent"]("phase", .8, rng)
    after = np.where(last, rng.normal(-1, .3, len(last)), xx[:, 7]) * np.where(y, times, 1)
    xx[:, 7:10] = np.c_[after, after ** 2, after >= 0]
    return [(r["excess"], r["p"], g["verdict"](r)[0]) for r in (analyse(unit, last, y, x), analyse(unit, last, y, xx))]


if __name__ == "__main__":
    rows = g["load"](sys.argv[1])
    events = list(csv.DictReader(open(os.path.join(sys.argv[1], "data/dswp/buzz_events.csv"))))
    events.sort(key=lambda r: (r["deployment_id"], r["dive_id"], float(r["buzz_start_s"])))
    for r, e in zip(rows, events, strict=True):
        assert (r["dep"], r["dive"]) == (e["deployment_id"], e["dive_id"])
        r["inside"] = float(e["avg_vertical_speed_m_s"])
    t = g["typed"](rows)
    full = [r for r in rows if np.isfinite(r["speed"])]
    print(f"speed against unsigned vertical speed inside the buzz, {len(full)} buzzes: r = {np.corrcoef([r['speed'] for r in full], [r['inside'] for r in full])[0, 1]:.2f}")
    unit, last, y, x = arrays(t)
    line("state before, and vertical speed inside the buzz", analyse(unit, last, y, np.c_[x, [r["inside"] for r in t]]))
    print("\nonly buzzes with the whale rising both before and after")
    rising = [r for r in t if not r["x"][6] and not r["post"][2]]
    unit, last, y, x = arrays(rising, post=True)
    line("state before", analyse(unit, last, y, x[:, :6]))
    line("state before and after", analyse(unit, last, y, x[:, [0, 1, 2, 3, 4, 5, 7, 8]]))
    print("\nbuzzes that are not the last: is the whale rising afterwards?")
    for kind in "AB":
        q = [not r["post"][2] for r in t if not r["last"] and r["type"] == kind]
        print(f"  {kind}: {sum(q)} of {len(q)} = {np.mean(q):.3f}")
    for name, same in (("direction kept", True), ("direction reversed", False)):
        q = [r["type"] == "B" for r in t if not r["last"] and (r["x"][6] == r["post"][2]) == same]
        print(f"  {name}: B {sum(q)} of {len(q)} = {np.mean(q):.3f}")
    print("\nwithout the dives that end in a buzz with no later click")
    silent = {(r["dep"], r["dive"]) for r in rows if r["terminal"]}
    q = [r for r in t if (r["dep"], r["dive"]) not in silent]
    line("state before", analyse(*arrays(q)))
    line("state before and after", analyse(*arrays(q, post=True)))
    line("state before, complete dives only", analyse(*arrays([r for r in q if r["clean"]])))

    def relast(q):
        """the latest buzz of each dive that is left in q"""
        end = {(r["dep"], r["dive"]): i for i, r in enumerate(q)}
        return [dict(r, last=end[r["dep"], r["dive"]] == i) for i, r in enumerate(q)]

    print("\nthe last buzz named anew after leaving out the buzzes with no later click")
    q = g["typed"](relast([r for r in rows if not r["terminal"]]))
    line("state before", analyse(*arrays(q)))
    line("state before and after", analyse(*arrays(q, post=True)))
    print("\nthe last typed buzz of a dive as its ending")
    line("state before", analyse(*arrays(relast(t))))
    line("state before and after", analyse(*arrays(relast(t), post=True)))
    print("\nwithout whales W002, W005 and W017")
    q = [r for r in t if r["whale"] not in ("W002", "W005", "W017")]
    line("state before", analyse(*arrays(q)))
    line("state before and after", analyse(*arrays(q, post=True)))
    print(f"\ndeployments with a typed last buzz: {len({r['dep'] for r in t if r['last']})}")
    d = analyse(*arrays(t))["d"]
    print(f"\nwhales with more B than expected among their last buzzes: {(d > 0).sum()} of {len(d)}")
    print("\ninvented data, 2000 worlds: B goes with the end, and B speeds up the motion after a buzz")
    with Pool() as pool:
        for times in (1.3, 1.6, 2.0):
            res = pool.map(world, [(times, i) for i in range(2000)], chunksize=25)
            g["report"](f"{times} times: state before", [r[0] for r in res])
            g["report"]("   state before and after", [r[1] for r in res])
