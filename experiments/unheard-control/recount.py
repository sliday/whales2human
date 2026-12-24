"""Second program for the planned test, written from plan.md and sharing no code with model.py.

    python3 recount.py hunts.csv
    python3 recount.py ten.csv      the ten dates of T-1369, added after the score

It builds the covariance of the depths themselves instead of transforming them, integrates the whale means out with a very wide
prior instead of fitting them, and searches with Nelder-Mead. p comes from the chi-square law instead of made-up worlds."""
import csv
import math
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.stats import multivariate_normal, norm

FOUR = {"4400837", "4405841", "4405843", "4405963"}
rows = list(csv.DictReader(open(sys.argv[1])))
if "day" in rows[0]:  # set the dates 10,000 days apart: nothing carries over
    far = {d: k * 864e6 for k, d in enumerate(sorted({r["day"] for r in rows}))}
    hunts = sorted((float(r["leaves"]) + far[r["day"]], float(r["back"]) + far[r["day"]], r["whale"], float(r["depth_m"])) for r in rows)
else:
    hunts = [(int(r["leaves"]), int(r["back"]), r["whale"], float(r["depth_m"])) for r in rows if r["whale"] in FOUR]
    hunts = sorted(h for h in hunts if 1175032200 <= h[0] <= 1175212800)
n = len(hunts)
cue = np.zeros((n, n))
for i, (leave, _, me, _) in enumerate(hunts):
    latest = {}
    for k, (l, back, who, _) in enumerate(hunts[:i]):
        if who != me and leave - l >= 900:
            latest[who] = (k, back)
    ok = [k for k, back in latest.values() if leave - back <= 3600]
    for k in ok:
        cue[i, k] = 1 / len(ok)
hours = np.array([h[0] for h in hunts]) / 3600
gap = np.abs(np.subtract.outer(hours, hours))
name = np.array([h[2] for h in hunts])
same = np.equal.outer(name, name)
depth = np.array([h[3] for h in hunts])
z = (depth - depth.mean()) / 100


def minus_log(v, b=None):
    a, ta, o, to, e = np.exp(v[:5])
    b = v[5] if b is None else b
    if not (.5 <= ta <= 96 and .5 <= to <= 96 and abs(b) < .95):
        return 1e6
    core = a * a * np.exp(-gap / ta) + same * o * o * np.exp(-gap / to) + e * e * np.eye(n)
    follow = np.linalg.inv(np.eye(n) - b * cue)
    return -multivariate_normal.logpdf(z, np.zeros(n), follow @ core @ follow.T + 1e4 * same, allow_singular=False)


def best(b=None):
    out = []
    for a, ta in ((1.0, 3), (.4, 12)):
        x = [math.log(a), math.log(ta), math.log(.8), math.log(6), 0] + ([0.0] if b is None else [])
        for _ in range(2):  # restart from the end: Nelder-Mead can stall
            r = minimize(minus_log, x, args=(b,), method="Nelder-Mead", options={"maxiter": 900, "xatol": 1e-3, "fatol": 1e-4})
            x = r.x
        out.append(r)
    return min(out, key=lambda r: r.fun)


free, none = best(), best(0.0)
root = math.copysign(math.sqrt(max(0, 2 * (none.fun - free.fun))), free.x[5])
print(f"{n} hunts, {(cue.sum(1) > 0).sum()} with a cue | pull {free.x[5]:+.3f} | root {root:+.2f} | one-sided p {norm.sf(root):.4f}")
