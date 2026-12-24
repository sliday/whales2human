#!/usr/bin/env python3
"""Ship index and sound levels, minute by minute, from the source files. Needs numpy, pandas and scipy.
build.py AIS_YYYY_MM_DD.zip MARS-YYYYMMDDT000000Z-2kHz.wav     prints the rank correlations and the difference from minute_validation_2d.csv."""
import csv, io, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from scipy import signal
from scipy.stats import spearmanr
LAT, LON, KN = 36.7128, -122.1868, 1943.844   # MARS recorder; 1 km/s in knots
z, w = sys.argv[1:]; day = Path(z).stem.replace("AIS_", "").replace("_", ""); assert day in Path(w).name
# ship tracks: a box around the recorder, columns by name
q = []
with zipfile.ZipFile(z) as f:
    for c in pd.read_csv(f.open(next(n for n in f.namelist() if n.lower().endswith(".csv"))), usecols=["MMSI", "BaseDateTime", "LAT", "LON", "SOG", "Length"], chunksize=1_000_000): q.append(c[(c.LAT > LAT - 1.35) & (c.LAT < LAT + 1.35) & (c.LON > LON - 1.7) & (c.LON < LON + 1.7)])
q = pd.concat(q); q["t"] = (pd.to_datetime(q.BaseDateTime) - pd.Timestamp(day)).dt.total_seconds(); q["x"] = (q.LON - LON) * 111.32 * np.cos(np.radians(LAT)); q["y"] = (q.LAT - LAT) * 111.2
T = np.arange(1440) * 60.0; power = np.zeros(1440); ships = unknown = 0
for _, g in q.sort_values("t").groupby("MMSI"):
    g = g.drop_duplicates("t"); t, x, y, v = (g[k].to_numpy(float) for k in ("t", "x", "y", "SOG"))
    for _ in range(3):   # drop a single position that jumps away and back at more than 50 knots
        if len(t) < 3: break
        j = np.hypot(np.diff(x), np.diff(y)) / np.maximum(np.diff(t), 1) * KN > 50; k = ~np.r_[False, j[:-1] & j[1:], False]
        if k.all(): break
        t, x, y, v = t[k], x[k], y[k], v[k]
    if len(t) < 3 or np.hypot(x, y).min() > 60: continue
    s = np.clip(np.hypot(np.diff(x), np.diff(y)) / np.maximum(np.diff(t), 1) * KN, 0, 45); bad = ~np.isfinite(v) | (v < 0) | (v >= 55)
    v = np.where(bad, np.r_[s[0], (s[:-1] + s[1:]) / 2, s[-1]], v)   # speed missing (102.3) or impossible: from the positions
    i = np.searchsorted(t, T).clip(1, len(t) - 1); ok = (T >= t[0] - 60) & (T <= t[-1] + 60) & (t[i] - t[i - 1] < 1800)   # no ship where two reports are 30 minutes or more apart
    if not ok.any(): continue
    L = g.Length.dropna(); L = float(L.iloc[0]) if len(L) else 0.0; ships += 1; unknown += L == 0
    r = np.round([np.interp(T, t, a) for a in (x, y, v)], 2); db = 60 * np.log10(np.maximum(r[2], .5) / 12) + 20 * np.log10(max(round(L), 12) / 90) - 20 * np.log10(np.maximum(np.hypot(r[0], r[1]), .9)); power += np.where(ok, 10 ** (db / 10), 0)
index = 10 * np.log10(power + 1e-6)
# sound: 24-bit samples at 2,000 a second
raw = Path(w).read_bytes(); p = 12
while raw[p:p + 4] != b"data": n = int.from_bytes(raw[p + 4:p + 8], "little"); p += 8 + n + n % 2
a = np.frombuffer(raw, np.uint8, offset=p + 8); a = a[: len(a) // 3 * 3].reshape(-1, 3); s = np.zeros((len(a), 4), np.uint8); s[:, 1:] = a; s = (s.view("<i4")[:, 0] / 2 ** 31).astype(np.float32); lo, hi = [], []
for m in range(1440):
    y = s[m * 120000:(m + 1) * 120000]; f, d = signal.welch(y - y.mean(), 2000, nperseg=2000); d = 10 * np.log10(d + 1e-20); lo.append(d[(f >= 40) & (f < 100)].mean()); hi.append(d[(f >= 100) & (f < 500)].mean())
c = [r for r in csv.DictReader(open(Path(__file__).parent / "minute_validation_2d.csv")) if r["day"] == day]; col = lambda k: np.array([float(r[k]) for r in c])
print(day, "ships", ships, "without a length", int(unknown)); print("rank correlation, rebuilt: 40-100 Hz %.3f, 100-500 Hz %.3f" % (spearmanr(index, lo)[0], spearmanr(index, hi)[0]))
e = np.abs(index - col("ais_db")); print("index: minutes off the committed table by more than 0.01 dB:", int((e > .01).sum()), "largest %.2f dB" % e.max())
for k, v in (("b_40_100_db", lo), ("b_100_500_db", hi)): o = col(k) - np.array(v); print(k, "committed minus rebuilt: %.3f dB; minutes off that by more than 0.1 dB: %d, largest %.1f dB" % (np.median(o), (np.abs(o - np.median(o)) > .1).sum(), np.abs(o - np.median(o)).max()))
