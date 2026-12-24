"""Checks chosen after the score. python -I after.py D"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import towards_buzz as tb  # noqa: E402


class Apart(tb.Whale):
    """The listener's forecast for a hunt is fitted on its other hunts only."""

    def learn(self, ahead):
        self.each = {}
        full = self.start, self.end
        for k in range(len(full[0])):
            self.start, self.end = np.delete(full[0], k), np.delete(full[1], k)
            super().learn(ahead)
            self.each[full[0][k]] = self.w
        self.start, self.end = full
        self.w = self

    def past(self, when):                                    # columns times the weights of the hunt that holds each moment
        X = super().past(when)
        if getattr(self, "w", None) is not self:
            return X
        W = np.array([self.each.get(h, np.full(X.shape[1], np.nan)) for h in self.hunt(when)])
        return Done(X * W)


class Done(np.ndarray):
    def __new__(cls, a):
        return np.asarray(a).view(cls)

    def __matmul__(self, other):
        return np.asarray(self).sum(1)


def limit(gap):
    def buzzes(t, z):
        fast = np.diff(np.r_[0, np.diff(t) < gap, 0].astype(int))
        a, b = np.flatnonzero(fast == 1), np.flatnonzero(fast == -1)
        a, b = a[b - a >= 10], b[b - a >= 10]
        new = np.r_[True, t[a[1:]] - t[b[:-1]] > 1]
        a, b = a[new], b[np.r_[new[1:], True]]
        return np.array([(t[i], t[j], np.median(z[i:j + 1])) for i, j in zip(a, b)]).reshape(-1, 3)
    return buzzes


clicks, base = tb.read(Path(sys.argv[1]))
rng = np.random.default_rng(5)
plain, rule = tb.Whale, tb.buzzes
tb.Whale = Apart
out = tb.group(clicks, base, tb.NEAR)
tb.say("forecast from the listener's other hunts", out, rng, 1999)
tb.say("  whale 18_140b buzzes, 18_140a moves", [p for p in out if p.name.startswith("18_140b")], rng, 1999)
tb.Whale = plain
for gap in (.05, .2):
    tb.buzzes = limit(gap)
    tb.say(f"gaps of a buzz under {gap} s", tb.group(clicks, base, tb.NEAR), rng, 1999)
tb.buzzes = rule
for step in (-20, 20):
    moved = {d: {k: o + step * n for n, (k, o) in enumerate(g.items())} for d, g in tb.NEAR.items()}
    tb.say(f"clocks {step:+d} s per later tag", tb.group(clicks, base, moved), rng, 1999)
pairs = tb.group(clicks, base, tb.NEAR)
for name in sorted({p.name.split(", ")[1][:7] for p in pairs}):
    tb.say(f"without listener {name}", [p for p in pairs if p.name.split(', ')[1][:7] != name], rng, 1999)
