"""After a coda that nobody answered, does the tag wearer give the same type again?

Plan: plan.md in this folder. Python 3.11+ and NumPy.
    python3 -I experiments/same-call-again/score.py --test          # invented tables only
    python3 -I experiments/same-call-again/score.py TABLE --census  # counts, no answer x repeat
    python3 -I experiments/same-call-again/score.py TABLE --power   # others moved in time, planted effects
    python3 -I experiments/same-call-again/score.py TABLE --rivals  # others moved in time, planted artefacts
    python3 -I experiments/same-call-again/score.py TABLE --score   # the score, once
"""
import argparse
import csv
import hashlib
import sys
from collections import Counter, defaultdict

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
JOINT = 0.15     # starts this close are joint starts and no answers (T-2357)
WAIT = 30.0      # longest silence of the wearer between two codas of a pair
SPLIT = 60.0     # silence of all voices that ends a session
SAME = 0.002     # s, one coda credited to the wearers of two tags
COMMON = 25      # a type gets its own term if it begins this many pairs
BIG = "2015-03-02"
MONTHS = {"מרץ": "03", "מאי": "05"}
SEED = 20261224
SHIFTS = 2000
LIMIT = 0.10


class Coda:
    __slots__ = "start end own type n day disputed ici tag unknown".split()

    def __init__(s, start, end, own, type, n, day, ici, tag, unknown=False):
        s.start, s.end, s.own, s.type, s.n, s.day = start, end, own, type, n, day
        s.ici, s.tag, s.unknown, s.disputed = ici, tag, unknown, False


