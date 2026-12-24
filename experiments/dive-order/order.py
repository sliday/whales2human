"""Does the same whale of a pair dive first? order.py PHOTOGRAPHS [--planted | --score]"""
import sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import photographs as ph

KNIFE = "5562"
NAME = {"5722": "Fingers", "5560": "Pinchy", "5561": "Mysterio", "5130": "Puzzle Piece", "5563": "Quasimodo", "5727": "Scar", "5987": "Jocasta", "5979": "Sophocles",
        "5981": "Laius", "5978": "Oedipus", "5151": "Fork", "5562": "Knife", "6058": "Canopener"}


def arrays(J):
    """One row for each pair and day: number of joint dives and in how many the first-named whale went first. Pairs of two days or more."""
    P = defaultdict(lambda: defaultdict(list))
    for a, b, d, first, _, _ in J:
        P[a, b][d].append(first)
    P = {k: v for k, v in P.items() if len(v) > 1}
    rows = [(i, d, len(z), sum(z)) for i, v in enumerate(P.values()) for d, z in v.items()]
    pair, day, n, x = zip(*rows)
    return list(P), np.array(pair), np.unique(day, return_inverse=True)[1], np.array(n, float), np.array(x, float)


def right(pair, day, n, x, past=False):
    """Share right if the whale that went first more often on the other days, or on earlier days only, is named. Ties count half."""
    x = np.atleast_2d(x); s = 2 * x - n; see = (pair[:, None] == pair) & (day < day[:, None] if past else day != day[:, None]); use = see.any(1); o = s @ see.T
    return np.where(o > 0, x, np.where(o < 0, n - x, n / 2))[:, use].sum(1) / n[use].sum(), int(n[use].sum())


def test(J, rng, past=False, draws=20000):
    """Chance: all orders of a day are reversed or not, by a coin."""
    P, pair, day, n, x = arrays(J); got, m = right(pair, day, n, x, past); null = np.concatenate([right(pair, day, n, np.where((rng.random((2000, day.max() + 1)) < .5)[:, day], x, n - x), past)[0] for _ in range(draws // 2000)])
    return got[0], (1 + (null >= got[0] - 1e-12).sum()) / (len(null) + 1), m, len(P), day.max() + 1


def tell(name, J, rng, **k):
    r, p, m, pairs, days = test(J, rng, **k); print(f"{name}: right {r:.1%} of {m} joint dives, one-sided p {p:.4f}, {pairs} pairs, {days} days")


def planted(J, rng, tries=300):
    P, pair, day, n, x = arrays(J); out = {}
    for lead in (.5, .6, .65, .7, .8):
        hit = 0
        for _ in range(tries):
            s = rng.random(len(P)) < .5; y = rng.binomial(n.astype(int), np.where(s, lead, 1 - lead)[pair]); c = right(pair, day, n, np.where((rng.random((499, day.max() + 1)) < .5)[:, day], y, n - y))[0]
            hit += (1 + (c >= right(pair, day, n, y)[0] - 1e-12).sum()) / 500 <= .05
        out[f"{lead:.0%}"] = f"{hit / tries:.0%}"
    return out


if __name__ == "__main__":
    R = ph.rows(sys.argv[1]); J = ph.joint(R); rng = np.random.default_rng(20261223)
    without = lambda who=(), year=None: [j for j in J if not set(who) & set(j[:2]) and j[2][:4] != year]
    if "--planted" in sys.argv:
        print("In every pair one whale goes first in ..., found in ... of tries\n   all:", planted(J, rng)); print("   without Knife and without 2015:", planted(without([KNIFE], "2015"), rng))
    if "--score" in sys.argv:
        tell("THE VOTE, leader of the other days", J, rng, draws=100000)
        print("After the score")
        tell("   leader of earlier days only", J, rng, past=True); tell("   without Knife", without([KNIFE]), rng); tell("   without 2015", without(year="2015"), rng); tell("   without both", without([KNIFE], "2015"), rng)
        tell("   2015 alone, without Knife", [j for j in without([KNIFE]) if j[2][:4] == "2015"], rng)
        for low in (1, 10): tell(f"   gaps from {low} s", ph.joint(R, low), rng)
        tell("   by the last photograph of each dive", ph.joint(R, last=True), rng)
        W, D, F = Counter(), defaultdict(set), Counter()
        for a, b, d, first, _, _ in J:
            for w, f in ((a, first), (b, not first)):
                W[w] += 1; F[w] += f; D[w].add(d)
        print("   first in ... of all joint dives, whales with 20 or more:", ", ".join(f"{NAME.get(w, w)} {F[w]} of {W[w]} on {len(D[w])} days" for w in sorted((w for w in W if W[w] >= 20), key=lambda w: -F[w] / W[w])))
        K = [(j[2], j[3] if j[0] == KNIFE else not j[3]) for j in J if KNIFE in j[:2]]; by = defaultdict(list)
        for d, f in K: by[d].append(f)
        print("   Knife: by year", {y: f"{sum(f for d, f in K if d[:4] == y)} of {sum(d[:4] == y for d, _ in K)}" for y in sorted({d[:4] for d, _ in K})}, "| days on which it went first more often than not:", sum(np.mean(v) > .5 for v in by.values()), "of", len(by))
