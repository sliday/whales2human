"""Does the order of coda kinds have a direction? If A is followed by B more than B by A
on some days, does that hold on other days? Plan: experiments/order-arrow-plan.md

python3 -I experiments/order_arrow.py --dialogues CSV --pacific CSV [--count | --simulate N]
"""
import argparse
import csv
import hashlib
import re
from collections import Counter, defaultdict

import numpy as np

SHA = {"dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"}


def read(path, name):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA[name], "unexpected input file"
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def form(g):
    """Click count and which gaps are long; regular if the longest is under 1.5 x the shortest."""
    n = len(g) + 1
    if n > 10:
        return "11+"
    if max(g) < 1.5 * min(g):
        return f"{n}R"
    cut = (max(g) * min(g)) ** .5
    return f"{n}" + "".join("L" if x > cut else "s" for x in g)


def dominica(path):
    """Blocks: (group, date, [kinds of each voice in order]). A block is one episode."""
    seen, ep = defaultdict(list), defaultdict(lambda: defaultdict(list))
    for r in read(path, "dialogues"):
        n = int(r["nClicks"])
        g = [float(r[f"ICI{j}"]) for j in range(1, n)]
        if n < 3 or min(g) <= 0:
            continue
        rec, t = r["REC"], float(r["TsTo"])
        if any(max(abs(a - b) for a, b in zip(g, h)) < .002 and (q[:6] != rec[:6] or (q == rec and abs(u - t) < .5)) for h, q, u in seen[rec[:5], n]):
            continue
        seen[rec[:5], n].append((g, rec, t))
        ep[rec][r["Whale"]].append((t, form(g)))
    return [("all", rec[:5], [[k for _, k in sorted(v)] for v in e.values()]) for rec, e in ep.items()]


def pacific(path):
    """A block is one clan on one day, in catalogue order. Days that look sorted by click count are left out."""
    d = defaultdict(list)
    for r in read(path, "pacific"):
        m = re.search(r"(\d+)$", r["coda_number"])
        if m and len(r["date"]) == 10:
            d[r["loc"], r["date"]].append((int(m[1]), int(r["nclicks"]), r["clan_name"], r["coda_type"]))
    rng, out, left = np.random.default_rng(0), [], 0
    for (loc, date), v in sorted(d.items()):
        v.sort(key=lambda x: x[0])
        n = np.array([x[1] for x in v])
        if len(v) < 20:
            continue
        if np.mean(np.diff(n) < 0) < .5 * np.mean([np.mean(np.diff(rng.permutation(n)) < 0) for _ in range(100)]):
            left += 1
            continue
        for clan in sorted({x[2] for x in v} - {"#N/A"}):
            runs, cur = [], []
            for x in v:                       # an unnamed type or another clan breaks the sequence
                if x[2] == clan and x[3] != "#N/A":
                    cur.append(x[3])
                elif cur:
                    runs.append(cur)
                    cur = []
            out.append((clan, loc + date, runs + [cur]))
    return out, left


