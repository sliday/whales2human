"""Reviewer's check of T-2511. Written from the text of plan.md, sharing no code with
calf_guard.py or codes.py. Standard library only.

  python3 -I check.py PHOTOS.xlsx GENETICS.xlsx

Part 1 repeats the planned rule and the rule chosen after the score.
Part 2 asks which codes carry the corrected answer, what is still not counted, and
whether the row called "the same first diver" compares the same whales.
Everything in part 2 was chosen after the results were known. Parts 1 to 2f are the
reviewer's. Parts 2g to 2j were added by the author when the review was worked in.
"""
import collections
import math
import random
import re
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile

X = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def sheet(path):
    z = zipfile.ZipFile(path)
    words = ["".join(t.text or "" for t in s.iter(X + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    out = []
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(X + "row"):
        d = {}
        for c in r:
            v = c.find(X + "v")
            if v is not None and v.text is not None:
                d[re.sub(r"\d", "", c.get("r"))] = (words[int(v.text)] if c.get("t") == "s" else v.text).strip()
        out.append(d)
    names = out[0]
    return [{names[k]: v for k, v in d.items() if k in names} for d in out[1:]]


def plain(s):
    return s[:-2] if s.endswith(".0") else s


def read(photo_file, family_file):
    fam = {plain(r["ID#"]): r.get("Social Unit", "") for r in sheet(family_file) if r.get("ID#")}
    photos = []
    for r in sheet(photo_file):
        g = lambda k: r.get(k, "")
        sec = float(r["DateTime"]) * 86400
        photos.append(dict(t=int(sec + .5), day=int(float(r["DateTime"])), cl=plain(g("Cluster")), m=plain(g("Males")),
                           a=plain(g("Adults")), c=plain(g("Calves")), part=g("Part").upper(), k=g("Class").upper(),
                           who=plain(g("IDN")), y=g("Year")[:4]))
    return photos, {k: v for k, v in fam.items() if v}


PLAN = lambda p: p["part"] == "F" and p["k"] in ("A", "AA")
AUTHOR = {"F", "NNF", "ESCF", "FF", "ESF", "SLOWF", "NN1F", "NN2F", "FFF"}
def codes(s):
    return lambda p: p["part"] in s and p["k"] in ("A", "AA")


def cases(photos, fam, dive):
    by = collections.defaultdict(list)
    for p in photos:
        if p["cl"]:
            by[p["cl"]].append(p)
    company = collections.defaultdict(set)
    for ps in by.values():
        if any(p["c"].isdigit() and int(p["c"]) > 0 for p in ps):
            for p in ps:
                if p["k"] in ("A", "AA") and p["who"]:
                    company[p["day"]].add(p["who"])
    out = []
    for cl, ps in by.items():
        t = {}
        for p in sorted(ps, key=lambda p: p["t"]):
            if p["who"] and dive(p):
                t.setdefault(p["who"], p["t"])
        A, C = {p["a"] for p in ps}, {p["c"] for p in ps}
        if (not t or len({p["day"] for p in ps}) > 1 or {p["m"] for p in ps} != {"0"}
                or any(p["k"] in ("M", "MA", "M?") for p in ps) or len(A) > 1 or len(C) > 1):
            continue
        a, c = A.pop(), C.pop()
        if not a.isdigit() or not c.isdigit() or (c == "0" and any(p["k"] in ("C", "CC", "CA", "C?") for p in ps)):
            continue
        lead = min(t, key=lambda w: (t[w], w))
        gone = sum(v - t[lead] <= 60 for v in t.values())
        out.append(dict(cl=cl, day=ps[0]["day"], y=ps[0]["y"], n=int(a), calf=int(c != "0"), lead=lead,
                        f=fam.get(lead, "?"), all=int(gone >= int(a)), two=int(gone >= 2),
                        near=int(c == "0" and lead in company[ps[0]["day"]])))
    return out


def solve(M, v):
    n = len(M)
    M = [row[:] + [b] for row, b in zip(M, v)]
    piv = []
    r = 0
    for c in range(n):
        k = max(range(r, n), key=lambda i: abs(M[i][c]))
        if abs(M[k][c]) < 1e-8:
            continue
        M[r], M[k] = M[k], M[r]
        M[r] = [x / M[r][c] for x in M[r]]
        for i in range(n):
            if i != r and M[i][c]:
                q = M[i][c]
                M[i] = [x - q * z for x, z in zip(M[i], M[r])]
        piv.append(c)
        r += 1
    b = [0.0] * n
    for i, c in enumerate(piv):
        b[c] = M[i][n]
    return b


def residual(v, D):
    n = len(D[0])
    XX = [[sum(d[i] * d[j] for d in D) for j in range(n)] for i in range(n)]
    b = solve(XX, [sum(d[i] * a for d, a in zip(D, v)) for i in range(n)])
    return [a - sum(x * z for x, z in zip(d, b)) for a, d in zip(v, D)]


def fit(g, mark="calf", y="all", extra=("n", "y", "f")):
    """Dummy-variable regression (normal equations), error added up by day."""
    names = sorted({(k, min(c[k], 4) if k == "n" else c[k]) for c in g for k in extra}, key=str)
    D = [[1.0 if (min(c[k], 4) if k == "n" else c[k]) == v else 0.0 for k, v in names] for c in g]
    m, o = residual([c[mark] for c in g], D), residual([c[y] for c in g], D)
    s = sum(x * x for x in m)
    d = sum(a * b for a, b in zip(m, o)) / s
    e = collections.Counter()
    for c, a, b in zip(g, m, o):
        e[c["day"]] += a * (b - d * a)
    se = math.sqrt(sum(x * x for x in e.values()) * len(e) / (len(e) - 1)) / s
    return d, d - 1.96 * se, d + 1.96 * se


def show(name, g, **k):
    d, lo, hi = fit(g, **k)
    word = "YES" if hi < 0 else "OPPOSITE" if lo > 0 else "NO" if lo > -.19 else "UNDECIDED"
    mark = k.get("mark", "calf")
    print("  %-52s %+.3f (%+.3f to %+.3f)  %3d against %3d  %s" % (
        name, d, lo, hi, sum(c[mark] for c in g), sum(1 - c[mark] for c in g), word))


def small(cs):
    return [c for c in cs if c["n"] in (2, 3)]


def raw(cs):
    for n in (2, 3):
        print("  %d adults: " % n + ", ".join("%s %d of %d = %.1f%%" % (
            w, sum(c["all"] for c in g), len(g), 100 * sum(c["all"] for c in g) / len(g))
            for w, g in ((w, [c for c in cs if c["n"] == n and c["calf"] == k]) for w, k in (("calf", 1), ("no calf", 0)))))


def main():
    photos, fam = read(sys.argv[1], sys.argv[2])
    print("PART 1. The author's two rules, rewritten from the plan")
    for title, rule in (("planned rule, code F", PLAN), ("the nine codes chosen after the score", codes(AUTHOR))):
        cs = cases(photos, fam, rule)
        s = small(cs)
        print(title)
        raw(s)
        show("main row", s)
        show("calf here against first diver with calf elsewhere", [c for c in s if c["calf"] or c["near"]])
        show("calf elsewhere against none", [c for c in s if not c["calf"]], mark="near")
        show("three or more adults, a second one follows", [c for c in cs if c["n"] > 2], y="two")

    print("\nPART 2a. Is the row 'the same first diver' about the same whales? (nine codes)")
    s = small(cases(photos, fam, codes(AUTHOR)))
    k = [c for c in s if c["calf"]]
    e = [c for c in s if c["near"]]
    pairs = {(c["day"], c["lead"]) for c in e}
    print("  calf cases whose first diver also led a no-calf case that same day: %d of %d" % (
        sum((c["day"], c["lead"]) in pairs for c in k), len(k)))
    whales = {c["lead"] for c in e}
    print("  calf cases whose first diver is anywhere among the no-calf cases of this row: %d of %d" % (
        sum(c["lead"] in whales for c in k), len(k)))
    m = [c for c in k if (c["day"], c["lead"]) in pairs]
    m += [c for c in e if (c["day"], c["lead"]) in {(c["day"], c["lead"]) for c in k}]
    for c in m:
        c["wd"] = (c["day"], c["lead"])
    print("  truly the same whale on the same day: %d cases, %d whale-days, %d days" % (
        len(m), len({c["wd"] for c in m}), len({c["day"] for c in m})))
    show("same whale, same day (whale-day and number of adults)", m, extra=("n", "wd"))
    show("same whale, any day (whale, year, number of adults)", s, extra=("n", "y", "lead"))

    print("\nPART 2b. Which codes carry the corrected answer")
    big3 = {"F", "NNF", "ESCF"}
    for name, st in (("F NNF ESCF", big3), ("  and ESF", big3 | {"ESF"}), ("  and SLOWF", big3 | {"SLOWF"}),
                     ("  and FF", big3 | {"FF"}), ("  and NN1F NN2F FFF", big3 | {"NN1F", "NN2F", "FFF"}),
                     ("  and ESF, FF", big3 | {"ESF", "FF"}), ("the nine codes", AUTHOR), ("nine without SLOWF", AUTHOR - {"SLOWF"}),
                     ("nine without ESF", AUTHOR - {"ESF"})):
        show(name, small(cases(photos, fam, codes(st))))
    yr = collections.Counter((p["y"], p["part"]) for p in photos if p["part"] in ("ESCF", "ESF", "SLOWF") and p["k"] in ("A", "AA"))
    print("  rows by year:", ", ".join("%s %s %d" % (a, b, yr[a, b]) for a, b in sorted(yr)))

    print("\nPART 2c. Adult dives the nine codes still leave out")
    kinds = collections.defaultdict(collections.Counter)
    for p in photos:
        if p["who"]:
            kinds[p["who"]]["c" if p["k"] in ("C", "CC") else "a" if p["k"] in ("A", "AA") else "o"] += 1
    calfid = {w for w, n in kinds.items() if n["c"] > n["a"]}
    # flukes of the adult written together with something else, or in a row for adult and calf (AC, CA)
    token = re.compile(r"(NNF|ESCF|ESF|NN\dF|NNSLOWF|ESCSLOWF)")

    def joint(p):
        return p["who"] not in calfid and p["k"] in ("A", "AA", "AC", "CA") and p["part"] not in AUTHOR and (
            bool(token.search(p["part"])) or p["part"] in ("EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE", "F - DORSAL SIDE",
                                                            "F- LOB", "F - LOB", "F - NOPIC", "NNF1", "NNF2")
            or (p["k"] in ("AC", "CA") and p["part"] in ("F", "FF")))
    left = collections.Counter()
    for p in photos:
        if p["who"] and joint(p):
            left["calf" if p["c"] not in ("0", "") else "no calf"] += 1
    print("  rows with a named adult and a mixed fluke code:", dict(left))
    wide = lambda p: codes(AUTHOR)(p) or joint(p)
    a, b = cases(photos, fam, codes(AUTHOR)), cases(photos, fam, wide)
    old = {c["cl"]: c for c in a}
    ch = [c for c in b if c["cl"] in old and c["n"] in (2, 3) and c["all"] != old[c["cl"]]["all"]]
    print("  clusters that change from 'one stayed' to 'all left': calf %d, no calf %d" % (
        sum(c["all"] and c["calf"] for c in ch), sum(c["all"] and not c["calf"] for c in ch)))
    print("  the first of them:", ", ".join(c["cl"] for c in ch[:6]))
    raw(small(b))
    show("main row, nine codes and mixed ones", small(b))
    show("two adults only", [c for c in b if c["n"] == 2])
    show("three adults only", [c for c in b if c["n"] == 3])
    show("three or more adults, a second one follows", [c for c in b if c["n"] > 2], y="two")

    print("\nPART 2d. Unnamed adults: a dive with no whale number cannot count")
    for title, calf in (("calf", 1), ("no calf", 0)):
        ids = {c["cl"] for c in small(b) if c["calf"] == calf and not c["all"]}
        anon = {p["cl"] for p in photos if p["cl"] in ids and not p["who"] and codes(AUTHOR)(p)}
        print("  %s: %d clusters 'one stayed', %d of them hold an unnamed adult's dive" % (title, len(ids), len(anon)))

    print("\nPART 2e. Seen again 2 to 20 minutes later, 2015 left out")
    seen = collections.defaultdict(list)
    for p in photos:
        if p["who"] and p["y"] != "2015":
            seen[p["day"], p["who"]].append(p["t"])
    for name, rule in [(q, codes({q})) for q in ("F", "NNF", "ESCF", "ESF", "SLOWF", "FF", "SF", "NNSF", "ESCSF", "NNLD", "NNRD", "LD", "RD")] + [("mixed", joint)]:
        last = {}
        for p in photos:
            if p["who"] and p["y"] != "2015" and rule(p):
                q = (p["day"], p["who"], p["cl"])
                last[q] = max(p["t"], last.get(q, 0))
        hit = sum(any(120 <= t - v <= 1200 for t in seen[q[:2]]) for q, v in last.items())
        print("  %-6s %4d  %5.1f%%" % (name, len(last), 100 * hit / max(1, len(last))))

    print("\nPART 2f. Calf marks shuffled among the clusters of one year and number of adults (nine codes, 1,000 times)")
    s = small(cases(photos, fam, codes(AUTHOR)))
    for title, g in (("nine codes", s), ("planned rule", small(cases(photos, fam, PLAN)))):
        cell = collections.defaultdict(list)
        for i, c in enumerate(g):
            cell[c["y"], c["n"]].append(i)

        def gap(m):
            u = v = 0.0
            for idx in cell.values():
                x = [g[i]["all"] for i in idx if m[i]]
                z = [g[i]["all"] for i in idx if not m[i]]
                if x and z:
                    w = len(x) * len(z) / len(idx)
                    u += w * (statistics.mean(x) - statistics.mean(z))
                    v += w
            return u / v
        m = [c["calf"] for c in g]
        real, rng, low = gap(m), random.Random(2511), 0
        for _ in range(1000):
            q = m[:]
            for idx in cell.values():
                vals = [m[i] for i in idx]
                rng.shuffle(vals)
                for i, x in zip(idx, vals):
                    q[i] = x
            low += gap(q) <= real + 1e-12
        print("  %-14s %+.3f, as low or lower by chance %.3f" % (title, real, (low + 1) / 1001))

    print("\nPARTS 2g to 2j were added when the review was worked in, also after the results")
    print("PART 2g. The years 2011 and 2012, the only ones with the code ESF")
    three, nine = small(cases(photos, fam, codes(big3))), small(cases(photos, fam, codes(AUTHOR)))
    late = ("2011", "2012")
    show("F NNF ESCF, 2011 and 2012 only", [c for c in three if c["y"] in late])
    show("F NNF ESCF, all other years", [c for c in three if c["y"] not in late])
    show("nine codes, 2011 and 2012 only", [c for c in nine if c["y"] in late])
    show("nine codes, all other years", [c for c in nine if c["y"] not in late])

    print("\nPART 2h. Mixed codes under narrower readings")
    sure = lambda p: joint(p) and p["part"] not in ("F", "FF")
    show("nine codes and mixed, no plain F of class AC", small(cases(photos, fam, lambda p: codes(AUTHOR)(p) or sure(p))))
    show("F NNF ESCF and mixed ones without ESF", small(cases(photos, fam, lambda p: codes(big3)(p) or (joint(p) and not re.search(r"(?<!N)ESF", p["part"])))))

    print("\nPART 2i. The drop in larger clusters, a second adult within 60 s (nine codes)")
    for title, keep in (("three adults", lambda c: c["n"] == 3), ("four or more", lambda c: c["n"] > 3)):
        g = [c for c in a if keep(c)]
        for word, q in (("calf", 1), ("no calf", 0)):
            h = [c for c in g if c["calf"] == q]
            print("  %s, %s: %d of %d, %.1f adults on average" % (title, word, sum(c["two"] for c in h), len(h), statistics.mean(c["n"] for c in h)))
        show(title, g, y="two")

    print("\nPART 2j. Counts named on the page")
    adult = [p for p in photos if p["k"] in ("A", "AA")]
    print("  rows of adults: " + ", ".join("%s %d" % (q, sum(p["part"] == q for p in adult)) for q in ("NNF", "ESCF", "ESF")))
    print("  of these with a calf counted in the cluster: " + ", ".join("%s %d" % (
        q, sum(p["part"] == q and p["c"] not in ("0", "") for p in adult)) for q in ("F", "NNF", "ESCF", "ESF")))
    first = {}
    for p in sorted(photos, key=lambda p: (p["t"], p["who"])):
        if p["who"] and codes(AUTHOR)(p):
            first.setdefault(p["cl"], p["part"])
    print("  code of the first diver, 295 calf cases:", dict(collections.Counter(first[c["cl"]] for c in nine if c["calf"]).most_common()))
    lone = [c for c in a if c["n"] == 1 and c["calf"]]
    own = {p["cl"] for p in photos if p["k"] in ("C", "CC") and p["part"] in ("F", "FCF")}
    shared = own | {p["cl"] for p in photos if "FCF" in p["part"] or (p["k"] in ("AC", "CA") and p["part"] in ("F", "FF"))}
    print("  a lone adult beside a calf dives: %d times on %d days; the calf's flukes in %d, with mixed codes in %d" % (
        len(lone), len({c["day"] for c in lone}), sum(c["cl"] in own for c in lone), sum(c["cl"] in shared for c in lone)))


main()
