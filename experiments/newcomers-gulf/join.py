"""Does a whale that starts to click take up the pace of one already heard? Gulf of Mexico. See plan.md.

    python3 join.py count       numbers only
    python3 join.py power       blind: the same newcomers with first whales of other days
    python3 join.py score       once"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GULF = HERE.parent / "gulf-pace"
sys.path.insert(0, str(GULF))
from pace import Gulf  # noqa: E402

SITES = ("canyon2018", "rest2018", "canyon2019", "slope2019")
BIN, LAGS, CUT = 30.0, range(2, 7), 0.7                    # s; bins: 1 to 3 minutes; log pace. All as in ../leaders/lead.py
LATER, WATCH = 120.0, 1200.0                               # s: the newcomer starts so much later, and is watched for so long
GONE = 2 * 3600.0                                          # s: a silent whale stopped before the newcomer started, at most so long ago
DRAWS = 200
WAYS = "every newcomer alike", "every pair alike", "every day alike"


class Data:
    def __init__(self):
        G = self.G = Gulf(GULF, SITES)
        self.series = {}
        for k in np.flatnonzero(G.good):
            b = np.round(G.t[k] / BIN).astype(int)
            x = np.full(b[-1] - b[0] + 1, np.nan)
            x[b - b[0]] = np.clip(G.p[k] - G.mean[k], -CUT, CUT)
            two = np.stack([x, np.r_[x[1:], np.nan]])                          # means of two neighbouring bins, one is enough
            n = np.isfinite(two).sum(0)
            self.series[k] = b[0], np.where(n, np.nansum(two, 0) / np.maximum(n, 1), np.nan)
        P = np.array([(i, j) if G.first[i] > G.first[j] else (j, i) for i, j in zip(G.I, G.J)])
        self.P = P[G.first[P[:, 0]] - G.first[P[:, 1]] >= LATER]               # newcomer, first whale
        self.day = G.day

    def terms(self, a, b, shift=0, share=0.0):
        """newcomer a, first whale b, whose series is moved by shift bins. The two sums and the number of lines"""
        (oa, x), (ob, y) = self.series[a], self.series[b]
        ob += shift
        s, e = max(oa, ob), min(oa + len(x), ob + len(y), oa + int(WATCH / BIN))
        x, y = x[max(s - oa, 0):max(e - oa, 0)], y[max(s - ob, 0):max(e - ob, 0)]
        n = m = k = 0
        for g in LAGS:
            if len(x) > g:
                a0, a1, b0, b1 = x[:-g], x[g:], y[:-g], y[g:]
                if share:
                    a1 = (1 - share) * a1 + share * b0
                v, w = a1 * b0 - b1 * a0, (a0 ** 2 + a1 ** 2 + b0 ** 2 + b1 ** 2) / 4
                ok = np.isfinite(v)
                n, m, k = n + v[ok].sum(), m + w[ok].sum(), k + ok.sum()
        return (n / k, m / k) if k >= 2 else (0.0, 0.0)

    def rows(self, triples, share=0.0):
        """newcomer, partner, shift -> the two sums of each pair, newcomer, day"""
        R = np.array([(*self.terms(a, b, h, share), a, self.day[a]) for a, b, h in triples])
        return R[R[:, 1] > 0]

    def pairs(self):
        return self.rows([(a, b, 0) for a, b in self.P])

    def as_if(self, a, b, c, d):
        """whale b moved in time so that a starts as long after it as newcomer c after its first whale d"""
        return a, b, self.series[a][0] - self.series[c][0] + self.series[d][0] - self.series[b][0]

    def strangers(self, rng, share=0.0):
        """the same newcomers with first whales of other days at the same array"""
        q = rng.permutation(len(self.P))
        return self.rows([self.as_if(a, d, c, d) for (a, _), (c, d) in zip(self.P, self.P[q]) if self.day[a] != self.day[c] and self.G.site[a] == self.G.site[c]], share)

    def silent(self, rng):
        """the same newcomers with whales of the array that had stopped before, up to two hours ago, played as if they clicked now"""
        G, out = self.G, []
        q = self.P[rng.permutation(len(self.P))]
        for (a, _), (c, d) in zip(self.P, q):
            w = [b for b in self.series if G.site[b] == G.site[a] and G.first[a] - GONE < G.last[b] < G.first[a]]
            if w:
                out.append(self.as_if(a, rng.choice(w), c, d))
        return self.rows(out)


def index(R, days, D=None):
    """the three ways to weigh. days: the days in play. D: how often each is drawn"""
    g = np.searchsorted(days, R[:, 3])
    c = 1 / np.unique(R[:, 2], return_inverse=True, return_counts=True)[2][np.unique(R[:, 2], return_inverse=True)[1]]
    S = np.array([np.bincount(g, w * v, len(days)) for w in (c, np.ones(len(R))) for v in (R[:, 0], R[:, 1])])
    D = np.ones((1, len(days))) if D is None else D
    has = S[3] > 0
    one = np.where(has, S[2] / np.where(has, S[3], 1), 0)
    return np.array([(D @ S[0]) / (D @ S[1]), (D @ S[2]) / (D @ S[3]), (D @ one) / np.maximum(D @ has, 1)])


def judge(R, less=(0, 0, 0), Q=None, reps=4000):
    """index less a constant, or less that of other rows on the same days drawn"""
    days = np.unique(R[:, 3])
    r = np.random.default_rng(0)
    D = np.array([np.bincount(r.integers(len(days), size=len(days)), minlength=len(days)) for _ in range(reps)], float)
    v, b = index(R, days)[:, 0], index(R, days, D)
    if Q is not None:
        Q = Q[np.isin(Q[:, 3], days)]
        v, b = v - index(Q, days)[:, 0], b - index(Q, days, D)
    return [(x - c, *(np.percentile(y, [2.5, 97.5]) - c)) for x, y, c in zip(v, b, less)]


def chance(D):
    rng = np.random.default_rng(0)
    R = np.array([index(r, np.unique(r[:, 3]))[:, 0] for r in (D.strangers(rng) for _ in range(DRAWS))])
    print("first whales of other days give " + ", ".join(f"{m:+.3f} (sd {s:.3f}) {w}" for m, s, w in zip(R.mean(0), R.std(0), WAYS)))
    return R.mean(0)


def count(D):
    R = D.pairs()
    c = np.unique(R[:, 3], return_counts=True)[1]
    print(f"{len(D.P)} pairs with a newcomer, {len(R)} with values at the same moments, {len(set(R[:, 2]))} newcomers on {len(c)} days")
    print("pairs a day", sorted(c.tolist(), reverse=True))
    Q = D.silent(np.random.default_rng(1))
    print(f"with a silent whale: {len(set(Q[:, 2]))} newcomers on {len(set(Q[:, 3]))} days")


def power(D, tries=300):
    c, rng = chance(D), np.random.default_rng(1)
    for share in (0, .03, .05, .1, .15, .2):
        v = np.array([[(x[0], x[1] > 0) for x in judge(D.strangers(rng, share), c, reps=400)] for _ in range(tries)])
        print(f"  takes over {share:.2f}: " + "; ".join(f"{w} {v[:, k, 0].mean():+.3f}, sd {v[:, k, 0].std():.3f}, above 0 in {v[:, k, 1].mean():.0%}" for k, w in enumerate(WAYS)), flush=True)


def show(name, r):
    print(name)
    for w, (v, a, b) in zip(WAYS, r):
        print(f"  {w:22s} {v:+.3f} ({a:+.3f} to {b:+.3f})")


def score(D):
    c, R = chance(D), D.pairs()
    print(f"{len(R)} pairs, {len(set(R[:, 2]))} newcomers, {len(set(R[:, 3]))} days")
    a = judge(R, c)
    show("1. The newcomer takes up the pace of the first whale, less chance", a)
    top = max(set(R[:, 3]), key=lambda k: (1 / np.unique(R[:, 2], return_counts=True)[1][np.searchsorted(np.unique(R[:, 2]), R[R[:, 3] == k, 2])]).sum())
    b = judge(R[R[:, 3] != top], c)
    show(f"   without the heaviest day, {D.G.names[int(top)]}", b)
    rng = np.random.default_rng(2)
    Q = np.vstack([D.silent(rng) for _ in range(20)])
    show("2. The same newcomers and whales that had fallen silent up to two hours before, less chance", judge(Q, c))
    d = judge(R[np.isin(R[:, 2], Q[:, 2])], Q=Q)
    show("   the whale heard now less the silent one, newcomers that have both", d)
    held = a[0][1] > 0 and b[0][1] > 0 and a[2][0] > 0
    print("1:", "HELD" if held else "NOT SHOWN, taking over 10% excluded" if a[0][1] <= 0 and max(a[0][2], a[1][2]) < 0.10 else "UNDETERMINED", "| 2:", "HELD" if held and d[0][1] > 0 else "NOT SHOWN")
    print("Without a vote")
    for name, sites in (("2018", (0, 1)), ("2018, files drawn first", (0,)), ("2018, the others", (1,)), ("2019", (2, 3))):
        m = np.isin(D.G.site[R[:, 2].astype(int)], sites)
        if len(set(R[m, 3])) > 4:
            show(f"  {name}: {m.sum()} pairs", judge(R[m], c))


if __name__ == "__main__":
    {"count": count, "power": power, "score": score}[sys.argv[1]](Data())
