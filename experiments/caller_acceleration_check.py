"""Independent recount for caller_acceleration.py (T-NEW caller acceleration).

Written separately from the published script: it vectorizes each REC,
finds runs with array comparisons, and fits the penalized logistic model
with scipy.optimize.minimize (L-BFGS) instead of Newton steps.
It recounts eligible cases, outcomes, the accelerating / steady / slowing
table and the leave-one-date-out gains of the primary comparison.

    python3 -m venv E && E/bin/pip install numpy scipy
    E/bin/python -I experiments/caller_acceleration_check.py D
"""
import sys
import numpy as np
from scipy.optimize import minimize

DEV = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]


def read(path, tags):
    import csv
    recs = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["REC"][:6] not in tags:
                continue
            n = int(float(r["nClicks"]))
            d = sum(float(r["ICI%d" % k] or 0) for k in range(1, n))
            recs.setdefault(r["REC"], []).append(
                (float(r["TsTo"]), d, n, r["Whale"].strip()))
    return recs


def cases(recs, window=10.0):
    X, y, g = [], [], []
    for rec in sorted(recs):
        a = sorted(recs[rec], key=lambda t: t[0])
        s = np.array([t[0] for t in a]); dur = np.array([t[1] for t in a])
        n = np.array([t[2] for t in a]); role = np.array([t[3] for t in a])
        e = s + dur
        for j in range(3, len(a)):
            i = j - 3
            if len(set(role[i:j + 1])) != 1:
                continue
            A = role[j]
            if s[j] - s[i] > 60:
                continue
            other = role != A
            if np.any(other & (s >= s[i]) & (s <= e[j])):
                continue
            iv = np.diff(s[i:j + 1])
            if np.any(iv < 0.3) or np.any(iv > 30):
                continue
            if not np.any(s > e[j] + window):
                continue
            prev = s[other & (s < s[i])]
            tb = min(300.0, e[j] - prev.max()) if prev.size else 300.0
            n60 = int(np.sum(prev >= s[i] - 60))
            out = int(np.any(other & (s > e[j]) & (s <= e[j] + window)))
            X.append([np.log(iv[2]), np.log(tb), n60, np.log(max(dur[j], .01)),
                      min(n[j], 12), np.log(iv[2]) - np.log(iv[0])])
            y.append(out); g.append(rec[:6])
    return np.array(X, float), np.array(y, float), np.array(g)


def fit(X, y, lam=1.0):
    mu, sd = X.mean(0), X.std(0)
    sd[sd < 1e-6] = 1.0
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])

    def f(w):
        eta = Z @ w
        ll = np.sum(np.logaddexp(0, eta) - y * eta)
        p = 1 / (1 + np.exp(-eta))
        grad = Z.T @ (p - y)
        ll += 0.5 * lam * np.sum(w[1:] ** 2)
        grad[1:] += lam * w[1:]
        return ll, grad

    w = minimize(f, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B",
                 options=dict(gtol=1e-10, maxiter=1000)).x
    return w, mu, sd


def ll(m, X, y):
    w, mu, sd = m
    eta = w[0] + ((X - mu) / sd) @ w[1:]
    return float(np.mean(np.logaddexp(0, eta) - y * eta))


def main():
    D = sys.argv[1]
    X, y, g = cases(read(D + "/S01/sperm-whale-dialogues.csv", set(DEV)))
    cue = X[:, 5]
    print("cases %d, outcomes %d" % (len(y), int(y.sum())))
    for lab, m in [("accelerating", cue < -np.log(1.25)),
                   ("steady", np.abs(cue) <= np.log(1.25)),
                   ("slowing", cue > np.log(1.25))]:
        print("  %s %d/%d" % (lab, int(y[m].sum()), int(m.sum())))
    gains = []
    for d in DEV:
        tr, te = g != d, g == d
        if not te.any():
            continue
        b = ll(fit(X[tr, :5], y[tr]), X[te, :5], y[te])
        t = ll(fit(X[tr], y[tr]), X[te], y[te])
        gains.append(b - t)
        print("%s n=%3d y=%2d base %.5f test %.5f gain %+.5f"
              % (d, te.sum(), y[te].sum(), b, t, b - t))
    print("equal-date gain %+.5f" % np.mean(gains))
    w = fit(X, y)[0]
    print("pooled cue coefficient (per SD) %+.4f" % w[-1])


if __name__ == "__main__":
    main()
