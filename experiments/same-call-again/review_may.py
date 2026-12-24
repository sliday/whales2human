"""Review of T-2637: how wide is the May 2018 result? Takes the matched boxes that may.py builds. Needs xlrd.

python3 -I review_may.py FOLDER_S04
"""
import random
import runpy
from math import comb
from pathlib import Path

g = runpy.run_path(str(Path(__file__).with_name("may.py")))
a, b, c, d = g["count"]["all"]
n, k = b + d, a + c
pr = lambda x: comb(k, x) * comb(n - k, b - x) / comb(n, b)
print("raw table, Fisher p %.3f" % sum(pr(x) for x in range(max(0, b - n + k), min(b, k) + 1) if pr(x) <= pr(a) * (1 + 1e-9)))
rnd, out = random.Random(1), []
for _ in range(4000):
    out.append(100 * g["effect"]([([rnd.choice(q) for _ in q], [rnd.choice(h) for _ in h]) for q, h in g["box"]]))
out.sort()
print("like with like, 95%% by redrawing pairs inside boxes: %+.1f to %+.1f points" % (out[100], out[3899]))
