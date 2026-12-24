"""After the review by @YevgeniyMovsesov: which moments of a rest are scored, and how the codas spread over rests. rests.py S06 retag.csv"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "next-move"))
import next_move as m  # noqa: E402
import again as g  # noqa: E402

known = {k.split("/")[-1]: v for v, k in (line.split() for line in (HERE / "inputs.sha256").read_text().splitlines())}
tags = sorted(k[:9] for k in known if k.startswith("sw"))
T = g.table({t: g.depth(sys.argv[1], t, known) for t in tags}, g.codas(sys.argv[2], tags))
R = []
for r in T:
    w, c = r["w"], np.sort(np.concatenate(r["c"]))
    for a, e, *_ in m.spells(w, "leave"):
        every, kept = w.t0 + np.arange(a, e, 10), w.t0 + np.arange(a + 60, min(e, a + 2400) + 1, 10)
        last = np.searchsorted(c, w.t0 + e) - np.searchsorted(c, w.t0 + a)
        R.append((r["tag"], (e - a) / 60, len(every), int(g.near(c, every, 60).sum()), len(kept), int(g.near(c, kept, 60).sum()), int(last)))
n = lambda i, q=R: sum(x[i] for x in q)
print(f"{len(R)} rests of {len(T)} tags, {sum(x[1] > 40 for x in R)} longer than 40 minutes")
print(f"whole rests: {n(2)} moments, {n(3)} with a coda in the last minute; scored, 1 to 40 minutes into a rest: {n(4)} and {n(5)}")
few = [x for x in R if x[0] not in ("sw14_106b", "sw15_100a")]
print(f"without 106b and 100a: {len(few)} rests, whole {n(2, few)} and {n(3, few)}, scored {n(4, few)} and {n(5, few)}")
C = sorted((x for x in R if x[6]), key=lambda x: -x[6])
print(f"{len(C)} rests with codas, {n(6)} codas; the three fullest hold {n(6, C[:3])}, rests of {', '.join(x[0] for x in C[:3])}")
K = sorted((x for x in R if x[5]), key=lambda x: -x[5])
print("scored moments with the cue, by rest:", ", ".join(f"{x[0]} {x[5]}" for x in K), f"; {len({x[0] for x in K})} whales")