class Arrow:
    """Signed counts of unlike neighbors, one row per block."""

    def __init__(self, blocks):
        self.parts = []
        for group in sorted({b[0] for b in blocks}):
            mine = [b for b in blocks if b[0] == group]
            pair, rows = {}, []
            for _, date, seqs in mine:
                c = Counter()
                for s in seqs:
                    for a, b in zip(s, s[1:]):
                        if a != b:
                            c[min(a, b), max(a, b), a < b] += 1
                rows.append(c)
                for a, b, _ in c:
                    pair.setdefault((a, b), len(pair))
            D, M = np.zeros((2, len(mine), len(pair)))
            for i, c in enumerate(rows):
                for (a, b, up), k in c.items():
                    D[i, pair[a, b]] += k if up else -k
                    M[i, pair[a, b]] += k
            date = np.unique([b[1] for b in mine], return_inverse=True)[1]
            G = np.eye(date.max() + 1)[date].T                # date x block
            Md = G @ M
            use = ((Md > 0).sum(0) > 1)                       # a pair must occur on two dates
            if use.any():
                self.parts.append((group, G, D[:, use], Md[:, use], M[:, use]))

    def score(self, flips=None):
        """Right minus wrong guesses of which came first, by the direction learned on the other dates,
        each guess weighed by how far the other dates lean. flips [run, block] turns whole blocks around. Returns (net, total weight)."""
        net, tried = 0., 0.
        at = 0
        for _, G, D, Md, _ in self.parts:
            b = D.shape[0]
            f = np.ones((1, b)) if flips is None else flips[:, at:at + b]
            at += b
            Dd = np.stack([(f[:, g > 0] @ D[g > 0]) for g in G], 1)          # run x date x pair
            lean = (Dd.sum(1, keepdims=True) - Dd) / (Md.sum(0) - Md + 4)      # -1 to 1, near 0 when little was seen
            net = net + (Dd * lean).sum((1, 2))
            tried = tried + (Md * np.abs(lean)).sum((1, 2))
        return net, tried

    @property
    def blocks(self):
        return sum(p[2].shape[0] for p in self.parts)

    def fixed(self):
        """Share of unlike neighbors in the more usual order of their pair, for the size of a plant."""
        return sum((np.abs(p[2].sum(0)) + p[4].sum(0)).sum() / 2 for p in self.parts) / sum(p[4].sum() for p in self.parts)

    def test(self, runs, rng):
        net, tried = self.score()
        x = (net / tried)[0]
        null = []
        for _ in range(max(1, runs // 100)):
            a, b = self.score(rng.choice((-1., 1.), (100, self.blocks)))
            null.append(a / b)
        null = np.concatenate(null)
        return x, (1 + (null >= x - 1e-12).sum()) / (len(null) + 1), np.quantile(null, .95), tried[0]


def plant(blocks, q, rng):
    """Turn every block around at random, then put a share q of unlike neighbors in one fixed order."""
    rank = defaultdict(rng.random)
    out = []
    for g, d, seqs in blocks:
        turn = rng.random() < .5
        new = []
        for s in seqs:
            s = s[::-1] if turn else list(s)
            i = 0
            while i < len(s) - 1:
                if s[i] != s[i + 1] and rng.random() < q:
                    if rank[g, s[i]] > rank[g, s[i + 1]]:
                        s[i], s[i + 1] = s[i + 1], s[i]
                    i += 1                    # leave a pair alone once it is in order
                i += 1
            new.append(s)
        out.append((g, d, new))
    return out


def plant_even(arrow, q, rng, only=None):
    """Added after review. Every unlike neighbor obeys the fixed order of its pair with chance q, on its own,
    in every clan or in one. The other clans get chance 1/2."""
    parts = []
    for group, G, D, Md, M in arrow.parts:
        way = rng.choice((-1., 1.), D.shape[1])
        n = M.astype(int)
        parts.append((group, G, way * (2 * rng.binomial(n, q if only in (None, group) else .5) - n), Md, M))
    new = object.__new__(Arrow)
    new.parts = parts
    return new


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--dialogues", required=True)
    a.add_argument("--pacific", required=True)
    a.add_argument("--count", action="store_true")
    a.add_argument("--simulate", type=int, default=0)
    a.add_argument("--even", type=int, default=0, help="planted worlds in which every neighbor obeys alike, Pacific only")
    a.add_argument("--clan", help="with --even: plant in this clan only")
    a.add_argument("--share", type=float, nargs="+", default=[.5, .526, .537, .55, .56, .6])
    a = a.parse_args()
    pac, left = pacific(a.pacific)
    if a.even:
        ar = Arrow(pac)
        for q in a.share:
            hit = 0
            for w in range(a.even):
                rng = np.random.default_rng([w, int(1000 * q)])
                hit += plant_even(ar, q, rng, a.clan).test(200, rng)[1] < .025
            print(f"{100 * q:.1f}% in order, {a.clan or 'every clan'}: found {hit}/{a.even}", flush=True)
        return
    for name, blocks in (("Dominica", dominica(a.dialogues)), ("Pacific", pac)):
        ar = Arrow(blocks)
        print(f"{name}: {len(blocks)} blocks, {len({b[1] for b in blocks})} dates, {ar.blocks} blocks in the test, "
              f"{sum(p[4].sum() for p in ar.parts):.0f} unlike neighbors of a pair seen on two dates" + (f", {left} sorted days left out" if name == "Pacific" else ""), flush=True)
        if a.count:
            continue
        if a.simulate:
            for q in (0, .1, .2, .3, .45):
                r = [Arrow(plant(blocks, q, np.random.default_rng(s))).test(200, np.random.default_rng(s)) for s in range(a.simulate)]
                print(f"  planted {q}: median weighted right {50 + 50 * np.median([x[0] for x in r]):.1f}%, found {sum(x[1] < .025 for x in r)}/{a.simulate}", flush=True)
            continue
        x, p, q, tried = ar.test(10000, np.random.default_rng(1))
        print(f"  which came first: {50 + 50 * x:.1f}% right, weighed by the lean of other dates, chance up to {50 + 50 * q:.1f}%, p {p:.4f}")


if __name__ == "__main__":
    main()
