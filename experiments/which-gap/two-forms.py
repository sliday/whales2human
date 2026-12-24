"""After the review by @crimeacs in #2681: the eastern average mixes two forms. No plan, counted after the results.
Run: python two-forms.py codas.csv   (uses score.py beside it; score.load compares the SHA-256 and stops at any other file)"""
import math, os, statistics as st, sys
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score

reps = score.load(sys.argv[1])
W, E = (lambda k: k[1:3] == ("BAL", "slow")), (lambda k: k[1:3] == ("HEL", "fast"))
opening = lambda g: 1000 * (g[0] + g[1])
form = lambda g: "close" if opening(g) < 100 else "slow" if opening(g) > 200 else "between"
med = lambda c: " ".join("%.0f" % (1000 * st.median(z)) for z in zip(*c)) + " ms"
three = lambda c: "last gap at least 1.3 times the others in %.0f%%" % (100 * sum(g[2] >= 1.3 * max(g[:2]) for g in c) / len(c))
west = [g for k, v in reps.items() if W(k) for g in v]
east = {k: v for k, v in reps.items() if E(k)}
print("west, all: %d calls, %s; %s" % (len(west), med(west), three(west)))
for f in ("close", "between", "slow"):
    c = [g for v in east.values() for g in v if form(g) == f]
    print("east, %s: %d calls, %s; %s" % (f, len(c), med(c), three(c)))

cnt = {k: Counter(map(form, v)) for k, v in east.items()}
print("eastern recording groups with both forms: %d of %d, with three of each %d" % (
    sum(c["close"] > 0 and c["slow"] > 0 for c in cnt.values()), len(cnt), sum(c["close"] > 2 and c["slow"] > 2 for c in cnt.values())))
fam = defaultdict(list)
for k, v in east.items(): fam[k[3]] += v
both = {u: v for u, v in fam.items() if min(Counter(map(form, v))[f] for f in ("close", "slow")) >= 3}


def step(v):
    a, b = ([st.median(z) for z in zip(*((math.log(g[0] + g[1]), math.log(g[2])) for g in v if form(g) == f))] for f in ("slow", "close"))
    return a[0] - b[0], a[1] - b[1]


for name, sel in (("any slow call", lambda g: True), ("slow calls with the last gap at least 1.3 times the others", lambda g: form(g) == "close" or g[2] >= 1.3 * max(g[:2]))):
    x = {u: [g for g in v if sel(g)] for u, v in fam.items()}
    x = {u: v for u, v in x.items() if min(Counter(map(form, v))[f] for f in ("close", "slow")) >= 3}
    d = [st.mean(z) for z in zip(*map(step, x.values()))]
    print("inside families, %s: %d of %d families; from slow to close the opening %.1f times shorter, the pause %.2f times, R %.2f" % (name, len(x), len(fam), math.exp(d[0]), math.exp(d[1]), d[1] / d[0]))

gw = score.groups(reps, W)
only = lambda f: {k: [g for g in v if form(g) == f] for k, v in east.items()}
for f in ("close", "slow"):
    r = {k: v for k, v in only(f).items() if len(v) >= (5 if f == "close" else 3)}
    score.compare("west against the %s calls of the east alone (%d recording groups)" % (f, len(r)), gw, score.groups(r, lambda k: True))
print("second planned question again, close calls of the east taken out")
r = {**{k: v for k, v in reps.items() if W(k)}, **{k: [g for g in v if form(g) != "close"] for k, v in east.items()}}
score.same_length({k: v for k, v in r.items() if v}, W, E)
