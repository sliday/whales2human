"""Second program for experiments/lead-placebo-interval-plan.md.

Imports neither lead_placebo.py nor lead_placebo_interval.py. It takes the reader and the
silences from wearer_join_interval_check.py, which was written for the T-737 audit without
either of them. Python 3.11+ and numpy.

    python3 -s -E experiments/lead_placebo_interval_check.py "$D" --ranges
    python3 -s -E experiments/lead_placebo_interval_check.py "$D" --tau 0.3 [--studies 1000] [--procs 3]

Differences from the first program: its own silences and covariates, draws by cumulative
probability with another seed, refits in small blocks of rows with fresh curvature for
every group, and the profile by a direct search over both cues.
"""
import argparse
import importlib.util
import math
import multiprocessing as mp
import os
from collections import Counter
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "base", Path(__file__).resolve().parent / "wearer_join_interval_check.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
SEC, between = base.SEC, base.between
T = {13: 2.160369, 14: 2.144787, 12: 2.178813}


def table(root):
    """Per start: distinct covariate rows, their counts, the row that started, date, whale."""
    tags = base.read(root)
    date = {t: Counter(r["day"] for r in rs if r["day"]).most_common(1)[0][0]
            for t, rs in tags.items()}
    bad = base.twins(tags, date)
    out = []
    for t, rows in tags.items():
        sil = base.silences(rows, bad) if any(r["own"] == "1.0" for r in rows) else []
        if not sil:
            continue
        z, length, hit = (np.array(c) for c in zip(*sil))
        oth = [r for r in rows if r["own"] == "0.0"]
        own = [r for r in rows if r["own"] == "1.0"]
        ons = np.sort(np.array([r["t0"] for r in oth], np.int64))
        ends = np.sort(np.array([r["t1"] for r in oth if r["whole"]], np.int64))
        mine = np.sort(np.array([r["t1"] for r in own if r["whole"] and r["i"] not in bad],
                                np.int64))
        name = Counter(r["idn"] for r in own).most_common(1)[0][0]
        for i in np.flatnonzero(hit):
            risk = np.flatnonzero(length >= length[i])
            now = z[risk] + length[i]
            x = np.column_stack([
                between(ons, now - SEC, now) > 0, between(ons, now, now + SEC) > 0,
                between(ends, now - 2 * SEC, now) > 0,
                np.log1p(between(ends, now - 60 * SEC, now - 2 * SEC)),
                np.log1p(between(ons, now - 60 * SEC, now - SEC)),
                np.log1p(between(mine, now - 60 * SEC, now))]).astype(float)
            u, inv, n = np.unique(x, axis=0, return_inverse=True, return_counts=True)
            me = int(inv.ravel()[np.flatnonzero(risk == i)[0]])
            out.append((u, n, me, date[t], name))
    return out


class Model:
    def __init__(self, data, lam=1.0, rows=3000):
        self.lam, self.n = lam, len(data)
        self.day = np.array([d[3] for d in data])
        self.who = np.array([d[4] for d in data])
        self.seen = np.array([d[0][d[2]] for d in data])
        self.data = data
        self.blocks, cur, size = [], [], 0
        for e, d in enumerate(data):
            cur.append(e)
            size += len(d[0])
            if size >= rows or e == self.n - 1:
                X = np.vstack([data[k][0] for k in cur])
                m = np.concatenate([data[k][1] for k in cur]).astype(float)
                w = np.array([len(data[k][0]) for k in cur])
                at = np.r_[0, np.cumsum(w)[:-1]]
                self.blocks.append((X, m, at, np.repeat(np.arange(len(cur)), w), np.array(cur)))
                cur, size = [], 0

    def moments(self, B, keep):
        """For each column of B: summed expected covariates and curvature over kept starts."""
        G = B.shape[1]
        E, H = np.zeros((G, 6)), np.zeros((G, 6, 6))
        for X, m, at, ev, idx in self.blocks:
            w = m[:, None] * np.exp(X @ B)
            w /= np.add.reduceat(w, at)[ev]
            k = keep[idx]
            for g in range(G):
                wx = w[:, g, None] * X
                mean = np.add.reduceat(wx, at)
                row = k[ev, g]
                E[g] += k[:, g] @ mean
                H[g] += (wx * row[:, None]).T @ X - (mean * k[:, g, None]).T @ mean
        return E, H

    def gradient(self, B, keep):
        E = np.zeros((B.shape[1], 6))
        for X, m, at, ev, idx in self.blocks:
            w = m[:, None] * np.exp(X @ B)
            w *= (keep[idx] / np.add.reduceat(w, at))[ev]
            E += w.T @ X
        return E

    def solve(self, seen, keep=None, b=None):
        keep = np.ones((self.n, 1)) if keep is None else keep.astype(float)
        G = keep.shape[1]
        B = np.repeat((np.zeros(6) if b is None else b)[:, None], G, 1)
        want = keep.T @ seen
        for turn in range(60):
            E, H = self.moments(B, keep)
            inv = np.linalg.inv(H + self.lam * np.eye(6))
            for _ in range(4):
                step = np.einsum("gij,gj->gi", inv, want - E - self.lam * B.T)
                B = B + step.T
                if abs(step).max() < 1e-6:
                    return B
                E = self.gradient(B, keep)
        raise RuntimeError("no convergence")

    def errors(self, seen, b, labels):
        out = []
        for lab in labels:
            names = sorted(set(lab))
            B = self.solve(seen, np.array([lab != g for g in names]).T, b)
            v, n = B[0] - B[1], len(names)
            out.append(math.sqrt((n - 1) / n * ((v - v.mean()) ** 2).sum()))
        return out

    def value(self, b):
        s = sum(np.log(np.add.reduceat(m * np.exp(X @ b), at)).sum()
                for X, m, at, _, _ in self.blocks)
        return (self.seen @ b).sum() - s - self.lam / 2 * b @ b


