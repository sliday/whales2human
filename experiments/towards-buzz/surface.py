"""Chosen after the scores, after a review of #2066: the same two scores without buzzes that begin near the surface.

python -I surface.py D
A buzz has the depth listed for its first click. 1,999 turns with another seed, so means and p differ a little from the main output."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import other_dates as od  # noqa: E402

tb, folder = od.tb, Path(sys.argv[1])
clicks, base, dates, _ = od.load(folder)
known, minutes = tb.read(folder)
plain = tb.buzzes


def begin(t, z):
    x = plain(t, z)
    return x, z[np.minimum(np.searchsorted(t, x[:, 0]), len(z) - 1)]


for lists in (known, clicks):
    for k, (t, z) in lists.items():
        x, d = begin(t, z)
        print(f"   {k}: {(x[:, 0] < 1e11).sum()} buzzes, {(d[x[:, 0] < 1e11] < 10).sum()} from above 10 m")
for limit in (0, 100):
    def deep(t, z):
        x, d = begin(t, z)
        x = x[d >= limit]
        return x if len(x) else np.full((1, 3), 1e12)
    tb.buzzes = deep
    for name, c, b, g in (("first plan", known, minutes, tb.NEAR), ("three other dates", clicks, base, dates)):
        tb.say(f"{name}, buzzes from {limit} m", tb.group(c, b, g), np.random.default_rng(1), 1999)
