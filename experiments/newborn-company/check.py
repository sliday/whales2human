"""Reviewer's own count for T-2632, written from plan.md. Shares no code with company.py or recount.py.

    python3 -I check.py PHOTOS.xlsx FAMILIES.xlsx
Part 1 follows the plan. Parts 2 to 6 were chosen by the reviewer after the score was public.
"""
import math, random, re, sys, zipfile
from collections import Counter, defaultdict
from statistics import mean, stdev
from xml.etree import ElementTree

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def read(path):
    with zipfile.ZipFile(path) as z:
        shared = ["".join(t.text or "" for t in si.iter(NS + "t")) for si in ElementTree.fromstring(z.read("xl/sharedStrings.xml"))]
        for row in ElementTree.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
            got = {}
            for c in row.iter(NS + "c"):
                v = c.find(NS + "v")
                if v is not None:
                    got[c.get("r").rstrip("0123456789")] = (shared[int(v.text)] if c.get("t") == "s" else v.text).strip()
            yield got


photos = [r for r in read(sys.argv[1])][1:]
photos = [r for r in photos if r.get("U") and r.get("A")]
listed = {r["A"]: r["C"] for r in list(read(sys.argv[2]))[1:] if r.get("A") and r.get("C")}
CALF = {"C", "c", "CC", "CA", "C?"}
BIRTHS = [("A", "5586", 2010), ("A", "5723", 2010), ("A", "5712", 2016), ("J", "5987", 2010), ("J", "5979", 2016),
          ("N", "5739", 2010), ("R", "5732", 2015), ("R", "5733", 2015), ("T", "5698", 2010)]
F2 = [("F", "5561", 2006), ("F", "5560", 2008)]
FIRST = {(w, y) for _, w, y in BIRTHS + F2}

# rule 1
group = defaultdict(list)
for r in photos:
    if r.get("C", ".") != ".":
        group[r["C"]].append(r)
G, lost = {}, Counter()
for c, rs in group.items():
    days = {math.floor(float(r["A"])) for r in rs}
    n = max([int(r["F"].rstrip("?")) for r in rs if re.fullmatch(r"\d+\??", r.get("F", ""))], default=0)
    if len(days) > 1:
        lost["two days"] += 1
    elif n < 1:
        lost["no adult"] += 1
    else:
        G[c] = (days.pop(), int(rs[0]["K"]), n, frozenset(r["U"] for r in rs))
# rule 3
kinds = defaultdict(list)
for r in photos:
    k = r.get("I", "")
    kinds[r["U"], int(r["K"])].append("calf" if k in CALF else "male" if k[:1] == "M" else "grown")
grown = {k for k, v in kinds.items() if 2 * v.count("grown") > len(v)}
calfyear = {k for k, v in kinds.items() if 2 * v.count("calf") > len(v)}
# rule 4
fam = dict(listed)
tie = defaultdict(list)
for day, y, n, who in G.values():
    for w in who - listed.keys():
        for f in {listed[x] for x in who if x in listed}:
            tie[w].append((f, y))
for w, v in tie.items():
    f, k = Counter(f for f, _ in v).most_common(1)[0]
    if 2 * k > len(v) and len({y for g, y in v if g == f}) > 1:
        fam[w] = f


def differences(groups):
    """rules 2 and 7: (whale, year) -> daily difference from the others, and the whale's own daily share"""
    score = defaultdict(lambda: defaultdict(list))
    for day, y, n, who in groups:
        for w in who:
            if w in fam and (w, y) in grown:
                score[fam[w], y, day][w].append(n >= 2)
    diff, own = defaultdict(list), defaultdict(list)
    for (f, y, day), v in score.items():
        m = {w: mean(x) for w, x in v.items()}
        for w in m:
            own[w, y].append(m[w])
            rest = [m[x] for x in m if x != w and (x, y) not in FIRST]
            if rest:
                diff[w, y].append(m[w] - mean(rest))
    return diff, own


def change(d, w, y, use=lambda w, y, z: True):
    a = d.get((w, y), [])
    b = [x for (v, z), q in d.items() if v == w and z != y and (v, z) not in FIRST and use(w, y, z) for x in q]
    return a, b


T = {1: 6.314, 2: 2.920, 3: 2.353, 4: 2.132}


