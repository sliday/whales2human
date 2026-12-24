"""After the second score: does one group carry it? And how do the groups differ?

Usage: python3 -I experiments/accent/caribbean_more.py S28V.xlsx
"""
import contextlib
import io
import pathlib
import sys

import numpy as np

path = pathlib.Path(__file__).with_name("caribbean.py")
code = path.read_text().split('print("groups:"')[0]
space = {"__file__": str(path), "__name__": "caribbean"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(code, str(path), "exec"), space)
s, q = space["s"], space["q"]


def run(keep, k=2000):
    rng = np.random.default_rng(3)
    groups, t = s.halves(q[q.group.isin(keep)], rng, 20)
    out = []
    for m in range(3):
        a, b = t[:, m, 0], t[:, m, 1]
        real, null = s.link(a, b), np.array([s.link(a, b[:, rng.permutation(len(groups))]) for _ in range(k)])
        out.append(f"{s.MEASURES[m]} {real:+.2f} (p {(1 + np.sum(null >= real - 1e-12)) / (k + 1):.3f})")
    return ", ".join(out)


every = sorted(q.group.unique())
for g in every:
    print(f"without {g:4}", run([x for x in every if x != g]))
print("without K and P (clan EC2)", run([x for x in every if x not in ("K", "P")]))
print("islands only, without EC1, K and P", run([x for x in every if x not in ("K", "P", "EC1")]))
w = q.groupby(["group", "n"]).speed.mean().unstack()
print("speed against the mean of the groups, % longer (+) or shorter (-) gaps, by number of clicks")
print((100 * (np.exp(w - w.mean()) - 1)).round(0).to_string(na_rep=""))
