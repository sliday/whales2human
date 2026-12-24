"""After the score: how it looks. Usage: more.py S06_DIR S06_NEW_DIR

How long whales lie upside down and how they come back, by hour of the tag (does the side wear off), by dive.
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("attack", pathlib.Path(__file__).with_name("attack.py"))
import contextlib, io
a = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    a.__dict__["__name__"] = "attack"
    spec.loader.exec_module(a)
s = a.s
back = {1: [0, 0], -1: [0, 0]}
early, late, stay, share, dives = {}, {}, [], [], []
for tag, (r, q, z, _, f) in a.T.items():
    ok = (z > 100) & (np.abs(q) < 60)
    share.append((np.abs(r[ok]) > 135).mean())
    state, side, t0, ev = None, 0, 0, []
    for i in range(len(r)):
        if not ok[i]:
            state = None
        elif abs(r[i]) < 45:
            if state == "over" and last:
                back[into][0 if last == into else 1] += 1  # comes back by the side it went, or goes on round
            state, side = "up", 0
        elif state == "up" and abs(r[i]) <= 135:
            side = np.sign(r[i])
        elif state == "up":
            if side and np.sign(r[i]) == side:
                state, into, last, t0 = "over", int(side), 0, i
                ev.append((i / len(r), side))
            else:
                state = None
        elif state == "over" and abs(r[i]) <= 135:
            last = int(np.sign(r[i]))
    e = np.array(ev)
    w = s.WHALE.get(tag, tag)
    if len(e) > 20:
        early.setdefault(w, []).append(e[:len(e) // 2, 1].mean()), late.setdefault(w, []).append(e[len(e) // 2:, 1].mean())
print(f"share of the time below 100 m spent upside down {100 * np.mean(share):.0f}%")
for k, word in ((1, "positive"), (-1, "negative")):
    x, y = back[k]
    print(f"rolls over by the {word} side: come back by the same side {x}, go on round {y} ({100 * y / (x + y):.0f}%)")
for word, d in (("first half of the rolls of a tag", early), ("second half", late)):
    v = {k: np.mean(x) for k, x in d.items()}
    m, p = s.crowd(v)
    print(f"{word}: {50 + 50 * m:.1f}% positive, {sum(x > 0 for x in v.values())} of {len(v)} whales, p {p:.4f}")
