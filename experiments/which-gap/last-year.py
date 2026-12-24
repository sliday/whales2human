"""Afterwards, no plan: on how many days and recordings does the low share of 2019 rest?
Run: python last-year.py codas.csv"""
import csv, hashlib, statistics as st, sys
from collections import Counter, defaultdict

raw = open(sys.argv[1], "rb").read()
if hashlib.sha256(raw).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
    sys.exit("Another file than the page names")
rows = [r for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()) if r["loc"] == "HEL"]
g = lambda r: [1000 * float(r["ICI%d" % i]) for i in range(1, int(r["nclicks"]))]
close = lambda r: r["nclicks"] == "4" and r["codatype"] in ("47", "49")
print("days in the east: unit, repertoire, dialect, files, calls by number of clicks, fast form of four-click calls")
d = defaultdict(list)
for r in rows:
    if r["year"] == "2019" or r["socunit"] == "Zante":
        y, m, a = r["year"], int(r["month"]), int(r["day"]); d["%s-%02d-%02d" % (y, m, a), r["socunit"] or "no unit", r["grpvar"], r["dialectname"]].append(r)
for k, v in sorted(d.items()):
    n = [r for r in v if r["nclicks"] == "4"]
    print("  %s %s, rep %s, %s, %d files: %s; %d of %d" % (*k, len({r["file"] for r in v}), dict(sorted(Counter(int(r["nclicks"]) for r in v).items())), sum(map(close, n)), len(n)))
for y in ("2008", "2019"):
    print("other four-click calls, Zante and 2019: " if y == "2019" else "other four-click calls, Zante 2008: ", end="")
    o = [g(r) for r in rows if r["year"] == y and r["nclicks"] == "4" and not close(r) and (y == "2019" or r["socunit"] == "Zante")]
    print(len(o), " ".join("%.0f" % st.median(z) for z in zip(*o)), "ms")
print("share of the fast form by day, all eastern days with five four-click calls or more")
t = defaultdict(list)
for r in rows:
    if r["nclicks"] == "4": t["%s-%02d-%02d" % (r["year"], int(r["month"]), int(r["day"]))].append(close(r))
print("  " + " ".join("%s:%.2f" % (k, st.mean(v)) for k, v in sorted(t.items()) if len(v) >= 5))
print("Zante 2019, four-click calls by recording: " + "; ".join("no. %d %s" % (i, dict(x[1])) for i, x in enumerate(sorted(
    (f, Counter(r["codatype"] for r in rows if r["file"] == f and r["nclicks"] == "4")) for f in {r["file"] for r in rows if r["socunit"] == "Zante" and r["year"] == "2019" and r["nclicks"] == "4"}), 1)))
