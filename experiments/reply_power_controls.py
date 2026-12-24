"""Why does an independent recount find a planted .3 more often? Post hoc, see theories/current/reply-power.md.

python3 -I experiments/reply_power_controls.py --dialogues CSV --test ending_following --shared 1

Draws the 60 worlds of reply_power.py and applies the rule twice: with the test's own shuffle and rotation, and with looser ones that
ignore the strata (cues are shuffled anywhere within a date) and the voices (a whole date is rotated as one row).
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reply_power import TESTS, Test

a = argparse.ArgumentParser()
a.add_argument("--dialogues", required=True)
a.add_argument("--test", choices=TESTS, required=True)
a.add_argument("--shared", type=int, choices=(0, 1), default=1)
a = a.parse_args()
t = Test(a.test, a.dialogues)
n, w = len(t.y), t.strength(.3, a.shared)
rows = [np.flatnonzero(t.tag == d) for d in t.views]


def loose(move):
    def order(cs, rng):
        out = np.arange(n)
        for i in rows:
            out[i] = move(i, rng)
        return out
    return order


shuffle, rotate = loose(lambda i, rng: rng.permutation(i)), loose(lambda i, rng: np.roll(i, rng.integers(len(i))))
found = np.zeros(6, int)
for k in range(60):
    rng = np.random.default_rng([k, 30, a.shared])
    y = t.draw(w, a.shared, rng)
    begun = t.start(y)
    g = t.gains(y, [np.arange(n)], begun)[0]
    if g.mean() <= 0 or t.coefficient(y) <= 0 or (g > 0).sum() < 5:
        continue
    s, r, ls, lr = (t.beats(y, begun, g.mean(), how, rng) for how in (t.m.shuffle, t.m.rotate, shuffle, rotate))
    found += [s and r, s, r, ls and lr, ls, lr]
print(f"{a.test}, next start {'shared' if a.shared else 'ignored'}, of 60: own controls {found[0]} (shuffle {found[1]}, rotation {found[2]}), "
      f"looser controls {found[3]} (shuffle {found[4]}, rotation {found[5]})")