def load(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("checksum mismatch")
    tags = defaultdict(list)
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        ici = np.array([float(r[f"ICI{k}"] or 0) for k in range(1, 41)])
        d, m, y = r["Date"].split("-")
        a = float(r["TsTo"])
        tags[r["Tag"]].append(Coda(
            a, a + max(float(r["Duration"]), ici.sum()), r["Focal"] in ("1", "1.0"),
            r["guy_coda_type"], int(float(r["nClicks"])), f"{y}-{MONTHS.get(m, m)}-{d}",
            ici, r["Tag"], r["Focal"] == ""))
    return tags


def sessions(tags):
    """Runs of codas of all voices without SPLIT s of silence, on tags with wearer flags."""
    tags = {t: v for t, v in tags.items() if any(c.own for c in v)}
    own = defaultdict(list)
    for v in tags.values():
        for c in v:
            if c.own:
                own[c.day, c.n].append(c)
    for v in own.values():
        for i, a in enumerate(v):
            for b in v[i + 1:]:
                if a.tag != b.tag and np.abs(a.ici - b.ici).max() <= SAME:
                    a.disputed = b.disputed = True
    out = []
    for t in sorted(tags):
        run, reach = [], -np.inf
        for c in sorted(tags[t], key=lambda c: c.start):
            if run and c.start - reach > SPLIT:
                out.append(run)
                run, reach = [], -np.inf
            run.append(c)
            reach = max(reach, c.end)
        out.append(run)
    return out


class Data:
    """Pairs a, b of successive wearer codas; p is the one before a, c the one after b."""

    def __init__(self, runs):
        self.pairs, self.oth, self.span, self.lost = [], [], [], Counter()
        for k, run in enumerate(runs):
            own = [c for c in run if c.own]
            self.oth.append(np.array([(c.start, c.end) for c in run if not c.own]).reshape(-1, 2))
            self.span.append((run[0].start, max(c.end for c in run)))
            blank = np.array([c.start for c in run if c.unknown])
            for i in range(1, len(own)):
                a, b = own[i - 1], own[i]
                gap = b.start - a.end
                if gap <= 0:
                    self.lost["overlap of two wearer codas"] += 1
                elif gap > WAIT:
                    self.lost["more than 30 s apart"] += 1
                elif a.disputed or b.disputed:
                    self.lost["credited to two wearers"] += 1
                elif "NOISE" in (a.type + b.type).upper() or not a.type or not b.type:
                    self.lost["no type"] += 1
                elif np.any((blank > a.start) & (blank < b.start)):
                    self.lost["a coda without caller flag between them"] += 1
                else:
                    p = own[i - 2] if i > 1 and 0 < a.start - own[i - 2].end <= WAIT else None
                    c = own[i + 1] if i + 1 < len(own) and 0 < own[i + 1].start - b.end <= WAIT else None
                    self.pairs.append((k, p, a, b, c, gap, run[0].start,
                                       sum(a.start - 60 <= q.start < a.start for q in own)))
        P = self.pairs
        self.n = len(P)
        self.y = np.array([q[2].type == q[3].type for q in P], float)
        self.day = np.array([q[2].day for q in P])
        self.days = sorted(set(self.day))
        self.mid = np.array([(q[2].end + q[3].start) / 2 for q in P])
        self.sess = np.array([q[0] for q in P])
        self.at = {}
        for name, col in (("p", 1), ("a", 2), ("b", 3), ("c", 4)):
            z = [q[col] for q in P]
            self.at[name] = (np.array([x.start if x else 0. for x in z]),
                             np.array([x.end if x else 0. for x in z]), np.array([x is not None for x in z]))
        first = Counter(q[2].type for q in P)
        self.types = sorted(t for t in first if first[t] >= COMMON)
        lg = np.log([q[5] for q in P])
        fixed = [[q[1] is None for q in P], [q[4] is None for q in P],
                 [q[1] is not None and q[1].type == q[2].type for q in P],
                 lg, lg ** 2, np.log1p([q[7] for q in P]),
                 np.log1p([q[2].start - q[6] for q in P])]
        fixed += [[q[2].type == t for q in P] for t in self.types]
        fixed += [self.day == d for d in self.days]
        self.fixed = np.array(fixed, float).T

    def moved(self, rng):
        """The others of each session, moved together round the session by a random time."""
        out = []
        for o, (lo, hi) in zip(self.oth, self.span):
            if len(o):
                s = lo + (o[:, 0] - lo + rng.uniform(.05, .95) * (hi - lo)) % (hi - lo)
                o = np.c_[s, s + o[:, 1] - o[:, 0]]
            out.append(o)
        return out

    def design(self, oth):
        """Columns: nobody between a and b, between p and a, between b and c; a overlapped,
        b overlapped; others in the minute before a; then the fixed columns."""
        far = 1e6 * np.arange(len(oth))     # sessions side by side on one axis
        s = np.sort(np.concatenate([o[:, 0] + f for o, f in zip(oth, far)]))
        e = np.sort(np.concatenate([o[:, 1] + f for o, f in zip(oth, far)]))
        upto = lambda t: np.searchsorted(s, t, "right")
        under = lambda t: np.searchsorted(s, t, "left")
        u, v, w = self.at["a"], self.at["b"], far[self.sess]
        quiet = lambda x, y: under(y + w - JOINT) <= upto(x + w + JOINT)
        over = lambda x: under(x[1] + w) > np.searchsorted(e, x[0] + w, "right")
        P, C = self.at["p"], self.at["c"]
        return np.c_[quiet(u[0], v[0]), quiet(P[0], u[0]) & P[2], quiet(v[0], C[0]) & C[2],
                     over(u), over(v), np.log1p(under(u[0] + w) - under(u[0] + w - 60)),
                     self.fixed].astype(float)

    def weights(self, X, keep=None):
        """Rows that turn the repeats into the three effects (least squares)."""
        keep = np.ones(self.n, bool) if keep is None else keep
        W = np.zeros((3, self.n))
        W[:, keep] = np.linalg.pinv(X[keep])[:3]
        return W


def pvalue(null, value):
    m = np.median(null)
    return (1 + np.sum(np.abs(null - m) >= abs(value - m))) / (1 + len(null))


def verdict(e, q, pe, pq, e2, half):
    if pe <= .05 and pq <= .05 and e * q > 0 and e * e2 > 0:
        return "same again" if e > 0 else "another form"
    if pe <= .05:
        return "not told from shared phases"
    return "no" if abs(e) + half < LIMIT else "undecided"


def banks(D, rng, k):
    X = [D.design(D.moved(rng)) for _ in range(k)]
    small = D.day != BIG
    return X, np.array([D.weights(x) for x in X]), np.array([D.weights(x, small) for x in X])


def judge(W, W2, k, y):
    """World k is taken as the truth, the other worlds are its chance model."""
    c = W @ y
    e, q = c[:, 0], c[:, 0] - c[:, 1:].mean(1)
    o = np.arange(len(e)) != k
    return verdict(e[k], q[k], pvalue(e[o], e[k]), pvalue(q[o], q[k]),
                   W2[k][0] @ y, 1.96 * e[o].std())


def rates(names):
    c = Counter(names)
    return "  ".join(f"{v} {c[v] / len(names):.3f}" for v in
                     ("same again", "another form", "not told from shared phases", "no", "undecided"))


def plant(y, quiet, d, rng):
    """Move the repeat rate by d between unanswered and answered, the mean stays."""
    y, h, m = y.copy(), rng.random(len(y)), y.mean()
    up, down = (quiet == 1, quiet == 0) if d > 0 else (quiet == 0, quiet == 1)
    d = abs(d)
    y[up & (y == 0) & (h < d / 2 / (1 - m))] = 1
    y[down & (y == 1) & (h < d / 2 / m)] = 0
    return y


def power(D, k=400, runs=2000):
    rng = np.random.default_rng(SEED)
    X, W, W2 = banks(D, rng, k)
    print("sd of the effect by chance %.4f" % (W[:, 0] @ D.y).std())
    for d in (0, .03, .05, .08, .10, .12, .15, -.05, -.08, -.10, -.15):
        r = []
        for _ in range(runs):
            j = rng.integers(k)
            r.append(judge(W, W2, j, plant(D.y, X[j][:, 0], d, rng)))
        print(f"planted {d:+.2f}  {rates(r)}")


def rivals(D, k=300, runs=1000):
    """No link from answer to repeat, but something that could look like one."""
    rng = np.random.default_rng(SEED + 1)
    X, W, W2 = banks(D, rng, k)
    own = np.array([[X[j][:, 3], X[j][:, 4]] for j in range(k)])
    for share in (.1, .2, .3):
        r = []
        for _ in range(runs):
            j, y = rng.integers(k), D.y.copy()
            for side in (0, 1):
                y[(own[j, side] == 1) & (rng.random(D.n) < share)] = 0
            r.append(judge(W, W2, j, y))
        print(f"type misread in {share:.0%} of overlapped codas  {rates(r)}")
    for share in (.1, .2):
        # A change of type is one coda missed: where another's coda overlaps the end of a pair,
        # the wearer's own next coda is lost and a later one, less alike, is taken for it.
        r = []
        for _ in range(runs):
            j, y = rng.integers(k), D.y.copy()
            later = rng.permutation(D.y) * D.y
            hit = (own[j, 1] == 1) & (rng.random(D.n) < share)
            y[hit] = later[hit]
            r.append(judge(W, W2, j, y))
        print(f"{share:.0%} of overlapped wearer codas not listed  {rates(r)}")
    real = D.oth
    for tau in (10, 30, 120, 300):
        r = []
        for _ in range(runs // 5):
            y, oth = D.y.copy(), D.moved(rng)
            for s, (lo, hi) in enumerate(D.span):
                t, state, edge, level = lo, rng.random() < .5, [], []
                while t < hi:
                    t += rng.exponential(tau)
                    edge.append(t)
                    level.append(state)
                    state = not state
                at = lambda x: np.array(level)[np.minimum(np.searchsorted(edge, x), len(edge) - 1)]
                if len(oth[s]):
                    oth[s] = oth[s][at(oth[s][:, 0]) | (rng.random(len(oth[s])) < .3)]
                i = np.flatnonzero(D.sess == s)
                if len(i):
                    y[i[at(D.mid[i]) & (rng.random(len(i)) < .2)]] = 0
            D.oth = oth
            _, V, V2 = banks(D, rng, 60)
            x = D.design(oth)
            V[0], V2[0] = D.weights(x), D.weights(x, D.day != BIG)
            r.append(judge(V, V2, 0, y))
            D.oth = real
        print(f"shared phases of {tau} s, others 30% as busy and 20% fewer changes lost  {rates(r)}")


def census(D):
    print("pairs", D.n, "tags", len({q[2].tag for q in D.pairs}), "dates", len(D.days),
          "sessions", len(set(D.sess)))
    print("left out", dict(D.lost))
    X = D.design(D.oth)
    print("nobody between %d, somebody %d; repeats of all pairs %.3f" % (
        X[:, 0].sum(), D.n - X[:, 0].sum(), D.y.mean()))
    hit = X[:, 0] == 0
    print("answered pairs whose first or second coda overlaps another coda",
          int((hit & (X[:, 3:5].sum(1) > 0)).sum()))
    print("types with a term", D.types)
    for d in D.days:
        i = D.day == d
        print(d, "pairs", i.sum(), "nobody", int(X[i, 0].sum()), "somebody", int((1 - X[i, 0]).sum()))


def score(D):
    rng = np.random.default_rng(SEED + 2)
    X = D.design(D.oth)
    W, small = D.weights(X), D.day != BIG
    eff = W @ D.y
    e, q = eff[0], eff[0] - eff[1:].mean()
    null = np.array([D.weights(D.design(D.moved(rng))) @ D.y for _ in range(SHIFTS)])
    nq = null[:, 0] - null[:, 1:].mean(1)
    e2 = (D.weights(X, small) @ D.y)[0]
    half = 1.96 * null[:, 0].std()
    pe, pq = pvalue(null[:, 0], e), pvalue(nq, q)
    quiet = X[:, 0] == 1
    print("raw repeats: nobody %d/%d, somebody %d/%d" % (
        D.y[quiet].sum(), quiet.sum(), D.y[~quiet].sum(), (~quiet).sum()))
    print("effect %+.4f (chance median %+.4f, half width %.4f) p %.4f" % (
        e, np.median(null[:, 0]), half, pe))
    print("neighbour before %+.4f, neighbour after %+.4f" % tuple(eff[1:]))
    print("beyond neighbours %+.4f (chance median %+.4f) p %.4f" % (q, np.median(nq), pq))
    print("without 2 March %+.4f" % e2)
    print("VERDICT:", verdict(e, q, pe, pq, e2, half))
    jack = []
    for d in D.days:
        i = D.day == d
        jack.append((D.weights(X, ~i) @ D.y)[0])
        a, b = i & quiet, i & ~quiet
        print(d, "nobody %d/%d somebody %d/%d" % (D.y[a].sum(), a.sum(), D.y[b].sum(), b.sum()),
              "effect without this date %+.4f" % jack[-1])
    jack, m = np.array(jack), len(jack)
    print("date jackknife standard error %.4f" % np.sqrt((m - 1) / m * np.sum((jack - jack.mean()) ** 2)))


def invented(rng, answer=0.0, dates=14):
    """Whales with their own rhythm and sticky types. answer: extra repeats after silence."""
    runs = []
    for d in range(dates):
        for _ in range(7):
            oth, t = [], rng.uniform(0, 10)
            while t < 150:
                oth.append(Coda(t, t + 1, False, "x", 5, "", np.zeros(40), ""))
                t += 1.5 + rng.exponential(7)
            own, t, kind = [], rng.uniform(0, 10), "A"
            while t < 150:
                if own:
                    quiet = not any(own[-1].start + JOINT < o.start < t - JOINT for o in oth)
                    if rng.random() < .19 - (answer / 2 if quiet else -answer / 2):
                        kind = rng.choice([k for k in "ABC" if k != kind])
                own.append(Coda(t, t + 1, True, str(kind), 5, f"d{d:02}", np.zeros(40), f"t{d}"))
                t += 2 + rng.exponential(4)
            runs.append(sorted(own + oth, key=lambda c: c.start))
    return runs


def test():
    """Hand-made table, then invented whales with and without a planted answer."""
    C = lambda s, own, kind: Coda(s, s + 1, own, kind, 5, "d", np.zeros(40), "t")
    run = [C(0, True, "A"), C(5, True, "A"), C(7.5, False, "x"), C(10, True, "B"),
           C(10.1, False, "x"), C(15, True, "B"), C(60, True, "B")]
    D = Data([run])
    X = D.design(D.oth)
    assert D.n == 3 and list(D.y) == [1, 0, 1]
    assert D.lost["more than 30 s apart"] == 1
    assert X[:, 0].tolist() == [1, 0, 1], "a joint start is no answer"
    assert X[:, 1].tolist() == [0, 1, 0] and X[:, 2].tolist() == [0, 1, 0]
    assert X[:, 3].tolist() == [0, 0, 1] and X[:, 4].tolist() == [0, 1, 0]
    rng = np.random.default_rng(1)
    for d in (0, .15, -.15):
        r = []
        for _ in range(40):
            D = Data(invented(rng, d))
            _, W, W2 = banks(D, rng, 100)
            x = D.design(D.oth)
            W[0], W2[0] = D.weights(x), D.weights(x)
            r.append(judge(W, W2, 0, D.y))
        print(f"invented whales, planted {d:+.2f}, {D.n} pairs:  {rates(r)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("table", nargs="?")
    for f in ("test", "census", "power", "rivals", "score"):
        ap.add_argument("--" + f, action="store_true")
    o = ap.parse_args()
    if o.test:
        test()
    if o.table:
        D = Data(sessions(load(o.table)))
        for f in ("census", "power", "rivals", "score"):
            if getattr(o, f):
                globals()[f](D)
