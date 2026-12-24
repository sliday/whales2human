"""Write the corrected S06 files for tools/rerun.py: corrected.py S06 OUT. One folder in OUT per correction, only the changed files in it.

  compass   the three compass records of #1613, magnetometer taken as wrong, by repair() of ../compass-repair/repair.py (@abarsegov)
  faults    the sensor faults of #1927 taken out of the depth, by the rule of ../fault-audit/mended.py (@sergey-nechaev, #2032)
  nothing   every file that one of the two changes, saved again as it is. No program may print anything else on it

The files keep the number types of the published ones: four programs read a file without scipy and check the type.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat, savemat
from scipy.ndimage import median_filter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "compass-repair"))
import repair


def faults(p, fs):
    """First and last sample of every fault. Copied from ../fault-audit/mended.py."""
    missing = ~np.isfinite(p)
    q = np.where(missing, 0, p)
    out = missing | (q < -5) | (q > 2000)
    out |= np.abs(q - median_filter(q, int(5 * fs) | 1, mode="reflect")) > 5
    k = round(fs)
    fast = np.flatnonzero(np.abs(q[k:] - q[:-k]) > 10)
    cover = np.zeros(len(p) + 1, int)
    np.add.at(cover, fast, 1)
    np.add.at(cover, fast + k + 1, -1)
    i = np.flatnonzero(out | (np.cumsum(cover)[:-1] > 0))
    if not len(i):
        return []
    cut = np.flatnonzero(np.diff(i) >= 10 * fs)
    return list(zip(i[np.r_[0, cut + 1]].tolist(), i[np.r_[cut, len(i) - 1]].tolist()))


def mend(p, fs):
    """A straight line in place of each fault, one second wider on both sides. Copied from the same file."""
    p, good, wide = p.astype(float).copy(), np.ones(len(p), bool), round(fs)
    for a, b in faults(p, fs):
        good[max(0, a - wide):b + wide + 1] = False
    i = np.arange(len(p))
    p[~good] = np.interp(i[~good], i[good], p[good])
    return p


def main(source, out):
    changed = set()
    for f in sorted(Path(source).glob("sw*prh*.mat")):
        d = {k: v for k, v in loadmat(f, mat_dtype=True).items() if not k.startswith("__")}
        new = {}
        if f.name[:9] in repair.BROKEN:
            m = {k: v.copy() for k, v in d.items()}
            repair.repair(m, "mag")
            new["compass"] = {**d, **{k: np.reshape(m[k], d[k].shape) for k in ("M", "Mw", "head")}}     # as in ../compass-audit/repaired.py
        p = mend(d["p"].ravel(), float(d["fs"].ravel()[0])).reshape(d["p"].shape)
        if not np.array_equal(p, d["p"]):
            new["faults"] = {**d, "p": p}
        if new:
            new["nothing"] = d
        for name, v in new.items():
            to = Path(out) / name / "S06" / f.name
            to.parent.mkdir(parents=True, exist_ok=True)
            savemat(to, v, do_compression=True)
            assert all(np.array_equal(loadmat(to)[k], v[k], equal_nan=True) and loadmat(to)[k].dtype == d[k].dtype for k in d), f
            print(name, f.name, "changed:", " ".join(k for k in d if not np.array_equal(d[k], v[k], equal_nan=True)) or "nothing")


main(*sys.argv[1:3])
