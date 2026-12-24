"""After review: whales as units, false turns with the windows of the plan, and the strength of the push. Usage: units.py S06_DIR"""
import importlib.util
import itertools
import pathlib
import sys

import numpy as np

sys.argv.append("--none")
spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
NAME = dict(sw15_078a="FORK", sw15_085a="FORK", sw15_090a="PINCHY", sw14_114a="SOPH", sw15_078b="NALGENE", sw15_100a="LAIUS")
turn = [r for r in s.rests(s.TURN) if r[2] not in s.WEAK]
stay = [r for r in s.rests(s.STAY) if r[2] not in s.WEAK]
one = {}
for r in turn:
    one.setdefault(NAME[r[2]], []).append(s.step(r, r[6]))
for r in stay:
    v = [s.step(r, r[4] + t) for t in range(180, 660, 20) if r[4] + 180 <= r[4] + t <= r[4] + r[5] - 180]
    if np.isfinite(v).any():
        one.setdefault(NAME[r[2]], []).append(np.nanmean(v))
w = {k: np.mean(v) for k, v in one.items()}
print("by whale: " + ", ".join(f"{k} {100 * v:+.1f}% ({len(one[k])} rests)" for k, v in w.items()))
x = np.array([w[k] for k in ("FORK", "PINCHY")] + [w[k] for k in w if k not in ("FORK", "PINCHY")])
d = x[:2].mean() - x[2:].mean()
z = [x[list(c)].mean() - np.delete(x, c).mean() for c in itertools.combinations(range(len(x)), 2)]
print(f"two whales that turn against {len(x) - 2} that do not: {100 * d:+.1f}%, exact p over whales {np.mean(np.array(z) >= d - 1e-12):.2f}, the least possible {1 / len(z):.2f}")
rows = []
for r in turn:
    v = [s.step(r, t) for t in range(r[4] + 30 + s.FAR, r[6] - 20 - s.FAR + 1, 10)]
    if np.isfinite(v).any():
        rows.append((r[2][5:], s.step(r, r[6]), np.nanmean(v)))
print("windows of the plan, false turns wholly head down: " + ", ".join(f"{t} {100 * a:+.0f} against {100 * b:+.0f}" for t, a, b in rows) + f"; mean excess {100 * np.mean([a - b for _, a, b in rows]):+.1f}% in {len(rows)} of {len(turn)} rests")
p = []
for r in turn:
    q = lambda a, b: np.mean(r[1][int(a * r[0]):int(b * r[0])] ** 2)
    p.append(q(r[6] - 150, r[6] - 30) / q(r[6] + 30, r[6] + 150))
print("power of the push from 1 to 4.6 Hz before the turn over after it: " + ", ".join(f"{r[2][5:]} {x:.1f}" for r, x in zip(turn, p)))
