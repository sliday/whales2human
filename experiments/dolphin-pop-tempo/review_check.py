"""Reviewer's recount for T-2526, written from plan.md. Shares no code with score.py, posthoc.py or check.py.
Standard library only.   python3 -I review_check.py DIR   (1 to 2 minutes)

A  counts, published r, following
B  the planned decision, with the strict rule as the plan words it ("A, B, A, B to the end")
C  the same decision when one odd interval is handled in three ways, and with each train left out
D  one dolphin or two, with blocks of the sheet split at empty rows by their row number
E  the published permutation, rows as released and in step
F  how strong a link could still give the value we see
G  does C depend on the random pools, or on the extra line of the author's strict rule? Five fresh pools each
C, F, G and the split in D were chosen by the reviewer after seeing the author's output."""
import csv, math, random, re, sys, zipfile
from collections import defaultdict

DIR = sys.argv[1]
rnd = random.Random(2526)


def table(name):
    with open(f"{DIR}/{name}", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# ---- data
shared = defaultdict(lambda: ("", [], []))
for r in table("Multi_male_pop_analysis.csv"):
    k = int(r["trains"])
    if k not in shared:
        shared[k] = (r["Alliance"], [], [])
    shared[k][1].append(float(r["male 1"]))
    shared[k][2].append(float(r["male 2"]))
REAL = [shared[k] for k in sorted(shared)]
solo = defaultdict(list)
for r in table("full_dataset_for_linear_regression.csv"):
    if r["Label"] == "IPI":
        solo[r["train"]].append(float(r["Duration (s)"]))
SOLO = [v for v in solo.values() if len(v) > 1]


# ---- statistics
def corr_sums(xs, ys):
    mx, my = math.fsum(xs) / len(xs), math.fsum(ys) / len(ys)
    return (math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys)),
            math.fsum((x - mx) ** 2 for x in xs), math.fsum((y - my) ** 2 for y in ys))


def inside(a, b):
    return corr_sums([math.log(v) for v in a], [math.log(v) for v in b])


def pooled(sums):
    c = x = y = 0.0
    for p, q, r in sums:
        c, x, y = c + p, x + q, y + r
    return c / math.sqrt(x * y)


def r_all(pairs):
    c, x, y = corr_sums([v for a, _ in pairs for v in a], [v for _, b in pairs for v in b])
    return c / math.sqrt(x * y)


def following(trains):
    return pooled([inside(a, b) for _, a, b in trains])


def point(v, q):
    v = sorted(v)
    return v[math.ceil(q * len(v)) - 1]


# ---- pairs that take no notice
def alternates(a, b, start):
    """Pops of male 1 at 0, a1, a1+a2...; of male 2 from `start`. True if sorted in time they go 1, 2, 1, 2."""
    t1, t2 = [0.0], [start]
    for v in a:
        t1.append(t1[-1] + v)
    for v in b:
        t2.append(t2[-1] + v)
    return all(p < q for p, q in zip(t1, t2)) and all(q < p for q, p in zip(t2, t1[1:]))


def same_count(a, b, start):
    gap = start + sum(b) - sum(a)
    return gap < a[-1] and -gap < b[-1]


def pool(source, n, rule, want=1500, most=3_000_000):
    """source: list of (origin, intervals); the two trains come from different origins."""
    src = [s for s in source if len(s[1]) >= n]
    out, tries = [], 0
    if len({o for o, _ in src}) < 2:
        return None, 0
    while len(out) < want and tries < most:
        tries += 1
        (o1, s), (o2, t) = src[int(rnd.random() * len(src))], src[int(rnd.random() * len(src))]
        if o1 == o2:
            continue
        i, j = int(rnd.random() * (len(s) - n + 1)), int(rnd.random() * (len(t) - n + 1))
        a, b = s[i:i + n], t[j:j + n]
        if rule(a, b, rnd.random() * a[0]):
            out.append((a, b, inside(a, b)))
    return (out if len(out) >= 50 else None), len(out) / tries


def level(trains, pools, draws=4000):
    use = [t for t in trains if pools.get(len(t[1]))]
    seen, r = following(use), r_all([t[1:] for t in use])
    f0, r0 = [], []
    for _ in range(draws):
        pick = [rnd.choice(pools[len(t[1])]) for t in use]
        f0.append(pooled([p[2] for p in pick]))
        r0.append(r_all([p[:2] for p in pick]))
    return dict(n=len(use), seen=seen, r=r, mid=point(f0, .5), q95=point(f0, .95), q975=point(f0, .975),
                p=(1 + sum(v >= seen for v in f0)) / (draws + 1), rmid=point(r0, .5),
                pr=(1 + sum(v >= r for v in r0)) / (draws + 1))


