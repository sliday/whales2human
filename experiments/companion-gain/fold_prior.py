"""Chosen after the score, for a comment by @siriusfreak on the pull request.

The planned program starts every whale from the mean dive and rest of all whales (typical(), priors()). These two means were taken over
all dates, also the date being forecast and later ones. Here they are taken anew for every date left out, from cycles that do not touch
that date, and the numbers of the training rows and of the rows forecast are both rebuilt from them.

    python -I fold_prior.py INPUTS
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import companion_gain as c  # noqa: E402
import after_review as a  # noqa: E402

def block(w, minute):
    """the name of the date (Gulf, Bahamas) or encounter (Dominica) at a minute of whale w, as in Table"""
    return w.group if w.group[:3] == "dom" else f"{w.group} {int(w.t0 + minute) // 1440}"


def priors_without(W, g):
    keep = lambda w, L: [(e, n) for e, n in L if g not in (block(w, e), block(w, e - n))]
    D, R = [keep(w, w.dives) for w in W], [keep(w, w.rests) for w in W]
    d = np.mean([np.mean([n for _, n in x]) for x in D if x])
    r = np.mean([np.mean([min(n, c.LONG_REST) for _, n in x]) for x in R if x])
    return (d, 120.0), (r, c.LONG_REST)


class Table(c.Table):
    def own(self):
        """Table.own() of the plan, with the two means and all columns made anew for each date left out"""
        assert self.by == "block"
        self.fold, self.left, means = {}, self.block, []
        for g in np.unique(self.left):
            prior = priors_without(self.W, g)
            means.append((prior[0][0], prior[1][0]))
            cols = [c.own_columns(w, prior) for w in self.W]
            L = np.zeros(len(self.y))
            for s in (0, 1):
                X = np.zeros((len(self.y), cols[0][1 - s].shape[1]))
                for i in range(len(self.W)):
                    k = self.i == i
                    X[k] = cols[i][1 - s][self.m[k]]
                k = self.s == s
                tr = k & (self.left != g)
                mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
                b = c.fit((X[tr] - mu) / sd, self.y[tr], c.OWN_RIDGE)
                L[k] = np.clip(b[0] + (X[k] - mu) / sd @ b[1:], -8, 8)
            self.fold[g] = L
        self.p0 = np.zeros(len(self.y))
        for g, L in self.fold.items():
            k = self.left == g
            self.p0[k] = 1 / (1 + np.exp(-L[k]))
        self.means = np.array(means)


def main(folder):
    for name, make in (("as planned", a.planned), ("all whales on one clock", a.aligned)):
        c.from_depth = make
        W = c.load(folder)
        (d, _), (r, _) = c.priors(W)
        print(f"\n{name}: mean dive and rest of all dates {d:.1f} and {r:.1f} min\n{c.HEAD}")
        for label, table in (("means of all dates", c.Table), ("means without the date", Table)):
            T, rng = table(W), np.random.default_rng(c.SEED)
            for kind, keep in (("both", None), ("came up", lambda T, R, K: K == 1), ("went down", lambda T, R, K: K == 0)):
                q = c.rule(T, rng, keep=keep)
                c.line(f"{label}: {kind}", q)
                n, (lo, hi) = a.encounters(T, q)
                print(f"{'':52s} {n} encounters drawn again: {lo:+.1f} to {hi:+.1f}")
            if label.endswith("the date"):
                lo, hi = T.means.min(0), T.means.max(0)
                print(f"  the means over the dates left out: dive {lo[0]:.1f} to {hi[0]:.1f}, rest {lo[1]:.1f} to {hi[1]:.1f} min; "
                      f"own forecast moved by at most {100 * np.abs(T.p0 - old).max():.1f} points, usually {100 * np.median(np.abs(T.p0 - old)):.2f}")
            else:
                old = T.p0.copy()


if __name__ == "__main__":
    main(sys.argv[1])
