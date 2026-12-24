"""Shared definitions for who-comes-next. See plan.md for every rule."""
import csv, datetime, hashlib, math
from collections import Counter
import numpy as np

SHA = "e51b2361abfebf0857cee7e579634df2d68068fe67d6e52c778bc6ec3283a664"
RARE = ["UNK", "C", "G", "I", "K", "KK", "P", "QQ", "X", "Y"]
FREQ = ["A", "D", "F", "F&U", "J", "L", "N", "Q", "R", "S", "T", "U", "V", "Z"]
STATES = FREQ + ["Male", "UNK"]
NAMED = sorted(["A", "D", "J", "L", "N", "Q", "R", "S", "T", "V", "Z", "FU"])


def load(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "different version of the table"
    rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    return [datetime.date.fromisoformat(r["Date"]) for r in rows], rows


def states(row, unk_only=False, merge=False):
    s = {c for c in FREQ + ["Male"] if row[c] == "1"}
    if any(row[c] == "1" for c in (["UNK"] if unk_only else RARE)):
        s.add("UNK")
    if merge and s & {"F", "U", "F&U"}:
        s = (s - {"F", "U", "F&U"}) | {"FU"}
    return frozenset(s)


def named(row):
    s = {c for c in NAMED if c != "FU" and row[c] == "1"}
    if any(row[c] == "1" for c in ("F", "U", "F&U")):
        s.add("FU")
    return frozenset(s)


def pairs(dates, gap=1):
    """Row pairs: block pairs within runs, and all transitions."""
    block, allp, i = [], [], 0
    while i < len(dates):
        j = i
        while j + 1 < len(dates) and (dates[j + 1] - dates[j]).days <= gap:
            j += 1
        block += [(a, a + 1) for a in range(i, j, 2)]
        allp += [(a, a + 1) for a in range(i, j)]
        i = j + 1
    return block, allp


def rank_top(score, k, days):
    order = sorted(score, key=lambda s: (-score[s], -days[s], s))
    return frozenset(order[:k])


def simple_rules(S, dates, use, trans, names, k_from="target", kfun=None):
    """Predictions of each rule for each pair in `use`; other years train."""
    out = []
    for Y in sorted({dates[b].year for _, b in use}):
        rows = [i for i in range(len(S)) if dates[i].year != Y]
        tr = [(a, b) for a, b in trans if dates[b].year != Y]
        days = Counter(s for i in rows for s in S[i])
        n1, N1 = Counter(), Counter()
        for a, b in tr:
            for s in names:
                N1[s, s in S[a]] += 1
                n1[s, s in S[a]] += s in S[b]
        for a, b in use:
            if dates[b].year != Y:
                continue
            x, y = S[a], S[b]
            k = len(y if k_from == "target" else x)
            if kfun:
                k = kfun(k)
            f = {s: days[s] for s in names}
            l = {s: (s in x) for s in names}
            m = {s: (n1[s, s in x] + 1) / (N1[s, s in x] + 2) for s in names}
            out.append(dict(a=a, b=b, k=k, LAST=x, ZERO=frozenset(),
                            FREQ_k=rank_top(f, k, days), LAST_k=rank_top(l, k, days),
                            MARKOV_k=rank_top(m, k, days)))
    return sorted(out, key=lambda r: r["a"])


def ridge(X, Y, lam=1.0):
    """One ridge logistic regression per column of Y; intercept unpenalised."""
    X = np.c_[np.ones(len(X)), X]
    P = lam * np.eye(X.shape[1]); P[0, 0] = 1e-6
    W = np.zeros((X.shape[1], Y.shape[1]))
    for c in range(Y.shape[1]):
        w = np.zeros(X.shape[1])
        for _ in range(50):
            p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
            st = np.linalg.solve((X.T * (p * (1 - p))) @ X + P, X.T @ (Y[:, c] - p) - P @ w)
            w += st
            if abs(st).max() < 1e-7:
                break
        W[:, c] = w
    return W


def pair_k(S, train, test, names, days, kfun=None):
    v = lambda i: [float(s in S[i]) for s in names]
    W = ridge(np.array([v(a) for a, _ in train]), np.array([v(b) for _, b in train]))
    out = []
    for a, b in test:
        z = np.r_[1.0, v(a)] @ W
        k = len(S[b]); k = kfun(k) if kfun else k
        out.append(rank_top(dict(zip(names, z)), k, days))
    return out


def binom_sf(n, p, c):
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(c, n + 1))