LEN = sorted({len(t[1]) for t in REAL})
lone = list(enumerate(SOLO))
STRICT = {n: pool(lone, n, alternates) for n in LEN}
LOOSE = {n: pool(lone, n, same_count) for n in LEN}
P_STRICT = {n: v[0] for n, v in STRICT.items()}
P_LOOSE = {n: v[0] for n, v in LOOSE.items()}


def mates_pools(trains):
    src = [(k, s) for k, t in enumerate(trains) for s in t[1:]]
    return {n: pool(src, n, alternates, most=300_000)[0] for n in {len(t[1]) for t in trains}}


def decide(trains, draws=4000, show=True):
    s, m, l = level(trains, P_STRICT, draws), level(trains, mates_pools(trains), draws), level(trains, P_LOOSE, draws)
    if show:
        for name, v in (("strict", s), ("mates", m), ("loose", l)):
            print(f"   {name:6s} {v['n']} trains: following {v['seen']:+.3f}, chance middle {v['mid']:+.3f}, "
                  f"95% {v['q95']:+.3f}, 97.5% {v['q975']:+.3f}, p {v['p']:.4f} | "
                  f"r {v['r']:+.3f}, chance middle {v['rmid']:+.3f}, p {v['pr']:.4f}")
    if s["seen"] > s["q975"] and m["seen"] > m["q975"]:
        return "FOLLOW, if the leave-one-pair-out and direction conditions hold"
    return "NOT SHOWN" if l["seen"] <= l["q95"] else "UNDECIDED"


print("A. counts")
print(f"   shared trains {len(REAL)}, pairs of intervals {sum(len(t[1]) for t in REAL)}; "
      f"lone trains {len(SOLO)}, intervals {sum(map(len, SOLO))}")
print(f"   published r {r_all([t[1:] for t in REAL]):+.4f}, following {following(REAL):+.4f}")

print("\nB. the planned decision")
print("  ", decide(REAL))
print("   share of random pairs of lone trains that go one for one to the end: "
      + ", ".join(f"{n} intervals {STRICT[n][1]:.1%}" for n in LEN))

print("\nC. one odd interval")
rows = [(max(b) / point(b, .5), k, b.index(max(b))) for k, (_, a, b) in enumerate(REAL) if len(b) >= 3]
_, K, J = max(rows)
who, a, b = REAL[K]
tot = math.fsum(inside(x, y)[2] for _, x, y in REAL)
print(f"   pair {who}, train {K + 1} of 21, interval {J + 1} of male 2: {b[J]:.4f} s; his others there "
      f"{min(v for v in b if v != b[J]):.4f} to {max(v for v in b if v != b[J]):.4f} s")
print(f"   this train holds {inside(a, b)[2] / tot:.0%} of all changes of male 2 (sum of squares), in "
      f"{len(b)} of {sum(len(t[1]) for t in REAL)} pairs")
print(f"   lone trains with an interval over 1.6 times their middle one: "
      f"{sum(max(s) > 1.6 * point(s, .5) for s in SOLO)} of {len(SOLO)}")
halved = b[:J] + [b[J] / 2] + b[J + 1:]
ways = [("without this train", REAL[:K] + REAL[K + 1:]),
        ("without this one pair of intervals (train cut there, the longer part kept)",
         REAL[:K] + [(who, a[J + 1:], b[J + 1:])] + REAL[K + 1:]),
        ("interval halved, as if one pop was missed", REAL[:K] + [(who, a, halved)] + REAL[K + 1:])]
for name, t in ways:
    print("  ", name)
    print("      ->", decide(t))
print("   each train left out in turn, 2,000 tables:")
res = defaultdict(list)
for k in range(len(REAL)):
    res[decide(REAL[:k] + REAL[k + 1:], 2000, False)].append(k + 1)
for v, ks in res.items():
    print(f"      {v}: without train {', '.join(map(str, ks))}")

