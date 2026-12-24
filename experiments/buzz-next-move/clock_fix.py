"""The 2019 score with the sender's last minute over before the listener's next one begins.
python -B clock_fix.py Supplementary_data.Rdata

next_move.py matches minutes by number. Two tags' minutes begin up to 43 s apart, so in one direction of a
pair the sender's last minute ran into the listener's next. Here that sender is read one minute earlier.
Everything else is next_move.py and full_fit.py."""
import os
import sys

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
import rdata

import next_move as M

path = sys.argv[1]
tags = M.load(path)
raw = rdata.read_rda(path)["mtab"]
begin = {k: float(raw[raw["ind"].astype(str) == "sw19_" + k]["datetime"].iloc[0]) % 60 for k in tags}


def strict(T):
    for p, (a, b) in zip(T.parts, [d for _, a, b, _, _ in M.pairs(tags) for d in ((a, b), (b, a))]):
        late = begin[b] - begin[a]                 # listener a, sender b
        if late > .5:
            p["past"], p["sok"], p["deep"] = (np.roll(p[k], 1) for k in ("past", "sok", "deep"))
            p["sok"] = p["sok"].copy()
            p["sok"][0] = False
            print(f"   {b} heard by {a}: ran {late:.0f} s into the next minute, now one minute earlier")
    return T


def full(T, shift, only):
    x, deep, ok = T.sender(shift)
    out = []
    for s in M.STATES:
        k = ok & only & (T.state == s)
        X, y, w = np.c_[T.own[k], deep[k], x[k]], T.y[k], np.zeros(5)
        for _ in range(30):
            p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
            H = (X * (p * (1 - p))[:, None]).T @ X + 1e-4 * np.eye(5)
            step = np.linalg.solve(H, X.T @ (y - p) - 1e-4 * w)
            w += step
            if abs(step).max() < 1e-7:
                break
        out.append((w[-1], w[-1] / np.sqrt(np.linalg.inv(H)[-1, -1])))
    return np.array(out)


def tell(name, T, only, f, deals=1999):
    rng = np.random.default_rng(7)
    seen = f(T, [0] * len(T.n), only)
    luck = np.array([f(T, T.deal(rng), only) for _ in range(deals)])
    p = (1 + ((luck[:, :, 1] ** 2).sum(1) >= (seen[:, 1] ** 2).sum()).sum()) / (deals + 1)
    c = luck[:, 0, 0] - np.median(luck[:, 0, 0])
    b = seen[0, 0] - np.median(luck[:, 0, 0])
    print(f"   {name:36s} all four p {p:.3f}, leaves the surface x{np.exp(b):.2f}, p {(1 + (abs(c) >= abs(b)).sum()) / (deals + 1):.3f}", flush=True)


one = lambda T, d, only: T.slopes(d, keep=only)
print("minutes read earlier")
S = strict(M.Table(tags))
for label, T in (("as scored on 22 December", M.Table(tags)), ("with the clock rule", S)):
    print(label)
    whole, near = np.ones(len(T.y), bool), T.date == "29 Aug"
    who = np.concatenate([[p["who"]] * len(p["t"]) for p in T.parts])
    tell("one step, all dates", T, whole, one)
    tell("full fit, all dates", T, whole, full)
    tell("full fit, without 12 September", T, T.date != "12 Sep", full)
    tell("full fit, 241a/b", T, near, full)
    tell("full fit, 241a listens", T, who == "241a", full)
    tell("full fit, 241b listens", T, who == "241b", full)
