"""Tides of the water near the recorder, from three months of NOAA's Gulf of Maine model.

    python3 water.py read series.npz          360 files of 5 MB, read and not kept. Writes the current every six minutes
    python3 water.py fit series.npz tides.json

Station 53 of the model (counted from one), 42.309 N 65.928 W, 231 m deep, 5 km from the recorder. Mean of 100 to 200 m below the surface."""
import datetime as dt
import io
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np

BASE = "https://noaa-nos-ofs-pds.s3.amazonaws.com/gomofs/netcdf/"
K = 52
HOURS = dict(M2=12.4206012, N2=12.65834751, S2=12.0, K1=23.93447213, O1=25.81933871)
FROM = (np.datetime64("2020-01-01") - np.datetime64("2016-01-01")) / np.timedelta64(1, "s")    # the model counts from 2016, we from 2020


def one(a):
    import h5py

    day, hour = a
    name = f"{day:%Y/%m/%d}/gomofs.t{hour:02d}z.{day:%Y%m%d}.stations.nowcast.nc"
    for k in range(4):
        try:
            f = h5py.File(io.BytesIO(urllib.request.urlopen(BASE + name, timeout=90).read()))
            break
        except OSError:
            if k == 3:
                raise
            time.sleep(3)
    h, hc, s, c = float(f["h"][K]), float(f["hc"][()]), f["s_rho"][:], f["Cs_r"][:]
    return f["ocean_time"][:], f["u"][:, K], f["v"][:, K], h * (hc * s + h * c) / (hc + h)


if __name__ == "__main__":
    if sys.argv[1] == "read":
        days = [dt.date(2025, 1, 1) + dt.timedelta(i) for i in range(90)]
        with ThreadPoolExecutor(6) as p:
            r = list(p.map(one, [(d, h) for d in days for h in (0, 6, 12, 18)]))
        np.savez(sys.argv[2], t=np.concatenate([x[0] for x in r]), u=np.concatenate([x[1] for x in r]), v=np.concatenate([x[2] for x in r]), z=r[0][3])
    else:
        d = np.load(sys.argv[2])
        _, i = np.unique(d["t"], return_index=True)
        t = (d["t"][i] - FROM) / 3600
        deep = (d["z"] < -100) & (d["z"] > -200)
        thick = np.gradient(d["z"])[deep]
        X = np.column_stack([np.ones(len(t))] + [g(2 * np.pi * t / p) for p in HOURS.values() for g in (np.cos, np.sin)])
        out = {}
        for name in "uv":
            y = d[name][i][:, deep] @ thick / thick.sum()
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            out[name] = dict(steady=b[0], share=1 - np.var(y - X @ b) / np.var(y), **{k: [b[1 + 2 * n], b[2 + 2 * n]] for n, k in enumerate(HOURS)})
        json.dump(out, open(sys.argv[3], "w"), indent=1)
        print(len(t), "moments", t[0], t[-1], "levels", int(deep.sum()))
