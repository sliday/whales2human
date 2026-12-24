"""After the fourth score: one clan, one place, or another cut between the eras? Usage: rivals_more.py S02.csv"""
import contextlib
import io
import pathlib
import sys

import numpy as np

path = pathlib.Path(__file__).with_name("rivals.py")
space = {"__file__": str(path), "__name__": "rivals"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(path.read_text().split("rng, k = ")[0], str(path), "exec"), space)
s, calls, held, cells = space["s"], space["calls"], space["held"], space["cells"]
inside, _ = held(calls)
A, B = cells(calls), cells(inside)


def p(groups, t):
    out = []
    every = s.orders(len(groups), np.random.default_rng(3))
    every = every[:: max(1, len(every) // 720)]
    for m in (0, 1):
        real = s.link(t[:, m, 0], t[:, m, 1])
        out.append(f"{s.MEASURES[m]} {real:+.2f} (p {np.mean([s.link(t[:, m, 0], t[:, m, 1][:, o]) >= real - 1e-12 for o in every]):.3f})")
    return f"{', '.join(out)}, {len(groups)} clans"


def split(first, second):
    groups = sorted(set(first.group) & set(second.group))
    t = np.full((1, 3, 2, len(groups), len(s.LENGTHS)), np.nan)
    for h, q in enumerate((first, second)):
        for i, g in enumerate(groups):
            t[0, :, h, i] = q[q.group == g].groupby("n")[s.MEASURES].mean().reindex(s.LENGTHS).values.T
    return p(groups, t - np.nanmean(t, 3, keepdims=True))


for g in sorted(A.group.unique()):
    print(f"without {g:4} | shared types {p(*s.halves(B[B.group != g], np.random.default_rng(1), 12))} | eras {split(A[(A.year <= 1995) & (A.group != g)], A[(A.year >= 1999) & (A.group != g)])}", flush=True)
g = A.day.str[:3] == "GAL"
print("eras, early Galápagos, late elsewhere |", split(A[(A.year <= 1995) & g], A[(A.year >= 1999) & ~g]))
print("eras, both Galápagos                  |", split(A[(A.year <= 1995) & g], A[(A.year >= 1999) & g]))
print("eras, up to 1995 and from 2005        |", split(A[A.year <= 1995], A[A.year >= 2005]))
for era, q in (("early", A[A.year <= 1995]), ("late", A[A.year >= 1999])):
    print(era, "dates by clan", q.groupby("group").day.nunique().to_dict())
