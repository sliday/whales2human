"""Do calls of five and six clicks open with the same close clicks in the east? Plan: plan-2.md
Run: python longer.py codas.csv"""
import csv, hashlib, random, statistics as st, sys
from collections import Counter, defaultdict

raw = open(sys.argv[1], "rb").read()
if hashlib.sha256(raw).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
    sys.exit("Another file than the plan names")
rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def gaps(r):
    return [float(r["ICI%d" % i]) for i in range(1, int(r["nclicks"]))]


def side(r):
    return {("BAL", "slow"): "west", ("HEL", "fast"): "east"}.get((r["loc"], r["dialectname"]))


def family(r):
    if r["loc"] == "BAL":
        return "W" + r["year"]
    return r["socunit"] if r["socunit"] not in ("", "NA") else "E-rep" + r["grpvar"]


def close(r):
    g = gaps(r)
    return g[0] < .05 and g[1] < .05


def test(lengths):
    rep = defaultdict(list)
    for r in rows:
        if r["nclicks"] in lengths and side(r):
            rep[side(r), family(r), r["grpvar"]].append(close(r))
    fam = defaultdict(list)
    for (s, f, _), v in rep.items():
        if len(v) >= 3:
            fam[s, f].append(st.mean(v))
    F = [(s, st.mean(v)) for (s, _), v in sorted(fam.items())]
    lab, x = [s for s, _ in F], [v for _, v in F]
    diff = lambda l: st.mean(v for s, v in zip(l, x) if s == "east") - st.mean(v for s, v in zip(l, x) if s == "west")
    true, names, ps = diff(lab), list(lab), []
    for seed, draws in [(20261224, 10000)] + ([(s, 100000) for s in range(1, 5)] if len(lengths) == 2 else []):
        rng, lab, n = random.Random(seed), list(names), 0
        for _ in range(draws):
            rng.shuffle(lab); n += diff(lab) >= true - 1e-12
        ps.append((n + 1) / (draws + 1))
    out = []
    for z in ("west", "east"):
        v = [a for s, a in F if s == z]; c = [q for (s, _, _), w in rep.items() if s == z and len(w) >= 3 for q in w]
        out.append("%s %.1f%% (%d families or years, %d of %d calls)" % (z, 100 * st.mean(v), len(v), sum(c), len(c)))
    print("clicks %s: %s, one-sided p %.4f" % ("+".join(lengths), "; ".join(out), ps[0]))
    if ps[1:]:
        print("  four other starts with 100,000 shuffles: p " + ", ".join("%.4f" % q for q in ps[1:]))


test(("5", "6"))
print("each length alone, no vote")
for n in "5678":
    try: test((n,))
    except st.StatisticsError: print("clicks %s: too few groups on one side" % n)
print("\nlongest gap of eastern calls that open so: its place among the gaps, and median gaps in ms")
for n in "5678":
    c = [gaps(r) for r in rows if r["nclicks"] == n and side(r) == "east" and close(r)]
    if c: print("clicks %s, %d calls: %s; %s" % (n, len(c), dict(sorted(Counter(g.index(max(g)) + 1 for g in c).items())), " ".join("%.0f" % (1000 * st.median(z)) for z in zip(*c))))
print("\nfour clicks, east, types 47 and 49 by year and unit")
for key in (lambda r: r["year"], lambda r: r["year"] + " " + (r["socunit"] or "no unit")):
    d = defaultdict(list)
    for r in rows:
        if r["nclicks"] == "4" and r["loc"] == "HEL": d[key(r)].append(r["codatype"] in ("47", "49"))
    print("  " + "; ".join("%s %d of %d" % (k, sum(v), len(v)) for k, v in sorted(d.items())))
