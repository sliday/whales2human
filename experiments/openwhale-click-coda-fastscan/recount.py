#!/usr/bin/env python3
"""Recount of the click groups in the released OpenWhale table, its split by source, and the detector check on DCLDE 2015 clips.
python3 recount.py TABLE.parquet     writes recount.csv and by_source.csv and prints all tables. Needs pandas and pyarrow.
TABLE: data/openwhale_sperm_social_units_v1.parquet of huggingface.co/datasets/crimeacs/OpenWhale (hash below)."""
import hashlib, sys
from pathlib import Path
import pandas as pd
H = Path(__file__).parent; SHA = "4132598101363351af10e1da84b018145c2268eb9920a034453008a7deb3d610"; KNOWN = ["WhAM_DSWP_S07", "Norway_Arctic_S09"]
p = Path(sys.argv[1]); got = hashlib.sha256(p.read_bytes()).hexdigest(); assert SHA in ("", got), "another version of the table: " + got
d = pd.read_parquet(p); other = ~d.source.isin(KNOWN); g = d.icis_s.map(lambda v: min(v) if v is not None and len(v) else 0)
three = d.n_clicks >= 3; high = three & (d.p_coda_max >= .94); strict = high & (d.p_coda_mean >= .6) & (d.n_clicks <= 12) & (d.dur_s <= 3) & (g >= .03)
rows = [("all units", d.n_clicks > 0), ("single clicks", d.n_clicks == 1), ("pairs", d.n_clicks == 2), ("three clicks or more", three), ("three or more, p_coda_max 0.94 or more", high), ("strict rule", strict)]
t = pd.DataFrame([dict(rows=k, all_recordings=int(m.sum()), other_sources=int((m & other).sum()), files_other_sources=int(d[m & other].file.nunique())) for k, m in rows]); t.to_csv(H / "recount.csv", index=False); print(t.to_string(index=False))
stem = lambda f: str(f).split("/")[-1].replace(".flac", "").replace(".wav", ""); done = {stem(f) for n in ("hawaii-codas-minutes.csv", "adeon-codas-files.csv") for f in pd.read_csv(H.parent / n).file}; d["searched"] = d.file.map(stem).isin(done)
b = d[other].groupby("source").size().rename("click_groups").to_frame(); s = d[other & strict].groupby("source").agg(strict_rule=("file", "size"), files_strict=("file", "nunique"), strict_in_files_already_searched=("searched", "sum")); b = b.join(s).fillna(0).astype(int).reset_index(); b.to_csv(H / "by_source.csv", index=False); print(b.to_string(index=False))
c = pd.read_csv(H / "detector_check.csv"); print(c.groupby("label").agg(clips=("file", "size"), seconds=("dur_s", "sum"), units=("total_units", "sum")))
