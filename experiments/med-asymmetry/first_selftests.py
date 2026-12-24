"""Self-tests: naive listings with itertools (whole numbers), independent of the DP and of listing()."""
import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first_lib import *
d, h = load(); reps, e, w, strings, C = structure(d); R = json.load(open(OUT + "first-results.json"))
T = pd.read_csv(OUT + "clusters.tsv", sep="\t", keep_default_na=False)
def naive(t, col):
    """sum of whole-number shares over itertools.combinations"""
    g = t.groupby(["loc", col]).y.agg(["sum", "count"]); L = math.lcm(*map(int, g["count"]))
    ev = [int(a) * (L // int(b)) for a, b in g.loc["HEL"].values]; wv = [int(a) * (L // int(b)) for a, b in g.loc["BAL"].values]
    v = ev + wv; m, r = len(ev), len(wv); S = sum(v); obs = abs(r * sum(ev) - m * sum(wv)); c = n = 0
    for x in itertools.combinations(v, m):
        n += 1; s = sum(x)
        c += abs(r * s - m * (S - s)) >= obs
    return c, n
def cmp(name, t, col="cluster_primary"):
    t0 = time.time(); c, n = naive(t, col); ok = (c, n) == (R[name]["count"], R[name]["total"])
    print(f"{'PASS' if ok else 'FAIL'} {name}: listing {c}/{n}, program {R[name]['count']}/{R[name]['total']} ({time.time()-t0:.0f}s)")
    if not ok: raise Stop("self-test failed")
cmp("primary", T)
year = T.date.str[:4].astype(int); mon = T.date.str[5:7].astype(int)
for yr in sorted(set(year[T["loc"] == "HEL"])):
    cmp(f"c1.dropyear.{yr}", T[~((T["loc"] == "HEL") & (year == yr))])
cmp("c5c", T[mon.isin([7, 8])])
T["mix"] = np.where(T["loc"] == "HEL", T.cluster_east_year, T.cluster_primary); cmp("c7.east_year", T, "mix")
dia = d.groupby("grpvar").dialectname.first(); dn = T.grpvar.map(dia)
cmp("c2a", T[~(((T["loc"] == "HEL") & (dn == "slow")) | ((T["loc"] == "BAL") & (dn == "fast")))])
# check 8, naive
g = T.groupby(["loc", "cluster_primary"]).y.agg(["sum", "count"]); cl = [(int(a), int(b)) for L in ("HEL", "BAL") for a, b in g.loc[L].values]
K, N = sum(a for a, _ in cl), 68; c = n = 0; ne = 42; ke = sum(a for a, _ in cl[:11]); on, od = abs(ke * N - K * ne), ne * (N - ne)
for x in itertools.combinations(range(25), 11):
    a = b = 0
    for i in x: a += cl[i][0]; b += cl[i][1]
    n += 1; c += abs(a * N - K * b) * od >= on * b * (N - b)
print("PASS" if (c, n) == (R["c8"]["count"], R["c8"]["total"]) else "FAIL", "c8", c, n)
# hypergeometric q: product formula (independent) and direct simulation
rng = np.random.default_rng(1); pos = T[T.n_foreign_identity > 0].sort_values("n_foreign_identity")
for i in (0, len(pos) // 2, len(pos) - 3):
    r = pos.iloc[i]; nn, k = int(r.n_rows), int(r.n_foreign_identity); q = float(q_hyper(nn, k, 25)); z = 1.0
    for j in range(25): z *= max(nn - k - j, 0) / (nn - j)
    a = np.arange(nn) < k; S = 40000; sim = np.mean([rng.choice(a, 25, replace=False).any() for _ in range(S)])
    se = max(math.sqrt(q * (1 - q) / S), 1e-9)
    print("PASS" if abs(1 - z - q) < 1e-12 and abs(sim - q) <= 4 * se + 1e-9 else "FAIL", f"q grpvar {r.grpvar} n={nn} k={k}: exact {q:.6f} product {1-z:.6f} simulated {sim:.6f} (se {se:.6f})")
