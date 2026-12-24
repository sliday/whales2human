"""Chosen after the score, for a point raised three times by @DenisSergeevitch in review.

Rule 6 of the plan trains the own forecast on every minute of the other dates. The planned program (Table.known) trains it only on
minutes at which a companion within reach is on record. Here it is trained on every minute, as the plan says. The cases, the moved
companions and everything else stay as they were.

    python -I every_minute.py INPUTS            the score and its two halves, both ways of training, about ten minutes
    python -I every_minute.py INPUTS rows       every planned row, trained on every minute, and how often whales followed
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import companion_gain as c  # noqa: E402
import after_review as a  # noqa: E402
import fold_prior as f  # noqa: E402


def every(base):
    class Every(base):
        def known(self, i, m):
            return np.ones(len(m), bool)

        def own(self):
            """train on all minutes, then keep the rows that the planned program scores"""
            super().own()
            k = np.zeros(len(self.y), bool)
            for i in range(len(self.W)):
                q = self.i == i
                k[q] = base.known(self, i, self.m[q])
            self.all, self.kept = len(k), int(k.sum())
            for name in ("group", "i", "m", "y", "s", "block", "left", "p0"):
                setattr(self, name, getattr(self, name)[k])
            self.fold = {g: L[k] for g, L in self.fold.items()}
    return Every


KINDS = (("both", None), ("came up", lambda T, R, K: K == 1), ("went down", lambda T, R, K: K == 0),
         ("both, outside the Gulf", lambda T, R, K: T.group[R] != "gulf07"),
         ("went down, outside the Gulf", lambda T, R, K: (K == 0) & (T.group[R] != "gulf07")),
         ("both, without the Bahamas", lambda T, R, K: ~np.char.startswith(T.group[R].astype(str), "bah")),
         ("went down, without the Bahamas", lambda T, R, K: (K == 0) & ~np.char.startswith(T.group[R].astype(str), "bah")))


def main(folder):
    for name, make in (("as planned", a.planned), ("all whales on one clock", a.aligned)):
        c.from_depth = make
        W = c.load(folder)
        for label, table in (("companion on record", c.Table), ("every minute", every(c.Table)), ("every minute, means without the date", every(f.Table))):
            T, rng = table(W), np.random.default_rng(c.SEED)
            T.own()
            print(f"\n{name}; trained on: {label}; {getattr(T, 'all', len(T.y))} minutes of whales, {len(T.y)} of them with a companion on record\n{c.HEAD}")
            for kind, keep in KINDS:
                q = c.rule(T, rng, keep=keep)
                c.line(kind, q)
                R, K, J, y, p0, p1, _ = q["raw"]
                k = np.ones(len(R), bool) if keep is None else keep(T, R, K)
                n, (lo, hi) = a.encounters(T, q)
                print(f"{'':52s} {n} encounters drawn again: {lo:+.1f} to {hi:+.1f}; followed {100 * y[k].mean():.1f}%, own forecast {100 * p0[k].mean():.1f}%, "
                      f"squared error of the own forecast {((p0 - y)[k] ** 2).mean():.4f}", flush=True)


def points(T, s, draws=199, boot=4000):
    """part 1 of after.py: how often it followed, in points above its own forecast, less the same for moved companions"""
    rng = np.random.default_rng(c.SEED)
    _, date = np.unique(T.block, return_inverse=True)
    d = date.max() + 1

    def tab(shift=None):
        R, K, _ = c.cases(T, shift)
        R = R[K == s]
        return np.array([np.bincount(date[R], (T.y - T.p0)[R], d), np.bincount(date[R], minlength=d)])
    A, M = tab(), np.array([tab(c.shifts(T.W, rng)) for _ in range(draws)])
    m, C = M.mean(0), rng.integers(0, d, (boot, d))
    v, null = A[0].sum() / A[1].sum(), M[:, 0].sum(1) / M[:, 1].sum(1)
    g = 100 * (A[0][C].sum(1) / A[1][C].sum(1) - m[0][C].sum(1) / m[1][C].sum(1))
    p = min(1, 2 * min((null >= v).mean(), (null <= v).mean()) + 1 / (draws + 1))
    return f"{A[1].sum():.0f} cases, {100 * (v - null.mean()):+.1f} points above a moved companion ({np.percentile(g, 2.5):+.1f} to {np.percentile(g, 97.5):+.1f}), p two-sided {p:.3f}"


def rows(folder):
    old = c.Table
    c.from_depth = a.aligned
    W = c.load(folder)
    print("How often it followed, all whales on one clock")
    for label, table in (("companion on record", old), ("every minute", every(old))):
        T = table(W)
        T.own()
        for s, n in ((1, "came up"), (0, "went down")):
            print(f"  trained on: {label}; companion {n}: {points(T, s)}", flush=True)
    c.from_depth, c.Table = a.planned, every(old)
    print("\nThe planned score and all planned rows, minutes as planned, trained on every minute", flush=True)
    c.score(c.load(folder))


if __name__ == "__main__":
    (rows if sys.argv[2:] == ["rows"] else main)(sys.argv[1])
