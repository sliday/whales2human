"""Rebuild the table of calls from the public OpenWhale unit table and compare it with the committed one; write groups.csv.

Usage: python3 -I build.py openwhale_sperm_social_units_v1.parquet      (needs numpy, pandas and pyarrow)
Table: https://huggingface.co/datasets/crimeacs/OpenWhale/blob/cfc5325b743395508837df63c88cd2dbcd860a23/data/openwhale_sperm_social_units_v1.parquet
"""
import hashlib
import sys
from pathlib import Path
import numpy as np
import pandas as pd

SHA = "4132598101363351af10e1da84b018145c2268eb9920a034453008a7deb3d610"
HERE = Path(__file__).resolve().parent
assert hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() == SHA, "different table version"
d = pd.read_parquet(sys.argv[1])
d = d[d.openwhale_public_eligible & (d.unit_kind == "coda_3plus") & d.n_clicks.between(5, 10)]
d = d.assign(gaps=[np.asarray(v, float) for v in d.icis_ms]); d = d[[v.min() >= 35 for v in d.gaps]]


def tilt(v):
    x = np.arange(len(v)) - (len(v) - 1) / 2
    return v - v.mean() - x * (x @ (v - v.mean())) / (x @ x)


q = d.assign(mean_ici_ms=[v.mean() for v in d.gaps], detrended_sd_ms=[np.sqrt((tilt(v) ** 2).sum() / max(len(v) - 2, 1)) for v in d.gaps], max_min_ratio=[v.max() / v.min() for v in d.gaps])
q = q[(q.max_min_ratio <= 1.45) & (q.detrended_sd_ms > .05)]
old = pd.read_csv(HERE / "openwhale_5_10_even_candidates.csv").set_index("uid"); new = q.set_index("uid")
assert set(old.index) == set(new.index); new = new.loc[old.index]
for c in ("mean_ici_ms", "detrended_sd_ms", "max_min_ratio"): assert np.abs(new[c] - old[c]).max() < 1e-3, c
print("calls:", len(new), "rows rebuilt, all equal")

sys.path.insert(0, str(HERE.parent / "weber"))
from score import Group      # T-1427's own error of a call: shape of the group and a steady tilt removed

rows = []
for rule in ("T-1427", "no outlier rule"):
    for (sea, src, file, n), g in d.groupby(["ocean", "source", "file", "n_clicks"]):
        x = np.stack(list(g.gaps))
        if rule == "T-1427": x = x[(np.abs(x / np.median(x, 0) - 1) <= .5).all(1)]
        if len(x) < 5 or x.mean(0).max() >= 1.3 * x.mean(0).min(): continue
        q = Group(sea, "none", file, x); rows.append((rule, sea, src, file, n, len(x), round(q.gap, 3), round(float(np.sqrt(q.square.mean())), 3)))
pd.DataFrame(rows, columns=["rule", "ocean", "source", "file", "n_clicks", "n_calls", "mean_gap_ms", "rms_err_ms"]).to_csv(HERE / "groups.csv", index=False)
print("groups.csv:", len(rows), "rows written")
