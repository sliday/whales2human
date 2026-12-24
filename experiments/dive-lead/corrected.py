"""Written AFTER the score and after the review: the same tests without the days on which two camera clocks differ.

  python3 -I corrected.py PHOTOS.xlsx GENETICS.xlsx            corrected.txt, about two minutes
  python3 -I corrected.py PHOTOS.xlsx --simulate [worlds]      corrected-simulation.txt, made-up orders on the days left

The frozen program and its output stay as they were. Here the cluster number is blanked on the bad days, so that no
joint dive is formed on them. Everything else, also the count of rows as adult, calf or male, is untouched.
"""
import collections
import datetime
import importlib.util
import pathlib
import random
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile

spec = importlib.util.spec_from_file_location("after", pathlib.Path(__file__).with_name("after.py"))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
L = A.L
LOAD = L.load
GENES = "8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1"
D = datetime.date


def bad(day):
    d = L.date(day)
    return D(2010, 2, 3) <= d <= D(2010, 2, 11) or d == D(2009, 3, 18)


def wide(day):
    d = L.date(day)
    return (d.year, d.month) in ((2010, 2), (2009, 3))


def without(rows, out):
    return [dict(r, cluster="") if out(r["day"]) else r for r in rows]


def scan(rows):
    """One whale cannot dive twice within minutes. If it seems to, at one spacing for several whales, clocks differ."""
    per, dives = collections.defaultdict(set), collections.Counter()
    for r in rows:
        if r["who"] not in ("", "0") and r["cluster"] and L.tail(r):
            per[r["day"], r["cluster"], r["who"]].add(r["t"])
    gaps = collections.defaultdict(list)
    for (d, c, w), ts in per.items():
        ts = sorted(ts)
        dives[d] += 1
        start = [ts[0]] + [b for a, b in zip(ts, ts[1:]) if b - a >= 20]      # first photograph of each series
        gaps[d] += [(b - a, w) for a, b in zip(start, start[1:]) if b - a <= 240]
    print("1. Same whale, same cluster, two series of tail photographs that start 20 to 240 s apart: seconds between them")
    alone = []
    for d in sorted(gaps):
        v = sorted(gaps[d])
        most = max((len({w for x, w in v if c <= x <= c + 3}) for c in range(20, 241)), default=0)
        if most >= 2 or bad(d):
            print("  %s  %2d dives, %2d whales within 3 s of one spacing: %s" % (L.date(d), dives[d], most, " ".join(str(x) for x, _ in v)))
        elif not L.two_cameras(d):
            alone += [x for x, _ in v]
    print("  all other days together, outside February and March 2015:", " ".join(map(str, sorted(alone))))


def second(name, js, target, draws=2000):
    A.show(name, js, target, draws)


def leader(js):
    """Agreement with the last joint dive of the day less agreement with other days, same pairs."""
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for j in js:
        by[j["a"], j["b"]][j["day"]].append(j["sign"])
    for name, f in (("within 90 minutes", lambda s: s <= L.RECENT), ("over 90 minutes", lambda s: s > L.RECENT), ("all repeats of the day", lambda s: True)):
        v = []
        for p, q in L.again(js):
            rest = [statistics.mean(s) for d, s in by[q["a"], q["b"]].items() if d != q["day"]]
            if rest and f(q["t"] - p["t"]):
                v.append((q["day"], float(p["sign"] == q["sign"]), (1 + q["sign"] * statistics.mean(rest)) / 2))
        s = L.share([(d, x - y) for d, x, y in v])
        print("  %-24s %3d cases on %2d days: same day %.1f%%, other days %.1f%%, difference %+.1f points (%+.1f to %+.1f)" % (
            name, s["n"], s["days"], 100 * statistics.mean(x for _, x, _ in v), 100 * statistics.mean(y for _, _, y in v),
            100 * s["est"], 100 * s["low"], 100 * s["high"]))


