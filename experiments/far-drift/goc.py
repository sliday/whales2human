"""Hunts and distances of the Gulf of California whales (Irvine et al. 2019, doi:10.5441/001/1.rj857167). Definitions in plan.md."""
import csv
import hashlib
import io
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HASH = {"accessory.csv.zip": "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c",
        "gps.csv": "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"}
MARCH = "4400837", "4405841", "4405843", "4405963"
APRIL = "4400829", "4405883", "4405910", "4405922"
WHALES = MARCH + APRIL
LOCAL = -7 * 3600  # Gulf of California, UTC-7
utc = lambda *a: datetime(*a, tzinfo=timezone.utc).timestamp()
FROM = {w: utc(2007, 3, 27, 21, 50) if w in MARCH else utc(2007, 4, 3) for w in WHALES}


def seconds(s):
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()


def check(folder):
    for name, want in HASH.items():
        with open(folder / name, "rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == want, name


def depths(folder):
    """whale -> (UTC seconds, depth). Kept as depths.npz beside the archive."""
    kept = folder / "depths.npz"
    if not kept.exists():
        rows, day = {w: ([], []) for w in WHALES}, {}
        with zipfile.ZipFile(folder / "accessory.csv.zip") as z:
            name = next(n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n)
            r = csv.reader(io.TextIOWrapper(z.open(name), "utf8"))
            head = next(r)
            w, t, v = (head.index(k) for k in ("individual-local-identifier", "timestamp", "bar:barometric-depth"))
            for row in r:
                if row[w] in rows and row[v]:
                    s = row[t]
                    if s[:10] not in day:
                        day[s[:10]] = seconds(s[:10])
                    rows[row[w]][0].append(day[s[:10]] + int(s[11:13]) * 3600 + int(s[14:16]) * 60 + float(s[17:]))
                    rows[row[w]][1].append(-float(row[v]))
        np.savez(kept, **{k + e: np.array(x) for k, v in rows.items() for e, x in zip("tz", v)})
    f = np.load(kept)
    return {w: (f[w + "t"], f[w + "z"]) for w in WHALES}


def hunts(t, z, deep=200., bottom=.8, least=600.):
    """[start, end, hunting depth]: first to last second below `deep` in one dive, median of the depths below `bottom` of its greatest"""
    e = np.flatnonzero(np.diff(np.r_[0, (z >= 10).astype(int), 0]))
    out = []
    for a, b in zip(e[::2], e[1::2]):
        d = z[a:b]
        if a > 60 and b < len(z) and d.max() >= deep:
            k = np.flatnonzero(d >= deep)
            if t[a + k[-1]] - t[a + k[0]] >= least:
                out.append((t[a + k[0]], t[a + k[-1]], np.median(d[d >= bottom * d.max()])))
    return np.array(out).reshape(-1, 3)


def fixes(folder):
    P = {w: [] for w in WHALES}
    for r in csv.DictReader(open(folder / "gps.csv", newline="")):
        if r["individual-local-identifier"] in P and r["location-lat"] and r["location-long"]:
            P[r["individual-local-identifier"]].append((seconds(r["timestamp"]), float(r["location-lat"]), float(r["location-long"])))
    return {w: np.array(sorted(p)) for w, p in P.items()}


def km(p, q, t, gap=4 * 3600):
    """distance at t from fixes at most four hours apart, NaN without them"""
    at = []
    for x in (p, q):
        j = np.searchsorted(x[:, 0], t)
        if j == 0 or j == len(x) or x[j, 0] - x[j - 1, 0] > gap:
            return np.nan
        at.append([np.interp(t, x[:, 0], x[:, k]) for k in (1, 2)])
    (a, b), (c, d) = at
    return float(np.hypot((a - c) * 111.2, (b - d) * 111.2 * np.cos(np.radians(a))))


def whole(folder):
    """hunts by (whale, local date) and fixes"""
    folder = Path(folder)
    check(folder)
    H = {}
    for w, (t, z) in depths(folder).items():
        h = hunts(t, z)
        h = h[h[:, 0] >= FROM[w]]
        day = ((h[:, :2].mean(1) + LOCAL) // 86400).astype(int)
        for d in np.unique(day):
            H[w, int(d)] = h[day == d]
    return H, fixes(folder)