def summary(per):
    v = [mean(x) for x in per.values() if x]
    if len(v) < 2:
        return "too few families"
    h = T[len(v) - 1] * stdev(v) / math.sqrt(len(v))
    lo, hi = mean(v) - h, mean(v) + h
    word = "LESS" if hi < 0 else "MORE" if lo > 0 else "NOT AS IN F" if lo > -.2 else "UNDECIDED"
    return f"{mean(v):+.3f} ({lo:+.3f} to {hi:+.3f}) {word}, {sum(map(len, per.values()))} births, {len(v)} families"


def row(name, d, use=lambda w, y, z: True, least=5):
    per = defaultdict(list)
    for f, w, y in BIRTHS:
        a, b = change(d, w, y, use)
        if len(a) >= least and len(b) >= least:
            per[f].append(mean(a) - mean(b))
    print(f"  {name}: {summary(per)}")


diff, own = differences(G.values())
print("1. The plan, counted again")
print(" ", len(photos), "rows,", len(G), "clusters, left out", dict(lost))
for f, w, y in BIRTHS + F2:
    a, b = change(diff, w, y)
    print(f"  {f} {w} {y}: {mean(a) - mean(b):+.3f}  {len(a)} days, {len(b)} days")
row("main row", diff)

print("2. What the 'other years' are made of")
# a calf's mother: the grown whale most often in its clusters, or the number rule for the nine
near = defaultdict(Counter)
for day, y, n, who in G.values():
    for c in who:
        if (c, y) in calfyear:
            near[c].update(x for x in who if x != c and (x, y) in grown)
nurse = {}
for c, k in near.items():
    if len({d for d, y, n, who in G.values() if c in who}) >= 3 and k:
        nurse[c] = k.most_common(1)[0][0]
nurse.update({"57123": "5712", "56981": "5698"})
calves = defaultdict(set)
for c, m in nurse.items():
    for (x, y) in calfyear:
        if x == c:
            calves[m, y].add(c)
total = Counter()
for f, w, y in BIRTHS:
    s = {z: len(q) for (v, z), q in sorted(diff.items()) if v == w and z != y}
    total["before"] += sum(k for z, k in s.items() if z < y)
    total["after"] += sum(k for z, k in s.items() if z > y)
    total["with a calf"] += sum(k for z, k in s.items() if calves[w, z])
    total["before, with a calf"] += sum(k for z, k in s.items() if z < y and calves[w, z])
    print(f"  {f} {w} {y}:", ", ".join(f"{z}: {k} days" + (f" (calf {' '.join(sorted(calves[w, z]))})" if calves[w, z] else "") for z, k in s.items()))
print("  days in all:", dict(total))
row("only years before", diff, lambda w, y, z: z < y, 3)
row("only years before, 5 days or more as in the plan", diff, lambda w, y, z: z < y)
row("only years after", diff, lambda w, y, z: z > y, 3)
row("without years in which another calf was photographed with her as its nearest adult", diff, lambda w, y, z: not calves[w, z], 3)

row("without the first seasons of calves of open age: Raucous 2008, Jocasta 2007, Lady Oracle 2008", diff,
    lambda w, y, z: (w, z) not in {("5732", 2008), ("5987", 2007), ("5712", 2008)}, 3)

print("3. How well 'not there before' is known: days on which the family, and the mother, were photographed")
seen = defaultdict(set)
for r in photos:
    d, y, w = math.floor(float(r["A"])), int(r["K"]), r["U"]
    seen[w, y].add(d)
    if w in fam:
        seen["family " + fam[w], y].add(d)
for f, w, y in BIRTHS + F2:
    print(f"  {f} {w} {y}:", ", ".join(f"{z}: {len(seen['family ' + f, z])} and {len(seen[w, z])}" for z in (y - 2, y - 1)))

print("4. If the mother really left the others, how much would the measure show?")
rng = random.Random(5)


def leave(events, cut):
    """in her first season she leaves a share of her groups with others: she is alone, they are one fewer"""
    out = []
    for day, y, n, who in G.values():
        m = [w for _, w, z in events if z == y and w in who]
        if n > 1 and m and rng.random() < cut:
            out += [(day, y, 1, frozenset([w])) for w in m]
            if n - len(m) > 0 and who - set(m):
                out.append((day, y, n - len(m), who - set(m)))
        else:
            out.append((day, y, n, who))
    return out


