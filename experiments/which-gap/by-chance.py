"""Afterwards, no plan: how often would the pause of another place lie as near to the Greek one as the Japanese does?
Run: python by-chance.py pacific_coda_data.csv DominicaCodas.csv"""
import csv, hashlib, math, statistics as st, sys
from collections import defaultdict

SHA = ("96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
GREECE, JAPAN = 201, 194  # medians in results/elsewhere.txt


def table(i):
    raw = open(sys.argv[i + 1], "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA[i]:
        sys.exit("Another file than the page names")
    return csv.DictReader(raw.decode("utf-8-sig").splitlines())


# Groups: clan, place and type. Calls of four clicks whose last gap is at least 1.3 times each other gap.
by = defaultdict(list)
for r in table(0):
    if r["nclicks"] == "4" and len(r["date"]) > 4 and r["clan_name"] != "#N/A":
        by[r["clan_name"], r["loc"], r["coda_type"]].append(r)
for r in table(1):
    if r["nClicks"] == "4":
        by[r["Clan"], r["Unit"], r["CodaType"]].append(r)
pts = {}
for k, v in by.items():
    g = [[1000 * float(r["ICI%d" % i]) for i in (1, 2, 3)] for r in v]
    g = [x for x in g if min(x) > 0 and x[2] >= 1.3 * max(x[:2])]
    if len(g) >= 10 and not (k[1] == "JPN_Ku" and st.median(x[0] + x[1] for x in g) < 100):
        pts[k] = (st.median(x[0] + x[1] for x in g), st.median(x[2] for x in g), len(g))
near = abs(math.log(JAPAN / GREECE))
p = sorted(b for _, b, _ in pts.values())
print("groups by clan, place and type with ten calls or more, without the close triple off Japan: %d" % len(p))
print("their openings %.0f to %.0f ms, pauses %.0f to %.0f ms, middle %.0f ms" % (min(a for a, _, _ in pts.values()), max(a for a, _, _ in pts.values()), p[0], p[-1], st.median(p)))
for name, lim in (("as near as Japan (%.1f%%)" % (100 * (math.exp(near) - 1)), near), ("within 10%", math.log(1.1)), ("within 20%", math.log(1.2))):
    n = sum(abs(math.log(b / GREECE)) <= lim for b in p)
    print("pause %s of 201 ms: %d of %d" % (name, n, len(p)))
q = sorted((a, b, n, k) for k, (a, b, n) in pts.items())[:6]
print("the six shortest openings: " + "; ".join("%s %s %.0f + %.0f ms (%d)" % (k[0], k[1], a, b, n) for a, b, n, k in q))
