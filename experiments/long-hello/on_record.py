"""After review: openings of 2014 to 2016 with the silence before them on record. Usage: python3 -I on_record.py S19A.csv S06_DIR S06_NEW_DIR

The first exchange of a tag is left out, since nobody knows what came before it. Everything else as in look.py.
"""
import contextlib
import io
import itertools
import pathlib
import runpy

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(pathlib.Path(__file__).with_name("look.py")))
C, E = g["C"], g["E"]
start = {t: c[0][0] for t, c in C.items()}


def show(word, E, top=None):
    day = {}
    for t, e in E:
        v = np.array([x[3] for x in e], float)
        v = np.minimum(v, top) if top else v
        day.setdefault(t[:-1], []).append(v[0] - v[1:].mean())
    d = np.concatenate(list(day.values()))
    m = np.array([np.mean(v) for v in day.values()])
    f = np.array(list(itertools.product((1, -1), repeat=len(m)))) @ m
    print(f"{word}: {len(d)} exchanges, first call {d.mean():+.2f} clicks; dates {len(m)}, mean {m.mean():+.2f}, above zero on {(m > 0).sum()}, exact one-sided p over dates {np.mean(f >= m.sum() - 1e-9):.4f}")


show("all", E)
late = [(t, e) for t, e in E if e[0][0] > start[t]]
show("silence of 60 s on record", late)
show("the same, clicks above 10 counted as 10", late, 10)
show("first exchange of a tag", [(t, e) for t, e in E if e[0][0] == start[t]])
