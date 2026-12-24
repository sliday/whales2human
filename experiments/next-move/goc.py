"""Depth of the whales of Irvine et al. 2019, doi:10.5441/001/1.rj857167. DIR holds accessory.csv.zip."""
import hashlib
import os
import zipfile

import numpy as np
import pandas as pd

HASH = "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"


def load(d):
    """whale -> (seconds UTC, depth in m), once a second; keeps a copy as depth.npz"""
    c, z = os.path.join(d, "depth.npz"), os.path.join(d, "accessory.csv.zip")
    with open(z, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == HASH, "another version of the archive"
    if not os.path.exists(c):
        z = zipfile.ZipFile(z)
        n = [x for x in z.namelist() if x.endswith("accessory.csv") and "MACOSX" not in x][0]
        w, t, v = "individual-local-identifier", "timestamp", "bar:barometric-depth"
        out = {}
        for q in pd.read_csv(z.open(n), usecols=[w, t, v], dtype={w: str, t: str}, chunksize=2_000_000):
            s = pd.to_datetime(q[t], format="%Y-%m-%d %H:%M:%S.%f").to_numpy().astype("datetime64[ms]").astype("int64") / 1000
            for k, i in q.groupby(w).indices.items():
                out.setdefault(k, []).append((s[i], -q[v].to_numpy(float)[i]))
        np.savez(c, **{f"{k}_{j}": np.concatenate([x[m] for x in v]) for k, v in out.items() for m, j in enumerate("tz")})
    f = np.load(c)
    return {k[:-2]: (f[k], f[k[:-2] + "_z"]) for k in f.files if k.endswith("_t")}


def dives(t, z, surface=10.0, deep=200.0, bottom=.8):
    """whole dives below `deep`: start, end, hunting depth (median of depths below `bottom` of the greatest)"""
    e = np.flatnonzero(np.diff(np.r_[0, (z >= surface).astype(int), 0]))
    return np.array([(t[a], t[b - 1] + 1, np.median(z[a:b][z[a:b] >= bottom * z[a:b].max()]))
                     for a, b in zip(e[::2], e[1::2]) if a > 60 and b < len(z) and z[a:b].max() >= deep])