def tied(M, seen):
    """Best fit with the same coefficient on both cues, by Newton in five directions."""
    P = np.vstack([np.eye(5)[0], np.eye(5)])
    b, keep = np.zeros(5), np.ones((M.n, 1))
    for _ in range(50):
        E, H = M.moments((P @ b)[:, None], keep)
        g = P.T @ (seen.sum(0) - E[0] - M.lam * P @ b)
        step = np.linalg.solve(P.T @ (H[0] + M.lam * np.eye(6)) @ P, g)
        b = b + step
        if abs(step).max() < 1e-9:
            return P @ b
    raise RuntimeError("no convergence")


def ranges(data):
    big = Counter(d[3] for d in data).most_common(1)[0][0]
    for name, part, lam in (("as published", data, 1.0), ("no penalty", data, 0.0),
                            (f"without {big}", [d for d in data if d[3] != big], 1.0)):
        M = Model(part, lam)
        b = M.solve(M.seen)[:, 0]
        d = b[0] - b[1]
        _, H = M.moments(b[:, None], np.ones((M.n, 1)))
        A = np.linalg.inv(H[0] + lam * np.eye(6))
        sm = math.sqrt(A[0, 0] + A[1, 1] - 2 * A[0, 1])
        sd, sw = M.errors(M.seen, b, (M.day, M.who))
        nd, nw = len(set(M.day)), len(set(M.who))
        print(f"{name}: starts {M.n}, heard {int(M.seen[:, 0].sum())}, not yet heard "
              f"{int(M.seen[:, 1].sum())}, ratio {math.exp(d):.4f}")
        print(f"  errors: independent {sm:.4f}, by date {sd:.4f}, by whale {sw:.4f}")
        for lab, se, q in (("dates, t", sd, T[nd - 1]), ("whales, t", sw, T[nw - 1])):
            print(f"  {lab:10s} {math.exp(d - q * se):.4f} to {math.exp(d + q * se):.4f}")


_S = {}


def study(job):
    level, tau, s = job
    M, b0 = _S["M"], _S["b0"]
    rng = np.random.default_rng([865, level, int(round(tau * 100)), s])
    lab = (M.day, M.who)[level]
    move = {g: rng.normal(0, tau) / 2 for g in sorted(set(lab))}
    seen = np.empty((M.n, 6))
    for e, (x, n, *_rest) in enumerate(M.data):
        p = np.cumsum(n * np.exp(x @ b0 + move[lab[e]] * (x[:, 0] - x[:, 1])))
        seen[e] = x[min(np.searchsorted(p, rng.random() * p[-1], "right"), len(p) - 1)]
    b = M.solve(seen, None, b0)[:, 0]
    return (b[0] - b[1], *M.errors(seen, b, (M.day, M.who)))


def alarms(data, tau, studies, procs):
    M = Model(data)
    b = M.solve(M.seen)[:, 0]
    d = b[0] - b[1]
    sd, sw = M.errors(M.seen, b, (M.day, M.who))
    _S.update(M=M, b0=tied(M, M.seen))
    print(f"spread {tau}: no direction at HR {math.exp(_S['b0'][0]):.4f}, {studies} studies")
    with mp.get_context("fork").Pool(procs) as pool:
        for level, name in enumerate(("dates differ", "whales differ")):
            r = np.array(pool.map(study, [(level, tau, s) for s in range(studies)], chunksize=10))
            e, jd, jw = r.T

            def pc(hit):
                p = hit.mean()
                return f"{100 * p:.1f}% (+/- {196 * math.sqrt(p * (1 - p) / studies):.1f})"
            print(f"  {name}: mean error by date {jd.mean():.4f}; dates, 1.96 {pc(e > 1.96 * jd)}; "
                  f"whales, 1.96 {pc(e > 1.96 * jw)}; calibrated p by date {pc(e / jd >= d / sd)}, "
                  f"by whale {pc(e / jw >= d / sw)}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--ranges", action="store_true")
    ap.add_argument("--tau", type=float)
    ap.add_argument("--studies", type=int, default=1000)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    rows = table(a.root)
    if a.ranges:
        ranges(rows)
    if a.tau is not None:
        alarms(rows, a.tau, a.studies, a.procs)
