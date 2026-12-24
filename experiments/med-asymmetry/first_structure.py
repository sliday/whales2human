"""Structure only: repertoires, clusters and every count the plan expects. No coda type is split by region."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first_lib import *
d, h = load(); print("sha ok", h); expect("rows", len(d), 5291)
print({c: d[c].value_counts().to_dict() for c in ("loc", "codacontam")}, "dialectname values", sorted(set(d.dialectname)))
print("codatype blanks/min/max", d.codatype.min(), d.codatype.max(), "codamax", d.codamax.dtype, d.codamax.isna().sum())
reps, e, w, strings, C = structure(d)
expect("HEL reps", len(e), 42); expect("BAL reps", len(w), 26)
print("strings, well sampled:", strings)
allstr = sorted(set(d[d["loc"] == "HEL"].socunit)); print("strings, whole file not in well sampled:", sorted(set(allstr) - set(strings)))
expect("n strings", len(strings), 17); expect("n names", len({x for s in strings for x in names_of(s)}), 15)
sz = lambda c: sorted(by_order(C[c]).values(), reverse=True)
expect("east primary", sz("primary"), [14, 6, 6, 3, 3, 3, 2, 2, 1, 1, 1])
# would links seen only in small repertoires change anything?
for m in ((), ("Zak", "Zante", "Zakpylos", "Pylos")):
    x, y = components(strings, m), components(allstr, m)
    part = lambda q: {frozenset(a for a in x if q[a] == q[b]) for b in x}
    print("links from all strings give same clusters:", part(x) == part(y))
ch = chain(w, 30); expect("west 30-day in date order", [by_order(ch)[k] for k in sorted(by_order(ch))], [3, 3, 1, 1, 1, 2, 2, 2, 2, 2, 3, 1, 2, 1])
expect("rule a", sz("rule_a"), [6, 6, 6, 3, 3, 3, 3, 3, 2, 2, 2, 1, 1, 1])
for k, v in (("east_year", 7), ("west_year", 12), ("west7", 20)):
    expect(k, len(set(C[k].values())), v); print("   sizes", sz(k))
print("unit strings with >1 date:", [(r["g"], r["dates"]) for r in reps if len(r["dates"]) > 1])
expect("BAL >=50", sum(r["n"] >= 50 for r in w), 18); expect("HEL >=50", sum(r["n"] >= 50 for r in e), 22)
ja = lambda r: set(r["months"]) <= {7, 8}
expect("BAL Jul-Aug", sum(map(ja, w)), 19); expect("HEL Jul-Aug", sum(map(ja, e)), 42)
print("dialectname constant within repertoire:", all(x.dialectname.nunique() == 1 for _, x in d[d.grpvar.isin([r["g"] for r in reps])].groupby("grpvar")))
print("STEP 1 PASSED")
