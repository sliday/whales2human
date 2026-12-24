"""Checks made after an independent review, on the common clock of after.py. All chosen after the score.

    python -I after_review.py INPUTS            each kind of move with whole encounters redrawn, outside the Gulf, who followed whom
    python -I after_review.py INPUTS leave N    N made-up seas of each kind in which whales answer only departures"""
import collections
import inspect
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import companion_gain as c  # noqa: E402

planned = c.from_depth


def aligned(name, group, t, z):
    """every record begins on a whole minute of the common clock, as in after.py"""
    k = np.flatnonzero(np.round(t).astype(int) % 60 == 0)[0]
    return planned(name, group, t[k:], np.asarray(z)[k:])


# the made-up seas of the plan, but a whale may answer only when its companion went down
LINE = "if j != i and D[j, t] != D[j, t - 1] and D[i, t] != D[j, t] and rng.random() < react:"
source = inspect.getsource(c.world)
assert source.count(LINE) == 1
box = dict(vars(c))
exec(source.replace(LINE, LINE.replace("D[j, t] != D[j, t - 1]", "D[j, t] > D[j, t - 1]")), box)
leave = box["world"]


def one(job):
    W, react, seed = job
    rng = np.random.default_rng(seed)
    T = c.Table(leave(W, rng, react=react))
    out = []
    for keep in (None, lambda T, R, K: K == 0):
        r = c.rule(T, rng, 99, 1000, keep=keep)
        out.append((r["verdict"], r["gain"], r["p"] <= .025 and r["range"][0] > 0))
    return out


def encounters(T, r, boot=10000):
    """95% range of the gain when whole encounters are drawn again, the Gulf as two (March and April)"""
    names = np.unique(T.block)
    g = np.array([("gulf March" if int(b.split()[1]) < 13605 else "gulf April") if b.startswith("gulf") else b.split()[0] for b in names])
    A, m, u = r["sums"], r["moved sums"], np.unique(g)
    B = np.array([[S[k][g == q].sum() for q in u] for S in (A, m) for k in (1, 0)])
    B = B[:, B[1] > 0]
    C = np.random.default_rng(c.SEED).integers(0, B.shape[1], (boot, B.shape[1]))
    S = B[:, C].sum(-1)
    return B.shape[1], np.percentile(100 * (S[0] / S[1] - S[2] / S[3]), [2.5, 97.5])


def lags(W, T, s, shift=None):
    """(follower, companion, minutes) for every time a whale went after its companion, if it had not gone before it; as in after.py"""
    out = []
    for i, a in enumerate(W):
        if a.group.startswith("bah"):
            continue
        go = {0: np.sort([e - n for e, n in a.dives]) + a.t0, 1: np.sort([e for e, _ in a.dives]) + a.t0}
        for j in T.mate[i]:
            b = W[j]
            for t in np.array([(e if s else e - n) for e, n in b.dives]) + b.t0 - (0 if shift is None else shift[j]):
                m = int(np.floor(t - a.t0))
                if 1 <= m < len(a.down) - 11 and c.near(a, b, np.array([m]), np.clip(np.array([m + a.t0 - b.t0]), 0, len(b.down) - 1))[0]:
                    later, other = go[s][go[s] >= t], go[1 - s][go[1 - s] >= t]
                    if len(later) and (not len(other) or later[0] < other[0]) and not np.isnan(a.down[m:m + 11]).any():
                        out.append((a.name, b.name, later[0] - t))
    return out


def main(folder):
    c.from_depth = aligned
    W = c.load(folder)
    T, rng = c.Table(W), np.random.default_rng(c.SEED)
    kinds = {"all": lambda T, R, K: K >= 0, "companion came up": lambda T, R, K: K == 1, "companion went down": lambda T, R, K: K == 0}
    away = lambda T, R: T.group[R] != "gulf07"
    print("1. Minutes of all whales on one clock, forecast trained on all other dates, 999 moved copies\n" + c.HEAD + "     encounters redrawn")
    for sea, f in (("", lambda T, R: np.ones(len(R), bool)), (", outside the Gulf", away), (", Gulf", lambda T, R: ~away(T, R))):
        for n, k in kinds.items():
            r = c.rule(T, rng, keep=lambda T, R, K, f=f, k=k: f(T, R) & k(T, R, K))
            c.line(n + sea, r)
            e, (lo, hi) = encounters(T, r)
            print(f"{'':52s} {e} encounters redrawn: {lo:+.1f} to {hi:+.1f}")
    print("2. Who went after whom, to the second (Gulf and Dominica)")
    pair = {"4405841", "4405963"}
    for s, n in ((0, "went down"), (1, "came up")):
        real, moved = lags(W, T, s), [lags(W, T, s, c.shifts(W, rng)) for _ in range(199)]
        for lo, hi in ((0, 10), (10, 60), (60, 120), (120, 300)):
            hit = [x for x in real if lo <= 60 * x[2] < hi]
            print(f"  companion {n}, {lo} to {hi} s: {len(hit)} times, by {len({x[0] for x in hit})} different whales; most by one pair:",
                  ", ".join(f"{a} after {b} {k}" for (a, b), k in collections.Counter(x[:2] for x in hit).most_common(2)))
            place = lambda x: "Gulf" if not x[0].startswith("sw") else "Dominica, clock from shared sounds" if x[0][5:8] in ("119", "078", "090", "091") else "Dominica, clock from the log only"
            print("      by place:", ", ".join(f"{k} {v}" for k, v in collections.Counter(map(place, hit)).most_common()), "| chances:", ", ".join(f"{k} {v}" for k, v in collections.Counter(map(place, real)).most_common()))
            rest = lambda L: [x for x in L if {x[0], x[1]} != pair]
            v = np.array([np.mean([lo <= 60 * x[2] < hi for x in rest(m)]) for m in moved]) * len(rest(real))
            print(f"      without the pair 4405841 and 4405963: {sum(lo <= 60 * x[2] < hi for x in rest(real))} times, moved companions {v.mean():.1f} ({np.percentile(v, 2.5):.0f} to {np.percentile(v, 97.5):.0f})")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        W, n = c.load(sys.argv[1]), int(sys.argv[3])
        print(f"{n} made-up seas each, 99 moved copies, seeds not used in the review; a whale answers a companion's departure if it has rested 3 minutes, and never a return")
        with get_context("spawn").Pool(3) as pool:
            for react in (0.0, .25, .5, 1.0):
                R = pool.map(one, [(W, react, 90000 + i) for i in range(n)], chunksize=2)
                for k, name in enumerate(("all cases together", "departures alone")):
                    g = np.array([r[k][1] for r in R])
                    print(f"answers {react:4.0%}, {name:18s}: gain {g.mean():+5.1f}% (middle 90% {np.percentile(g, 5):+.1f} to {np.percentile(g, 95):+.1f}), help seen {np.mean([r[k][2] for r in R]):4.0%}; "
                          + ", ".join(f"{v} {np.mean([r[k][0] == v for r in R]):.0%}" for v in ("HELPS", "HELPS, BUT LITTLE", "TOO SMALL TO MATTER", "UNDECIDED")), flush=True)
