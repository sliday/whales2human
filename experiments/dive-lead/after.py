"""Chosen AFTER the score: attempts to break the second result of dive_lead.py, and what it is made of.

  python3 -I after.py PHOTOS.xlsx [GENETICS.xlsx]
"""
import collections
import importlib.util
import pathlib
import random
import re
import statistics
import sys

spec = importlib.util.spec_from_file_location("dive_lead", pathlib.Path(__file__).with_name("dive_lead.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
rng = random.Random(7)
DRAWS = 1000


def show(name, js, target=lambda j: True, draws=DRAWS):
    s = L.share(L.record(js, target))
    print("  %-58s %5.1f%% of %3d  (%5.1f to %5.1f)  p %.4f  %d days" % (
        name, 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"], L.chance_record(js, target, rng, draws), s["days"]), flush=True)


def by_pair(js, target):
    """T-2023's own forecast: the whale that went first more often in the same pair on other days."""
    tot, per = collections.Counter(), collections.Counter()
    for j in js:
        tot[j["a"], j["b"]] += j["sign"]; per[j["a"], j["b"], j["day"]] += j["sign"]
    days = collections.defaultdict(set)
    for j in js:
        days[j["a"], j["b"]].add(j["day"])
    out = []
    for j in js:
        if target(j) and len(days[j["a"], j["b"]]) > 1:
            r = (tot[j["a"], j["b"]] - per[j["a"], j["b"], j["day"]]) * j["sign"]
            out.append((j["day"], 1.0 if r > 0 else 0.0 if r < 0 else 0.5))
    return out


def earlier(js):
    out, order = [], sorted(js, key=lambda j: j["day"])
    tot, n, wait, day = collections.Counter(), collections.Counter(), [], None
    for j in order:
        if j["day"] != day:
            for k in wait:
                tot[k["a"]] += k["sign"]; tot[k["b"]] -= k["sign"]; n[k["a"]] += 1; n[k["b"]] += 1
            wait, day = [], j["day"]
        wait.append(j)
        if n[j["a"]] or n[j["b"]]:
            r = (tot[j["a"]] / (n[j["a"]] + 2) - tot[j["b"]] / (n[j["b"]] + 2)) * j["sign"]
            out.append((j["day"], 1.0 if r > 1e-12 else 0.0 if r < -1e-12 else 0.5))
    return out


def main():
    rows = L.load(sys.argv[1])
    everyone = L.groups(rows)
    g = L.main_groups(everyone)
    js = L.joint(g)
    new = L.fresh(L.old_set(rows))
    print("1. Why did T-2023 not see it? Forecast by whale (ours) and by pair (T-2023), Knife and early 2015 out")
    show("by whale, joint dives T-2023 read", js, lambda j: not new(j))
    show("by whale, joint dives it did not read", js, new)
    for name, f in (("read", lambda j: not new(j)), ("not read", new), ("all", lambda j: True)):
        s = L.share(by_pair(js, f))
        print("  by pair, %-49s %5.1f%% of %3d  (%5.1f to %5.1f)  %d days" % (name, 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"], s["days"]))
    train = [j for j in js if not new(j)]
    tot, n = collections.Counter(), collections.Counter()
    for j in train:
        for w, x in ((j["a"], j["sign"]), (j["b"], -j["sign"])):
            tot[w, j["day"]] += x; n[w, j["day"]] += 1
    out = []
    for j in js:
        if new(j):
            r = [sum(v for (w, d), v in tot.items() if w == z and d != j["day"]) / (2 + sum(v for (w, d), v in n.items() if w == z and d != j["day"])) for z in (j["a"], j["b"])]
            out.append((j["day"], 0.5 if r[0] == r[1] else float((r[0] > r[1]) == (j["sign"] > 0))))
    s = L.share(out)
    print("  record taken only from the read, scored on the not read:    %5.1f%% of %3d  (%5.1f to %5.1f)" % (100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"]))
    s = L.share(earlier(js))
    print("  record of earlier days only:                                %5.1f%% of %3d  (%5.1f to %5.1f)" % (100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"]))

    print("\n2. Is it the camera? Scored by gap, record from all")
    for a, b in ((1, 2), (3, 4), (5, 9), (10, 29), (30, 300)):
        show("gap %d to %d s" % (a, b), js, lambda j: a <= j["gap"] <= b)
    far = [j for j in js if j["gap"] >= 5]
    show("only gaps of 5 s or more, record too", far)
    show("only gaps of 10 s or more, record too", [j for j in js if j["gap"] >= 10])

    print("\n3. Is it calves or the codes?")
    calves = collections.defaultdict(set)
    for r in rows:
        calves[r["day"], r["cluster"]].add(r["calves"])
    calf = lambda j: any(re.fullmatch(r"[1-9]\d*", x) for x in calves[j["day"], j["cluster"]])
    show("a calf beside them, record too", [j for j in js if calf(j)])
    show("no calf beside them, record too", [j for j in js if not calf(j)])
    show("code F only, record too", L.joint(L.main_groups(L.groups(rows, lambda r: L.tail(r) and r["part"] == "F"))))
    ever = collections.defaultdict(collections.Counter)
    for r in rows:
        ever[r["who"]][r["cls"][:1]] += 1
    young = {w for w in ever if ever[w]["C"] > 0.02 * ever[w]["A"]}
    show("without whales with over 2%% of rows as calf (%d)" % len({w for j in js for w in (j["a"], j["b"]) if w in young}),
         [j for j in js if j["a"] not in young and j["b"] not in young])
    show("clusters of two divers only", [j for j in js if len(g[j["day"], j["cluster"]]) == 2])

    print("\n4. Is it one whale, one year, one day?")
    first, count, days = collections.Counter(), collections.Counter(), collections.defaultdict(set)
    for j in js:
        for w, x in ((j["a"], j["sign"] > 0), (j["b"], j["sign"] < 0)):
            first[w] += x; count[w] += 1; days[w].add(j["day"])
    res = []
    for w in count:
        s = L.share(L.record([j for j in js if w not in (j["a"], j["b"])]))
        res.append((s["est"], w))
    res.sort()
    print("  without each whale in turn: %.3f (%s), %.3f (%s) ... %.3f (%s)" % (res[0] + res[1] + res[-1]))
    left, gone = js, []
    for k in range(4):
        res = sorted((L.share(L.record([j for j in left if w not in (j["a"], j["b"])]))["est"], w)
                     for w in {x for j in left for x in (j["a"], j["b"])})
        gone.append(res[0][1])
        left = [j for j in left if gone[-1] not in (j["a"], j["b"])]
        show("without the %d whales that carry most: %s" % (k + 1, " ".join(gone)), left)
    back = {"5560", "5714", "5987"}
    show("without Pinchy, Rounder and Jocasta", [j for j in js if j["a"] not in back and j["b"] not in back])
    for y in sorted({L.date(j["day"]).year for j in js}):
        s = L.share(L.record(js, lambda j: L.date(j["day"]).year == y))
        t = L.share(L.record([j for j in js if L.date(j["day"]).year != y]))
        print("  %d: %5.1f%% of %3d    without it %5.1f%%" % (y, 100 * s["est"], s["n"], 100 * t["est"]))
    tot, n = collections.Counter(), collections.Counter()
    for j in js:
        y = L.date(j["day"]).year
        for w, x in ((j["a"], j["sign"]), (j["b"], -j["sign"])):
            tot[w, y] += x; n[w, y] += 1; tot[w] += x; n[w] += 1
    out = []
    for j in js:
        y = L.date(j["day"]).year
        a, b = ((tot[w] - tot[w, y]) / (n[w] - n[w, y] + 2) for w in (j["a"], j["b"]))
        if n[j["a"]] > n[j["a"], y] or n[j["b"]] > n[j["b"], y]:
            out.append((y * 1000 + j["day"] % 1000, 0.5 if a == b else float((a > b) == (j["sign"] > 0))))
    s = L.share(out)
    print("  record of other YEARS only:                                 %5.1f%% of %3d  (%5.1f to %5.1f)" % (100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"]))

    print("\n5. How often each whale with 25 or more joint dives goes first (Knife and early 2015 out)")
    name = {}
    if len(sys.argv) > 2:
        import zipfile, xml.etree.ElementTree as ET
        z = zipfile.ZipFile(sys.argv[2]); NS = L.NS
        words = ["".join(t.text or "" for t in si.iter(NS + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        for row in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
            v = []
            for c in list(row)[:4]:
                t = c.find(NS + "v"); t = "" if t is None else t.text
                v.append(words[int(t)] if c.get("t") == "s" and t else t)
            name[L.number(v[0])] = " ".join(v[1:4])
    for w in sorted((w for w in count if count[w] >= 25), key=lambda w: -first[w] / count[w]):
        print("  %s %-28s %3d of %3d = %3.0f%%  %d days" % (w, name.get(w, ""), first[w], count[w], 100 * first[w] / count[w], len(days[w])))

    print("\n6. Do the young go second? Young = more than 2% of the rows of its life here as a calf")
    old = {w for w in ever if ever[w]["C"] <= 0.02 * ever[w]["A"]}

    def elder(name, use):
        m = [(j["day"], float((j["sign"] > 0) == (j["a"] in old))) for j in use]
        if len({d for d, _ in m}) < 3:
            return
        per = collections.defaultdict(float)
        for d, v in m:
            per[d] += v - 0.5
        seen = abs(sum(per.values()))
        p = (1 + sum(abs(sum(x * rng.choice((1, -1)) for x in per.values())) >= seen - 1e-9 for _ in range(5000))) / 5001
        s = L.share(m)
        print("  %-58s %5.1f%% of %3d  (%5.1f to %5.1f)  p %.4f  %d days" % (name, 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"], p, s["days"]))

    mixed = [j for j in js if (j["a"] in old) != (j["b"] in old)]
    elder("the whale never seen as a calf goes first", mixed)
    elder("  gaps of 5 s or more", [j for j in mixed if j["gap"] >= 5])
    for w in ("5701", "5978", "6058", "5698"):
        elder("  without %s %s" % (w, name.get(w, "")), [j for j in mixed if w not in (j["a"], j["b"])])
    show("the forecast by record among whales never seen as calves", [j for j in js if j["a"] in old and j["b"] in old])

    print("\n7. A tie the plan did not settle: on 26 March 2011 whale 5548 has two rows in one second, clusters 201121003 and 201112003")
    pairs = L.main_pairs(js)
    print("  first row counts (the score): %d of %d. Other row counts, one more case:" % (sum(v for _, v in L.marks(pairs)), len(pairs)))
    other = [dict(r, cluster="201112003") if r["cluster"] == "201121003" and r["who"] == "5548" else r for r in rows]
    more = L.joint(L.main_groups(L.groups(other)))
    s = L.share(L.marks(L.main_pairs(more)))
    print("  %.0f of %d = %.1f%%  (%.1f to %.1f)  p %.4f" % (s["est"] * s["n"], s["n"], 100 * s["est"], 100 * s["low"], 100 * s["high"],
          L.chance_again(L.main_pairs(more), rng, 20000)))
    show("the second test then", more, L.fresh(L.old_set(rows)))


if __name__ == "__main__":
    main()
