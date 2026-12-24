"""Steep or gentle: the type of call by the tilt of the nose while the whale sinks. Usage: steep.py S19A.csv S06_DIR S06_NEW_DIR

Calls below 5 m, sinking faster than 0.3 m/s, of whales with five calls of 5R1 or more.
"""
import collections
import importlib.util
import pathlib

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
R, _ = s.load()
users = {k for k, n in collections.Counter(r[1] for r in R if r[2] == "5R1").items() if n >= 5}
for word, who in ((f"{len(users)} whales", users), ("ATWOOD alone", {"ATWOOD"})):
    for name, a, b in (("steeper than 60 degrees", -91, -60), ("45 to 60 degrees", -60, -45), ("less than 45 degrees", -45, 21)):
        v = [r for r in R if r[1] in who and r[3] > 5 and r[5] > .3 and a <= r[4] < b]
        if v:
            print(f"{word}, sinking, nose down {name}: {len(v)} calls, 5R1 {sum(r[2] == '5R1' for r in v)}, 1+1+3 {sum(r[2] == '1+1+3' for r in v)}, {len({r[1] for r in v})} whales, {len({(r[0], r[7]) for r in v})} dives, median depth {np.median([r[3] for r in v]):.0f} m, speed {np.median([r[5] for r in v]):.1f} m/s")
# for the size of the next test: whales with calls both ways between 60 and 250 m
both = {}
for w in {r[1] for r in R}:
    n = [sum(r[1] == w and 60 < r[3] < 250 and r[6] == k for r in R) for k in ("down", "up")]
    if min(n) >= 1:
        both[w] = n
print(f"60 to 250 m, whales with calls going down and going up: {len(both)} of {len({r[1] for r in R})}, with three each way {sum(min(n) >= 3 for n in both.values())}: " + ", ".join(f"{k} {a} and {b}" for k, (a, b) in sorted(both.items())))
# tags of one day are one encounter
v = collections.defaultdict(list)
for d, w in {(r[0][:-1], r[1]) for r in R}:
    x, y = ([r[6] == "down" for r in R if r[0][:-1] == d and r[1] == w and r[2] == k] for k in ("5R1", "1+1+3"))
    if len(x) >= 3 and len(y) >= 3:
        v[d].append(np.mean(x) - np.mean(y))
print(f"dates with a whale that has three calls of each type on that day: {len(v)}, difference above zero on {sum(np.mean(x) > 0 for x in v.values())}, exact two-sided p {2 / 2 ** len(v):.3f}")
