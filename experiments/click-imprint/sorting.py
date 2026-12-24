"""Shared recurrence and calibration for the two mixed-stream tests."""

from functools import cache
from itertools import product
from math import log, log1p

import numpy as np

from score import template, unit, vector


def decode(times, z):
    """State stores two last positions per stream, and best (value, negative binary code)."""
    n = len(times)
    t = times.tolist()

    @cache
    def cost(i, j, k):
        if j < 0:
            return 0.0
        gap = t[k] - t[j]
        if not 249 <= gap <= 1501:
            return None
        if i < 0:
            return 0.0
        return log1p((log(gap / (t[j] - t[i])) / 0.1) ** 2)

    states = {(-1, -1, -1, -1): (0.0, 0)}
    for k, reward in enumerate((0.05 * z).tolist()):
        nxt = {}
        for (a, b, c, d), (score, path) in states.items():
            ca = cost(a, b, k)
            if ca is not None:
                key = (b, k, c, d)
                item = (score + reward - ca, 2 * path)
                if key not in nxt or item > nxt[key]:
                    nxt[key] = item
            cb = cost(c, d, k)
            if cb is not None:
                key = (a, b, d, k)
                item = (score - reward - cb, 2 * path - 1)
                if key not in nxt or item > nxt[key]:
                    nxt[key] = item
        states = nxt
    if not states:
        cost.cache_clear()
        return None
    value, code = max(states.values())
    cost.cache_clear()
    return value, np.array([int(b) for b in format(-code, f"0{n}b")])


def exhaustive(times, z):
    best = (-np.inf, None)
    for path in product((0, 1), repeat=len(times)):
        penalty = 0.0
        for j in (0, 1):
            g = np.diff(times[np.array(path) == j])
            if np.any((g < 249) | (g > 1501)):
                break
            penalty += np.log1p((np.diff(np.log(g)) / 0.1) ** 2).sum()
        else:
            value = 0.05 * z @ (1 - 2 * np.array(path)) - penalty
            if value > best[0]:
                best = (value, path)
    return best


def calibrate(d, t):
    w = template(np.stack([vector(d, x) for x in t]))

    def project(times):
        u = times * 10
        i = np.floor(u).astype(int)
        f = (u - i)[..., None, None]
        k = i[..., None] + np.arange(-3, 2)
        assert k.min() >= 0 and k.max() + 1 < len(d)
        x = (1 - f) * d[k] + f * d[k + 1]
        assert np.isfinite(x).all()
        return unit(x.reshape(*u.shape, 15)) @ w

    background = project(np.concatenate(t)[None, :] + np.array([-17, 17])[:, None])
    rms = np.sqrt(np.mean(background**2))
    return lambda times: project(times) / (rms or 1)