def t1_verdict(n, c, p0):
    q1 = binom_sf(n, p0, c)
    q10, q200 = 1 - (1 - q1) ** 10, 1 - (1 - q1) ** 200
    v = "EXPLAINED" if q1 >= .05 else "EXPLAINED WITH SELECTION" if q10 >= .05 else "NOT EXPLAINED"
    return v, q1, q10, q200


# ---- T2 -------------------------------------------------------------------
def seasons(dates):
    s = [0]
    for i in range(1, len(dates)):
        s.append(s[-1] + ((dates[i] - dates[i - 1]).days > 30))
    return s


def arrivals(N, dates, reverse=False):
    """Arrival transitions with candidates and baseline features (2)-(5)."""
    seas = seasons(dates)
    seen = {}
    for i, s in enumerate(N):
        seen.setdefault(seas[i], set()).update(s)
    last, info = {}, []
    for i, s in enumerate(N):
        if i and seas[i] != seas[i - 1]:
            last = {}
        for u in s:
            last[u] = i
        info.append(dict(last))
    ev = []
    for i in range(len(N) - 1):
        if (dates[i + 1] - dates[i]).days != 1:
            continue
        arr = N[i + 1] - N[i]
        if not arr:
            continue
        cand = [u for u in NAMED if u not in N[i]]
        F = np.zeros((len(cand), 5))
        for r, u in enumerate(cand):
            if u in info[i]:
                d = (dates[i] - dates[info[i][u]]).days
                F[r, 1 if d <= 3 else 2 if d <= 14 else 3] = 1
            F[r, 4] = seas[i] > 0 and u in seen.get(seas[i] - 1, ())
        y = np.array([(u in arr) / len(arr) for u in cand])
        ev.append(dict(i=i, year=dates[i + 1].year, x=N[i], arr=arr, cand=cand, F=F, y=y,
                       ix=np.array([NAMED.index(u) for u in cand])))
    return ev


def clogit(ev, share, lam=0.1):
    w = np.zeros(5)
    Z = [np.c_[share[e["ix"]], e["F"][:, 1:]] for e in ev]
    for _ in range(40):
        g, H = -2 * lam * w, 2 * lam * np.eye(5)
        for z, e in zip(Z, ev):
            t = z @ w; p = np.exp(t - t.max()); p /= p.sum()
            m = z.T @ p
            g = g + z.T @ (e["y"] - p); H += (z.T * p) @ z - np.outer(m, m)
        st = np.linalg.solve(H, g); w += st
        if abs(st).max() < 1e-7:
            break
    return w


def baseline(ev):
    """Leave-one-year-out probability of each candidate, stored in e['p']."""
    for Y in sorted({e["year"] for e in ev}):
        tr = [e for e in ev if e["year"] != Y]
        cnt = np.ones(len(NAMED))
        for e in tr:
            cnt[e["ix"]] += e["y"]
        share = np.log(cnt / cnt.sum())
        w = clogit(tr, share)
        for e in ev:
            if e["year"] == Y:
                t = np.c_[share[e["ix"]], e["F"][:, 1:]] @ w
                p = np.exp(t - t.max()); e["p"] = p / p.sum()


def cases(ev, links):
    """(year, o - e, cue, partner, event) for X on day t and P absent."""
    out = []
    for e in ev:
        for X, P in links:
            if X in e["x"] and P not in e["x"]:
                c = e["cand"].index(P)
                out.append((e["year"], e["y"][c] - e["p"][c], X, P, e))
    return out


def interval(cs, rng, n=10000):
    ys = sorted({c[0] for c in cs})
    s = np.array([sum(c[1] for c in cs if c[0] == y) for y in ys])
    m = np.array([sum(c[0] == y for c in cs) for y in ys])
    d = rng.integers(0, len(ys), (n, len(ys)))
    b = s[d].sum(1) / m[d].sum(1)
    return s.sum() / m.sum(), *np.percentile(b, [2.5, 97.5])


def t2_verdict(d, lo, hi):
    return "SUPPORTED" if d >= .10 and lo > 0 else "BELOW" if hi < .10 else "NO ANSWER"


AFU = [("A", "FU"), ("FU", "A")]
