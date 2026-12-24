"""ADDED AFTER THE SCORE. None of this was planned; it describes the result and changes no label.
usage: after.py INPUT.csv OUTPUT_FOLDER      writes after.tsv (part, item, field, value)
Tests use the primary design of plan.md section 6 (11 + 14 clusters, exact p). Quartiles: numpy, linear interpolation."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first_lib import *
d, h = load(); reps, e, w, strings, C = structure(d)
clean, sure = d.codacontam == "clean", d.codamax >= 0.80
info = {r["g"]: r for r in reps}; T = []
put = lambda part, item, **kw: T.extend((part, item, k, v) for k, v in kw.items())
own = lambda g: WEST_ID if info[g]["loc"] == "HEL" else EAST_ID
print("Added after the score"); print("=====================")

def positives(mask, west=WEST_ID, east=EAST_ID):
    """g -> 1 if the repertoire holds a foreign identity coda among the rows allowed by mask"""
    ct = {g: d.codatype[(d.grpvar == g) & mask] for g in info}
    return {g: int(ct[g].isin(west if info[g]["loc"] == "HEL" else east).any()) for g in info}

def primary(y):
    s = [[mean_exact(v) for v in shares({r["g"]: y[r["g"]] for r in side}, C[k]).values()] for side, k in ((e, "primary"), (w, "west30"))]
    return dict(east_positive=sum(y[r["g"]] for r in e), west_positive=sum(y[r["g"]] for r in w), **exact_dp(*s))

def alone(y):
    """All 68 repertoires alone, hypergeometric, two-sided: the last part of check 7."""
    a, K = sum(y[r["g"]] for r in e), sum(y.values()); dd = lambda j: abs(F(j, 42) - F(K - j, 26))
    p = F(sum(math.comb(K, j) * math.comb(68 - K, 42 - j) for j in range(K + 1) if dd(j) >= dd(a)), math.comb(68, 42))
    return dict(east_positive=a, west_positive=K - a, p=float(p))

every = clean | True
r = primary(positives(every)); assert (r["count"], r["total"]) == (373320, 4457400), "primary test not reproduced"

print("\na. The 17 positive repertoires: their foreign identity codas")
print(f"{'rep':>4} {'region':6} {'unit':12} {'rows':>4} {'foreign codas by type':22} {'contam':>6} {'>=.80':>5} {'both':>4}")
for g, y in positives(every).items():
    if not y:
        continue
    m = (d.grpvar == g) & d.codatype.isin(own(g)); x = d[m]
    by = " ".join(f"{t}:{n}" for t, n in sorted(x.codatype.value_counts().items()))
    o = dict(region=REG[info[g]["loc"]], unit=info[g]["unit"], rows=info[g]["n"], foreign=len(x), foreign_by_type=by,
             contam=int((x.codacontam == "contam").sum()), codamax_ge_080=int((m & sure).sum()), clean_and_ge_080=int((m & sure & clean).sum()))
    put("a", f"rep.{g}", **o)
    print(f"{g:>4} {o['region']:6} {o['unit'] or '-':12} {o['rows']:>4} {by:22} {o['contam']:>6} {o['codamax_ge_080']:>5} {o['clean_and_ge_080']:>4}")

# eastern repertoires whose foreign identity codas are all of type 43, pooled
only = [r["g"] for r in e if set(d.codatype[(d.grpvar == r["g"]) & d.codatype.isin(WEST_ID)]) == {43}]
m = d.grpvar.isin(only) & (d.codatype == 43); x = d[m]
o = dict(repertoires=len(only), codas=len(x), contam=int((m & ~clean).sum()), codamax_ge_080=int((m & sure).sum()),
         clean_and_ge_080=int((m & sure & clean).sum()))
for c in ("duration", "codamax"):
    o[f"{c}_median"] = f"{x[c].median():.3f}"
o.update({"duration_below_0.462": int((x.duration < 0.462).sum()), "duration_below_0.532": int((x.duration < 0.532).sum())})
put("a", "type43_alone.pooled", **o)
print(f"\n   Pooled: the {len(x)} type 43 codas of the {len(only)} eastern repertoires that are positive through type 43 alone")
print(f"   contam {o['contam']}, codamax >= 0.80 {o['codamax_ge_080']}, both clean and >= 0.80 {o['clean_and_ge_080']}")
print(f"   median duration {o['duration_median']} s, median codamax {o['codamax_median']}")
print(f"   duration below 0.462 s (centroid of type 46, Table S2 of the paper): {o['duration_below_0.462']}")
print(f"   duration below 0.532 s (halfway between types 46 and 43, 0.462 and 0.603 s): {o['duration_below_0.532']}")

print("\nb. Types 43, 41 and 47 over all 5,291 codas, by region")
print("   (groups of fewer than 10 codas: counts only)")
print(f"{'type':>4} {'region':6} {'codas':>5} {'contam':>7}   codamax quartiles      duration quartiles, s")
for t in (43, 41, 47):
    for loc in ("HEL", "BAL"):
        x = d[(d.codatype == t) & (d["loc"] == loc)]; o = dict(codas=len(x)); q = {}
        if len(x) < 10:
            o["contam"] = int((x.codacontam == "contam").sum())
        else:
            o["share_contam"] = f"{(x.codacontam == 'contam').mean():.4f}"
            for c in ("codamax", "duration"):
                q[c] = [f"{v:.3f}" for v in np.percentile(x[c], [25, 50, 75])]
                o.update({f"{c}_q{i}": v for i, v in enumerate(q[c], 1)})
        put("b", f"type{t}.{REG[loc]}", **o)
        print(f"{t:>4} {REG[loc]:6} {len(x):>5} " + (f"{o['share_contam']:>7}   {' '.join(q['codamax'])}      {' '.join(q['duration'])}" if len(x) >= 10 else f"{o['contam']:>3} of {len(x)}"))

def show(part, item, text, r):
    put(part, item, east_positive=r["east_positive"], west_positive=r["west_positive"],
        **({"D": f"{r['D']:.12f}", "count": r["count"], "total": r["total"]} if "D" in r else {}), p=f"{r['p']:.12f}")
    print(f"{text:44} {r['east_positive']:>2} of 42, {r['west_positive']} of 26" +
          (f"  D = {r['D']:+.6f}  {r['count']:,} of {r['total']:,}" if "D" in r else "") + f"  p = {r['p']:.6f}")

print("\nc. The two halves of check 3, and the codamax limit alone (primary design)")
show("c", "primary", "every coda counts (the primary test)", primary(positives(every)))
show("c", "clean_only", "(i) clean codas only, any codamax", primary(positives(clean)))
show("c", "codamax_ge_0.80", "(ii) codamax >= 0.80 only, any flag", primary(positives(sure)))
show("c", "both", "both halves (check 3)", primary(positives(clean & sure)))
for lim in (0.50, 0.60, 0.70, 0.80, 0.90):
    show("c", f"sweep.{lim:.2f}", f"(iii) codamax >= {lim:.2f}, any flag", primary(positives(d.codamax >= lim)))

print("\nd. Every repertoire alone (the count the paper implies), hypergeometric two-sided p")
W2 = WEST_ID - {43}
show("d", "as_published", "every coda counts", alone(positives(every)))
show("d", "without_43", "without type 43", alone(positives(every, west=W2)))
show("d", "confident", "clean and codamax >= 0.80 only", alone(positives(clean & sure)))
show("d", "without_43_confident", "both: without type 43, confident only", alone(positives(clean & sure, west=W2)))
with open(OUT + "after.tsv", "w", encoding="utf-8", newline="\n") as f:
    f.write("part\titem\tfield\tvalue\n" + "".join("\t".join(map(str, r)) + "\n" for r in T))
