"""Does a sperm whale mother lose the company of other adults in the first season of a new calf?

    python3 -I company.py PHOTOS.xlsx FAMILIES.xlsx counts|blind|synthetic|score

Standard library only. "counts" prints who qualifies and never an outcome of a mother.
"blind" uses real outcomes of other whales only: every mother of the test is deleted first.
"""
import collections, hashlib, itertools, math, random, re, statistics as st, sys, zipfile
import xml.etree.ElementTree as ET

SHA = {"photos": "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
       "families": "8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1"}
CALF = {"C", "c", "CC", "CA", "C?"}
# calf, mother, first season. Rule in plan.md. F is the family of the published claim.
EVENTS = {
    "A": [("55861", "5586", "2010"), ("57232", "5723", "2010"), ("57123", "5712", "2016")],
    "J": [("59871", "5987", "2010"), ("59791", "5979", "2016")],
    "N": [("57391", "5739", "2010")],
    "R": [("57321", "5732", "2015"), ("57332", "5733", "2015")],
    "T": [("56981", "5698", "2010")],
}
PUBLISHED = {"F": [("6068", "5561", "2006"), ("6070", "5560", "2008")]}
NEAR = 5        # days needed with other adults of the family, on each side
T4 = {3: 2.353, 4: 2.132, 5: 2.015, 2: 2.920, 1: 6.314}   # one-sided 5% of Student's t


