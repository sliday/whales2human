"""Second reader's recount of dive-lead, written from plan.md alone, before dive_lead.py was opened.
Usage: python3 -I check.py PHOTOS.xlsx    (standard library only)"""
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from itertools import combinations

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
KNIFE = "5562"
ADULT = {"A", "AA", "AC", "CA"}
EXACT = {"F", "FF", "FFF", "EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE", "F - DORSAL SIDE", "F- LOB", "F - LOB", "F - NOPIC"}
INSIDE = re.compile(r"NNF|ESCF|ESF|NN\dF|SLOWF")


def table(path):
    z = zipfile.ZipFile(path)
    words = ["".join(t.text or "" for t in s.iter(NS + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    head, out = None, []
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
        d = {}
        for c in r:
            v = c.find(NS + "v")
            if v is not None:
                d[re.match("[A-Z]+", c.get("r")).group()] = words[int(v.text)] if c.get("t") == "s" else v.text
        if head is None:
            head = d
        else:
            out.append({head[k]: v for k, v in d.items() if k in head})
    return out


def prepare(path):
    rows = []
    for r in table(path):
        who = r.get("IDN", "").strip()
        if who in ("", "0", ".") or not r.get("DateTime"):
            continue
        t = round(float(r["DateTime"]) * 86400)
        rows.append(dict(w=who, t=t, day=t // 86400, cl=(r.get("Cluster") or "").strip(), part=(r.get("Part") or "").strip().upper(),
                         k=(r.get("Class") or "").strip(), year=int(r["Year"]), month=int(r["Month"])))
    return rows


def dives(rows, part_ok, class_ok, drop, chain=True):
    per = defaultdict(list)
    for r in rows:
        if part_ok(r["part"]) and class_ok(r["k"]):
            per[r["w"]].append(r)
    out = []
    for w, rs in per.items():
        rs.sort(key=lambda r: (r["t"], r["cl"]))
        last = None
        for r in rs:
            if last is None or r["day"] != last[1] or r["t"] - last[0] >= 120:
                if not drop(r):
                    out.append(r)
                last = r["t"], r["day"]
            elif chain:
                last = r["t"], r["day"]
    return out


def joint(ds, lo=1, hi=300):
    groups = defaultdict(dict)
    for d in sorted(ds, key=lambda d: d["t"]):
        if d["cl"] and d["cl"] != ".":
            groups[d["day"], d["cl"]].setdefault(d["w"], d)
    out = []
    for (day, cl), g in groups.items():
        for a, b in combinations(sorted(g), 2):
            x, y = g[a], g[b]
            gap = abs(x["t"] - y["t"])
            if lo <= gap <= hi:
                f, s = (a, b) if x["t"] < y["t"] else (b, a)
                out.append(dict(day=day, cl=cl, a=a, b=b, first=f, second=s, t=min(x["t"], y["t"]), gap=gap, year=x["year"], month=x["month"]))
    return sorted(out, key=lambda j: (j["t"], j["a"], j["b"]))


def repeats(js, lo=0, hi=90):
    per = defaultdict(list)
    for j in js:
        per[j["day"], j["a"], j["b"]].append(j)
    out = []
    for js2 in per.values():
        for p, q in zip(js2, js2[1:]):
            if lo < (q["t"] - p["t"]) / 60 <= hi:
                out.append((p, q))
    return out


def beta_cf(a, b, x):
    c, d = 1.0, 1 - (a + b) * x / (a + 1)
    d = 1 / d
    h = d
    for m in range(1, 300):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 / (1 + num * d)
            c = 1 + num / c
            h *= d * c
    return h


def t_two_sided(t, df):
    x, a, b = df / (df + t * t), df / 2, 0.5
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    return front * beta_cf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - front * beta_cf(b, a, 1 - x) / b


def t_crit(df):
    lo, hi = 1.0, 60.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_two_sided(mid, df) > .05 else (lo, mid)
    return lo


def day_range(pairs):
    """pairs: (day, score). Share, 95% range with whole days as units, effective number of days (Kish)."""
    s, n = defaultdict(float), Counter()
    for d, v in pairs:
        s[d] += v
        n[d] += 1
    N, D = sum(n.values()), len(n)
    p = sum(s.values()) / N
    se = math.sqrt(sum((s[d] - p * n[d]) ** 2 for d in n) * D / (D - 1)) / N
    eff = N * N / sum(v * v for v in n.values())
    return p, p - t_crit(eff - 1) * se, p + t_crit(eff - 1) * se, eff


def main_p(rep, unit, n=20000, seed=1):
    """Coin per unit (cluster or day) that reverses all orders in it."""
    rng = random.Random(seed)
    keys = sorted({unit(j) for pq in rep for j in pq})
    ix = {k: i for i, k in enumerate(keys)}
    trip = [(ix[unit(p)], ix[unit(q)], p["first"] == q["first"]) for p, q in rep]
    obs = abs(sum(s for *_, s in trip) - len(trip) / 2)
    hit = 0
    for _ in range(n):
        c = [rng.random() < .5 for _ in keys]
        hit += abs(sum(s == (c[a] == c[b]) for a, b, s in trip) - len(trip) / 2) >= obs - 1e-9
    return (hit + 1) / (n + 1)


def record_scores(use, target, flip=None, other=lambda a, b: a != b):
    """Rule 7. Returns the score of each target joint dive."""
    tot, n = defaultdict(Counter), defaultdict(Counter)
    net, cnt = Counter(), Counter()
    for j in use:
        s = -1 if flip and flip[j["day"]] else 1
        for w, v in ((j["first"], s), (j["second"], -s)):
            net[w] += v
            cnt[w] += 1
            tot[w][j["day"]] += v
            n[w][j["day"]] += 1
    out = []
    for j in target:
        r = {w: (net[w] - tot[w][j["day"]]) / (cnt[w] - n[w][j["day"]] + 2) for w in (j["first"], j["second"])}
        x = r[j["first"]] - r[j["second"]]
        if flip and flip[j["day"]]:
            x = -x
        out.append(.5 if abs(x) < 1e-12 else float(x > 0))
    return out


def record_p(use, target, n=2000, seed=2):
    rng = random.Random(seed)
    days = sorted({j["day"] for j in use} | {j["day"] for j in target})
    obs = sum(record_scores(use, target)) / len(target)
    draws = [sum(record_scores(use, target, {d: rng.random() < .5 for d in days})) / len(target) for _ in range(n)]
    mean = sum(draws) / n
    return obs, mean, (1 + sum(abs(x - .5) >= abs(obs - .5) - 1e-12 for x in draws)) / (n + 1)


def line(name, rep):
    v = [(q["day"], p["first"] == q["first"]) for p, q in rep]
    p, lo, hi, eff = day_range(v)
    print(f"{name:58s} {sum(x for _, x in v):3d} of {len(v):3d} = {100*p:.1f}% ({100*lo:.1f} to {100*hi:.1f})  p {main_p(rep, lambda j: (j['day'], j['cl'])):.4f}  days {len({d for d, _ in v})}")


def main():
    rows = prepare(sys.argv[1])
    m, ac = Counter(), Counter()
    dm = defaultdict(Counter)
    ever_m = set()
    for r in rows:
        k = r["k"]
        m[r["w"]] += k == "M"
        ac[r["w"]] += k in ADULT or k == "C"
        if k == "M":
            ever_m.add(r["w"])
        dm[r["w"], r["day"]]["C" if k.upper().startswith("C") else "A" if k.upper().startswith("A") else "x"] += 1
    young = lambda r: dm[r["w"], r["day"]]["C"] > dm[r["w"], r["day"]]["A"]
    ds = dives(rows, lambda p: p in EXACT or bool(INSIDE.search(p)), lambda k: k in ADULT, lambda r: m[r["w"]] > ac[r["w"]] or young(r))
    js = joint(ds)
    twocam = lambda j: j["year"] == 2015 and j["month"] in (2, 3)
    main_set = [j for j in js if KNIFE not in (j["a"], j["b"]) and not twocam(j)]
    print("dives, one a cluster", len({(d["day"], d["cl"], d["w"]) for d in ds if d["cl"]}), "on", len({d["day"] for d in ds if d["cl"]}), "days | joint dives, everybody", len(js), "| main set", len(main_set), "on", len({j["day"] for j in main_set}), "days,", len({(j["a"], j["b"]) for j in main_set}), "pairs")
    print("whales kept although once class M:", [(w, m[w], ac[w]) for w in sorted(ever_m) if m[w] <= ac[w]])

    rep = repeats(main_set)
    print("repeats on the same day", len(repeats(main_set, 0, 1e9)), "| within 90 min", len(rep), "| pairs", len({(q["a"], q["b"]) for _, q in rep}))
    line("MAIN TEST, same whale first again", rep)
    line("more than 90 minutes", repeats(main_set, 90, 1e9))
    line("all repeats of the day", repeats(main_set, 0, 1e9))
    line("both gaps 5 s or more", [x for x in rep if min(x[0]["gap"], x[1]["gap"]) >= 5])
    line("without 5 February 2010", [x for x in rep if x[1]["day"] != 40214])
    line("only one repeat a cluster of divers: clusters of two", [x for x in rep if all(sum(j["cl"] == k["cl"] and j["day"] == k["day"] for k in main_set) == 1 for j in x)])

    old_all = {}
    for lo in (1, 3):
        od = dives(rows, lambda p: p.startswith("F"), lambda k: True, lambda r: r["w"] in ever_m or young(r))
        old = joint(od, lo)
        old_all[lo] = old
        key = {(j["day"], j["a"], j["b"], j["first"]) for j in old}
        ckey = {(j["day"], j["cl"], j["a"], j["b"]) for j in old}
        new = [j for j in main_set if (j["day"], j["cl"], j["a"], j["b"]) not in ckey]
        obs, mean, p = record_p(main_set, new)
        r = day_range(list(zip([j["day"] for j in new], record_scores(main_set, new))))
        print(f"SECOND TEST, T-2023 = gaps from {lo} s: T-2023 set {len(old)}, not read {len(new)} on {len({j['day'] for j in new})} days: {100*obs:.1f}% ({100*r[1]:.1f} to {100*r[2]:.1f}) chance mean {100*mean:.1f}% p {p:.4f}")
        if lo == 1:
            NEW = new
    obs, mean, p = record_p(main_set, main_set)
    r = day_range(list(zip([j["day"] for j in main_set], record_scores(main_set, main_set))))
    print(f"all of the main set: {100*obs:.1f}% ({100*r[1]:.1f} to {100*r[2]:.1f}) chance mean {100*mean:.1f}% p {p:.4f}")
    cameras(rows, main_set, NEW)
    attack(rows, main_set, NEW)


def daynum(y, m, d):
    import datetime
    return (datetime.date(y, m, d) - datetime.date(1899, 12, 30)).days


def cameras(rows, js, new):
    """The same whale cannot lift its tail for a dive twice within two minutes. Where many whales do so at one fixed gap, two camera clocks differ."""
    print("\nTWO CAMERA CLOCKS outside February and March 2015: same whale, tail photographs 20 to 119 s apart in one cluster")
    per = defaultdict(set)
    for r in rows:
        if r["k"] in ADULT and (r["part"] in EXACT or INSIDE.search(r["part"])) and r["cl"]:
            per[r["day"], r["cl"], r["w"]].add(r["t"])
    found = defaultdict(list)
    for (day, cl, w), ts in per.items():
        ts = sorted(ts)
        for a, b in zip(ts, ts[1:]):
            if 20 <= b - a < 120:
                found[day].append((w, b - a))
    for day in sorted(found):
        if len({w for w, _ in found[day]}) > 1:
            print("  day", day, "whales", len({w for w, _ in found[day]}), "gaps, s:", sorted(g for _, g in found[day]))
    print("  one cluster of 5 February 2010 (201013102), seconds of the tail photographs of each whale from the first:")
    one = {w: sorted(ts) for (d, cl, w), ts in per.items() if cl == "201013102" and d == daynum(2010, 2, 5)}
    zero = min(min(t) for t in one.values())
    print("   ", {w: [t - zero for t in ts] for w, ts in sorted(one.items(), key=lambda kv: kv[1])})
    win = lambda j: daynum(2010, 2, 3) <= j["day"] <= daynum(2010, 2, 11) or j["day"] == daynum(2009, 3, 18)
    wide = lambda j: j["year"] == 2010 and j["month"] == 2 or j["year"] == 2009 and j["month"] == 3
    newkeys = {(j["day"], j["cl"], j["a"], j["b"]) for j in new}
    for name, bad in (("3 to 11 February 2010 and 18 March 2009", win), ("all of February 2010 and March 2009", wide)):
        keep = [j for j in js if not bad(j)]
        nk = [j for j in keep if (j["day"], j["cl"], j["a"], j["b"]) in newkeys]
        print("Without", name, "| joint dives lost", len(js) - len(keep), "of", len(js))
        rep = repeats(keep)
        line("  main test", rep)
        line("  more than 90 minutes", repeats(keep, 90, 1e9))
        line("  all repeats of the day", repeats(keep, 0, 1e9))
        for lab, use, tgt in (("second test, not read by T-2023", keep, nk), ("all joint dives", keep, keep),
                              ("gaps of 10 s or more", [j for j in keep if j["gap"] >= 10], [j for j in keep if j["gap"] >= 10])):
            o, _, p = record_p(use, tgt, 2000)
            r = day_range(list(zip([j["day"] for j in tgt], record_scores(use, tgt))))
            print(f"  {lab:40s} {100*o:.1f}% of {len(tgt)} ({100*r[1]:.1f} to {100*r[2]:.1f}) p {p:.4f} on {len({j['day'] for j in tgt})} days")


def young(rows, js):
    print("The young go second: 'noted as a calf' = more than 2% of adult rows, as on the page")
    years = defaultdict(Counter)
    for r in rows:
        k = r["k"].upper()[:1]
        if k in "AC" and k:
            years[r["w"]][r["year"], k] += 1
    tot = lambda w, k: sum(n for (y, c), n in years[w].items() if c == k)
    yng = {w for w in years if tot(w, "C") > .02 * tot(w, "A")}
    used = Counter(w for j in js if (j["a"] in yng) != (j["b"] in yng) for w in (j["a"], j["b"]) if w in yng)
    late = set()
    for w, n in used.most_common():
        fa = [y for (y, c), k in years[w].items() if c == "A" and k >= 4]
        fc = [y for (y, c), k in years[w].items() if c == "C"]
        if fa and max(fc) > min(fa):
            late.add(w)
        print(f"  {w} in {n:3d} joint dives, years as adult {sorted(fa)}, as calf {sorted(fc)}{'  <- calf notes after a year as adult' if w in late else ''}")
    bad = lambda j: daynum(2010, 2, 3) <= j["day"] <= daynum(2010, 2, 11) or j["day"] == daynum(2009, 3, 18)
    for name, y, keep in (("as on the page", yng, js), ("page rule, without the two-clock days", yng, [j for j in js if not bad(j)]),
                          ("only whales whose calf notes end before the adult years", yng - late, [j for j in js if not ({j["a"], j["b"]} & late)])):
        m = [(j["day"], float(j["second"] in y)) for j in keep if (j["a"] in y) != (j["b"] in y)]
        r = day_range(m)
        print(f"  {name:58s} elder first {100*r[0]:.1f}% of {len(m)} ({100*r[1]:.1f} to {100*r[2]:.1f})")


def attack(rows, js, new):
    print("\nATTACKS (chosen by the reviewer after the score)")
    print("The record read on the 327 unread joint dives only, by what is taken away from record and target")
    ids = lambda j: {j["a"], j["b"]}
    newkeys = {(j["day"], j["cl"], j["a"], j["b"]) for j in new}
    isnew = lambda j: (j["day"], j["cl"], j["a"], j["b"]) in newkeys

    def sec(name, use, target):
        o, _, p = record_p(use, target, 1000)
        r = day_range(list(zip([j["day"] for j in target], record_scores(use, target))))
        print(f"  {name:62s} {100*o:.1f}% of {len(target)} ({100*r[1]:.1f} to {100*r[2]:.1f}) p {p:.4f}")

    sec("as planned", js, new)
    sec("record from the joint dives T-2023 had read", [j for j in js if not isnew(j)], new)
    sec("record from the unread ones only", new, new)
    added = {"5560", "5714", "5987"}
    sec("without Pinchy, Rounder, Jocasta (5560 5714 5987)", [j for j in js if not ids(j) & added], [j for j in new if not ids(j) & added])
    left, gone = js, []
    for _ in range(4):
        w = min(sorted({w for j in left for w in ids(j)}), key=lambda w: sum(record_scores([j for j in left if w not in ids(j)], [j for j in left if w not in ids(j) and isnew(j)])) / max(1, sum(w not in ids(j) and isnew(j) for j in left)))
        gone.append(w)
        left = [j for j in left if w not in ids(j)]
        sec("without " + " ".join(gone), left, [j for j in left if isnew(j)])

    print("Same day against other days, same pairs, same weights (share now less share on other days)")
    by = defaultdict(lambda: defaultdict(list))
    for j in js:
        by[j["a"], j["b"]][j["day"]].append(j["first"] == j["a"])
    for name, lo, hi in (("within 90 minutes", 0, 90), ("over 90 minutes", 90, 1e9), ("all repeats of the day", 0, 1e9)):
        v, now, oth = [], [], []
        for p, q in repeats(js, lo, hi):
            rest = [sum(x) / len(x) for d, x in by[q["a"], q["b"]].items() if d != q["day"]]
            if rest:
                m = sum(rest) / len(rest)
                o = m if q["first"] == q["a"] else 1 - m
                s = float(p["first"] == q["first"])
                now.append(s), oth.append(o), v.append((q["day"], s - o))
        d, l, h, _ = day_range(v)
        print(f"  {name:24s} {len(v):3d} cases: now {100*sum(now)/len(v):.1f}%, other days {100*sum(oth)/len(v):.1f}%, difference {100*d:+.1f} ({100*l:+.1f} to {100*h:+.1f})")

    young(rows, js)
    for a, b in (("5560", "5727"), ("5712", "5714"), ("5163", "5701"), ("5978", "5987")):
        x = [j["first"] == a for j in js if (j["a"], j["b"]) == (a, b)]
        print(f"  pair {a} {b}: {a} first in {sum(x)} of {len(x)}")
    print("The 95% range of the main test by other units (limit for NEITHER: 30 to 70%)")
    rep = repeats(js)
    marks = [((q["a"], q["b"]), q["day"], float(p["first"] == q["first"])) for p, q in rep]
    for name, f in (("days", lambda m: m[1]), ("pairs", lambda m: m[0]), ("pair on a day", lambda m: m[:2])):
        r = day_range([(f(m), m[2]) for m in marks])
        g = defaultdict(list)
        for m in marks:
            g[f(m)].append(m[2])
        g, rng, boot = list(g.values()), random.Random(3), []
        for _ in range(5000):
            x = [v for _ in g for v in rng.choice(g)]
            boot.append(sum(x) / len(x))
        boot.sort()
        print(f"  {name:14s} Student {100*r[1]:.1f} to {100*r[2]:.1f} | bootstrap {100*boot[125]:.1f} to {100*boot[4874]:.1f}")
    c = Counter(m[0] for m in marks)
    g = defaultdict(list)
    for m in marks:
        g[m[0]].append(m[2])
    print("  one vote a pair:", f"{100*sum(sum(v)/len(v) for v in g.values())/len(g):.1f}% of {len(g)} pairs;", "largest pairs", [(k, sum(g[k]), n) for k, n in c.most_common(5)])


if __name__ == "__main__":
    main()
