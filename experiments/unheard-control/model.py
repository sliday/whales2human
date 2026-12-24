"""Listening and shared drift in one model of hunting depth. The rules are written out in plan.md.

    python3 model.py clall.txt ten.csv     hunts of the ten dates of T-1369 (S429C, keep private)

plan.py, control.py and score.py use this file. Needs numpy and scipy."""
import csv
import multiprocessing as mp
import os
import sys
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import numpy as np  # noqa: E402
from scipy.linalg import cho_factor, cho_solve  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "companion-depth"))
MARCH = ("4400837", "4405841", "4405843", "4405963")
APRIL = ("4400829", "4405883", "4405910", "4405922")
START, END = 1175032200, 1175212800  # 27 March 21:50 to 30 March 00:00 UTC, 2007
LEAD, RECENT = 900, 3600


class Group:
    """Hunts of whales on common clocks. day: independent sets of whales. leaves, back in seconds, y in metres."""

    def __init__(self, rows, finished=False):
        rows = sorted(rows, key=lambda r: (r[0], r[2]))
        self.day = np.array([r[0] for r in rows])
        self.who = np.array([r[1] for r in rows])
        self.leaves = np.array([r[2] for r in rows], float)
        self.back = np.array([r[3] for r in rows], float)
        self.y = np.array([r[4] for r in rows], float)
        n = len(rows)
        self.H = np.zeros((n, n))
        for i in range(n):
            last = []
            for a in np.unique(self.who[self.day == self.day[i]]):
                k = np.flatnonzero((self.who == a) & (self.leaves <= self.leaves[i] - LEAD))
                if a != self.who[i] and len(k):
                    k = k[-1]
                    gap = self.leaves[i] - self.back[k]
                    if gap <= RECENT and not (finished and gap < 0):
                        last.append(k)
            for k in last:
                self.H[i, k] = 1 / len(last)
        whales = np.unique(self.who)
        self.X = (self.who[:, None] == whales).astype(float)
        self.blocks = [np.flatnonzero(self.day == d) for d in np.unique(self.day)]
        self.dt = np.abs(self.leaves[:, None] - self.leaves) / 3600
        self.same = self.who[:, None] == self.who
        self.cases = int((self.H.sum(1) > 0).sum())

    def cov(self, p, i):
        """p: log sd of the shared drift, its log hours, log sd of own drift, its log hours, log sd of noise."""
        q = np.exp(p)
        dt = self.dt[np.ix_(i, i)]
        return (q[0] ** 2 * np.exp(-dt / q[1]) + q[2] ** 2 * np.exp(-dt / q[3]) * self.same[np.ix_(i, i)]
                + q[4] ** 2 * np.eye(len(i)))

    def nll(self, p, b, y):
        """Minus log likelihood, whale means fitted by generalised least squares. (I - bH)(y - mean) = drifts + noise."""
        A, c, r, logdet = 0, 0, 0, 0
        for i in self.blocks:
            L = np.eye(len(i)) - b * self.H[np.ix_(i, i)]  # determinant 1: hunts only follow earlier ones
            f = cho_factor(self.cov(p, i), lower=True, check_finite=False)
            LX, Ly = L @ self.X[i], L @ y[i]
            S = cho_solve(f, np.column_stack([LX, Ly]), check_finite=False)
            A, c, r = A + LX.T @ S[:, :-1], c + LX.T @ S[:, -1], r + Ly @ S[:, -1]
            logdet += 2 * np.log(np.diag(f[0])).sum()
        return .5 * (logdet + r - c @ np.linalg.solve(A, c))

    def fit(self, y, b=None, start=None):
        """Best parameters. b fixed if given. Bounds keep the drifts between half an hour and four days."""
        s = y.std()
        lo = np.log([s / 100, .5, s / 100, .5, s / 20])
        hi = np.log([s * 3, 96, s * 3, 96, s * 3])
        starts = [start] if start is not None else [np.log([s * a, h, s * .4, 6, s * .7]) for a, h in ((.5, 3), (.2, 12))]
        best = None
        for p0 in starts:
            p0 = np.clip(p0[:5], lo + 1e-3, hi - 1e-3)
            if b is None:
                f, x0, bd = (lambda v: self.nll(v[:5], v[5], y)), np.r_[p0, 0], [*zip(lo, hi), (-.95, .95)]
            else:
                f, x0, bd = (lambda v: self.nll(v, b, y)), p0, [*zip(lo, hi)]
            r = minimize(f, x0, method="L-BFGS-B", bounds=bd)
            if best is None or r.fun < best.fun:
                best = r
        return best

    def made(self, p, b, rng):
        """Depths of whales that drift by p and listen with pull b. Means are left at zero: the fit removes them."""
        y = np.empty(len(self.y))
        for i in self.blocks:
            e = np.linalg.cholesky(self.cov(p, i)) @ rng.normal(size=len(i))
            y[i] = np.linalg.solve(np.eye(len(i)) - b * self.H[np.ix_(i, i)], e)
        return y

    def test(self, y):
        """Estimate of b and the signed root of the likelihood ratio, positive when b > 0."""
        free, none = self.fit(y), self.fit(y, 0)
        return free.x[5], np.sign(free.x[5]) * np.sqrt(max(0, 2 * (none.fun - free.fun))), free, none


def gulf(path, whales, window=(START, END), **k):
    rows = [("2007", r["whale"], float(r["leaves"]), float(r["back"]), float(r["depth_m"])) for r in csv.DictReader(open(path))
            if r["whale"] in whales and window[0] <= float(r["leaves"]) <= window[1]]
    return Group(rows, **k)


def table(clicks_path, out):
    """Hunts of the ten dates of T-1369, with its reader, clocks and hunting depth. Keep the file private: S429C has no licence."""
    import companion_depth as cd
    clicks = cd.read(clicks_path, {t for c in cd.CLOCK.values() for t in c})
    with open(out, "w") as f:
        print("day,whale,leaves,back,depth_m,first_click", file=f)
        for date, clock in cd.CLOCK.items():
            for tag, shift in clock.items():
                for h in cd.hunts(clicks[tag], shift):
                    if date != "2002-09-11" or h[0] >= cd.AIRGUNS_END:
                        print(date, tag, *(f"{v:.3f}" for v in (h[5], h[1], h[2], h[0])), sep=",", file=f)


def ten(path, **k):
    return Group([(r["day"], r["whale"], float(r["leaves"]), float(r["back"]), float(r["depth_m"]))
                  for r in csv.DictReader(open(path))], **k)


G = {}


def one(job):
    name, p, b, seed = job
    g = G[name]
    est, root, *_ = g.test(g.made(np.array(p), b, np.random.default_rng(seed)))
    return est, root


def run(jobs):
    with mp.get_context("fork").Pool(8) as pool:
        return np.array(pool.map(one, jobs, chunksize=2))


if __name__ == "__main__":
    table(*sys.argv[1:3])
