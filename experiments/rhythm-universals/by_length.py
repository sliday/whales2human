"""Share of calls whose last gap is the longest, for every group and number of clicks. Asked for in review.

Usage: python3 -I experiments/rhythm-universals/by_length.py S02.csv S28V.xlsx S782M.csv
Two ways to combine lengths: by calls (every call against the chance of its length) and lengths equal, which the
first version used without saying so. Days count equally inside a group and length.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
d = s.read(sys.argv[1:4])
rows = []
for n, q in d.groupby("n"):
    g = q[[f"ICI{i}" for i in range(1, n)]].astype(float).values
    ok = (g > 0).all(1)
    rows.append(q[ok][["sea", "group", "day", "n"]].assign(hit=g[ok].argmax(1) == n - 2))
r = pd.concat(rows)
print("last gap the longest, % of calls with days equal (calls, days); chance 25, 20, 17, 14%")
print(f"{'group':26}" + "".join(f"{n} clicks".rjust(18) for n in s.CLICKS) + "   times chance: calls equal, days equal, lengths equal")
for (sea, group), q in r.groupby(["sea", "group"]):
    if len(q) < 20:
        continue
    line, by_call, by_day, even, w = "", 0, 0, [], 0
    for n in s.CLICKS:
        p = q[q.n == n]
        if len(p) < 20:
            line += "-".rjust(18)
            continue
        days = p.groupby("day").hit.mean().mean()
        line += f"{100 * days:.0f} ({len(p)}, {p.day.nunique()})".rjust(18)
        by_call += p.hit.sum() * (n - 1)
        by_day += days * (n - 1) * len(p)
        even.append(days * (n - 1))
        w += len(p)
    if w:
        print(f"{sea + ' ' + group:26}{line}   {by_call / w:.2f}, {by_day / w:.2f}, {np.mean(even):.2f}")
