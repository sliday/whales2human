"""Does a whale's next hunt follow the depth of the companion's hunt it could have heard, beyond a drift both share?

    python3 score.py main  hunts.csv            the planned test, 999 made-up worlds for chance
    python3 score.py checks hunts.csv           planned checks on the same whales
    python3 score.py april hunts.csv            four whales mostly kilometres apart
    python3 score.py ten ten.csv                the ten dates of T-1369, used before"""
import sys

import numpy as np
from scipy.stats import norm

import model as m


def bound(g, y, free, side):
    """One-sided 95% profile likelihood bound of b."""
    lo, hi, p = free.x[5], free.x[5] + side * .8, free.x[:5]
    for _ in range(9):
        mid = (lo + hi) / 2
        if g.fit(y, mid, start=p).fun - free.fun > 1.645 ** 2 / 2:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def report(todo, worlds):
    """todo: [(name, group, depths)]. Chance: worlds with the drifts and noise fitted to these depths and no listening.
    With worlds = 0 the normal law instead: checks without a vote. plan.txt has the false alarms at its 5% line."""
    real, jobs = [], []
    for k, (name, g, y) in enumerate(todo):
        m.G[name] = g
        real.append(g.test(y))
        jobs += [(name, tuple(real[-1][3].x[:5]), 0, (3, k, s)) for s in range(worlds)]
    r = m.run(jobs).reshape(len(todo), worlds, 2) if worlds else np.empty((len(todo), 0, 2))
    for (name, g, y), (est, root, free, none), x in zip(todo, real, r):
        q = np.exp(none.x[:5])
        p = (1 + (x[:, 1] >= root).sum()) / (1 + worlds) if worlds else norm.sf(root)
        print(f"{name:34s} hunts {len(y):3d}, with a cue {g.cases:3d} | pull {est:+.3f}, one-sided 95% bounds {bound(g, y, free, -1):+.2f} and "
              f"{bound(g, y, free, 1):+.2f} | p {p:.4f} | no listening: shared drift {q[0]:.3g} over {q[1]:.1f} h, own {q[2]:.3g} over "
              f"{q[3]:.1f} h, noise {q[4]:.3g}", flush=True)


if __name__ == "__main__":
    part, path = sys.argv[1:3]
    if part == "main":
        g = m.gulf(path, m.MARCH)
        report([("March 2007, planned test", g, g.y)], 999)
    elif part == "checks":
        g, done, mid = m.gulf(path, m.MARCH), m.gulf(path, m.MARCH, finished=True), (m.START + m.END) / 2
        todo = [("companion's hunt finished", done, done.y), ("log depth", g, np.log(g.y)),
                ("ranks of depth", g, np.argsort(np.argsort(g.y)) / len(g.y))]
        for w in m.MARCH:
            h = m.gulf(path, [v for v in m.MARCH if v != w])
            todo.append((f"without {w}", h, h.y))
        for name, win in (("first half", (m.START, mid)), ("second half", (mid, m.END))):
            h = m.gulf(path, m.MARCH, win)
            todo.append((name, h, h.y))
        part = int(sys.argv[3]) if len(sys.argv) > 3 else None  # halves of the list, to run side by side
        report(todo if part is None else todo[part::2], 0)
    elif part == "april":
        # From the last tagging of 2 April to the end of the third longest record, 10 April 04:50 UTC.
        g = m.gulf(path, m.APRIL, (1175558400, 1176180625))
        report([("April 2007, mostly far apart", g, g.y)], 0)
    elif part == "ten":
        g = m.ten(path)
        todo = [("ten dates of T-1369", g, g.y)]
        report(todo, 499)
