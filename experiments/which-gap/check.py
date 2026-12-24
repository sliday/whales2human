"""Second program for score.py and after.py. Written from plan.md, shares no code with them.
Run: python check.py codas.csv"""
import hashlib
import sys
import numpy as np

if hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
    sys.exit("Another file than the plan names")

with open(sys.argv[1], encoding="utf-8-sig") as f:
    head = f.readline().rstrip("\n").split(",")
    rows = [dict(zip(head, line.rstrip("\n").split(","))) for line in f]
four = [r for r in rows if r["nclicks"] == "4"]
G = np.array([[float(r["ICI1"]), float(r["ICI2"]), float(r["ICI3"])] for r in four])
rep = np.array([int(r["grpvar"]) for r in four]); loc = np.array([r["loc"] for r in four])
dial = np.array([r["dialectname"] for r in four]); typ = np.array([r["codatype"] for r in four])
grp = np.array([("y" + r["year"]) if r["loc"] == "BAL" else (r["socunit"] if r["socunit"] not in ("", "NA") else "r" + r["grpvar"]) for r in four])
F = np.column_stack([np.log(G[:, 0] + G[:, 1]), np.log(G[:, 2])])
last = (G[:, 2] > G[:, 0]) & (G[:, 2] > G[:, 1])


def side(mask):
    ids = [i for i in np.unique(rep[mask]) if (mask & (rep == i)).sum() >= 5]
    med = np.array([np.median(F[mask & (rep == i)], axis=0) for i in ids])
    g = np.array([grp[mask & (rep == i)][0] for i in ids])
    return np.array([med[g == u].mean(axis=0) for u in np.unique(g)]), len(ids), med


W, nw, _ = side(last & (loc == "BAL") & (dial == "slow")); E, ne, _ = side(last & (loc == "HEL") & (dial == "fast"))
d = W.mean(0) - E.mean(0)
rng = np.random.default_rng(7)
a = W[rng.integers(0, len(W), (20000, len(W)))].mean(1) - E[rng.integers(0, len(E), (20000, len(E)))].mean(1)
print("repertoires", nw, ne, "groups", len(W), len(E))
print("opening %.3f, pause %.3f, R %.3f (%.3f to %.3f, other draws)" % (d[0], d[1], d[1] / d[0], *np.quantile(a[:, 1] / a[:, 0], [.025, .975])))
print("smallest dO among draws %.3f" % a[:, 0].min())
_, n, m = side((loc == "BAL") & np.isin(typ, ["41", "43", "46"]))
c = np.cov(m.T); s = c[0, 1] / c[0, 0]
e = (loc == "HEL") & np.isin(typ, ["47", "49"]); o = np.log(np.median(G[e, 0] + G[e, 1]))
print("western rule, three types: %d repertoires, slope %.2f, both sides %.2f" % (n, s, np.sqrt(c[1, 1] / c[0, 0])))
print("pause the rule gives at %.0f ms: %.0f ms, seen in the east %.0f ms" % (1000 * np.exp(o), 1000 * np.exp(m[:, 1].mean() + s * (o - m[:, 0].mean())), 1000 * np.median(G[e, 2])))

# second question: the share of the pause at the same whole length
total, share = G.sum(1), G[:, 2] / G.sum(1)
step = np.floor(np.log(total) / np.log(1.1)).astype(int)
enough = np.array([(last & (rep == r)).sum() >= 5 for r in rep]) & last
w = enough & (loc == "BAL") & (dial == "slow"); e = enough & (loc == "HEL") & (dial == "fast")
num = den = 0; signs = []
for b in np.unique(step[w | e]):
    x, y = ([np.median(share[m & (step == b) & (rep == r)]) for r in np.unique(rep[m & (step == b)])] for m in (w, e))
    if min(len(x), len(y)) >= 3:
        k = min(len(x), len(y)); diff = np.mean(y) - np.mean(x); num += k * diff; den += k; signs.append((round(1000 * 1.1 ** b), diff > 0))
print("same length: east minus west %.3f; larger in the east at %s ms and up, smaller at %s ms and up" % (num / den, [b for b, z in signs if z], [b for b, z in signs if not z]))

# second plan: share of calls of five and six clicks with both first gaps under 50 ms
def shares(place, name):
    d = {}
    for r in rows:
        if r["nclicks"] in ("5", "6") and r["loc"] == place and r["dialectname"] == name:
            f = r["year"] if place == "BAL" else (r["socunit"] if r["socunit"] not in ("", "NA") else "r" + r["grpvar"])
            d.setdefault((f, r["grpvar"]), []).append(max(float(r["ICI1"]), float(r["ICI2"])) < .05)
    d = {k: np.mean(v) for k, v in d.items() if len(v) >= 3}
    return np.array([np.mean([v for k, v in d.items() if k[0] == f]) for f in sorted({k[0] for k in d})])


a, b = shares("BAL", "slow"), shares("HEL", "fast"); z = np.concatenate([a, b])
null = np.array([z[p[len(a):]].mean() - z[p[:len(a)]].mean() for p in (rng.permutation(len(z)) for _ in range(100000))])
print("five and six clicks: west %.1f%%, east %.1f%%, p %.4f" % (100 * a.mean(), 100 * b.mean(), (null >= b.mean() - a.mean() - 1e-12).mean()))

# third plan: the same form in the Pacific table, given as a second file
if len(sys.argv) > 2:
    data = open(sys.argv[2], "rb").read()
    if hashlib.sha256(data).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        sys.exit("Another Pacific file than the plan names")
    lines = data.decode("utf-8-sig").splitlines(); h = lines[0].split(",")
    at = {k: h.index(k) for k in ("clan_name", "loc", "date", "nclicks", "ICI1", "ICI2", "ICI3")}
    hit = {}
    for line in lines[1:]:
        x = line.split(",")
        if x[at["nclicks"]] == "4" and "-" in x[at["date"]]:
            g = [float(x[at[k]]) for k in ("ICI1", "ICI2", "ICI3")]
            if 0 < g[0] < .05 and 0 < g[1] < .05:
                hit.setdefault(x[at["clan_name"]], []).append((x[at["loc"]] + " " + x[at["date"]], *g))
    for k, v in sorted(hit.items()):
        day = {}
        for d, *g in v: day.setdefault(d, []).append(.103 <= round(g[2], 6) <= .246)
        big = [np.mean(q) for q in day.values() if len(q) >= 3]
        print("%s: %d close four-click calls on %d days, median %s ms, same pause %.0f%% over %d days, places %s" % (
            k, len(v), len(day), np.round(1000 * np.median([g for _, *g in v], axis=0)).astype(int), 100 * np.mean(big) if big else -1, len(big), sorted({d.split()[0] for d in day})))
