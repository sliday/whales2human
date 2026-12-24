"""The sea floor from ETOPO 2022, 15 arc-seconds (NOAA NCEI, doi:10.25921/fd45-gt74). How to fetch the box is in plan.md."""
import hashlib

import numpy as np

HASH = "27dfad7627c1a9ec72cd6abd71628fee4282e00a280698710f3bf374d6dc437c"


def load(path):
    """(latitudes, longitudes, depth in metres, positive below the sea surface) of the box, cell centres"""
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == HASH, "not the box of plan.md"
    rows, axis, want = [], {}, None
    for s in open(path):
        if s.startswith("["):
            rows.append([float(x) for x in s.split(",")[1:]])
        elif want:
            axis[want], want = np.array([float(x) for x in s.split(",")]), None
        elif s.startswith(("z.lat[", "z.lon[")):
            want = s[2:5]
    z = -np.array(rows)
    assert z.shape == (len(axis["lat"]), len(axis["lon"])) == (408, 552)
    return axis["lat"], axis["lon"], z


def floor(chart, la, lo):
    """depth of the sea floor at each place, between the four nearest cell centres; NaN outside the box"""
    lat, lon, z = chart
    la, lo = np.asarray(la, float), np.asarray(lo, float)
    i, j = (la - lat[0]) / (lat[1] - lat[0]), (lo - lon[0]) / (lon[1] - lon[0])
    ok = (i >= 0) & (i <= len(lat) - 1) & (j >= 0) & (j <= len(lon) - 1)
    a = np.clip(np.floor(np.where(ok, i, 0)).astype(int), 0, len(lat) - 2)
    b = np.clip(np.floor(np.where(ok, j, 0)).astype(int), 0, len(lon) - 2)
    f, g = np.where(ok, i, 0) - a, np.where(ok, j, 0) - b
    v = z[a, b] * (1 - f) * (1 - g) + z[a + 1, b] * f * (1 - g) + z[a, b + 1] * (1 - f) * g + z[a + 1, b + 1] * f * g
    return np.where(ok, v, np.nan)
