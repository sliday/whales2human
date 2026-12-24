"""Added after the recount by a separate agent, which found the weak spot. python3 -I review.py RELEASE_FOLDER"""
import csv
import hashlib
import os
import runpy
import sys
from collections import defaultdict

import numpy as np

g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "last_tactic.py"))
analyse, line, arrays = g["analyse"], g["line"], g["arrays"]
name = os.path.join(sys.argv[1], "data/dswp/buzz_clicks.csv")
assert hashlib.sha256(open(name, "rb").read()).hexdigest() == "1b5244e499b29724b8c09d80d9061bd679816ea4fe9249227715401bb5c26b75"

rows = g["load"](sys.argv[1])
# load() keeps no event name, so repeat its order: dive, then start time
events = list(csv.DictReader(open(os.path.join(sys.argv[1], "data/dswp/buzz_events.csv"))))
events.sort(key=lambda r: (r["deployment_id"], r["dive_id"], float(r["buzz_start_s"])))
clicks = defaultdict(list)
for r in csv.DictReader(open(name)):
    clicks[r["event_id"]].append(float(r["click_time_from_buzz_start_s"]))
for r, e in zip(rows, events, strict=True):
    assert (r["dep"], r["dive"]) == (e["deployment_id"], e["dive_id"]) and abs(r["x"][1] * 1000 - float(e["buzz_start_s"])) < 1e-6
    c = np.sort(clicks[e["event_id"]])
    gap = np.diff(c)
    r["opening"] = np.median(gap[:5])
    r["length"], r["plateau"] = float(e["buzz_duration_s"]), float(e["plateau_duration_s"])
    r["on"] = {}
    for hz in (10, 15, 20):
        fast = gap < 1 / hz
        run = np.flatnonzero(fast[:-2] & fast[1:-1] & fast[2:])
        if len(run):
            r["on"][hz] = c[run[0]]

full = [r for r in rows if np.isfinite(r["ramp"]) and np.isfinite(r["speed"])]
get = lambda q, k: np.array([r[k] for r in q])
above = lambda v: v > np.median(v)
last = get(full, "last")
print("Every line knows the motion before and after the buzz.\n")
print(f"median of the first five gaps: last buzzes {np.median(get(full, 'opening')[last]):.3f} s, others {np.median(get(full, 'opening')[~last]):.3f} s")
long = above(get(full, "ramp"))
unit, end, y, x = arrays(full, post=True, y=long)
line("build-up as listed", analyse(unit, end, y, x))
line("   the first gaps known too", analyse(unit, end, y, np.c_[x, np.log(get(full, "opening"))]))
for hz in (10, 15, 20):
    q = [r for r in full if hz in r["on"]]
    on = np.array([r["on"][hz] for r in q])
    line(f"build-up from the first three gaps faster than {hz} Hz", analyse(*arrays(q, post=True, y=above(np.maximum(get(q, "ramp") - on, 0)))))
    line("   the clicks before that point", analyse(*arrays(q, post=True, y=above(on))))
line("whole length of the buzz", analyse(*arrays(full, post=True, y=above(get(full, "length")))))
line("its fast middle part", analyse(*arrays(full, post=True, y=above(get(full, "plateau")))))
print("\nwithout the buzzes after which no click was heard before surfacing")
t = [r for r in g["typed"](rows) if not r["terminal"]]
line("type, state before", analyse(*arrays(t)))
line("type, state before and after", analyse(*arrays(t, post=True)))
q = [i for i, r in enumerate(full) if not r["terminal"]]
line("build-up as listed", analyse(*arrays([full[i] for i in q], post=True, y=long[q])))
