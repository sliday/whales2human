"""Primary test and checks 1-8. Results to first-results.json; finished blocks are skipped on rerun."""
import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first_lib import *
t0 = time.time()
d, h = load(); reps, e, w, strings, C = structure(d)
gate = json.load(open(OUT + "first-gate.json"))
if abs(gate["HEL"] - 15) > 2 or abs(gate["BAL"] - 2) > 2:
    raise Stop("STOP: gate")
R = json.load(open(OUT + "first-results.json")) if os.path.exists(OUT + "first-results.json") else {}
rows = {r["g"]: d[d.grpvar == r["g"]] for r in reps}; info = {r["g"]: r for r in reps}
E = [r["g"] for r in e]; W = [r["g"] for r in w]; P, W30 = C["primary"], C["west30"]
dia = {g: rows[g].dialectname.iloc[0] for g in rows}
if any(rows[g].dialectname.nunique() != 1 for g in rows):
    raise Stop("STOP: dialectname varies inside a repertoire")

def foreign(west=WEST_ID, east=EAST_ID, strict=False):
    o = {}
    for g, x in rows.items():
        m = x.codatype.isin(west if info[g]["loc"] == "HEL" else east)
        if strict:
            m &= (x.codacontam == "clean") & (x.codamax >= 0.80)
        o[g] = int(m.sum())
    return o
KF = foreign(); Y = {g: int(v > 0) for g, v in KF.items()}

def run(y, keep=None, el=P, wl=W30, method=exact_dp, **kw):
    keep = set(rows) if keep is None else set(keep)
    a = shares({g: y[g] for g in E if g in keep}, el); b = shares({g: y[g] for g in W if g in keep}, wl)
    r = method([mean_exact(v) for v in a.values()], [mean_exact(v) for v in b.values()], **kw)
    r.update(east_reps=sum(map(len, a.values())), west_reps=sum(map(len, b.values())), east_clusters=len(a), west_clusters=len(b),
             east_pos=sum(v > 0 for x in a.values() for v in x), west_pos=sum(v > 0 for x in b.values() for v in x),
             east_mean=float(sum(map(mean_exact, a.values())) / len(a)), west_mean=float(sum(map(mean_exact, b.values())) / len(b)))
    return r

def do(key, f):
    if key not in R:
        R[key] = f(); save("first-results.json", R)
    r = R[key]; print(f"{key:20s} E {r['east_reps']}/{r['east_clusters']} W {r['west_reps']}/{r['west_clusters']} pos {r['east_pos']},{r['west_pos']} D={r['D']:+.6f} n={r['count']}/{r['total']} p={r['p']:.6f} {r['cls']}  [{time.time()-t0:.0f}s]")

do("primary", lambda: run(Y))
# bootstrap (section 6 step 5)
se = np.array([float(mean_exact(v)) for v in shares({g: Y[g] for g in E}, P).values()])
sw = np.array([float(mean_exact(v)) for v in shares({g: Y[g] for g in W}, W30).values()])
rng = np.random.default_rng(20261223); b = np.empty(20000)
for i in range(20000):
    ie = rng.integers(0, 11, size=11); iw = rng.integers(0, 14, size=14)
    b[i] = se[ie].mean() - sw[iw].mean()
b.sort(); R["boot"] = dict(lo=float(b[500]), hi=float(b[19499])); print("boot", R["boot"])
# 1
for side, G, L in (("east", E, P), ("west", W, W30)):
    for k in sorted(set(L.values())):
        do(f"c1.drop.{side}.{k}", lambda: run(Y, [g for g in rows if not (g in G and L[g] == k)]))
for yr in sorted({info[g]["year"] for g in E}):
    do(f"c1.dropyear.{yr}", lambda: run(Y, [g for g in rows if not (g in E and info[g]["year"] == yr)]))
# 2
do("c2a", lambda: run(Y, [g for g in rows if dia[g] != ("slow" if g in E else "fast")]))
print("  dropped", {s: [g for g in G if dia[g] == s] for s, G in (("slow", E), ("fast", W))}, "NA:", [g for g in rows if dia[g] == "NA"])
do("c2b", lambda: run({g: int(4 * KF[g] >= info[g]["n"]) for g in rows}))
# 3
ks = foreign(strict=True); do("c3", lambda: run({g: int(ks[g] > 0) for g in rows}))
print("  repertoires with no confident coda at all:", [g for g, x in rows.items() if not ((x.codacontam == "clean") & (x.codamax >= .8)).any()])
# 4
for n, a, z in (("a", {33, 41}, {47, 49, 82}), ("b", {41}, {82}), ("c", {33, 41, 43}, {47, 82}), ("d", {42, 43, 46}, {32, 44, 47, 49, 54, 62, 71, 82})):
    ky = foreign(a, z); do("c4" + n, lambda: run({g: int(v > 0) for g, v in ky.items()}))