def sheet(path, want):
    assert hashlib.sha256(open(path, "rb").read()).hexdigest() == want, "other version of " + path
    n = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(path)
    words = ["".join(t.text or "" for t in s.iter(n + "t"))
             for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    out = []
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(n + "row"):
        d = {}
        for c in r.iter(n + "c"):
            v = c.find(n + "v")
            if v is None:
                continue
            k = 0
            for ch in re.match("[A-Z]+", c.get("r")).group():
                k = k * 26 + ord(ch) - 64
            d[k - 1] = words[int(v.text)] if c.get("t") == "s" else v.text
        out.append(d)
    return out


def load(photos, families):
    rows = []
    for d in sheet(photos, SHA["photos"])[1:]:
        g = lambda k: d.get(k, "").strip()
        if g(20) and g(0):
            rows.append(dict(day=int(float(g(0))), cluster=g(2), males=g(4), adults=g(5), calves=g(6),
                             part=g(7), cls=g(8), year=g(10), who=g(20), link=g(3)))
    unit = {d.get(0, "").strip(): d.get(2, "").strip() for d in sheet(families, SHA["families"])[1:]}
    return rows, {w: u for w, u in unit.items() if u}


def clusters(rows):
    """cluster -> day, year, adults counted by the observer, whales named in it"""
    raw = collections.defaultdict(list)
    for r in rows:
        if r["cluster"] not in ("", "."):
            raw[r["cluster"]].append(r)
    out, left = {}, collections.Counter()
    for c, rs in raw.items():
        if len({r["day"] for r in rs}) > 1:
            left["number used on two days"] += 1
            continue
        n = [int(m.group(1)) for r in rs for m in [re.match(r"(\d+)\??$", r["adults"])] if m]
        if not n or max(n) < 1:
            left["no adult counted"] += 1
            continue
        out[c] = dict(day=rs[0]["day"], year=rs[0]["year"], n=max(n), who={r["who"] for r in rs}, rows=rs)
    return out, left


def members(rows, listed, cl):
    """family of each whale: published list, else the family it shared clusters with in two years or more"""
    fam = dict(listed)
    seen = collections.defaultdict(lambda: collections.defaultdict(list))
    for c in cl.values():
        for w in c["who"]:
            if w not in listed:
                for f in {listed[x] for x in c["who"] if x in listed}:
                    seen[w][f].append(c["year"])
    for w, d in seen.items():
        f = max(sorted(d), key=lambda f: len(d[f]))
        if len(set(d[f])) >= 2 and len(d[f]) > sum(map(len, d.values())) / 2:
            fam[w] = f
    return fam


def grown(rows):
    """(whale, year) that is not a calf and not a mature male in most of its rows"""
    k = collections.defaultdict(collections.Counter)
    for r in rows:
        k[r["who"], r["year"]]["C" if r["cls"] in CALF else "M" if r["cls"].startswith("M") else "A"] += 1
    return {key for key, c in k.items() if c["A"] > sum(c.values()) / 2}


# codes of a deep dive, read off T-2511 (experiments/calf-guard/codes.py on its branch)
DIVE = {"F", "NNF", "ESCF", "FF", "ESF", "SLOWF", "NN1F", "NN2F", "FFF"}


def table(cl, fam, ok, hide=(), keep=None, dive=False, value=lambda c: float(c["n"] > 1)):
    """(whale, day, year) -> share of its clusters with another adult, and number of clusters"""
    d = collections.defaultdict(list)
    for c in cl.values():
        if keep and not keep(c):
            continue
        who = {r["who"] for r in c["rows"] if r["part"].upper() in DIVE} if dive else c["who"]
        for w in who:
            if w in fam and (w, c["year"]) in ok and w not in hide:
                d[w, c["day"], c["year"]].append(value(c))
    return {k: (st.mean(v), len(v)) for k, v in d.items()}


NEW = {(m, y) for d in (EVENTS, PUBLISHED) for v in d.values() for _, m, y in v}


class Days:
    """day by day, a whale against the mean of the other grown whales of its family.
    A mother in the first season of a calf is never one of those others."""
    def __init__(self, tab, fam):
        by = collections.defaultdict(dict)
        for (w, day, y), (v, n) in tab.items():
            by[fam[w], day, y][w] = v
        self.d = collections.defaultdict(lambda: collections.defaultdict(list))
        for (f, day, y), v in by.items():
            for w in v:
                o = [v[x] for x in v if x != w and (x, y) not in NEW]
                if o:
                    self.d[w][y].append(v[w] - st.mean(o))

    def event(self, w, year, skip=(), least=NEAR):
        a = self.d[w].get(year, [])
        b = [x for y, v in self.d[w].items() if y != year and y not in skip for x in v]
        if len(a) < max(least, 1) or len(b) < max(least, 1):
            return None
        return st.mean(a) - st.mean(b), len(a), len(b)


def other_first(w, year):
    return {y for d in (EVENTS, PUBLISHED) for v in d.values() for _, m, y in v if m == w and y != year}


def verdict(fams):
    """mean over families, 90% range by Student's t, one family one vote"""
    k = len(fams)
    m, s = st.mean(fams), st.stdev(fams) / math.sqrt(k)
    lo, hi = m - T4[k - 1] * s, m + T4[k - 1] * s
    v = "LESS" if hi < 0 else "MORE" if lo > 0 else "NOT AS IN F" if lo > LIMIT else "UNDECIDED"
    return m, lo, hi, v


LIMIT = -0.20


def mothers(events):
    return {m for v in events.values() for _, m, _ in v}


def run(D, events, least=NEAR, out=False):
    res = {}
    for f, v in events.items():
        e = []
        for calf, w, y in v:
            r = D.event(w, y, other_first(w, y), least)
            if out:
                print(f"  {f} mother {w} calf {calf} {y}: " + ("too few days" if r is None else
                      f"{r[0]:+.2f}  ({r[1]} days in the first season, {r[2]} in other years)"))
            if r:
                e.append(r[0])
        if e:
            res[f] = st.mean(e)
    return res


def show(res):
    m, lo, hi, v = verdict(list(res.values()))
    print("  families", {f: round(x, 3) for f, x in res.items()})
    print(f"  mean {m:+.3f}, 90% range {lo:+.3f} to {hi:+.3f}: {v}")


def pseudo(D, fam, ok, hide):
    """for each event, other grown whales of that family and season that qualify"""
    opts = {}
    for f, v in EVENTS.items():
        for i, (_, m, y) in enumerate(v):
            opts[f, i] = [w for w in sorted(D.d) if fam[w] == f and w not in hide and D.event(w, y)]
    return opts


def blind(cl, fam, ok, rounds=4000, seed=1):
    hide = mothers(EVENTS)
    tab = table(cl, fam, ok, hide)
    D = Days(tab, fam)
    opts = pseudo(D, fam, ok, hide)
    print("stand-ins per event:", {f"{f}{i}": len(o) for (f, i), o in opts.items()})
    rng = random.Random(seed)
    # effect planted by turning company into being alone, in that season only
    for cut in (0, .3, .5, .7, .9):
        got, means = collections.Counter(), []
        for _ in range(rounds):
            fams = collections.defaultdict(list)
            for (f, i), o in opts.items():
                if not o:
                    continue
                w, y = rng.choice(o), EVENTS[f][i][2]
                r = D.event(w, y)
                drop = cut * st.mean(tab[k][0] for k in tab if k[0] == w and k[2] == y) if cut else 0
                fams[f].append(r[0] - drop)
            m, lo, hi, v = verdict([st.mean(x) for x in fams.values()])
            got[v] += 1
            means.append(m)
        print(f"  planted cut {cut:.0%}: mean {st.mean(means):+.3f} sd {st.pstdev(means):.3f}",
              {k: f"{n / rounds:.1%}" for k, n in sorted(got.items())})


def blind_wide(cl, fam, ok, rounds=20000, seed=3):
    """false alarms with real company: any grown whale and season as a stand-in, five families at a time"""
    hide = mothers(EVENTS) | mothers(PUBLISHED)
    D = Days(table(cl, fam, ok, hide), fam)
    pool = collections.defaultdict(list)
    for w in sorted(D.d):
        for y in sorted(D.d[w]):
            r = D.event(w, y)
            if r:
                pool[fam[w]].append(r[0])
    every = [x for v in pool.values() for x in v]
    print(f"  {len(every)} stand-ins in families", {f: len(v) for f, v in pool.items()},
          f"mean {st.mean(every):+.3f} sd {st.pstdev(every):.3f}")
    rng = random.Random(seed)
    fams = sorted(f for f in pool if len(pool[f]) >= 3)
    print("  five random families, 3+2+2+1+1 stand-ins:")
    for shift in (0, -.1, -.2, -.31, -.4):
        got = collections.Counter()
        for _ in range(rounds):
            pick = rng.sample(fams, 5)
            got[verdict([st.mean(rng.sample(pool[f], k)) + shift for f, k in zip(pick, (3, 2, 2, 1, 1))])[3]] += 1
        print(f"    planted {shift:+.2f}:", {k: f"{v / rounds:.1%}" for k, v in sorted(got.items())})


def synthetic(cl, fam, ok, rounds=1000, seed=2):
    """real days and numbers of clusters, invented company; nothing of an outcome is read"""
    n = {k: v[1] for k, v in table(cl, fam, ok, value=lambda c: 0.0).items()}
    rng = random.Random(seed)
    ev = {(m, y) for v in EVENTS.values() for _, m, y in v}
    exp = lambda x: 1 / (1 + math.exp(-x))
    def world(cut=0.0, sw=.5, sy=.9, sd=1.0, extra=0.0):
        got, spread = collections.Counter(), []
        for _ in range(rounds):
            a, b, c = {}, {}, {}
            tab = {}
            for (w, day, y), k in n.items():
                e = (a.setdefault(w, rng.gauss(0, sw)) + b.setdefault((w, y), rng.gauss(0, sy))
                     + c.setdefault((fam[w], day), rng.gauss(0, sd)))
                p = exp(-.4 + e)
                new = (w, y) in ev
                if new:
                    p *= 1 - cut
                hits = [rng.random() < p for _ in range(k)]
                if new and extra:       # a mother alone with her calf is photographed more readily
                    hits += [False for h in hits if not h and rng.random() < extra]
                tab[w, day, y] = (st.mean(hits), len(hits))
            D = Days(tab, fam)
            res = run(D, EVENTS)
            if not cut and not extra:
                spread.extend(r[0] for w in D.d if w not in mum for y in D.d[w] for r in [D.event(w, y)] if r)
            got[verdict(list(res.values()))[3]] += 1
        note = f"   (sd of a stand-in {st.pstdev(spread):.3f})" if spread else ""
        return " ".join(f"{k} {v / rounds:.1%}" for k, v in sorted(got.items())) + note
    mum = mothers(EVENTS)
    for name, kw in (("no link", {}), ("no link, whales change more from year to year", dict(sy=1.3)),
                     ("no link, days differ more", dict(sd=2.0)), ("company cut by 30%", dict(cut=.3)),
                     ("company cut by 50%", dict(cut=.5)), ("company cut by 75%", dict(cut=.75)),
                     ("ARTEFACT: no link, a lone mother counted twice as often", dict(extra=1.0)),
                     ("ARTEFACT: the same, half as strong", dict(extra=.5))):
        print(f"  {name}: {world(**kw)}")


def main():
    rows, listed = load(sys.argv[1], sys.argv[2])
    cl, left = clusters(rows)
    fam, ok = members(rows, listed, cl), grown(rows)
    mode = sys.argv[3]
    if mode == "counts":
        print(len(rows), "rows with a time and a number,", len(cl), "clusters, left out:", dict(left))
        for f in sorted(set(fam.values())):
            w = sorted(x for x in fam if fam[x] == f and any((x, str(y)) in ok for y in range(2005, 2017)))
            print("  family", f, len(w), "grown:", " ".join(x + ("" if x in listed else "*") for x in w))
        tab = table(cl, fam, ok, value=lambda c: 0.0)
        D = Days(tab, fam)
        for f, v in {**EVENTS, **PUBLISHED}.items():
            for calf, w, y in v:
                r = D.event(w, y, other_first(w, y), 0) if D.d[w] else None
                print("  ", f, "calf", calf, "mother", w, y, "days first season", r and r[1], "other years", r and r[2],
                      "clusters", sum(tab[k][1] for k in tab if k[0] == w and k[2] == y),
                      sum(tab[k][1] for k in tab if k[0] == w and k[2] != y))
        print("family F, known from the paper and used to set the size:")
        T = table(cl, {w: f for w, f in fam.items() if f == "F"}, ok)
        run(Days(T, fam), PUBLISHED, out=True)
    if mode == "blind":
        blind(cl, fam, ok)
        blind_wide(cl, fam, ok)
    if mode == "synthetic":
        synthetic(cl, fam, ok)
    if mode == "score":
        print("MAIN")
        T = table(cl, fam, ok)
        show(run(Days(T, fam), EVENTS, out=True))
        print("share of clusters with another adult, mean over days: first season / other years")
        for f, v in {**EVENTS, **PUBLISHED}.items():
            for calf, w, y in v:
                a = [x[0] for k, x in T.items() if k[0] == w and k[2] == y]
                b = [x[0] for k, x in T.items() if k[0] == w and k[2] not in other_first(w, y) | {y}]
                print(f"  {f} {w} {y}: {st.mean(a):.2f} / {st.mean(b):.2f}")
        print("PLANNED CHECK 1, only clusters where the whale was photographed diving")
        show(run(Days(table(cl, fam, ok, dive=True), fam), EVENTS, out=True))
        print("PLANNED CHECK 2, the last season with 2 days or more before the birth, against all other years")
        print("  (the season of the birth is left out of both sides)")
        D = Days(T, fam)
        back = collections.defaultdict(list)
        for f, v in EVENTS.items():
            for calf, w, y in v:
                early = [z for z in sorted(D.d[w]) if z < y and len(D.d[w][z]) >= 2]
                r = early and D.event(w, early[-1], other_first(w, y) | {y}, 2)
                print(f"  {f} {w} {y}:", f"season {early[-1]} {r[0]:+.2f} ({r[1]} and {r[2]} days)" if r else "none")
                if r:
                    back[f].append(r[0])
        show({f: st.mean(v) for f, v in back.items()})
        print("PLANNED CHECK 3, number of other adults, at most 5")
        show(run(Days(table(cl, fam, ok, value=lambda c: min(c["n"] - 1, 5)), fam), EVENTS))
        print("PLANNED CHECK 4, clusters without a mature male")
        show(run(Days(table(cl, fam, ok, keep=lambda c: all(r["males"] in ("0", "") for r in c["rows"])), fam), EVENTS))
        print("PLANNED CHECK 5, clusters without a calf, and share of the mother's clusters with a calf in the first season")
        show(run(Days(table(cl, fam, ok, keep=lambda c: all(r["calves"] in ("0", "") for r in c["rows"])), fam), EVENTS, out=True))
        print("PLANNED CHECK 6, without one family")
        full = run(D, EVENTS)
        for f in full:
            m, lo, hi, v = verdict([x for g, x in full.items() if g != f])
            print(f"  without {f}: {m:+.3f} ({lo:+.3f} to {hi:+.3f}) {v}")
        print("PUBLISHED FAMILY, not part of the test")
        run(D, PUBLISHED, out=True)


if __name__ == "__main__":
    main()
