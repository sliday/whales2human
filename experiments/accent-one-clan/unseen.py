"""Six families of EC2 with one date each, left out so far. See plan-2.md.

Usage: python3 -I experiments/accent-one-clan/unseen.py S28V.xlsx --known | --score | --clicks

--clicks was added after the score and a review: the same places from fewer numbers of clicks.
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("families", pathlib.Path(__file__).with_name("families.py"))
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
FAST, SLOW, NEW = ["15", "16", "5"], ["4", "K", "P", "X"], ["3", "6", "21", "22", "EE", "H"]


def place(day, q, keep=range(4, 9)):
    """-1 is the mean of the fast families, +1 of the slow ones, over the numbers of clicks of this date."""
    fam = q.groupby(["group", "n"]).speed.mean().unstack()
    fast, slow = fam[fam.index.isin(FAST)].mean(), fam[fam.index.isin(SLOW)].mean()
    v = day.set_index("n").speed
    n = [k for k in v.index if np.isfinite(fast.get(k, np.nan)) and np.isfinite(slow.get(k, np.nan)) and k in keep]
    return 2 * (v[n] - fast[n]).sum() / (slow[n] - fast[n]).sum() - 1, n


q = f.days_table(sys.argv[1])
if sys.argv[2] == "--known":
    for (g, k), p in q.groupby(["group", "day"]):
        v, n = place(p, q[q.group != g])
        print(f"{g:3} {'fast' if g in FAST else 'slow'} {k} {v:+.2f}  clicks {n}")
    new = f.days_table(sys.argv[1], NEW)
    print("new families, counts only:")
    for (g, k), p in new.groupby(["group", "day"]):
        print(f"{g:3} {k} calls {', '.join(f'{c} of {n}' for n, c in zip(p.n, p.calls))}")
elif sys.argv[2] == "--clicks":
    new = f.days_table(sys.argv[1], NEW)
    known = q[q.group.isin(FAST + SLOW)]
    print("calls of the seven known families that make the scale")
    for n, p in known.groupby("n"):
        if n <= 8:
            fast = p[p.group.isin(FAST)]
            print(f"{n} clicks: {int(p.calls.sum())} calls on {len(p)} dates, {int(fast.calls.sum())} of the fast families")
    for keep in (range(4, 9), range(5, 9), range(5, 8), range(5, 7), [4], [5], [6], [7], [8]):
        row, inside = [], 0
        for (g, k), p in new.groupby(["group", "day"]):
            v, n = place(p, q, keep) if set(p.n) & set(keep) else (np.nan, [])
            inside += abs(v) < .5
            row.append(f"{g} {v:+.2f}" if n else f"{g} none")
        print("clicks", ",".join(map(str, keep)), "|", ", ".join(row), "| between", inside)
else:
    new, inside = f.days_table(sys.argv[1], NEW), 0
    for (g, k), p in new.groupby(["group", "day"]):
        v, n = place(p, q)
        inside += abs(v) < .5
        print(f"{g:3} {k} {v:+.2f}  clicks {n}")
    print("between the sets:", inside)
