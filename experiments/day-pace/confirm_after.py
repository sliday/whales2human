"""After the score of plan 2, not planned: is the link of pace only the shadow of a shared hunting depth? confirm_after.py CLALL TAGS"""
import importlib.util, sys
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location("confirm", Path(__file__).with_name("confirm.py")); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)


def other(rows, which):
    """Hunts as in confirm.py, holding the log of the gap (2) or of the depth (3) as it is."""
    out = {}
    for r in rows:
        out.setdefault(r[0], {}).setdefault(r[1], []).append((r[4], r[which]))
    return {k: [np.array(v) for _, v in sorted(g.items()) if len(v) >= 10] for k, g in out.items()}


def cleared(v, z):
    x = z - z.mean(); v = v - v.mean(); return v - x * (x @ v) / (x @ x)


def held(G, D, groups, rng, name):
    """The own depth of each hunt taken out of the pace inside every pair, for the real companions and for the strangers alike."""
    P, Q = c.overlaps(G, groups), c.overlaps(D, groups); real = [(a, b, np.c_[cleared(v[:, 0], z[:, 0]), cleared(v[:, 1], z[:, 1])]) for (a, b, v), (_, _, z) in zip(P, Q)]
    S = c.Strangers(G, P); mean = lambda H, t: np.array([q[:, 1].mean() for q in H[t]])
    for i, (a, b, v) in enumerate(P):
        for side, keep in ((0, a), (1, b)):
            S.runs[i, side] = [c.unit(cleared(mean(G, t)[k:k + len(v)], mean(D, t)[k:k + len(v)])) for t in G if t[:-1] != keep[:-1] for k in range(len(G[t]) - len(v) + 1)]
    c.tell(name, real, S, rng)


if __name__ == "__main__":
    rows, _ = c.d.minutes(*sys.argv[1:3]); H, G, D = c.hunts(rows), other(rows, 2), other(rows, 3); rng = np.random.default_rng(9)
    for name, groups in (("new pairs", c.NEW), ("opened pairs", c.h.CLOCK), ("all pairs", c.NEW + c.h.CLOCK)):
        for what, X in (("hunting depth itself", D), ("pace as it is", G), ("pace with the change inside a whale taken out, as in the vote", H)):
            P = c.overlaps(X, groups); c.tell(f"{name}, {what}", P, c.Strangers(X, P), rng)
        held(G, D, groups, rng, f"{name}, pace with the depth of each hunt held")
