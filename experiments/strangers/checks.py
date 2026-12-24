"""Checks. python checks.py clall.txt six|warm 10|180   planned
python checks.py clall.txt nomemory 10 | gap 20|40|65|100 | power 25|50   after the score"""
import sys

import numpy as np

import strangers as s

tags, kind, k = s.singles(sys.argv[1]), sys.argv[2], int(sys.argv[3])
rng, more, n = np.random.default_rng(11), {}, s.POOL
if kind == "warm":
    tags = {t: v for t, v in tags.items() if not t.startswith(s.cs.NORWAY)}
if kind == "nomemory":
    tags = s.memoryless(tags, rng)
if kind == "gap":
    more, n = {"least": {20: 10, 40: 20, 65: 40, 100: 65}[k]}, 700
if kind == "power":
    more, n = {"join": k / 100}, 700
made = s.make(tags, rng, n, 10 if kind == "power" else k, **more)
print({"six": "six pairs in place of 14", "warm": f"without the Norwegian tags, {len(tags)} whales", "nomemory": "whales without memory",
       "gap": f"first hunts {more.get('least')} to {k} minutes apart", "power": f"{k}% of the second whale's later hunts begin with the first's, if within 30 min"}[kind]
      + ("" if kind in ("gap", "power") else f", first hunts up to {k} minutes apart"))
s.show(s.alarms(*made, rng, 6 if kind == "six" else s.PAIRS))
