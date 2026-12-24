"""Counts behind checks 3 and 4, one line per positive repertoire. The table of all checks is checks.tsv."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first_lib import *
d, h = load(); T = pd.read_csv(OUT + "clusters.tsv", sep="\t", keep_default_na=False)
for r in T[T.y == 1].itertuples():
    x = d[(d.grpvar == r.grpvar) & d.codatype.isin(WEST_ID if r.loc == "HEL" else EAST_ID)]
    c = x[(x.codacontam == "clean") & (x.codamax >= .8)]
    print(r.grpvar, r.loc, r.socunit, r.cluster_primary, f"{r.n_foreign_identity}/{r.n_rows}", x.codatype.value_counts().to_dict(), "confident", c.codatype.value_counts().to_dict())
f = d[(d["loc"] == "HEL")].groupby("grpvar").dialectname.first(); print("slow HEL", f[f == "slow"].index.tolist(), "slow in BAL?", d[d["loc"] == "BAL"].groupby("grpvar").dialectname.first().value_counts().to_dict())
