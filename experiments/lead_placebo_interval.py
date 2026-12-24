"""Does T-865's "directional" verdict survive a sounder range?

Implements experiments/lead-placebo-interval-plan.md. Needs Python 3.11+ and numpy.

    python3 -s -E experiments/lead_placebo_interval.py "$D" [--studies 2000] [--procs 10]
    python3 -s -E experiments/lead_placebo_interval.py "$D" --tau 0.4      # another spread

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv, as for
lead_placebo.py, whose own code builds the silences, risk sets and covariates here.
"""
import argparse
import contextlib
import csv
import importlib.util
import io
import math
import multiprocessing as mp
import os
from collections import Counter
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")         # one thread per process, before numpy loads

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
SEED = 20261223
Z = 1.96
T13, T14 = 2.160369, 2.144787              # Student t, 97.5%, 13 and 14 degrees of freedom
C = np.array([1.0, -1.0, 0, 0, 0, 0])      # heard minus not yet heard


class Cox:
    """One row per distinct covariate vector in each risk set, with its multiplicity."""

    def __init__(self, sets, dates, whales, lam=1.0):
        X, m, ev, obs = [], [], [], []
        for e, s in enumerate(sets):
            for k, mu in Counter(map(tuple, s[1])).items():
                X.append(k)
                m.append(mu)
                ev.append(e)
            obs.append(s[1][0])
        self.X, self.m = np.array(X, float), np.array(m, float)
        self.ev, self.obs = np.array(ev), np.array(obs, float)
        self.at = np.flatnonzero(np.r_[True, self.ev[1:] != self.ev[:-1]])
        self.outer = (self.X[:, :, None] * self.X[:, None, :]).reshape(len(X), -1)
        self.p, self.lam = self.X.shape[1], lam
        self.groups = []                   # (names, group of each start, mask rows x groups)
        for lab in (dates, whales):
            names = sorted(set(lab))
            g = np.array([names.index(x) for x in lab])
            self.groups.append((names, g, g[self.ev][:, None] == np.arange(len(names))))
        own = np.add.reduceat(self.m[:, None] * self.X, self.at)
        self.expect = own / np.add.reduceat(self.m, self.at)[:, None]

    def parts(self, b):
        w = self.m * np.exp(self.X @ b)
        S = np.add.reduceat(w, self.at)
        w /= S[self.ev]
        mean = np.add.reduceat(w[:, None] * self.X, self.at)
        sq = np.add.reduceat(w[:, None] * self.outer, self.at).reshape(-1, self.p, self.p)
        return np.log(S), mean, sq - mean[:, :, None] * mean[:, None, :]

    def value(self, b):
        return (self.obs @ b).sum() - self.parts(b)[0].sum() - self.lam / 2 * b @ b

    def fit(self, obs, b=None, delta=None):
        """Newton. delta: hold heard minus not yet heard at this value."""
        b = np.zeros(self.p) if b is None else b.copy()
        T = np.eye(self.p)
        if delta is not None:
            b[0] = b[1] + delta
            T = T[:, 1:].copy()
            T[0, 0] = 1                    # both cues move together
        for _ in range(100):
            _, mean, cov = self.parts(b)
            g = (obs - mean).sum(0) - self.lam * b
            H = cov.sum(0) + self.lam * np.eye(self.p)
            step = T @ np.linalg.solve(T.T @ H @ T, T.T @ g)
            b += step
            if np.abs(step).max() < 1e-6:
                return b
        raise RuntimeError("no convergence")

    def left_out(self, obs, b, which):
        """delta without each group, all refits at once, curvature held at b."""
        names, g, own = self.groups[which]
        cov = self.parts(b)[2]
        full = cov.sum(0) + self.lam * np.eye(self.p)
        inv = np.linalg.inv(np.array([full - cov[g == k].sum(0) for k in range(len(names))]))
        want = np.array([obs[g != k].sum(0) for k in range(len(names))]).T
        B = np.repeat(b[:, None], len(names), 1)
        for _ in range(300):
            w = self.m[:, None] * np.exp(self.X @ B)
            w /= np.add.reduceat(w, self.at)[self.ev]
            w[own] = 0
            step = np.einsum("kij,jk->ik", inv, want - self.X.T @ w - self.lam * B)
            B += step
            if np.abs(step).max() < 1e-6:
                return C @ B
        raise RuntimeError("no convergence")

    def errors(self, obs, b):
        """Independent-starts and date-sandwich errors of delta."""
        _, mean, cov = self.parts(b)
        A = np.linalg.inv(cov.sum(0) + self.lam * np.eye(self.p))
        names, g, _ = self.groups[0]
        s = np.array([(obs - mean)[g == k].sum(0) for k in range(len(names))])
        n = len(names)
        return math.sqrt(C @ A @ C), math.sqrt(C @ A @ s.T @ s @ A @ C * n / (n - 1))

    def dates_for(self, obs):
        """T-865's guard: at least half of the dates with 10 starts favour heard."""
        names, g, _ = self.groups[0]
        yes = n = 0
        for k in range(len(names)):
            if (g == k).sum() >= 10:
                n += 1
                O, E = obs[g == k].sum(0), self.expect[g == k].sum(0)
                yes += O[0] * E[1] > O[1] * E[0]
        return 2 * yes >= n


