"""Counts asked for by the review of @siriusfreak on #2531. All after the score, all without the days of two camera clocks.

  python3 -I review.py PHOTOS.xlsx        review.txt, about a minute
"""
import collections
import importlib.util
import math
import pathlib
import random
import re
import sys

spec = importlib.util.spec_from_file_location("corrected", pathlib.Path(__file__).with_name("corrected.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
A, L = C.A, C.L
A.rng = random.Random(20261225)
DRAWS = 5000


def has(j, *whales):
    return bool({j["a"], j["b"]} & set(whales))


def key(j):
    return j["day"], j["cluster"], j["a"], j["b"]


def right(js, use):
    v = [x for j, (_, x) in zip(js, L.record(js)) if use(j)]
    return "%g of %d" % (sum(v), len(v))


def tally(js, w):
    first = sum((j["sign"] > 0) == (j["a"] == w) for j in js if has(j, w))
    n = sum(has(j, w) for j in js)
    return "%s first %d of %d (%+d/%d)" % (w, first, n, 2 * first - n, n)


def main():
    everything = L.load(sys.argv[1])
    quality = [r.get("Q") or "" for r in L.table(sys.argv[1])]
    for r, q in zip(everything, quality):
        r["q"] = int(q) if q.isdigit() else -1
    old = L.old_set(everything)
    new = L.fresh(old)
    rows = C.without(everything, C.bad)
    js = L.joint(L.main_groups(L.groups(rows)))
    every = lambda j: True

    print("1. Gaps, all joint dives. 'both' = record and score from these gaps only (the page's row); 'score only' = record from all dives")
    for low in (5, 10, 20, 30):
        far = lambda j: j["gap"] >= low
        A.show("%d s or more, both, all joint dives" % low, [j for j in js if far(j)], every, DRAWS)
        A.show("%d s or more, both, not read by T-2023" % low, [j for j in js if far(j)], new, DRAWS)
        A.show("%d s or more, score only, all joint dives" % low, js, far, DRAWS)
        A.show("%d s or more, score only, not read by T-2023" % low, js, lambda j: far(j) and new(j), DRAWS)

    print("\n2. Joint dives not read by T-2023, without Rounder (5714) and Pinchy (5560)")
    two = "5714", "5560"
    A.show("taken out of record and score (the page's row)", [j for j in js if not has(j, *two)], new, DRAWS)
    A.show("taken out of the score only", js, lambda j: new(j) and not has(j, *two), DRAWS)

    print("\n3. Is it who is photographed most?")
    photos = collections.Counter(r["who"] for r in everything)
    for name, use in (("not read by T-2023", new), ("all joint dives", every)):
        s = L.share([(j["day"], float((photos[j["a"]] > photos[j["b"]]) == (j["sign"] > 0))) for j in js if use(j) and photos[j["a"]] != photos[j["b"]]])
        print("  the whale with more rows in the whole table went first, %s: %.1f%% of %d (%.1f to %.1f)" % (name, 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"]))
    for name, use in (("not read by T-2023", new), ("all joint dives", every)):
        votes = collections.defaultdict(float)
        for j, (_, x) in zip(js, L.record(js)):
            if use(j):
                votes[j["a"], j["b"]] += x - 0.5
        up, down = sum(x > 0 for x in votes.values()), sum(x < 0 for x in votes.values())
        p = min(1, 2 * sum(math.comb(up + down, k) for k in range(max(up, down), up + down + 1)) / 2 ** (up + down))
        print("  one vote a pair, %s: forecast right more often than wrong in %d pairs, wrong in %d, even in %d; sign test p %.4f" % (
            name, up, down, len(votes) - up - down, p))

    print("\n4. A family without an order: Oedipus 5978, Laius 5981, Jocasta 5987")
    before = L.joint(L.main_groups(L.groups(everything)))
    for name, x in (("all days", before), ("without the days of two clocks", js)):
        print("  %s: %s; forecast right for joint dives of Jocasta %s, for the pair 5981 and 5987 %s; not read only: %s and %s" % (
            name, "; ".join(tally(x, w) for w in ("5978", "5981", "5987")), right(x, lambda j: has(j, "5987")),
            right(x, lambda j: (j["a"], j["b"]) == ("5981", "5987")), right(x, lambda j: new(j) and has(j, "5987")),
            right(x, lambda j: new(j) and (j["a"], j["b"]) == ("5981", "5987"))))

    print("\n5. Quality of the first tail photograph (Q, higher is better), the worse of the two, joint dives not read by T-2023")
    for name, pick in (("the first row of that second counts", lambda x, y: x), ("the best row of that second counts", max)):
        q = {}
        for r in rows:
            if L.tail(r):
                k = r["day"], r["who"], r["t"]
                q[k] = pick(q[k], r["q"]) if k in q else r["q"]
        worse = {}                                  # fixed before any order is reversed by a coin
        for j in js:
            first, then = (j["a"], j["b"]) if j["sign"] > 0 else (j["b"], j["a"])
            worse[key(j)] = min(q[j["day"], first, j["t"]], q[j["day"], then, j["t"] + j["gap"]])
        print("  " + name)
        for low, high in ((-1, 1), (2, 2), (3, 3), (4, 6)):
            A.show("  worse Q %s" % ("none, 0 or 1" if low < 0 else low if low == high else "4 to 6"), js, lambda j: new(j) and low <= worse[key(j)] <= high, DRAWS)
        A.show("  worse Q 4 to 6, all joint dives", js, lambda j: worse[key(j)] >= 4, DRAWS)

    print("\n6. Plan rule 3 read to the letter: rows named UNID or XX and a number have no whale number and are left out")
    named = [dict(r, who=r["who"] if re.fullmatch(r"\d+", r["who"]) else "") for r in everything]
    for name, x in (("all days", named), ("without the days of two clocks", C.without(named, C.bad))):
        g = L.groups(x)
        k = L.joint(L.main_groups(g))
        r, p = L.line("  main test, " + name, L.main_pairs(k), random.Random(20261224))
        print("    %d dives, %d joint dives; %s" % (sum(map(len, g.values())), len(k), L.verdict(r, p)))
        A.show("second test, " + name, k, new, DRAWS)

    print("\n7. Knife 5562 in the joint dives of T-2023's codes, 3 to 300 s apart")
    f = [j for j in L.joint(L.groups(rows, dive=lambda r: r["part"].startswith("F"), one_m=True), 3) if has(j, L.KNIFE)]
    days = collections.defaultdict(set)
    for j in f:
        days[j["a"], j["b"]].add(j["day"])
    for name, k in (("all", f), ("only pairs seen on two days or more, as in T-2023's vote", [j for j in f if len(days[j["a"], j["b"]]) > 1])):
        print("  %s: %s" % (name, tally(k, L.KNIFE)))


if __name__ == "__main__":
    main()
