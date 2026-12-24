"""Written after review of #2358: does the result depend on how "a stretch of 20 calls" is counted? Not part of the plan's rule.

Usage: python3 -I stretch.py S02.csv rows | merged | restart [DRAWS]      (needs numpy and pandas)
rows: 20 table rows, as scored. merged: 20 calls after equal neighbours become one. restart: merged, numbered anew after a call without a type.
Each is tried with the first block starting at five places. Calls trade only inside one catalogue sequence.
"""
import sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import score as S

path, mode, draws = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 500
d = pd.read_csv(path, low_memory=False, encoding="utf-8-sig"); d = d[(d.date.astype(str).str.len() == 10) & d.clan_name.notna()].copy()
x = d.coda_number.astype(str); d["k"] = pd.to_numeric(x.str.extract(r"(\d+)$")[0]); d["pre"] = x.str.replace(r"\d+$", "", regex=True); T = []
for nq, ((clan, day, *_), q) in enumerate(d.sort_values("k", kind="stable").groupby(["clan_name", "date", "grpvar", "pre"], dropna=False)):
    runs, last, n = [[]], None, -1
    for i, (k, m) in enumerate(zip(q.coda_type, q.nclicks)):
        if pd.isna(k): runs.append([]); last = None; n = -1 if mode == "restart" else n + 1; continue
        if mode != "rows" and k == last: continue
        n += 1; runs[-1].append((i if mode == "rows" else n, str(k), int(m))); last = k
    for r in runs: T += [dict(t, q=nq) for t in S.triples(r, pd.Timestamp(day), clan)]
for shift in (0, 4, 8, 12, 16):
    def cells(T, near):
        g = defaultdict(list)
        for i, t in enumerate(T): g[t["q"], t["b"], int((t["pos"] + shift) // near)].append(i)
        return [v for v in g.values() if len(v) > 1]
    S.cells = cells; r, null, p, *_ = S.test(T, S.NEAR_N, 30, 1, draws)
    print(f"{mode}, first block {20 - shift} calls: {len(T)} runs, returns {r}, shuffled {null.mean():.0f}, p {p:.3f}", flush=True)