def jack_se(v):
    n = len(v)
    return math.sqrt((n - 1) / n * ((v - v.mean()) ** 2).sum())


_S = {}


def study(M, b0, level, tau, rng):
    """One world without direction: redraw which silence ends at every start."""
    shift = 0.0
    if tau:
        names, g, _ = M.groups[level]
        shift = (tau * rng.standard_normal(len(names)))[g][M.ev]
    eta = M.X @ b0 + shift / 2 * (M.X[:, 0] - M.X[:, 1]) + np.log(M.m)
    z = eta - np.log(rng.exponential(size=len(eta)))
    pick = np.flatnonzero(z == np.maximum.reduceat(z, M.at)[M.ev])
    return M.X[pick]


def simulate(job):
    world, level, tau, first, count, short = job
    M, b0 = _S["M"], _S["b0"]
    out = []
    for s in range(first, first + count):
        obs = study(M, b0, level, tau, np.random.default_rng([SEED, world, s]))
        b = M.fit(obs, b0)
        sd = jack_se(M.left_out(obs, b, 0))
        sw = 0.0 if short else jack_se(M.left_out(obs, b, 1))
        out.append((C @ b, sd, sw, M.dates_for(obs)))
    return out


def spread(pool, world, level, tau, n, short=False):
    jobs = [(world, level, tau, k, min(20, n - k), short) for k in range(0, n, 20)]
    return np.array([x for part in pool.imap(simulate, jobs) for x in part], float)


def wilson(k, n):
    p = k / n
    mid = (p + Z * Z / (2 * n)) / (1 + Z * Z / n)
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / (1 + Z * Z / n)
    return mid - half, mid + half


