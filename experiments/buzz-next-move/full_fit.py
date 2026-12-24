"""Full logistic fits beside the one-step slopes of next_move.py. Added after review of #1655.
python -B full_fit.py Supplementary_data.Rdata

Rows, terms and slides are those of next_move.py. Only the fit differs: Newton steps to the end, with a
penalty of 1e-4 on every squared weight so that a slide without any case does not run away."""
import sys

import numpy as np

import next_move as M

DEALS = 1999


def fit(X, y):
    w = np.zeros(X.shape[1])
    for _ in range(30):
        p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        H = (X * (p * (1 - p))[:, None]).T @ X + 1e-4 * np.eye(len(w))
        step = np.linalg.solve(H, X.T @ (y - p) - 1e-4 * w)
        w += step
        if abs(step).max() < 1e-7:
            break
    return w[-1], w[-1] / np.sqrt(np.linalg.inv(H)[-1, -1])


def slope(T, shift, state, only, phase):
    x, deep, ok = T.sender(shift)
    k = ok & only & (T.state == state)
    if phase:
        extra = []
        for p, (S, q) in zip(T.parts, T.other):
            i = (p["t"] + T.lead + shift[q]) % p["n"]
            t = np.log1p(S["stay"][i])
            extra.append(np.c_[[S["state"][i] == s for s in M.STATES]].T.astype(float))
            extra[-1] = np.c_[extra[-1], t, t * (S["state"][i] == "LRS")]
        deep = np.concatenate(extra)
    return fit(np.c_[T.own[k], deep[k], x[k]], T.y[k])


def show(name, T, state, only=None, phase=False):
    only = np.ones(len(T.y), bool) if only is None else only
    rng = np.random.default_rng(7)
    b = slope(T, [0] * len(T.n), state, only, phase)[0]
    c = np.array([slope(T, T.deal(rng), state, only, phase)[0] for _ in range(DEALS)])
    m = np.median(c)
    lo, hi = np.exp(b - m - np.quantile(c - m, [.975, .025]))
    p = (1 + (abs(c - m) >= abs(b - m)).sum()) / (DEALS + 1)
    print(f"   {name:34s} odds x{np.exp(b - m):.2f} (95% {lo:.2f} to {hi:.2f}), p {p:.3f}", flush=True)
    return p


def four(name, T, only=None):
    only = np.ones(len(T.y), bool) if only is None else only
    rng = np.random.default_rng(7)
    f = lambda d: sum(slope(T, d, s, only, False)[1] ** 2 for s in M.STATES)
    seen, luck = f([0] * len(T.n)), np.array([f(T.deal(rng)) for _ in range(DEALS)])
    print(f"   {name:34s} p {(1 + (luck >= seen).sum()) / (DEALS + 1):.3f}", flush=True)


tags = M.load(sys.argv[1])
part = sys.argv[2] if len(sys.argv) > 2 else "all"
T, U = M.Table(tags), M.Table(tags, lead=6)
for V in (T, U):
    V.other = [(c[o], q) for q, (_, a, b, _, c) in enumerate(M.pairs(tags)) for o in (b, a)]
near = T.date == "29 Aug"
who = np.concatenate([[p["who"]] * len(p["t"]) for p in T.parts])
late = np.concatenate([p["t"] >= p["n"] / 2 for p in T.parts])
if part in ("all", "1"):
    print("all four moves together")
    four("as planned", T)
    for d in M.GROUPS:
        four(f"without {d}", T, T.date != d)
if part in ("all", "2"):
    print("each move, all dates")
    for s in M.STATES:
        show(M.WORDS[s], T, s)
if part in ("all", "3"):
    print("each move on each date, 16 cells")
    ps = [show(f"{d}, {M.WORDS[s]}", T, s, T.date == d) for d in M.GROUPS for s in M.STATES]
    print(f"   smallest p {min(ps):.3f}, times 16 {min(1, 16 * min(ps)):.2f}")
if part in ("all", "4"):
    print("29 Aug, leaving the surface")
    show("sender's phase held", T, "Surface", near, True)
    show("buzzes not yet heard, phase held", U, "Surface", U.date == "29 Aug", True)
    show("241a listens", T, "Surface", who == "241a")
    show("241b listens", T, "Surface", who == "241b")
    show("first half", T, "Surface", near & ~late)
    show("second half", T, "Surface", near & late)