def rows_for(title, rows, old, draws=2000):
    js = L.joint(L.main_groups(L.groups(rows)))
    new, ids = L.fresh(old), lambda j: {j["a"], j["b"]}
    rng = random.Random(20261224)
    print("\n" + title)
    print("  joint dives %d on %d days, %d pairs" % (len(js), len({j["day"] for j in js}), len({(j["a"], j["b"]) for j in js})))
    pairs, far = L.main_pairs(js), [(a, b) for a, b in L.again(js) if b["t"] - a["t"] > L.RECENT]
    r, p = L.line("  main test, within 90 minutes", pairs, rng)
    print("    verdict by the frozen rule:", L.verdict(r, p))
    L.line("  more than 90 minutes", far, rng)
    L.line("  all repeats of the day", L.again(js), rng)
    leader(js)
    second("second test, joint dives T-2023 did not read", js, new, draws)
    second("all joint dives", js, lambda j: True, draws)
    cross(js, new)
    for low in (5, 10):
        second("gaps of %d s or more, record too" % low, [j for j in js if j["gap"] >= low], lambda j: True, draws)
        second("  of these not read by T-2023", [j for j in js if j["gap"] >= low], new, draws)
    left, gone = js, []
    for _ in range(4):
        def rest(w):
            use = [j for j in left if w not in ids(j)]
            return L.share(L.record(use, new))["est"], w
        gone.append(min(rest(w) for w in {w for j in left for w in ids(j)})[1])
        left = [j for j in left if gone[-1] not in ids(j)]
        second("not read, without " + " ".join(gone), left, new, 1000)


