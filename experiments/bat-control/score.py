"""Does the rhythm of a bat's call tell whether the addressee leaves, and does that depend on the situation? See plan.md.

  score.py INPUTS --score      the planned score, held-out days, once
  score.py INPUTS --planted    made-up reactions of a known size: how many cases does each model need? (several minutes on eight cores)
INPUTS is a folder outside the repository with Annotations.csv and FileInfo.csv of Prat et al. 2017 (CC0). No sound is used.
"""
import csv, hashlib, os, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
import numpy as np

MD5 = {"Annotations.csv": "7781a3725d6f2277de74da84b1383ce0", "FileInfo.csv": "b27252490ac5618bd55a9038110809d5"}
NAMES = {2: "biting", 3: "feeding", 4: "fighting", 5: "grooming", 6: "isolation", 7: "kissing", 9: "mating protest", 10: "threat", 11: "general", 12: "sleeping"}
RATE, LAMBDAS = 250_000.0, (1, 3, 10, 30, 100, 300)
SIGNS = ("number of segments", "whole time", "median segment", "median pause", "rate", "spread of segments", "first segment", "first pause")
ALL, OPENING = list(range(8)), [6, 7]


def cases(folder):
    """(day, emitter, addressee, context, emitter's and addressee's action before, addressee leaves, eight signs)"""
    for name, digest in MD5.items():
        assert hashlib.md5((Path(folder) / name).read_bytes()).hexdigest() == digest, f"{name} is another version"
    files, out = {}, []
    with open(Path(folder) / "FileInfo.csv") as f:
        next(f)
        for line in f:
            p = line.rstrip("\n").split(",")
            v = [int(x) for x in p[6:] if x]
            files[p[0]] = p[5][:10], np.array(v[:len(v) // 2 * 2]).reshape(-1, 2)
    for r in csv.reader(open(Path(folder) / "Annotations.csv")):
        if r[0] == "FileID":
            continue
        emitter, addressee, context, before_e, before_a, _, after_a, start, end = map(int, r[1:10])
        if emitter <= 0 or addressee <= 0 or not 2 <= context <= 12 or not before_a or not after_a:
            continue
        day, s = files[r[0]]
        s = s[(s[:, 1] > start) & (s[:, 0] < end)] / RATE
        if len(s) >= 2:
            pause, voice, whole = np.maximum(s[1:, 0] - s[:-1, 1], 0.001), s[:, 1] - s[:, 0], s[-1, 1] - s[0, 0]
            out.append((day, emitter, addressee, context, before_e, before_a, int(after_a in (2, 4)), np.log(len(s)), np.log(whole), np.log(np.median(voice)),
                        np.log(np.median(pause)), np.log(len(s) / whole), np.std(np.log(voice)), np.log(voice[0]), np.log(pause[0])))
    n = Counter(c[3] for c in out)
    return [c for c in out if n[c[3]] >= 100]


class Data:
    def __init__(self, folder):
        c = cases(folder)
        self.day, who = np.array([x[0] for x in c]), [np.array([x[i] for x in c]) for i in range(1, 7)]
        self.context, self.left, self.X = who[2], who[5], np.array([x[7:] for x in c])
        days = np.array(sorted(set(self.day)))
        self.held = np.isin(self.day, np.random.default_rng(20261224).permutation(days)[:len(days) // 2])
        self.kinds = np.unique(self.context)
        self.base = np.column_stack([(v[:, None] == np.unique(v)[None]).astype(float) for v in (who[2], who[3], who[4], who[0], who[1])])

    def design(self, model, cols, train):
        """A: known before the call. B: and its rhythm. C: and its rhythm in each situation."""
        if model == "A":
            return self.base
        Z = np.clip((self.X[:, cols] - self.X[train][:, cols].mean(0)) / self.X[train][:, cols].std(0), -4, 4)
        return np.column_stack([self.base, Z] + ([Z * (self.context == k)[:, None] for k in self.kinds] if model == "C" else []))


def fit(M, y, lam):
    """Ridge logistic regression, Newton steps, halved while they do not help."""
    M = np.column_stack([np.ones(len(M)), M])
    R = np.r_[1e-6, np.full(M.shape[1] - 1, float(lam))]
    b = np.zeros(M.shape[1])
    b[0] = np.log((y.mean() + 1e-3) / (1 - y.mean() + 1e-3))
    cost = lambda b: (np.logaddexp(0, M @ b) - y * (M @ b)).sum() + 0.5 * (R * b * b).sum()
    now = cost(b)
    for _ in range(60):
        p = 1 / (1 + np.exp(-np.clip(M @ b, -35, 35)))
        step = np.linalg.solve((M * (p * (1 - p) + 1e-9)[:, None]).T @ M + np.diag(R), M.T @ (p - y) + R * b)
        while cost(b - step) > now + 1e-9 and np.abs(step).max() > 1e-9:
            step = step / 2
        b, now = b - step, cost(b - step)
        if np.abs(step).max() < 1e-7:
            break
    return b


def loss(b, M, y):
    q = M @ b[1:] + b[0]
    return np.logaddexp(0, q) - y * q


def penalty(d, model, cols, train):
    M, days = d.design(model, cols, train), np.unique(d.day[train])
    fold = dict(zip(days, np.random.default_rng(5).integers(0, 5, len(days))))
    k = np.array([fold.get(q, -1) for q in d.day])
    tried = lambda lam: sum(loss(fit(M[train & (k != j)], d.left[train & (k != j)], lam), M[train & (k == j)], d.left[train & (k == j)]).sum() for j in range(5))
    return min(LAMBDAS, key=tried)


def flips(gain, day, n=9999, seed=1):
    """Whole days change sign. One-sided p for a gain, share of days that gain."""
    s = np.bincount(np.unique(day, return_inverse=True)[1], gain)
    z = np.random.default_rng(seed).choice((-1, 1), (n, len(s))) @ s
    return (1 + np.sum(z >= s.sum())) / (n + 1), np.mean(s > 0)


def questions(d, cols, name):
    train, test, L = ~d.held, d.held, {}
    for model in "ABC":
        lam, M = penalty(d, model, cols, train), d.design(model, cols, train)
        L[model] = loss(fit(M[train], d.left[train], lam), M[test], d.left[test])
        print(f"{name}, model {model}: penalty {lam}, loss a case {L[model].mean():.4f}")
    for label, a, b in (("Q1 average effect, A to B", "A", "B"), ("Q2 depends on the situation, B to C", "B", "C"), ("both together, A to C", "A", "C")):
        p, share = flips(L[a] - L[b], d.day[test])
        print(f"  {label}: saves {(L[a] - L[b]).sum() / L['A'].sum():+.2%} of the loss, days better {share:.0%}, p {p:.4f}", flush=True)


def situation(d):
    """The rule of #1895: pairs of cases of one day in different situations ranked right by rhythm alone."""
    train, test = ~d.held, d.held
    Z = (d.X - d.X[train].mean(0)) / d.X[train].std(0)
    i = np.searchsorted(d.kinds, d.context)
    mean = np.array([Z[train & (i == k)].mean(0) for k in range(len(d.kinds))])
    E = Z[train] - mean[i[train]]
    S = E.T @ E / len(E)
    V, day = Z[test] @ np.linalg.solve(0.5 * S + 0.5 * np.eye(8) * np.trace(S) / 8, mean.T), d.day[test]

    def share(t):
        got = defaultdict(lambda: [0.0, 0.0])
        for q in np.unique(day):
            j = np.flatnonzero(day == q)
            here = [(k, j[t[j] == k]) for k in np.unique(t[j])]
            for m, (k, u) in enumerate(here):
                for l, v in here[m + 1:]:
                    D, w = (V[u, k] - V[u, l])[:, None] - (V[v, k] - V[v, l])[None], len(u) * len(v) / (len(u) + len(v))
                    got[k, l][0] += w * np.mean((D > 0) + 0.5 * (D == 0))
                    got[k, l][1] += w
        return sum(v[0] for v in got.values()) / sum(v[1] for v in got.values()), {k: v[0] / v[1] for k, v in got.items() if v[1] >= 20}

    s, pairs = share(i[test])
    rng, z = np.random.default_rng(2), []
    for _ in range(99):
        t = i[test].copy()
        for q in np.unique(day):
            j = np.flatnonzero(day == q)
            t[j] = rng.permutation(t[j])
        z.append(share(t)[0])
    print(f"Q4 situation from rhythm alone: {s:.1%} of pairs ranked right, chance {np.mean(z):.1%}, p {(1 + np.sum(np.array(z) >= s)) / 100:.2f}")
    print("  " + ", ".join(f"{NAMES[d.kinds[k]]}/{NAMES[d.kinds[l]]} {v:.0%}" for (k, l), v in sorted(pairs.items(), key=lambda q: -q[1])))


def one_try(job):
    folder, kind, beta, n, seed = job
    global D
    if "D" not in globals():
        D = Data(folder)
        M = D.design("A", ALL, ~D.held)
        b = fit(M[~D.held], D.left[~D.held], 10)
        order = sorted(D.kinds, key=lambda k: -np.sum(D.context == k))
        D.odds, D.sign = M @ b[1:] + b[0], np.array([1 if order.index(k) % 2 else -1 for k in D.context])
    rng, z = np.random.default_rng((13, seed)), (D.X[:, 4] - D.X[:, 4].mean()) / D.X[:, 4].std()
    y = (rng.random(len(z)) < 1 / (1 + np.exp(-(D.odds + beta * z * (1 if kind == "same" else D.sign))))).astype(int)
    a, b = (rng.choice(np.flatnonzero(m), min(n, m.sum()), False) for m in (~D.held, D.held))
    if y[a].sum() < 2:
        return 0, 0, 0
    train, L = np.isin(np.arange(len(y)), a), {}
    for model in "ABC":
        M = D.design(model, ALL, train)
        L[model] = loss(fit(M[a], y[a], 10), M[b], y[b])
    return [flips(L[p] - L[q], D.day[b], 499, seed)[0] <= 0.05 for p, q in ("AB", "AC", "BC")]


PLANTED = [(kind, beta, n) for kind, beta, sizes in (("same", 0.5, (100, 300, 1000, 3000, 9000)), ("mixed", 0.5, (100, 300, 1000, 3000, 9000)), ("mixed", 0.3, (9000,)),
                                                     ("mixed", 0.0, (100, 1000, 3000, 9000))) for n in sizes]


def planted(folder, part=None):
    """part: every second line from this one on, so that two runs can share the work"""
    print("A planted reaction to the rate of the call, odds of leaving x1.65 (or as said) for one standard deviation. Share of tries in which it is found, with 95% error")
    with ProcessPoolExecutor(8) as pool:
        for kind, beta, n in PLANTED if part is None else PLANTED[part::2]:
            tries = 200 if n == 9000 else 500
            r = np.mean(list(pool.map(one_try, [(folder, kind, beta, n, s) for s in range(tries)], chunksize=4)), 0)
            what = {"same": "alike in all situations", "mixed": "opposite in half of them"}[kind] if beta else "no reaction"
            say = lambda q: f"{q:4.0%} ±{1.96 * np.sqrt(max(q * (1 - q), 0.002) / tries):.0%}"
            print(f"  {what}, odds x{np.exp(beta):.2f}, {n:5d} cases, {tries} tries: average model over base {say(r[0])} | model with situations over base {say(r[1])} | over the average model {say(r[2])}", flush=True)


def main():
    folder = sys.argv[1]
    if "--planted" in sys.argv:
        return planted(folder, int(sys.argv[-1]) if sys.argv[-1] in ("0", "1") else None)
    assert "--score" in sys.argv
    d = Data(folder)
    for name, m in (("open", ~d.held), ("held out", d.held)):
        print(f"{name}: {m.sum()} cases on {len(set(d.day[m]))} days, the addressee leaves in {d.left[m].sum()}")
    questions(d, ALL, "all eight signs")
    questions(d, OPENING, "first two segments only")
    situation(d)


if __name__ == "__main__":
    main()
