"""Second program for vowel-length-plan.md. Shares no code with vowel_length.py.

Reads the tables with pandas, builds bouts by a merge, fits the bout model with dummy columns,
the mixed model by maximising the full REML likelihood, and finds the dip by linear programs.

python experiments/vowel_length_check.py INPUTS
"""
import hashlib
import io
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import linprog, minimize
from scipy.stats import t as student

root = sys.argv[1]


def source(name):
    """The bytes of one input, refused if missing or not the listed version. Written apart from the first program."""
    listed = dict(reversed(line.split()) for line in pathlib.Path(__file__).with_name("vowel-length.sha256").read_text().splitlines())
    path = pathlib.Path(root) / name
    if name not in listed or not path.is_file():
        sys.exit(f"refused, missing or not listed: {name}")
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != listed[name]:
        sys.exit(f"refused, not the listed version: {name} {digest}")
    print("verified", digest, name)
    return io.BytesIO(data)


s19 = pd.read_csv(source("S19A/retag.csv"), encoding="utf-8-sig", usecols=["Tag", "TsTo", "Duration", "Focal", "codaNUM2018"], low_memory=False)
own = s19[s19.Focal == 1].sort_values(["Tag", "TsTo"]).copy()
end = (own.TsTo + own.Duration).groupby(own.Tag).shift()
own["bout"] = (~(own.TsTo - end < 10)).cumsum()
lab = pd.read_csv(source("S58B/codamd.csv"), encoding="utf-8-sig")
d = lab[(lab.codatype == "1+1+3") & lab.handv.isin(["a", "i"]) & lab.whale.isin(["ATWOOD", "FORK", "PINCHY", "TBB"])]
d = d.merge(own[["codaNUM2018", "Tag", "TsTo", "bout"]], left_on="codanum", right_on="codaNUM2018", validate="1:1").sort_values(["Tag", "TsTo"]).reset_index(drop=True)
d["i"] = (d.handv == "i").astype(float)
print(len(d), "codas,", d.bout.nunique(), "bouts")

y, x, whale = d.Duration.to_numpy(), d.i.to_numpy(), pd.get_dummies(d.whale).to_numpy(float)
X = np.column_stack([np.ones(len(y)), x])
Z = np.hstack([whale, whale * x[:, None]])


def minus_reml(q, full=False):
    a, b, c, s = np.exp(q[0]), q[1], np.exp(q[2]), np.exp(q[3])
    L = np.array([[a, 0], [b, c]])
    G = np.kron(L @ L.T, np.eye(4))
    H = Z @ G @ Z.T + s * s * np.eye(len(y))
    R = np.linalg.cholesky(H)
    u, v = np.linalg.solve(R, X), np.linalg.solve(R, y)
    A = u.T @ u
    B = np.linalg.solve(A, u.T @ v)
    if full:
        return B[1], B[1] / np.sqrt(np.linalg.inv(A)[1, 1])
    e = v - u @ B
    return np.log(np.diag(R)).sum() + np.linalg.slogdet(A)[1] / 2 + e @ e / 2


fit = minimize(minus_reml, [-2.5, -.02, -3, -2], method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-6, maxiter=600))
print("published model: %.4f s, t = %.2f" % minus_reml(fit.x, True))


def slope(f):
    D = np.column_stack([f.i, pd.get_dummies(f.bout).to_numpy(float)])
    return np.linalg.lstsq(D, f.Duration.to_numpy(), rcond=None)[0][0]


m = d[d.groupby("bout").i.transform("nunique") == 2]
b = slope(m)
left = np.array([slope(m[m.bout != k]) for k in m.bout.unique()])
n = len(left)
half = student.ppf(.975, n - 1) * np.sqrt((n - 1) ** 2 / n * left.var(ddof=1))
rng = np.random.default_rng(77)
parts = [(f.i.to_numpy() - f.i.mean(), f.Duration.to_numpy() - f.Duration.mean()) for _, f in m.groupby("bout")]
bottom = sum(p @ p for p, _ in parts)
draw = np.array([sum(np.roll(p, rng.integers(len(p))) @ q for p, q in parts) / bottom for _ in range(20000)])
print(f"inside a bout: {b:+.4f} s [{b - half:+.4f}, {b + half:+.4f}], p = {np.mean(np.r_[True, abs(draw) >= abs(b) - 1e-12]):.4f}, {n} bouts, {len(m)} codas")

g = d.groupby("bout")
turn = (g.i.diff().abs() == 1) & (d.TsTo - (d.TsTo + d.Duration).shift() < 10)
jump = d.Duration.diff()[turn] * g.i.diff()[turn]
print(f"where the label changes: {jump.mean():+.4f} s, {turn.sum()} changes, i shorter in {(jump < 0).sum()}")


def dip(v):
    """Smallest h for which some single-peaked distribution stays within h of the sample's step function.
    One linear program per place of the peak: convex up to it, concave after it, a jump allowed at it."""
    v = np.sort(np.asarray(v, float)) + np.arange(len(v)) * 1e-9
    n, best = len(v), 1.
    for k in range(1, n + 1):  # peak at or just above v[k - 1]: value k - 1 before the jump, n + 1 after it
        left, right = list(range(k)), [n] + list(range(k, n))
        at = np.r_[v, v[k - 1]]
        A, c = [], []

        def row(pairs, h, bound):
            r = np.zeros(n + 2)
            for j, w in pairs:
                r[j] += w
            r[n + 1] = h
            A.append(r)
            c.append(bound)
        for side, sign in (left, 1), (right, -1):
            for p, q, r in zip(side, side[1:], side[2:]):
                e, f = at[q] - at[p], at[r] - at[q]
                row([(p, -sign * f), (q, sign * (e + f)), (r, -sign * e)], 0, 0)
        order = left + right
        for p, q in zip(order, order[1:]):
            row([(p, 1), (q, -1)], 0, 0)
        for j in range(n):
            row([(j if j != k - 1 else n, -1)], -1, -(j + 1) / n)
            row([(j, 1)], -1, j / n)
        got = linprog(np.r_[np.zeros(n + 1), 1], A_ub=np.array(A), b_ub=c, bounds=[(0, 1)] * (n + 2), method="highs")
        if got.status == 0:
            best = min(best, got.fun)
    return best


for name, f in d[d.i == 1].groupby("whale"):
    print(name, "dip of i", round(dip(f.Duration), 4), len(f), flush=True)
