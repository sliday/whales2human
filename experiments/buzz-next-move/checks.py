"""Planned checks of next_move.py. python -B checks.py Supplementary_data.Rdata"""
import sys

import numpy as np

import next_move as M

DEALS = 1999


def line(name, T, keep=None, col=None):
    rng = np.random.default_rng(7)
    f = (lambda d: T.slopes(d, keep=keep)) if col is None else (lambda d: state_only(T, d))
    seen = f([0] * len(T.n))
    luck = np.array([f(T.deal(rng)) for _ in range(DEALS)])
    tot = (luck[:, :, 1] ** 2).sum(1)
    odds = np.exp(seen[:, 0] - luck[:, :, 0].mean(0))
    c = luck[:, :, 0]
    each = (1 + (abs(c - c.mean(0)) >= abs(seen[:, 0] - c.mean(0))).sum(0)) / (DEALS + 1)
    print(f"{name:44s} p {(1 + (tot >= M.whole(seen)).sum()) / (DEALS + 1):.3f}   odds "
          + "  ".join(f"{o:.2f} ({p:.2f})" for o, p in zip(odds, each)), flush=True)


def state_only(T, shift):
    """The sender searching at depth or not, as the cue."""
    x, d, ok = T.sender(shift)
    out = []
    for s in M.STATES:
        k = ok & (T.state == s)
        X = np.c_[T.own[k], d[k]]
        w = T.p[k] * (1 - T.p[k])
        V = np.linalg.pinv((X * w[:, None]).T @ X)
        b = V @ (X.T @ (T.y[k] - T.p[k]))
        out.append((b[-1], b[-1] / np.sqrt(V[-1, -1])))
    return np.array(out)


def held_out(T):
    """Log loss per minute, in bits, on a date left out: rate alone, own past, sender added."""
    x, d, ok = T.sender([0] * len(T.n))
    x = np.where(ok, x, 0)
    sets = {"state alone": T.own[:, :1], "and its own past": T.own, "and the sender's state": np.c_[T.own, d],
            "and the sender's buzzes": np.c_[T.own, d, x]}
    for name, X in sets.items():
        loss = []
        for date in M.GROUPS:
            e = np.zeros(len(T.y))
            for s in M.STATES:
                a, b = ok & (T.state == s) & (T.date != date), ok & (T.state == s) & (T.date == date)
                w = np.zeros(X.shape[1])
                for _ in range(40):
                    p = 1 / (1 + np.exp(-np.clip(X[a] @ w, -30, 30)))
                    H = (X[a] * (p * (1 - p))[:, None]).T @ X[a] + 1e-6 * np.eye(len(w))
                    w += np.linalg.solve(H, X[a].T @ (T.y[a] - p))
                p = np.clip(1 / (1 + np.exp(-X[b] @ w)), 1e-6, 1 - 1e-6)
                e[b] = -np.log2(np.where(T.y[b] == 1, p, 1 - p))
            loss.append(e[ok & (T.date == date)].mean())
        print(f"   {name:26s} {np.mean(loss):.4f}   by date " + " ".join(f"{v:.4f}" for v in loss))


tags = M.load(sys.argv[1])
T = M.Table(tags)
print("order of odds: leaves the surface, ends the way down, ends the search, ends the way up")
line("as planned", T)
line("buzzes of the next five minutes, not yet heard", M.Table(tags, lead=6))
line("the sender searching at depth, as the cue", T, col="state")
for date in M.GROUPS:
    line(f"without {date}", T, keep=T.date != date)
for w in (2, 10):
    M.WINDOW = w
    line(f"window of {w} minutes", M.Table(M.load(sys.argv[1])))
M.WINDOW = 5
no = M.Table(tags)
for p in no.parts:
    p["deep"] = p["deep"] * 0
line("without the sender's state", no)
print("chosen after the score: leaving the surface, one date at a time")
for date in M.GROUPS:
    rng, only = np.random.default_rng(7), T.date == date
    b = T.slopes([0] * len(T.n), keep=only)[0, 0]
    c = np.array([T.slopes(T.deal(rng), keep=only)[0, 0] for _ in range(DEALS)])
    print(f"   {date:8s} {int(T.y[only & (T.state == 'Surface')].sum())} leaves, odds {np.exp(b - np.median(c)):.2f}, "
          f"p {(1 + (abs(c - np.median(c)) >= abs(b - np.median(c))).sum()) / (DEALS + 1):.3f}")
print("the same, with the sender's own phase held: which state, how long in it")


def phase(T, tags, shift, only):
    """Leaving the surface: slope of the buzz minutes beyond the sender's state and time in it."""
    X = []
    for p, (who, other, q) in zip(T.parts, order):
        S = M.pairs(tags)[q][4][other] if (q, other) not in memo else memo[q, other]
        memo[q, other] = S
        i = (p["t"] + T.lead + shift[q]) % p["n"]
        X.append(np.c_[p["own"], *[(S["state"][i] == s).astype(float) for s in M.STATES],
                       np.log1p(S["stay"][i]), (S["state"][i] == "LRS") * np.log1p(S["stay"][i]), p["past"][i], S["ok"][i]])
    X = np.concatenate(X)
    k = only & (T.state == "Surface") & (X[:, -1] == 1) & np.isfinite(X[:, -2])
    X, r, w = X[k, :-1], T.y[k] - T.p[k], T.p[k] * (1 - T.p[k])
    return (np.linalg.pinv((X * w[:, None]).T @ X) @ (X.T @ r))[-1]


memo, order = {}, [(w, o, q) for q, (_, a, b, _, _) in enumerate(M.pairs(tags)) for w, o in ((a, b), (b, a))]
for name, U in (("past buzzes", T), ("buzzes not yet heard", M.Table(tags, lead=6))):
    for date in ("all", "29 Aug", "12 Sep"):
        rng, only = np.random.default_rng(7), (U.date == date) | (date == "all")
        b = phase(U, tags, [0] * len(U.n), only)
        c = np.array([phase(U, tags, U.deal(rng), only) for _ in range(499)])
        print(f"   {name}, {date}: odds {np.exp(b - np.median(c)):.2f}, "
              f"p {(1 + (abs(c - np.median(c)) >= abs(b - np.median(c))).sum()) / 500:.3f}")
print("the near pair of 29 Aug taken apart, leaving the surface")
who = np.concatenate([[p["who"]] * len(p["t"]) for p in T.parts])
late = np.concatenate([p["t"] >= p["n"] / 2 for p in T.parts])
for name, only in (("241a listens", who == "241a"), ("241b listens", who == "241b"),
                   ("first half", (T.date == "29 Aug") & ~late), ("second half", (T.date == "29 Aug") & late)):
    rng = np.random.default_rng(7)
    b = T.slopes([0] * len(T.n), keep=only)[0, 0]
    c = np.array([T.slopes(T.deal(rng), keep=only)[0, 0] for _ in range(499)])
    print(f"   {name}: {int(T.y[only & (T.state == 'Surface')].sum())} leaves, odds {np.exp(b - np.median(c)):.2f}, "
          f"p {(1 + (abs(c - np.median(c)) >= abs(b - np.median(c))).sum()) / 500:.3f}")
k = (T.date == "29 Aug") & (T.state == "Surface")
x = T.sender([0] * len(T.n))[0]
for lo, hi in ((0, 0), (1, 2), (3, 5)):
    j = k & (x >= lo) & (x <= hi)
    print(f"   {lo} to {hi} buzz minutes: leaves in {int(T.y[j].sum())} of {j.sum()} minutes")
print("bits lost a minute on a date left out, dates equal")
held_out(T)