def cross(js, new, draws=2000):
    """Record from the joint dives T-2023 had read, scored on those it had not. Whole days are reversed by a coin."""
    rng, days = random.Random(5), sorted({j["day"] for j in js})

    def marks(coin):
        total, per, n, nd = (collections.Counter() for _ in range(4))
        for j in js:
            if not new(j):
                for w, s in ((j["a"], j["sign"]), (j["b"], -j["sign"])):
                    s *= coin[j["day"]]
                    total[w] += s; per[w, j["day"]] += s; n[w] += 1; nd[w, j["day"]] += 1
        out = []
        for j in js:
            if new(j):
                x, y = ((total[w] - per[w, j["day"]]) / (n[w] - nd[w, j["day"]] + 2) for w in (j["a"], j["b"]))
                out.append((j["day"], 0.5 if abs(x - y) < 1e-12 else float((x > y) == (j["sign"] * coin[j["day"]] > 0))))
        return out

    m = marks(dict.fromkeys(days, 1))
    s, off = L.share(m), lambda m: abs(sum(v for _, v in m) - len(m) / 2)
    hit = sum(off(marks({d: rng.choice((1, -1)) for d in days})) >= off(m) - 1e-9 for _ in range(draws))
    print("  %-58s %5.1f%% of %3d  (%5.1f to %5.1f)  p %.4f  %d days" % (
        "record from what T-2023 had read, scored on the rest", 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"], (1 + hit) / (1 + draws), s["days"]))


def young(rows, js):
    print("\n6. The young go second: two ways to say who is young")
    year = collections.defaultdict(collections.Counter)
    for r in rows:
        if r["cls"][:1] in ("A", "C"):
            year[r["who"]][L.date(r["day"]).year, r["cls"][:1]] += 1
    n = lambda w, k: sum(v for (_, c), v in year[w].items() if c == k)
    calf = {w for w in year if n(w, "C") > 0.02 * n(w, "A")}
    late = set()
    for w in calf:
        grown = [y for (y, c), v in year[w].items() if c == "A" and v >= 4]
        if grown and max(y for (y, c) in year[w] if c == "C") > min(grown):
            late.add(w)
    for name, y, use in (("rows as calf over 2% of rows as adult", calf, js),
                         ("  and no row as calf after the first year with 4 rows as adult", calf - late, [j for j in js if not {j["a"], j["b"]} & late])):
        m = [(j["day"], float((j["b"] if j["sign"] > 0 else j["a"]) in y)) for j in use if (j["a"] in y) != (j["b"] in y)]
        s = L.share(m)
        per, rng = collections.defaultdict(float), random.Random(6)
        for d, v in m:
            per[d] += v - 0.5
        seen = abs(sum(per.values()))
        p = (1 + sum(abs(sum(x * rng.choice((1, -1)) for x in per.values())) >= seen - 1e-9 for _ in range(5000))) / 5001
        print("  %-66s the other whale first in %.1f%% of %d (%.1f to %.1f)  p %.4f  %d days, %d young whales" % (
            name, 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"], p, s["days"], len({w for j in use for w in (j["a"], j["b"]) if w in y and (j["a"] in y) != (j["b"] in y)})))


def genes(path, rows, everything, kept):
    import hashlib
    with open(path, "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == GENES, "file differs"
    z = zipfile.ZipFile(path)
    words = ["".join(t.text or "" for t in si.iter(L.NS + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    table = []
    for row in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(L.NS + "row"):
        d = {}
        for c in row:
            v = c.find(L.NS + "v")
            d["".join(x for x in c.get("r") if x.isalpha())] = "" if v is None else words[int(v.text)] if c.get("t") == "s" else v.text
        table.append(d)
    col = sorted(table[1], key=lambda c: (len(c), c))          # the second cell of each marker has no heading
    whale = {L.number(r[col[0]]): r for r in table[1:] if r.get(col[0])}
    markers = [(a, b) for a, b in zip(col[5::2], col[6::2])]

    def compare(a, b):
        clash = both = 0
        for x, y in markers:
            p, q = [whale[a].get(x, ""), whale[a].get(y, "")], [whale[b].get(x, ""), whale[b].get(y, "")]
            if not set(p + q) & {"", "0"}:
                both += 1
                clash += not set(p) & set(q)
        return clash, both

    print("\n7. Four pairs picked by eye. Parent and child share a variant at every marker, so a clash speaks against it")
    seen = collections.defaultdict(collections.Counter)
    for r in rows:
        seen[r["who"]][r["cls"][:1], L.date(r["day"]).year] += 1
    for a, b in (("5560", "5727"), ("5712", "5714"), ("5163", "5701"), ("5978", "5987")):
        f = lambda js: "%d of %d" % (sum((j["sign"] > 0) for j in js if (j["a"], j["b"]) == (a, b)), sum((j["a"], j["b"]) == (a, b) for j in js))
        print("  %s %s and %s %s: the former first in %s, without the bad days %s; clashes %d at %d markers; notes as calf: %s" % (
            a, whale[a][col[1]], b, whale[b][col[1]], f(everything), f(kept), *compare(a, b),
            "; ".join("%s %s" % (w, ", ".join("%d in %d" % (v, y) for (c, y), v in sorted(seen[w].items()) if c == "C") or "none") for w in (a, b))))
    for same in (True, False):
        v = [compare(a, b) for i, a in enumerate(sorted(whale)) for b in sorted(whale)[i + 1:]
             if bool(whale[a].get(col[2])) and bool(whale[b].get(col[2])) and (whale[a][col[2]] == whale[b][col[2]]) == same]
        v = [c for c, n in v if n >= 12]
        print("  no clash among all pairs of one family" if same else "  no clash among all pairs of two families", "with 12 or more markers: %d of %d" % (v.count(0), len(v)))


def main():
    rows = LOAD(sys.argv[1])
    old = L.old_set(rows)
    kept = without(rows, bad)
    if "--simulate" in sys.argv:
        L.old_set = lambda _: old
        L.simulate(kept, some=[int(x) for x in sys.argv[sys.argv.index("--simulate") + 1:]] or None)
        return
    scan(rows)
    rows_for("2. As scored, all days", rows, old)
    rows_for("3. WITHOUT 3 to 11 February 2010 and 18 March 2009", kept, old)
    rows_for("4. Without all of February 2010 and March 2009", without(rows, wide), old)
    print("\n5. Which joint dives had T-2023 read? The plan did not say. Used: its codes and exclusions, gaps of 1 to 300 s,"
          "\n   also pairs seen on one day only. With gaps from 3 s, as in its main test:")
    old3 = {(j["day"], j["cluster"], j["a"], j["b"]) for j in L.joint(L.groups(rows, dive=lambda r: r["part"].startswith("F"), one_m=True), 3)}
    for name, use in (("all days", rows), ("without the bad days", kept)):
        second("not read, " + name, L.joint(L.main_groups(L.groups(use))), L.fresh(old3))
    young(kept, L.joint(L.main_groups(L.groups(kept))))
    genes(sys.argv[2], rows, L.joint(L.main_groups(L.groups(rows))), L.joint(L.main_groups(L.groups(kept))))
    print("\n\nEVERY ROW OF output.txt WITHOUT THE BAD DAYS\n")
    L.score(kept)
    print("\n\nEVERY ROW OF after.txt WITHOUT THE BAD DAYS\n")
    L.load = lambda path: without(LOAD(path), bad)
    A.rng = random.Random(7)
    A.main()


if __name__ == "__main__":
    main()