def build(root):
    spec = importlib.util.spec_from_file_location("lead_placebo", HERE / "lead_placebo.py")
    L = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(L)
    with contextlib.redirect_stdout(io.StringIO()):
        rows, date = L.load(str(root))
        L.flag_duplicates(rows, date)
        ivs, _ = L.build_intervals(rows, date)
    by = {}
    for w in rows:
        by.setdefault(w.tag, []).append(w)
    sets = L.risk_sets(ivs, {t: L.Tag(r) for t, r in by.items()}, [(-1, 0), (0, 1)])
    whale = {}
    with open(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv", newline="",
              encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Focal"].strip() == "1.0":
                whale.setdefault(r["Tag"], r["IDN"].strip())
    return sets, [date[s[0]] for s in sets], [whale[s[0]] for s in sets]


def show(d, se, q):
    return f"{math.exp(d - q * se):.4f} to {math.exp(d + q * se):.4f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--studies", type=int, default=2000)
    ap.add_argument("--procs", type=int, default=10)
    ap.add_argument("--tau", type=float, help="skip the matching and use this spread")
    a = ap.parse_args()
    sets, dates, whales = build(a.root)
    M = Cox(sets, dates, whales)
    b = M.fit(M.obs)
    d = C @ b
    left, leftw = M.left_out(M.obs, b, 0), M.left_out(M.obs, b, 1)
    sd, sw = jack_se(left), jack_se(leftw)
    got = (len(sets), int(M.obs[:, 0].sum()), int(M.obs[:, 1].sum()), f"{math.exp(b[0]):.2f}",
           f"{math.exp(b[1]):.2f}", f"{math.exp(d):.2f}",
           *(f"{math.exp(d + s * Z * e):.2f}" for e in (sd, sw) for s in (-1, 1)))
    print("gate:", *got)
    if got != (959, 262, 272, "2.99", "1.91", "1.57", "1.12", "2.19", "1.06", "2.31"):
        raise SystemExit("GATE FAILED")
    print("gate PASS")

    sm, ss = M.errors(M.obs, b)
    top = M.value(b)
    ends = []
    for sign in (-1, 1):
        x, y = d, d + 1.5 * sign
        for _ in range(30):
            mid = (x + y) / 2
            x, y = (mid, y) if top - M.value(M.fit(M.obs, b, mid)) < 1.92 else (x, mid)
        ends.append((x + y) / 2)
    ranges = {"profile": tuple(ends), "date sandwich, t": (d - T13 * ss, d + T13 * ss),
              "date jackknife, t": (d - T13 * sd, d + T13 * sd),
              "whale jackknife, t": (d - T14 * sw, d + T14 * sw)}
    if a.tau is None:
        print(f"\nPart A, ratio {math.exp(d):.4f}, delta {d:.6f}")
        print(f"  published, dates, 1.96   SE {sd:.4f}  {show(d, sd, Z)}")
        print(f"  published, whales, 1.96  SE {sw:.4f}  {show(d, sw, Z)}")
        print(f"  independent starts       SE {sm:.4f}  {show(d, sm, Z)}")
        print(f"  date sandwich            SE {ss:.4f}")
        for k, (x, y) in ranges.items():
            print(f"  {k:24s}            {math.exp(x):.4f} to {math.exp(y):.4f}")
    wide = max(ranges, key=lambda k: ranges[k][1] - ranges[k][0])
    lo, hi = ranges[wide]
    print(f"replacement range: {wide}, {math.exp(lo):.4f} to {math.exp(hi):.4f}")

    b0 = M.fit(M.obs, b, 0.0)
    print(f"no direction: both cues at HR {math.exp(b0[0]):.4f}")
    _S.update(M=M, b0=b0)
    with mp.get_context("fork").Pool(a.procs) as pool:
        tau = a.tau
        if tau is None:
            grid = [k / 10 for k in range(11)]
            means = [spread(pool, 100 + k, 0, t, 200, True)[:, 1].mean()
                     for k, t in enumerate(grid)]
            tau = grid[int(np.argmin([abs(x - sd) for x in means]))]
            print("mean date-jackknife error by spread:",
                  ", ".join(f"{t} {x:.4f}" for t, x in zip(grid, means)))
        print(f"spread used: {tau}\n\nPart B, {a.studies} studies per world, 2.5% meant")
        ps = []
        for world, (name, level, t) in enumerate((("alike", 0, 0.0), ("dates differ", 0, tau),
                                                  ("whales differ", 1, tau))):
            if a.tau is not None and world == 0:
                continue
            r = spread(pool, world, level, t, a.studies)
            e, jd, jw, ok = r.T
            print(f"{name}: true spread {e.std(ddof=1):.4f}, mean error by date {jd.mean():.4f}, "
                  f"by whale {jw.mean():.4f}")
            for label, hit in (("T-865's rule", (e - Z * jd > 0) & (ok == 1)),
                               ("dates, 1.96", e - Z * jd > 0), ("dates, t", e - T13 * jd > 0),
                               ("whales, 1.96", e - Z * jw > 0), ("whales, t", e - T14 * jw > 0)):
                k = int(hit.sum())
                x, y = wilson(k, len(r))
                tail = ""
                if label == "T-865's rule":
                    tail = ("  TOO MANY" if x > .04 else "  ADEQUATE" if y < .04
                            else "  UNRESOLVED")
                print(f"  {label:13s} says directional in {100 * k / len(r):.2f}% "
                      f"({100 * x:.2f} to {100 * y:.2f}){tail}")
            pd, pw = float((e / jd >= d / sd).mean()), float((e / jw >= d / sw).mean())
            print(f"  calibrated p: by date {pd:.4f}, by whale {pw:.4f}")
            if world:
                ps += [pd, pw]
    verdict = ("FALLS, inconclusive by T-865's rule" if lo <= 0 else
               "STANDS" if max(ps) <= 0.025 else "FRAGILE")
    print(f"\nVERDICT on directional: {verdict} (largest calibrated p {max(ps):.4f})")


if __name__ == "__main__":
    main()
