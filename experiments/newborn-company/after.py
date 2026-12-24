"""Checks chosen after the score of company.py. Same two files.

    python3 -I after.py PHOTOS.xlsx FAMILIES.xlsx
"""
import collections, importlib.util, math, pathlib, random, statistics as st, sys

spec = importlib.util.spec_from_file_location("company", pathlib.Path(__file__).with_name("company.py"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)


def show(name, per):
    fams = {f: st.mean(v) for f, v in per.items() if v}
    m, lo, hi, v = co.verdict(list(fams.values()))
    print(f"  {name}: {m:+.2f} ({lo:+.2f} to {hi:+.2f}) {v}  {sum(map(len, per.values()))} births,",
          {f: round(x, 2) for f, x in fams.items()})


# solid points of Figure 2a in Gero, Gordon and Whitehead 2013, read off the author's PDF by program
# (centres of the black discs between the frame lines 0 and 3), seasons 2005 to 2010
FIG = {"Fingers 5722": (1.43, 1.05, 1.84, 1.37, 1.14, 1.42), "Pinchy 5560": (1.49, 1.65, 1.75, .68, 1.64, 1.36),
       "Mysterio 5561": (1.87, 1.05, 2.04, 1.39, 1.44, 1.60), "Quasimodo 5563": (.77, .01, .33, .01, .72, .53),
       "Scar 5727": (1.45, 1.25, 1.22, .45, .29, 1.37)}
SEASONS = ("2005", "2006", "2007", "2008", "2009", "2010")


def unit_f(year):
    return ["5560", "5561", "5563", "5722", "5727"] + (["5130", "5703"] if year == "2005" else ["6068"]) + (["6070"] if year >= "2008" else [])


def named(photos, good=("3", "4", "5", "6")):
    """year -> whale -> (time, cluster). good=None takes photographs of every quality"""
    by = collections.defaultdict(lambda: collections.defaultdict(set))
    for d in co.sheet(photos, co.SHA["photos"])[1:]:
        g = lambda k: d.get(k, "").strip()
        if g(20) and g(0) and g(2) not in ("", ".") and (not good or g(9) in good):
            by[g(10)][g(20)].add((float(g(0)), g(2)))
    return by


def strength(by, year, w, others, per_day):
    """sum over members of the half-weight index: x / (x + both seen apart + half of one seen alone)"""
    cut = lambda q: {(int(t * per_day), c) for t, c in q}
    a = cut(by[year][w])
    pa = {p for p, _ in a}
    s = 0
    for x in others:
        if x == w or x not in by[year]:
            continue
        b = cut(by[year][x])
        pb = {p for p, _ in b}
        same = len({p for p, _ in a & b})
        s += same / (len(pa & pb) + .5 * len(pa ^ pb))
    return s


def main():
    rows, listed = co.load(sys.argv[1], sys.argv[2])
    cl, _ = co.clusters(rows)
    fam, ok = co.members(rows, listed, cl), co.grown(rows)
    T = co.table(cl, fam, ok)
    D = co.Days(T, fam)

    print("1. Other ways to compare")
    share = collections.defaultdict(lambda: collections.defaultdict(list))
    for (w, day, y), (v, n) in T.items():
        share[w][y].append(v)
    raw, rest, before, last, least3 = ({f: [] for f in co.EVENTS} for _ in range(5))
    for f, v in co.EVENTS.items():
        for calf, w, y in v:
            skip = co.other_first(w, y) | {y}
            raw[f].append(st.mean(share[w][y]) - st.mean(x for z, q in share[w].items() if z not in skip for x in q))
            o = [st.mean(share[x][y]) - st.mean(e for z, q in share[x].items() if z != y for e in q)
                 for x in share if fam[x] == f and x != w and (x, y) not in co.NEW and len(share[x][y]) >= 3
                 and sum(len(q) for z, q in share[x].items() if z != y) >= 3]
            if o:
                rest[f].append(st.mean(o))
            e = [x for z, q in D.d[w].items() if z < y and z not in skip for x in q]
            if len(e) >= 3:
                before[f].append(st.mean(D.d[w][y]) - st.mean(e))
            z = [z for z in sorted(D.d[w]) if z < y and len(D.d[w][z]) >= 2]
            if z:
                last[f].append(st.mean(D.d[w][y]) - st.mean(D.d[w][z[-1]]))
    show("mother with herself, the others left out of it", raw)
    show("the other adults with themselves, same seasons", rest)
    show("only years before the birth, 3 days or more", before)
    show("only the last season before it, 2 days or more", last)
    all9 = [x for f, v in co.EVENTS.items() for x in [D.event(w, y, co.other_first(w, y))[0] for _, w, y in v]]
    s = st.stdev(all9) / 3
    print(f"  one birth one vote: {st.mean(all9):+.2f} ({st.mean(all9) - 1.86 * s:+.2f} to {st.mean(all9) + 1.86 * s:+.2f}), {sum(x < 0 for x in all9)} of 9 lower")

    print("2. Another mother where two are possible")
    for name, f, i, new in (("Aurora: Rounder 5714", "A", 2, "5714"), ("56981: 5699", "T", 0, "5699")):
        ev = {k: list(v) for k, v in co.EVENTS.items()}
        ev[f][i] = (ev[f][i][0], new, ev[f][i][2])
        keep = set(co.NEW)
        co.NEW = {(m, y) for d in (ev, co.PUBLISHED) for v in d.values() for _, m, y in v}
        print("  " + name)
        co.show(co.run(co.Days(T, fam), ev))
        co.NEW = keep

    print("3. Is the drop in family F itself unusual? Stand-ins as in the plan")
    hide = co.mothers(co.EVENTS) | co.mothers(co.PUBLISHED)
    H = co.Days(co.table(cl, fam, ok, hide), fam)
    pool = [r[0] for w in sorted(H.d) for y in sorted(H.d[w]) for r in [H.event(w, y)] if r]
    rng = random.Random(4)
    two = [st.mean(rng.sample(pool, 2)) for _ in range(20000)]
    print(f"  {sum(x <= -.45 for x in pool)} of {len(pool)} stand-ins fell by .45 or more, {sum(x <= -.17 for x in pool)} by .17 or more;"
          f" two drawn together average -.31 or less in {st.mean(x <= -.31 for x in two):.1%}")

    print("4. The measure of the 2013 paper in family F: figure / rebuilt by day / rebuilt by two hours, calves included")
    adults = ["5560", "5561", "5563", "5722", "5727"]
    for label, by in (("photographs of every quality", named(sys.argv[1], None)), ("quality 3 or more, as the paper says", named(sys.argv[1]))):
        print("  --", label)
        gap = {1: [], 12: []}
        for name, pub in FIG.items():
            w = name.split()[1]
            r = {k: [strength(by, y, w, unit_f(y), k) for y in SEASONS] for k in (1, 12)}
            print(f"  {name:15}", "  ".join(f"{y} {p:.2f}/{a:.2f}/{b:.2f}" for y, p, a, b in zip(SEASONS, pub, r[1], r[12])))
            for k in r:
                gap[k].append([abs(p - x) for p, x in zip(pub, r[k])])
        for k, n in ((1, "by day"), (12, "by two hours")):
            print(f"  mean distance to the figure {n}: 2005-2009 {st.mean(x for v in gap[k] for x in v[:5]):.3f}, 2010 {st.mean(v[5] for v in gap[k]):.3f}")
        print("  adults there in both seasons, no calves:")
        for w, y0, y1 in (("5561", "2005", "2006"), ("5560", "2007", "2008")):
            for k, n in ((1, "by day"), (12, "by two hours")):
                print(f"    {w} {y0} -> {y1} {n}: {strength(by, y0, w, adults, k):.2f} -> {strength(by, y1, w, adults, k):.2f}; others",
                      " ".join(f"{x} {strength(by, y0, x, adults, k):.2f} -> {strength(by, y1, x, adults, k):.2f}" for x in adults if x != w))
    print("  clusters per whale and day in F:", {y: round(st.mean(len({c for t, c in q if int(t) == d}) for w, q in by[y].items() if w in unit_f(y) for d in {int(t) for t, _ in q}), 2) for y in SEASONS})

    print("5. The same measure at the nine births: grown whales there in both seasons, season with the newborn minus the last season before with 3 days or more")
    for k, n in ((1, "by day"), (12, "by two hours")):
        own, more = collections.defaultdict(list), collections.defaultdict(list)
        for f, v in co.EVENTS.items():
            for calf, w, y in v:
                z = [z for z in sorted(by) if z < y and len({int(t) for t, _ in by[z].get(w, ())}) >= 3]
                if not z:
                    continue
                z = z[-1]
                both = [x for x in fam if fam[x] == f and (x, y) in ok and (x, z) in ok and x in by[y] and x in by[z]]
                d = {x: strength(by, y, x, both, k) - strength(by, z, x, both, k) for x in both + [w]}
                o = [d[x] for x in both if x != w and (x, y) not in co.NEW]
                own[f].append(d[w])
                if o:
                    more[f].append(d[w] - st.mean(o))
        for name, per in (("mother", own), ("mother beyond the others", more)):
            x = [st.mean(v) for v in per.values()]
            h = co.T4[len(x) - 1] * st.stdev(x) / math.sqrt(len(x))
            print(f"  {n}, {name}: {st.mean(x):+.2f} ({st.mean(x) - h:+.2f} to {st.mean(x) + h:+.2f}), {sum(map(len, per.values()))} births, {len(x)} families")

    print("6. Did all families meet less in those seasons? Grown whales of families without a newborn of the test, change of the share with company")
    got = collections.defaultdict(list)
    for x in share:
        for y in ("2010", "2015", "2016"):
            if fam[x] not in co.EVENTS or not any(z == y for v in [co.EVENTS[fam[x]]] for _, _, z in v):
                q = [e for z, v in share[x].items() if z != y for e in v]
                if len(share[x][y]) >= 3 and len(q) >= 3:
                    got[y, fam[x]].append(st.mean(share[x][y]) - st.mean(q))
    print(" ", {f"{y} {f}": f"{st.mean(v):+.2f} ({len(v)})" for (y, f), v in sorted(got.items())})


if __name__ == "__main__":
    main()
