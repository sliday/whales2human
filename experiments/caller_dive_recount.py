"""Independent recount of caller_dive.py (written separately: pandas parsing,
rolling trailing median, run-length visits, Newton ridge fit). Reads the same
inputs for every row, recomputes the held-out gain, per-date gains, cluster
bootstrap and the verdict.

    python3 -I experiments/caller_dive_recount.py RETAG.csv S06_DIR
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

DEV = "sw106a sw106b sw114b sw119a sw119b sw061b sw078a sw078b sw078c sw085a sw090a sw090b".split()
HELD = "sw091a sw091b sw097a sw100a sw100b sw103a sw115b sw133a sw134a".split()
FLAG = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485, sw106a=30655,
            sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)
HEB = {"מרץ": "3", "אפר": "4", "אפר׳": "4", "אפריל": "4", "מאי": "5"}

retag, s06 = Path(sys.argv[1]), Path(sys.argv[2])
# Post hoc after review: full checksums for every input (retag and each prh).
HERE = Path(__file__).resolve().parent
HASH = {}
for lst in (HERE / "inputs.sha256", HERE / "w02-later.sha256"):
    for ln in lst.read_text().splitlines():
        if len(ln.split()) == 2:
            HASH[Path(ln.split()[1]).name] = ln.split()[0]
assert hashlib.sha256(retag.read_bytes()).hexdigest() == HASH["retag.csv"], "retag hash"
df = pd.read_csv(retag, low_memory=False).copy()
df["line"] = np.arange(len(df)) + 2
df["n"] = df["nClicks"].astype(float).astype(int)
ici = df[[f"ICI{k}" for k in range(1, 41)]].to_numpy(float)
df["date"] = [None if not isinstance(s, str) else
              "%s-%02d-%02d" % (s.split("-")[2], int(HEB.get(s.split("-")[1], s.split("-")[1])), int(s.split("-")[0]))
              for s in df["Date"]]
date = df.groupby("Tag")["date"].first().to_dict()
on = {}
for tag, s in df.groupby("Tag")["TagOnTime"].first().items():
    on[tag] = sum(int(float(x)) * f for x, f in zip(str(s).split(":"), (3600, 60, 1))) if ":" in str(s) else 0
clicks = [r["TsTo"] + np.concatenate([[0], np.cumsum(ici[i, :max(r["n"] - 1, 0)])]) for i, r in df.iterrows()]
df["foc"] = df["Focal"] == 1


def prh(tag):
    f = [p for p in s06.glob(f"sw1?_{tag[2:]}prh*.mat")]
    assert len(f) == 1, tag
    assert hashlib.sha256(f[0].read_bytes()).hexdigest() == HASH[f[0].name], f[0].name
    m = loadmat(f[0], squeeze_me=True, variable_names=["p", "pitch", "fs"])
    fs = float(m["fs"])
    p = pd.Series(np.where(m["p"] > 2500, np.nan, m["p"]).astype(float))
    if tag in FLAG:
        p = p.iloc[:round(fs * (FLAG[tag] - 30))]
    p.iloc[0] = p.iloc[1]
    isna = p.isna().to_numpy()
    z = p.interpolate(limit_direction="both").rolling(2 * round(0.25 * fs) + 1).median().to_numpy().copy()
    z[isna] = np.nan
    end = len(z)
    if tag not in FLAG:
        deep = np.where(np.nan_to_num(z) > 10)[0]
        end = min(end, deep[-1] + round(60 * fs) + 1)
    shallow = np.zeros(end, bool)
    zz = z[:end]
    shallow[:] = np.where(np.isnan(zz), False, zz <= 10)
    # visit start = first sample of a run of >= 5 s of shallow samples, plus every later start
    L = round(5 * fs)
    run = np.zeros(end + 1, int)
    for i in range(end - 1, -1, -1):
        run[i] = run[i + 1] + 1 if shallow[i] else 0
    vstart = np.where(run[:end] >= L)[0]
    return fs, z, np.asarray(m["pitch"], float), end, shallow, vstart


# exclusions
bad = set()
for tag, g in df.groupby("Tag"):
    idx = list(g.index)
    for i in idx:
        if not df.at[i, "foc"]:
            continue
        for j in idx:
            if i != j and abs(df.at[j, "TsTo"] - df.at[i, "TsTo"]) <= 30:
                if np.abs(np.subtract.outer(clicks[i], clicks[j])).min() <= 0.001:
                    bad.add(i)
                    break
tags = DEV + HELD
for a in tags:
    for b in tags:
        if a < b and date[a] == date[b]:
            A = df[(df.Tag == a) & df.foc]
            B = df[(df.Tag == b) & df.foc]
            for i, r in A.iterrows():
                for j, s in B.iterrows():
                    if r.n == s.n and abs(s.TsTo + on[b] - on[a] - r.TsTo) <= 300 and \
                            np.all(np.abs(ici[i, :4] - ici[j, :4]) <= 0.003):
                        bad.update([i, j])

recs = []
n_elig = n_bad = 0
for tag in tags:
    fs, z, pitch, end, shallow, vstart = prh(tag)
    for i, r in df[(df.Tag == tag) & df.foc & (df.n >= 5)].iterrows():
        f5 = int(np.floor(fs * clicks[i][4]))
        if f5 >= end or not (z[f5] > 10):
            continue
        n_elig += 1
        n_bad += i in bad
        if i in bad or f5 + round(1205 * fs) > end:
            continue
        t = r.TsTo
        a, b, c = round(t * fs), round((t - 6) * fs), round((t - 1) * fs)
        if b < 0 or np.isnan([z[a], z[b], z[c]]).any():
            continue
        vz = (z[c] - z[b]) / 5
        th = np.nanmean(pitch[b:c + 1])
        hs = min(4.0, abs(vz) * abs(np.cos(th)) / max(abs(np.sin(th)), np.sin(np.pi / 9)))
        prev = np.where(shallow[:a + 1])[0]
        last = prev[-1] if len(prev) else 0
        k = np.searchsorted(vstart, f5)
        lo = vstart[k - 1] / fs if k else 0.0
        hi = vstart[k] / fs if k < len(vstart) else end / fs
        away = not np.any((vstart >= f5) & (vstart < f5 + round(1200 * fs)))
        recs.append(dict(tag=tag, date=date[tag], line=r.line, depth=z[a], vz=vz, pitch=th, hs=hs,
                         el=np.log1p((a - last) / fs), mx=np.nanmax(z[last:a + 1]),
                         fast=float(clicks[i][4] - t < 0.5), y=float(away), exc=f"{tag}:{k}",
                         lo=on[tag] + lo, hi=on[tag] + hi))
E = pd.DataFrame(recs)
E["w"] = 1 / E.groupby("exc")["exc"].transform("size")
dev, held = E[E.tag.isin(DEV)], E[E.tag.isin(HELD)]
print(f"scored codas: dev {len(dev)} ({dev.exc.nunique()} excursions), held {len(held)} "
      f"({held.exc.nunique()} excursions); excluded rows {len(bad)} (any row), "
      f"eligible wearer codas {n_elig}, of them excluded {n_bad}")
R = ["depth", "vz", "pitch", "hs", "el", "mx"]


def newton(d, cols):
    X = d[cols].to_numpy(float)
    w = d.w.to_numpy()
    mu = (X * w[:, None]).sum(0) / w.sum()
    sd = np.sqrt(((X - mu) ** 2 * w[:, None]).sum(0) / w.sum())
    sd[sd == 0] = 1
    X = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    y = d.y.to_numpy()
    P = np.eye(X.shape[1])
    P[0, 0] = 0
    b = np.zeros(X.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b))
        gvec = X.T @ (w * (p - y)) + P @ b
        H = X.T @ (X * (w * p * (1 - p))[:, None]) + P
        step = np.linalg.solve(H, gvec)
        b -= step
        if np.abs(step).max() < 1e-10:
            break
    return lambda e: (lambda Z: np.logaddexp(0, Z) - e.y.to_numpy() * Z)(
        np.column_stack([np.ones(len(e)), (e[cols].to_numpy(float) - mu) / sd]) @ b), b


lr_f, br = newton(dev, R)
lf_f, bf = newton(dev, R + ["fast"])
H = held.assign(gain=lr_f(held) - lf_f(held))
ex = H.groupby("exc").agg(gain=("gain", "mean"), date=("date", "first"), tag=("tag", "first"),
                          lo=("lo", "first"), hi=("hi", "first"))
gain = ex.gain.mean()
per = ex.groupby("date").gain.mean()
print(f"fast coefficient {bf[-1]:+.3f}; held-out gain {gain:+.5f}; dates {len(per)}")
print(per.round(5).to_string())
# clusters: overlapping same-date excursions on different tags
keys = list(ex.index)
lab = {k: k for k in keys}
for i, a in enumerate(keys):
    for b in keys[i + 1:]:
        A, B = ex.loc[a], ex.loc[b]
        if A.date == B.date and A.tag != B.tag and A.lo < B.hi and B.lo < A.hi:
            old, new = lab[a], lab[b]
            lab = {k: (new if v == old else v) for k, v in lab.items()}
ex["cl"] = [lab[k] for k in ex.index]
groups = [g.gain.to_numpy() for _, g in ex.groupby("cl")]
rng = np.random.default_rng(12345)
reps = [np.concatenate([groups[j] for j in rng.integers(0, len(groups), len(groups))]).mean()
        for _ in range(4000)]
lo = np.percentile(reps, 2.5)
print(f"clusters {len(groups)}; bootstrap 2.5% {lo:+.5f}, 97.5% {np.percentile(reps, 97.5):+.5f}")
# Post hoc after review: development leave-one-date-out, recomputed here.
dg = []
for d in sorted(dev.date.unique()):
    tr, te = dev[dev.date != d], dev[dev.date == d]
    r_, _ = newton(tr, R)
    f_, _ = newton(tr, R + ["fast"])
    dg.append(te.assign(g=r_(te) - f_(te)).groupby("exc").g.mean().mean())
print(f"dev LODO mean {np.mean(dg):+.5f}, positive {sum(g > 0 for g in dg)}/{len(dg)}")
ok = bf[-1] > 0 and gain > 0 and lo > 0 and (per > 0).sum() > len(per) / 2
print("RECOUNT VERDICT:", "HELD" if ok else "FAILED" if gain <= 0 else "INCONCLUSIVE")
