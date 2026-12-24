"""Hunting depth of each dive of the 2007 Gulf of California whales, from the depth archive.

    python3 hunts.py accessory.csv.zip > hunts.csv

Reader and dive rule of #2405 (../up-together/dives.py, same ten-whale table). Hunting depth is the median of the readings
deeper than 80% of the greatest depth of the dive (#1566). Times are seconds since 1970, UTC. No two whales are compared."""
import collections
import statistics
import sys
from bisect import bisect_left
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "up-together"))
import dives  # noqa: E402

print("whale,leaves,back,depth_m")
for whale, x in sorted(dives.read(sys.argv[1]).items()):
    if x[0][0] > 1199145600:  # 2008: no two tags overlap
        continue
    found, zero = dives.dives(x)
    t = [a for a, _ in x]
    for leaves, _, back, deepest in found:
        z = [v - zero for _, v in x[bisect_left(t, leaves):bisect_left(t, back)]]
        print(f"{whale},{leaves:.0f},{back:.0f},{statistics.median([v for v in z if v > .8 * deepest]):.1f}")
