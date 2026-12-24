"""Is the fast opening of W02 the type 5R1? Usage: fast_opening.py S19A.csv S06_DIR S06_NEW_DIR

W02 (discoveries/dive.md): when the first five clicks of a call take less than 0.5 s, the caller stays down long. Calls of five clicks or more
made by the wearer below 10 m, both copies of double credits left out.
"""
import collections
import csv
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
R, _ = s.load()
span = {}
with open(sys.argv[1]) as f:
    r = csv.reader(f)
    head = next(r)
    n, g = head.index("nClicks"), head.index("ICI1")
    for x in r:
        if x[4] == "1.0" and float(x[n]) >= 5:
            span[x[0][2:].lstrip("0"), round(float(x[1]), 3)] = sum(float(e or 0) for e in x[g:g + 4])
V = [(r[2], r[6], span[r[0], round(r[8], 3)], r[0], r[3], r[1]) for r in R if r[3] > 10 and (r[0], round(r[8], 3)) in span]
fast = [v for v in V if v[2] < .5]
print(f"{len(V)} calls below 10 m; fast openings {len(fast)}, of these " + ", ".join(f"{k} {c}" for k, c in collections.Counter(v[0] for v in fast).most_common(6)))
print("share of fast openings by type: " + ", ".join(f"{k} {100 * np.mean([v[2] < .5 for v in V if v[0] == k]):.0f}% of {c}" for k, c in collections.Counter(v[0] for v in V).most_common(9)))
for name, w in (("all types", V), ("without 5R1", [v for v in V if v[0] != "5R1"]), ("without the regular types 5R1 5R2 5R3 6R 7i 8R 8i 9i 9R 10i 10R", [v for v in V if v[0] not in ("5R1", "5R2", "5R3", "6R", "7i", "8R", "8i", "9i", "9R", "10i", "10R", "7R")]), ("1+1+3 alone", [v for v in V if v[0] == "1+1+3"]), ("5R1 alone", [v for v in V if v[0] == "5R1"])):
    a, b = ([x[1] == "down" for x in w if (x[2] < .5) == q] for q in (True, False))
    print(f"{name}: on the way down {100 * np.mean(a) if a else np.nan:.0f}% of {len(a)} fast and {100 * np.mean(b) if b else np.nan:.0f}% of {len(b)} slower openings")
for w in ("down", "up", "other"):
    v = [x for x in V if 60 < x[4] < 250 and x[1] == w]
    print(f"60 to 250 m, {w}: fast openings {100 * np.mean([x[2] < .5 for x in v]):.0f}% of {len(v)}, without 5R1 {100 * np.mean([x[2] < .5 for x in v if x[0] != '5R1']):.0f}% of {sum(x[0] != '5R1' for x in v)}")
print("whale by whale, share on the way down of fast and of slower openings: " + "; ".join(f"{k} {100 * np.mean(a):.0f}% of {len(a)}, {100 * np.mean(b):.0f}% of {len(b)}" for k in sorted({x[5] for x in V}) if len(a := [x[1] == "down" for x in V if x[5] == k and x[2] < .5]) >= 3 and len(b := [x[1] == "down" for x in V if x[5] == k and x[2] >= .5]) >= 3))
