"""Looked at after the score of score.py. Not planned, so it decides nothing.
Run: python after.py codas.csv pacific_coda_data.csv DominicaCodas.csv IDcallR_SpermWhaleCodas.csv"""
import csv, hashlib, math, random, statistics as st, sys
from collections import defaultdict

SHA = (
    "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4",
)
MAIN, EAST = ("41", "43", "46"), ("47", "49")


def table(path):
    if hashlib.sha256(open(path, "rb").read()).hexdigest() not in SHA:
        sys.exit("Not the file used here: " + path)
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


def gaps(r, n):
    return [float(r["ICI%d" % i]) for i in range(1, n)]


def fit(p):
    """Slope of the pause on the opening in logs: plain, and with error on both sides (reduced major axis)."""
    x, y = zip(*p); mx, my = st.mean(x), st.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in p); sxx = sum((a - mx) ** 2 for a in x); syy = sum((b - my) ** 2 for b in y)
    return sxy / sxx, math.copysign(math.sqrt(syy / sxx), sxy), sxy / math.sqrt(sxx * syy)


med = [r for r in table(sys.argv[1]) if r["nclicks"] == "4"]
print("1. Does a western whale that calls faster shorten the pause as much as the opening?")
for name, keep in (("types 41, 43, 46 (three and one)", lambda r: r["codatype"] in MAIN), ("all with the last gap longest", lambda r: float(r["ICI3"]) > max(gaps(r, 3)))):
    by = defaultdict(list)
    for r in med:
        if r["loc"] == "BAL" and keep(r):
            g = gaps(r, 4); by[r["grpvar"], r["year"]].append((math.log(g[0] + g[1]), math.log(g[2])))
    by = {k: v for k, v in by.items() if len(v) >= 5}
    m = {k: tuple(st.median(c) for c in zip(*v)) for k, v in by.items()}
    years = defaultdict(list)
    for k in m: years[k[1]].append(k)
    rng, B = random.Random(20261224), []
    for _ in range(4000):
        B.append(fit([m[k] for y in rng.choices(list(years), k=len(years)) for k in years[y]])[:2])
    q = lambda i: tuple(sorted(b[i] for b in B)[j] for j in (100, 3899))
    f = fit(list(m.values()))
    inside = [(a - m[k][0], b - m[k][1]) for k, v in by.items() for a, b in v]
    w = fit(inside)
    print("  %s: %d repertoires, %d calls, openings of repertoires %.0f to %.0f ms" % (name, len(m), len(inside), *(1000 * math.exp(z([a for a, _ in m.values()])) for z in (min, max))))
    print("    between repertoires: slope %.2f (%.2f to %.2f), with error on both sides %.2f (%.2f to %.2f), r %.2f" % (f[0], *q(0), f[1], *q(1), f[2]))
    print("    inside repertoires: slope %.2f, with error on both sides %.2f, r %.2f" % w)

    e = [r for r in med if r["loc"] == "HEL" and r["codatype"] in EAST]
    lo = math.log(st.median(sum(gaps(r, 3)) for r in e)); cx, cy = (st.mean(c) for c in zip(*m.values()))
    say = lambda s: 1000 * math.exp(cy + s * (lo - cx))
    print("    at the eastern opening of %.0f ms this rule gives a pause of %.0f ms (%.0f to %.0f by the four ends of the bands); the east has %.0f ms" % (
        1000 * math.exp(lo), say(f[0]), min(map(say, q(0) + q(1))), max(map(say, q(0) + q(1))), 1000 * st.median(float(r["ICI3"]) for r in e)))

print("2. Calls of four clicks by the length of the opening (first to third click)")
for name, loc in (("west", "BAL"), ("east", "HEL")):
    o = [sum(gaps(r, 3)) for r in med if r["loc"] == loc]
    print("  %s: %d calls, under 100 ms %.1f%%, 100 to 200 ms %.1f%%, over 200 ms %.1f%%" % (name, len(o), *(100 * sum(a <= x < b for x in o) / len(o) for a, b in ((0, .1), (.1, .2), (.2, 9)))))
tr = [r for r in med if r["loc"] == "HEL" and r["codatype"] in EAST]
print("  eastern types 47 and 49: %d calls, %d repertoires, %d named units, median gaps %.0f %.0f %.0f ms" % (len(tr), len({r["grpvar"] for r in tr}),
      len({r["socunit"] for r in tr} - {"", "NA"}), *(1000 * st.median(c) for c in zip(*(gaps(r, 4) for r in tr)))))
q = lambda x, p: sorted(x)[int(p * len(x))]
o = [sum(gaps(r, 3)) for r in tr]; p = [float(r["ICI3"]) for r in tr]
print("  middle 80%%: opening %.0f to %.0f ms, pause %.0f to %.0f ms" % tuple(1000 * q(x, a) for x in (o, p) for a in (.1, .9)))
print("  calls whose two first gaps differ by less than a quarter: %.0f%%" % (100 * sum(abs(math.log(r[0] / r[1])) < math.log(1.25) for r in (gaps(r, 3) for r in tr)) / len(tr)))

units = defaultdict(list)
for r in med:
    if r["loc"] == "HEL" and r["socunit"] not in ("", "NA"): units[r["socunit"]].append(r["codatype"] in EAST)
print("  share of these types among the four-click calls of each named unit: " + ", ".join("%s %d of %d" % (u, sum(v), len(v)) for u, v in sorted(units.items())))

print("3. Is there such a close triple elsewhere? Calls of four or more clicks with the first two gaps both under 50 ms")
def close(rows, n, key):
    tot, hit = defaultdict(int), defaultdict(int)
    for r in rows:
        try: k = int(float(r[n])); g = gaps(r, k) if 4 <= k <= 10 else None
        except (ValueError, KeyError): continue
        if g and min(g) > 0:
            tot[key(r)] += 1; hit[key(r)] += g[0] < .05 and g[1] < .05
    print("  " + "; ".join("%s %d of %d" % (k, hit[k], tot[k]) for k in sorted(tot)))
close(table(sys.argv[1]), "nclicks", lambda r: r["loc"])
close(table(sys.argv[2]), "nclicks", lambda r: r["clan_name"])
close(table(sys.argv[3]), "nClicks", lambda r: r["Clan"])
close(table(sys.argv[4]), "nclicks", lambda r: r["recloc"])
