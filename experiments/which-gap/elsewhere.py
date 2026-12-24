"""Do whales of other oceans make the eastern form: a close triple, about 200 ms, one click? Plan: plan-3.md
Run: python elsewhere.py codas.csv pacific_coda_data.csv DominicaCodas.csv"""
import csv, hashlib, statistics as st, sys
from collections import Counter, defaultdict

SHA = ("67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")


def table(i):
    raw = open(sys.argv[i + 1], "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA[i]:
        sys.exit("Another file than the plan names: " + sys.argv[i + 1])
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


calls = []  # clan, day, three gaps in ms, type
for r in table(0):
    if r["nclicks"] == "4" and r["loc"] == "HEL":
        calls.append(("Greece", r["date"], r, r["codatype"]))
for r in table(1):
    if r["nclicks"] == "4" and len(r["date"]) > 4:
        calls.append(("Pacific " + r["clan_name"].replace("#N/A", "no name"), r["date"] + r["loc"], r, r["coda_type"]))
for r in table(2):
    if r["nClicks"] == "4":
        calls.append(("Dominica " + r["Clan"], r["Date"], r, r["CodaType"]))
calls = [(c, d, [1000 * float(r["ICI%d" % i]) for i in (1, 2, 3)], t) for c, d, r, t in calls]


def run(limit, full):
    by, total = defaultdict(list), Counter(c for c, *_ in calls)
    for c, d, g, t in calls:
        if 0 < min(g) and g[0] < limit and g[1] < limit:
            by[c].append((d, g, t))
    good = 0
    for c in sorted(total):
        v = by[c]; days = defaultdict(list)
        for d, g, _ in v: days[d].append(103 <= g[2] <= 246)
        big = [st.mean(x) for x in days.values() if len(x) >= 3]
        counts = len(v) >= 20 and len(big) >= 3
        if counts and c != "Greece": good += st.mean(big) >= .5
        if full or counts:
            print("  %-16s %4d of %4d four-click calls, %d days" % (c, len(v), total[c], len(days)), end="")
            if v: print("; median gaps %s ms" % " ".join("%.0f" % st.median(z) for z in zip(*(g for _, g, _ in v))), end="")
            if big: print("; pause 103 to 246 ms in %.0f%% (mean of %d days), %d of %d calls" % (100 * st.mean(big), len(big), sum(map(sum, days.values())), len(v)), end="")
            print("" if counts else "  [too few]")
            if full and counts:
                q = sorted(g[2] for _, g, _ in v)
                print("      third gap, tenths: " + " ".join("%.0f" % q[int(k * (len(q) - 1) / 10)] for k in range(11)) + "; types " + ", ".join("%s %d" % x for x in Counter(t for *_, t in v).most_common(4)))
    print("  clans outside the Mediterranean with 50% or more:", good)


for limit in (50, 40, 60):
    print("both first gaps under %d ms%s" % (limit, "" if limit == 50 else ", no vote")); run(limit, limit == 50)

print("\nAfterwards, no vote: calls that open with two gaps under 50 ms, by number of clicks, median gaps in ms")
greek, ri = defaultdict(list), defaultdict(list)
where = Counter(); all_ri = defaultdict(set)
for r in table(0):
    if r["loc"] == "HEL": greek[int(r["nclicks"])].append(r)
for r in table(1):
    if r["clan_name"] == "RI" and len(r["date"]) > 4:
        ri[int(r["nclicks"])].append(r); all_ri[r["loc"], r["year"]].add(r["date"])
for n in range(4, 9):
    for name, src in (("Greece", greek), ("RI", ri)):
        g = [[1000 * float(r["ICI%d" % i]) for i in range(1, n)] for r in src[n]]
        c = [(x, r) for x, r in zip(g, src[n]) if 0 < min(x) and x[0] < 50 and x[1] < 50]
        if name == "RI": where.update((r["loc"], r["year"], "%d clicks" % n if n == 4 else "longer") for _, r in c)
        if c:
            print("  %d clicks %-6s %3d of %3d calls, %2d days: %s" % (n, name, len(c), len(g), len({r["date"] for _, r in c}), " ".join("%.0f" % st.median(z) for z in zip(*(x for x, _ in c)))))
print("  RI days in the table: " + ", ".join("%s %s %d" % (*k, len(v)) for k, v in sorted(all_ri.items())))
print("  RI calls that open so: " + ", ".join("%s %s %s %d" % (*k, v) for k, v in sorted(where.items())))
print("  RI calls of four clicks by place, close opening of all: " + ", ".join("%s %d of %d" % (
    p, sum(0 < float(r["ICI1"]) < .05 and 0 < float(r["ICI2"]) < .05 for r in ri[4] if r["loc"] == p), sum(r["loc"] == p for r in ri[4])) for p in sorted({r["loc"] for r in ri[4]})))
