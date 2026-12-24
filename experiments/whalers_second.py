"""Second program for whalers-plan.md, written with pandas and without importing the first. python experiments/whalers_second.py INPUTS"""
import hashlib
import io
import pathlib
import re
import sys
import zipfile

import numpy as np
import pandas as pd
from scipy.optimize import minimize

want = pathlib.Path(__file__).with_name("whalers.sha256").read_text().split()[0]
path = pathlib.Path(sys.argv[1]) / "W21/si_002.xlsx"
data = path.read_bytes() if path.is_file() else sys.exit("refused, missing file")
if hashlib.sha256(data).hexdigest() != want:
    sys.exit("refused, not the listed version")
print("verified", want, "W21/si_002.xlsx")
z = zipfile.ZipFile(io.BytesIO(data))
shared = [re.sub("<[^>]+>", "", s) for s in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
cell = re.compile(r'<c r="([A-Z]+)(\d+)"([^>]*?)(?:/>|>(?:<f>.*?</f>)?(?:<v>(.*?)</v>)?.*?</c>)', re.S)
book = {}
for col, row, kind, v in cell.findall(z.read("xl/worksheets/sheet1.xml").decode()):
    book.setdefault(col, {})[int(row)] = shared[int(v)] if 't="s"' in kind else v
t = pd.DataFrame(book).sort_index()
t.columns = [str(c) for c in t.iloc[0]]
t = t.iloc[1:].copy()
for c in ("Lat", "Lon", "Day", "Month", "Year", "Jul", "NStruck", "NTried"):
    t[c] = pd.to_numeric(t[c], errors="coerce")
t["v"] = t.VIDYearSSeq.str.extract(r"^(\d+):", expand=False)
per = t.groupby("v").Enc.agg(met=lambda e: (e != "NoEnc").sum(), hit=lambda e: (e == "Strike").sum())
bare = set(per.index[(per.met >= 10) & (per.hit == 0)])
t["s"] = t.NStruck.where(t.Species == "Sperm", 0).fillna(0)
t["sperm"] = t.Species == "Sperm"
key = ["VIDYearSSeq", "Jul"]
d = t.groupby(key, sort=True).agg(n=("s", "size"), s=("s", "sum"), sperm=("sperm", "any"), **{c: (c, "first") for c in ("Lat", "Lon", "Day", "Month", "Year", "Activity", "Source", "v")}).reset_index()
part = d.groupby("VIDYearSSeq").Jul
d = d[(d.Activity == "Unspecified") & ((d.n > 1) | (part.diff() == 1) | (part.diff(-1) == -1))]
print(len(per), "voyages,", len(d), "voyage-days,", len(bare), "sightings-only")
d = d[d.sperm & (d.Lat > 10) & (d.Lat < 50)].reset_index(drop=True)
u = np.radians(d.Lat.to_numpy()), np.radians(-d.Lon.to_numpy())
xyz = np.column_stack([np.cos(u[0]) * np.cos(u[1]), np.cos(u[0]) * np.sin(u[1]), np.sin(u[0])])
far = np.cos(np.radians(1000 / (60 * 1.852)))
jul = d.Jul.to_numpy()
d["lag"] = [(jul[i] - jul[xyz @ xyz[i] > far].min()) / 365.25 for i in range(len(d))]
print(len(d), "sperm days")
d = d[~d.v.isin(bare) & ((d.lag < 2.4) | ((d.lag >= 5) & (d.lag < 26)))].reset_index(drop=True)
d["early"] = (d.lag < 2.4).astype(float)
print(d.groupby("early").v.agg(["size", "nunique"]).to_string())

east, doy = (360 - d.Lon) % 360, (d.Month - 1) * 30.4 + d.Day
Z = np.column_stack([np.ones(len(d)), d.early, d.Lat - 30, (d.Lat - 30) ** 2, east - 190, (east - 190) ** 2, np.sin(2 * np.pi * doy / 365.25), np.cos(2 * np.pi * doy / 365.25), d.Source == "CoML"]).astype(float)
Z[:, 2:6] /= np.array([10, 100, 10, 100])
y = d.s.to_numpy()


def loss(b, w):
    e = np.exp(np.clip(Z @ b, -20, 5))
    return w @ (e - y * (Z @ b)), Z.T @ (w * (e - y))


full = minimize(loss, np.zeros(9), args=(np.ones(len(y)),), jac=True, method="BFGS", options=dict(gtol=1e-6)).x
rng = np.random.default_rng(5)
code, names = pd.factorize(d.v)
draws = []
for _ in range(1500):
    w = np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names))[code].astype(float)
    if w @ d.early > 0:
        draws.append(minimize(loss, full, args=(w,), jac=True, method="BFGS", options=dict(gtol=1e-3)).x[1])
print(f"b {full[1]:+.4f} [{np.quantile(draws, .025):+.3f}, {np.quantile(draws, .975):+.3f}], 1,500 draws")

r = d.groupby(["v", "early"]).s.agg(["sum", "size"]).reset_index()
s, n, e = r["sum"].to_numpy(), r["size"].to_numpy(), r.early.to_numpy() > 0


def ratio(e):
    return np.log((s[e].sum() / n[e].sum()) / (s[~e].sum() / n[~e].sum())) if s[e].sum() else -np.inf


real = ratio(e)
null = np.array([ratio(rng.permutation(e)) for _ in range(20000)])
print(f"raw log ratio {real:+.4f}; whole voyages moved between the arms: p {(1 + (null >= real - 1e-12).sum()) / 20001:.4f} one-sided, {(1 + (np.abs(null) >= abs(real) - 1e-12).sum()) / 20001:.4f} two-sided")
big = r[e & (n >= 10)]
print("rates of early voyages with 10 days or more:", ", ".join(f"{v} {a / b:.2f} ({b})" for v, a, b in zip(big.v, big["sum"], big["size"])))
late = r[(~e) & (n >= 10)]
print(f"late voyages with 10 days or more: {len(late)}, rates {np.quantile(late['sum'] / late['size'], .1):.2f} to {np.quantile(late['sum'] / late['size'], .9):.2f} (10 to 90%), median {np.median(late['sum'] / late['size']):.2f}")