# 5
ex = dict(method=listing, extra=(1e-12, 1e-7))
do("c5a", lambda: run({g: q_hyper(info[g]["n"], KF[g], 25) for g in rows}, **ex))
big = [g for g in rows if info[g]["n"] >= 50]
do("c5b", lambda: run({g: q_hyper(info[g]["n"], KF[g], 50) for g in big}, big, **ex))
expect("c5b clusters/total", [R["c5b"][k] for k in ("east_clusters", "west_clusters", "total")], [8, 12, 125970])
do("c5c", lambda: run(Y, [g for g in rows if set(info[g]["months"]) <= {7, 8}]))
expect("c5c clusters", [R["c5c"][k] for k in ("east_clusters", "west_clusters")], [11, 11])
# 6
do("c6", lambda: run({g: F(KF[g], info[g]["n"]) for g in rows}, **ex))
print("  other tolerances", {k: (R[k]["count"], R[k]["other_tol"]) for k in ("c5a", "c5b", "c6")})
# 7
alone = {g: g for g in rows}
do("c7.rule_a", lambda: run(Y, el=C["rule_a"])); do("c7.east_year", lambda: run(Y, el=C["east_year"]))
do("c7.west_year", lambda: run(Y, wl=C["west_year"])); do("c7.west_7day", lambda: run(Y, wl=C["west7"]))
do("c7.west_alone", lambda: run(Y, wl=alone)); do("c7.alone", lambda: run(Y, el=alone, wl=alone))
K = sum(Y.values()); a0 = sum(Y[g] for g in E); D0 = abs(F(a0, 42) - F(K - a0, 26))
ph = F(sum(math.comb(K, j) * math.comb(68 - K, 42 - j) for j in range(K + 1) if abs(F(j, 42) - F(K - j, 26)) >= D0), math.comb(68, 42))
R["c7.alone"]["p_hyper"] = float(ph); print("  hypergeometric p", float(ph)); assert abs(float(ph) - R["c7.alone"]["p"]) < 1e-12
# 8
pe = [(sum(v), len(v)) for v in shares({g: Y[g] for g in E}, P).values()]; pw = [(sum(v), len(v)) for v in shares({g: Y[g] for g in W}, W30).values()]
def c8():
    r = weighted_dp(pe, pw); r.update({k: R["primary"][k] for k in ("east_reps", "west_reps", "east_clusters", "west_clusters", "east_pos", "west_pos")}); return r
do("c8", c8)
save("first-results.json", R)
# tables
cl = lambda m, g, s: f"{s}.{m[g]}" if g in m else ""
with open(OUT + "clusters.tsv", "w", encoding="utf-8", newline="\n") as f:
    f.write("grpvar\tloc\tdate\tn_rows\tsocunit\tcluster_primary\tcluster_rule_a\tcluster_west_year\tcluster_west_7day\tcluster_east_year\ty\tn_foreign_identity\n")
    for g in sorted(rows):
        r = info[g]
        f.write("\t".join(map(str, [g, r["loc"], ",".join(map(str, r["dates"])), r["n"], r["unit"], cl(P, g, "east") or cl(W30, g, "west"),
            cl(C["rule_a"], g, "east"), cl(C["west_year"], g, "west"), cl(C["west7"], g, "west"), cl(C["east_year"], g, "east"), Y[g], KF[g]])) + "\n")
with open(OUT + "cluster_table.tsv", "w", encoding="utf-8", newline="\n") as f:
    f.write("cluster\tregion\tunits_or_dates\trepertoires\tpositive\tshare\n")
    for s, G, L in (("east", E, P), ("west", W, W30)):
        for k in sorted(set(L.values())):
            m = [g for g in G if L[g] == k]
            t = "+".join(sorted({x for g in m for x in names_of(info[g]["unit"])})) if s == "east" else f"{min(info[g]['first'] for g in m)} to {max(info[g]['last'] for g in m)}"
            p = sum(Y[g] for g in m); f.write(f"{s}.{k}\t{s}\t{t}\t{len(m)}\t{p}\t{p/len(m):.6f}\n")
with open(OUT + "first-compare.tsv", "w", encoding="utf-8", newline="\n") as f:
    o = lambda k, v: f.write(f"{k}\t{v:.12f}\n" if isinstance(v, float) else f"{k}\t{v}\n")
    o("sha256", h); o("n_rows", len(d))
    for g in sorted(rows):
        o(f"rep.{g}.n", info[g]["n"]); o(f"rep.{g}.y", Y[g])
    for s, L in (("east", P), ("west", W30)):
        for k in sorted(set(L.values())):
            o(f"cluster.{s}.{k}", " ".join(str(g) for g in sorted(L) if L[g] == k))
    o("gate.HEL.pos", gate["HEL"]); o("gate.BAL.pos", gate["BAL"])
    for key, r in R.items():
        if key == "boot":
            o("boot.lo", r["lo"]); o("boot.hi", r["hi"]); continue
        for q in ("D", "p") if key == "c7.alone" else ("D", "count", "total", "p"):
            o(f"{key}.{q}", r[q])
        if key not in ("primary", "c4b", "c5a", "c7.alone", "c7.rule_a") and not key.startswith("c1.drop."):
            for q in ("east_reps", "west_reps", "east_clusters", "west_clusters"):
                o(f"{key}.{q}", r[q])
with open(OUT + "checks.tsv", "w", encoding="utf-8", newline="\n") as f:
    c = ("east_reps", "east_clusters", "west_reps", "west_clusters", "east_pos", "west_pos")
    f.write("key\t" + "\t".join(c) + "\tD\tcount\ttotal\tp\n")
    for key, r in R.items():
        if key != "boot":
            f.write("\t".join([key] + [str(r[q]) for q in c] + [f"{r['D']:.12f}", str(r["count"]), str(r["total"]), f"{r['p']:.12f}"]) + "\n")
print("DONE", round(time.time() - t0), "s")