print("\nD. one dolphin or two")
z = zipfile.ZipFile(f"{DIR}/Moore_et_al_localised_pop_data_for_Proc_B.xlsx")
words = ["".join(re.findall(r"<t[^>]*>([^<]*)</t>", s)) for s in
         re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
blocks, last = [], -9
for num, body in re.findall(r'<row r="(\d+)"[^>]*[^/]>(.*?)</row>', z.read("xl/worksheets/sheet3.xml").decode(), re.S):
    c = {}
    for col, at, v in re.findall(r'<c r="([A-Z])\d+"([^>]*)><v>([^<]*)</v>', body):
        c[col] = words[int(v)] if 't="s"' in at else v
    if c.get("C") in ("A", "B"):
        if int(num) != last + 1:
            blocks.append((c.get("A"), int(num), [], []))
        blocks[-1][2].append(float(c["B"]))
        blocks[-1][3].append(c["C"])
        last = int(num)


def ratio(d):
    one = [abs(d[i + 1] - d[i]) for i in range(len(d) - 1)]
    two = [abs(d[i + 2] - d[i]) for i in range(len(d) - 2)]
    return (sum(one) / len(one)) / (sum(two) / len(two))


limit, yes, total, alt = {}, 0, 0, 0
for who, row, d, lab in blocks:
    if len(d) < 7:
        continue
    n = len(d)
    if n not in limit:
        limit[n] = point([ratio([rnd.gauss(0, 1) for _ in range(n)]) for _ in range(4000)], .95)
    total, ok = total + 1, ratio(d) > limit[n]
    turns = sum(p != q for p, q in zip(lab, lab[1:]))
    yes, alt = yes + ok, alt + (turns == n - 1)
    print(f"   {who} from row {row}: {n} pops, turns {turns}/{n - 1}, ratio {ratio(d):.2f} against {limit[n]:.2f}"
          f" {'two' if ok else 'not told apart'}")
print(f"   two animals in {yes} of {total} longer trains; one for one throughout in {alt} of {total}")

print("\nE. the published permutation, 10,000 draws")
by = defaultdict(list)
for s in SOLO:
    by[len(s)].append(s)
for who in ("RR", "KS", "PB", "SB", "AC"):
    use = [t for t in REAL if t[0] == who and by[len(t[1])]]
    x = [v for t in use for v in t[1]]
    seen = r_all([t[1:] for t in use])
    # as released: the matrix (trains in rows) is read out column by column
    order = sorted((j, i) for i, t in enumerate(use) for j in range(len(t[1])))
    n1 = n2 = 0
    for _ in range(10000):
        pick = [rnd.choice(by[len(t[1])]) for t in use]
        n1 += r_all([(x, [pick[i][j] for j, i in order])]) >= seen
        n2 += r_all([(x, [v for p in pick for v in p])]) >= seen
    print(f"   {who}: {len(use)} trains, r {seen:+.2f}, p as released {(1 + n1) / 10001:.4f}, in step {(1 + n2) / 10001:.4f}")

print("\nF. male 2 takes a share of male 1's changes: following in 2,000 made-up tables of 21 trains")
for w in (0, .3, .5, .6, .7, .85):
    f = []
    for _ in range(2000):
        t = []
        for _, a0, _ in REAL:
            n = len(a0)
            src = [s for s in SOLO if len(s) >= n]
            while True:
                s, q = rnd.choice(src), rnd.choice(src)
                i, j = rnd.randrange(len(s) - n + 1), rnd.randrange(len(q) - n + 1)
                a, o = s[i:i + n], q[j:j + n]
                la, lo = [math.log(v) for v in a], [math.log(v) for v in o]
                ma, mo = sum(la) / n, sum(lo) / n
                b = [math.exp(ma + w * (u - ma) + math.sqrt(1 - w * w) * (v - mo)) for u, v in zip(la, lo)]
                if alternates(a, b, rnd.random() * a[0]):
                    break
            t.append(inside(a, b))
        f.append(pooled(t))
    print(f"   {w:.0%}: 5% {point(f, .05):+.2f}, middle {point(f, .5):+.2f}, 95% {point(f, .95):+.2f}; "
          f"at or below the real +0.415 in {sum(v <= .4153 for v in f) / 2000:.1%}, "
          f"at or below +0.544 (without the odd train) in {sum(v <= .544 for v in f) / 2000:.1%}")

print("\nG. five fresh pools, 4,000 tables each: p of following")


def author_strict(a, b, start):
    """As the plan words it, and the last pop of male 2 less than one interval after the last of male 1."""
    return alternates(a, b, start) and start + sum(b) < sum(a) + a[-1]


AC = [k for k, t in enumerate(REAL) if t[0] == "AC"][0]
sets = [("all 21 trains", REAL), (f"without train {K + 1}", ways[0][1]), ("odd pair of intervals cut out", ways[1][1]),
        ("odd interval halved", ways[2][1]), (f"without train {AC + 1} (all of pair AC)", REAL[:AC] + REAL[AC + 1:])]
got = {name: defaultdict(list) for name, _ in sets}
for _ in range(5):
    fresh = {how: {n: pool(lone, n, rule)[0] for n in LEN}
             for how, rule in (("strict", alternates), ("strict as coded", author_strict), ("loose", same_count))}
    for name, trains in sets:
        for how, pools in list(fresh.items()) + [("mates", mates_pools(trains))]:
            v = level(trains, pools)
            got[name][how].append((v["p"], v["seen"] > v["q95"], v["seen"] > v["q975"]))
for name, _ in sets:
    print("  ", name)
    for how, v in got[name].items():
        ps = [x[0] for x in v]
        print(f"      {how:15s} p {min(ps):.3f} to {max(ps):.3f}; above the 95% point in {sum(x[1] for x in v)} of 5, "
              f"above the 97.5% point in {sum(x[2] for x in v)} of 5")