for name, events in (("nine births", BIRTHS), ("family F", F2)):
    for cut in (.5, 1):
        hers, beyond = [], []
        for _ in range(40 if cut < 1 else 1):
            d2, o2 = differences(leave(events, cut))
            h, b = defaultdict(list), defaultdict(list)
            for f, w, y in events:
                h[f].append(mean(o2[w, y]) - mean(own[w, y]))
                b[f].append(mean(d2[w, y]) - mean(diff[w, y]) if d2.get((w, y)) else 0)
            hers.append(mean(mean(v) for v in h.values()))
            beyond.append(mean(mean(v) for v in b.values()))
        print(f"  {name}, she leaves {cut:.0%} of her shared groups: her own share {mean(hers):+.3f}, the plan's measure {mean(beyond):+.3f}")

print("  the main row itself, if every mother had been alone in every group of her first season:")
row("all company gone", differences(leave(BIRTHS, 1))[0])
for cut in (.3, .5, .7, .9):
    words, means = Counter(), []
    for _ in range(100):
        d2 = differences(leave(BIRTHS, cut))[0]
        per = defaultdict(list)
        for f, w, y in BIRTHS:
            a, b = change(d2, w, y)
            per[f].append(mean(a) - mean(b))
        t = summary(per)
        means.append(float(t.split()[0]))
        words[t.split(") ")[1].split(",")[0]] += 1
    print(f"  she leaves {cut:.0%} of the shared groups she really had: main row {mean(means):+.3f}", dict(words))
share = [(mean(own[w, y]), mean(change(own, w, y)[1])) for _, w, y in F2]
print("  family F, own share then / other years:", ", ".join(f"{a:.2f} / {b:.2f}" for a, b in share),
      f"= {1 - mean(a for a, b in share) / mean(b for a, b in share):.0%} of company lost")
row("her own share only, against all other years", own)
row("her own share only, against the years before", own, lambda w, y, z: z < y, 3)

print("5. The other adults in the same seasons, with and without the groups that hold the mother")
for name, drop in (("all groups", False), ("groups without the mother", True)):
    per = defaultdict(list)
    for f, w, y in BIRTHS:
        o = differences([g for g in G.values() if not (drop and w in g[3])])[1]
        v = []
        for x in {x for x, _ in o if fam[x] == f and x != w and (x, y) not in FIRST}:
            a, b = o.get((x, y), []), [e for (q, z), l in o.items() if q == x and z != y for e in l]
            if len(a) >= 3 and len(b) >= 3:
                v.append(mean(a) - mean(b))
        if v:
            per[f].append(mean(v))
    print(f"  {name}: {summary(per)}")

print("6. Figure 2a: does the two-hour reading depend on where the periods start? Sum of half-weight indices, all qualities")
rows = defaultdict(lambda: defaultdict(list))
for r in photos:
    if r.get("C", ".") != ".":
        rows[int(r["K"])][r["U"]].append((float(r["A"]), r["C"]))
UNIT = {2005: "5130 5560 5561 5563 5703 5722 5727", 2006: "5560 5561 5563 5722 5727 6068", 2007: "5560 5561 5563 5722 5727 6068",
        2008: "5560 5561 5563 5722 5727 6068 6070"}


def total_index(w, y, hours, shift, members=None):
    cut = {x: {(math.floor((t * 24 - shift) / hours), c) for t, c in rows[y][x]} for x in rows[y]}
    out = 0
    for x in (members or UNIT[y]).split():
        if x != w and x in cut:
            a, b = {p for p, _ in cut[w]}, {p for p, _ in cut[x]}
            out += len({p for p, _ in cut[w] & cut[x]}) / ((len(a) + len(b)) / 2)
    return out


for name, w, y0, y1 in (("Mysterio", "5561", 2005, 2006), ("Pinchy", "5560", 2007, 2008)):
    print(f"  {name} by day: {total_index(w, y0, 24, 0):.2f} -> {total_index(w, y1, 24, 0):.2f}; by two hours, periods starting 0, 0.5, 1, 1.5 h after midnight:",
          ", ".join(f"{total_index(w, y0, 2, s):.2f} -> {total_index(w, y1, 2, s):.2f}" for s in (0, .5, 1, 1.5)))
    both = "5560 5561 5563 5722 5727"
    print("    only the five adults there in both seasons:", ", ".join(f"{total_index(w, y0, 2, s, both):.2f} -> {total_index(w, y1, 2, s, both):.2f}" for s in (0, .5, 1, 1.5)))
