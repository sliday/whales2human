"""Does a humpback start calling soon after another one, beyond shared minutes?

A start is a call of Y after at least QUIET s without a call of Y.
X is 'just heard' at that moment if a call of X is going on or ended at most
REPLY s before. Chance: the same after moving all calls of X by NEAR s.
"""
import numpy as np

QUIET = 10.0
REPLY = 5.0
NEAR = (8.0, 16.0)
EDGE = 60.0


def starts(Y, lo, hi, use=None):
    """All calls of Y decide what is quiet; only starts with use=True are returned."""
    if len(Y) == 0:
        return np.zeros(0)
    e = np.maximum.accumulate(Y[:, 1])
    first = np.r_[True, Y[1:, 0] - e[:-1] >= QUIET]
    if use is not None:
        first &= use
    s = Y[first, 0]
    return s[(s >= lo + EDGE) & (s <= hi - EDGE)]


def heard(s, X, reply=REPLY):
    if len(X) == 0 or len(s) == 0:
        return np.zeros(len(s), bool)
    e = np.maximum.accumulate(X[:, 1])
    i = np.searchsorted(X[:, 0], s, side="left") - 1
    return (i >= 0) & (s - e[np.maximum(i, 0)] <= reply)


def shifts(near=NEAR):
    k = np.arange(near[0], near[1] + 0.25, 0.5)
    return np.r_[-k[::-1], k]


def score(ps, rng, use=lambda Z: np.ones(len(Z), bool), draws=2000, reply=REPLY, near=NEAR):
    """ps as from calls.pairs. Both directions of every pair, pooled ratio and p."""
    rows = []
    for name, A, B, lo, hi in ps:
        for X, Y, d in ((A, B, "2nd after 1st"), (B, A, "1st after 2nd")):
            s = starts(Y, lo, hi, use(Y))
            x = X[use(X)]
            null = np.array([heard(s - k, x, reply).sum() for k in shifts(near)])
            rows.append((name, d, int(heard(s, x, reply).sum()), len(s), null))
    O = sum(r[2] for r in rows)
    N = np.array([r[4] for r in rows])
    k = rng.integers(0, N.shape[1], (draws, len(rows)))
    tot = N[np.arange(len(rows))[None, :], k].sum(1)
    E = N.mean(1).sum()
    return dict(rows=rows, O=O, E=E, n=sum(r[3] for r in rows),
                p=(1 + (tot >= O).sum()) / (1 + draws), ratio=O / E if E else np.nan)


def handovers(A, B, within=100.0):
    """The published number. All calls of two whales in order: where the caller
    changes, how often is it within 100 s, start to start? Also the share of all
    calls that have a call of the other whale within the next 100 s."""
    t = np.r_[A[:, 0], B[:, 0]]
    w = np.r_[np.zeros(len(A)), np.ones(len(B))]
    i = np.argsort(t, kind="stable")
    t, w = t[i], w[i]
    ch = w[1:] != w[:-1]
    f = 0
    for x, y in ((A[:, 0], np.sort(B[:, 0])), (B[:, 0], np.sort(A[:, 0]))):
        f += int((np.searchsorted(y, x + within, "right") > np.searchsorted(y, x, "right")).sum())
    return np.array([ch.sum(), (ch & (np.diff(t) <= within)).sum(), len(t), f])


def around(X, lo, hi, rng):
    """All calls of X moved by one random time, around the window."""
    X = X.copy()
    X[:, 0] = lo + (X[:, 0] - lo + rng.uniform(0, hi - lo)) % (hi - lo)
    return X


def memory(A, B, rng, block=30.0, draws=200):
    """Changes of caller, and the same after dealing the callers anew among the
    calls of each 30 s. Equal numbers: the labels are as if drawn call by call."""
    t = np.r_[A[:, 0], B[:, 0]]
    w = np.r_[np.zeros(len(A)), np.ones(len(B))]
    i = np.argsort(t, kind="stable")
    t, w = t[i], w[i]
    k = np.floor(t / block).astype(int)
    same = k[1:] == k[:-1]
    real = int(((w[1:] != w[:-1]) & same).sum())
    tot = 0
    for _ in range(draws):
        v = w[np.lexsort((rng.random(len(w)), k))]
        tot += ((v[1:] != v[:-1]) & same).sum()
    return real, tot / draws
