"""Reviewer's attacks on the study. Uses the author's program on purpose (recount.py is the independent count).

    python -I review_attacks.py INPUTS control      how good is the own forecast of the beaked whale control
    python -I review_attacks.py INPUTS outside      the 146 cases outside the Gulf, forecast trained on all seas as planned
    python -I review_attacks.py INPUTS leave N      made-up seas where whales answer only departures, or only returns"""
import inspect
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import companion_gain as c  # noqa: E402

LINE = "if j != i and D[j, t] != D[j, t - 1] and D[i, t] != D[j, t] and rng.random() < react:"
source = inspect.getsource(c.world)
assert source.count(LINE) == 1
SEA = {}
for name, state in (("departures", 1), ("returns", 0)):
    box = dict(vars(c))
    exec(source.replace(LINE, LINE[:-1] + f" and D[j, t] == {state}:"), box)
    SEA[name] = box["world"]


def one(job):
    W, name, react, seed = job
    rng = np.random.default_rng(seed)
    T = c.Table(SEA[name](W, rng, react=react))
    r = c.rule(T, rng, 99, 1000)
    part = c.rule(T, rng, 99, 1000, keep=lambda T, R, K: K == (0 if name == "departures" else 1))
    return r["verdict"], r["gain"], r["p"] <= .025 and r["range"][0] > 0, part["gain"], part["verdict"], part["p"] <= .025 and part["range"][0] > 0


def share(W):
    """squared error of the own forecast against always naming the usual share of the other dates, at the cases"""
    T = c.Table(W)
    T.own()
    R, K, _ = c.cases(T)
    y, p = T.y[R], T.p0[R]
    u = np.zeros(len(R))
    for g in np.unique(T.block[R]):
        for s in (0, 1):
            te, tr = (T.block[R] == g) & (K == s), (T.block[R] != g) & (K == s)
            u[te] = y[tr].mean() if tr.any() else .5
    for s, n in ((1, "came up"), (0, "went down")):
        k = K == s
        print(f"  companion {n:9s} {k.sum():4d} cases, followed {100 * y[k].mean():5.1f}%, own forecast said {100 * p[k].mean():5.1f}%")
    print(f"  own forecast wrong in {100 * np.mean((p >= .5) != (y > .5)):.1f} of 100; always naming the usual share after such a move: wrong in {100 * np.mean((u >= .5) != (y > .5)):.1f}")
    q = [c.cases(T, c.shifts(W, np.random.default_rng(i)))[0] for i in range(50)]
    print(f"  own forecast wrong in {100 * np.mean([np.mean((T.p0[r] >= .5) != (T.y[r] > .5)) for r in q]):.1f} of 100 when the companion is moved")
    print(f"  the usual share takes {100 * (1 - ((u - y) ** 2).sum() / ((p - y) ** 2).sum()):+.0f}% off the squared error of the own forecast")


if __name__ == "__main__":
    folder, what = sys.argv[1], sys.argv[2]
    if what == "control":
        print("sperm whales"); share(c.load(folder))
        c.LONG_REST = 150.0
        print("beaked whales, the control"); share(c.beaked(folder))
    elif what == "outside":
        T, rng = c.Table(c.load(folder)), np.random.default_rng(c.SEED)
        print(c.HEAD)
        out = lambda T, R, K: T.group[R] != "gulf07"
        c.line("outside the Gulf, planned pooled forecast", c.rule(T, rng, keep=out, draws=999, boot=10000))
        c.line("Gulf, planned pooled forecast", c.rule(T, rng, keep=lambda T, R, K: ~out(T, R, K), draws=999, boot=10000))
    else:
        W, n = c.load(folder), int(sys.argv[3])
        print(f"{n} made-up seas each: whole planned rule, then the row of the answered kind alone")
        with get_context("spawn").Pool(3) as pool:
            for name in SEA:
                for react in ((.25, .5, 1.0) if name == "departures" else (.25, .5)):
                    A = pool.map(one, [(W, name, react, 4000 + i) for i in range(n)], chunksize=2)
                    g, q = np.array([a[1] for a in A]), np.array([a[3] for a in A])
                    print(f"answers {react:.0%} of {name:10s}: gain {g.mean():+.1f}% ({np.percentile(g, 5):+.1f} to {np.percentile(g, 95):+.1f}), help seen {np.mean([a[2] for a in A]):.0%}, "
                          + ", ".join(f"{v} {np.mean([a[0] == v for a in A]):.0%}" for v in ("HELPS", "HELPS, BUT LITTLE", "TOO SMALL TO MATTER", "UNDECIDED"))
                          + f" | that kind alone: gain {q.mean():+.1f}% ({np.percentile(q, 5):+.1f} to {np.percentile(q, 95):+.1f}), help seen {np.mean([a[5] for a in A]):.0%}", flush=True)
