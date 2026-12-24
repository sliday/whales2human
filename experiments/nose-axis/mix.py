"""May the new pitch and heading stand beside the published roll? How far the body turns in 2 seconds, by the angles and by the tag itself.

mix.py S06          prints mix.txt

A and M of the tag give this turn without any frame of the whale: a fixed turn between tag and whale does not change it. Three angles
that describe one body give the same. Counted once a second, deeper than 20 m, where put_right() moves the pitch by more than 5 degrees.
Needs NumPy and SciPy. A few seconds.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frame import put_right  # noqa: E402


def body(d):
    """The axes of the body from the three angles. The files count the heading the other way round."""
    p, r, h = (np.ravel(d[k]).astype(float) for k in ("pitch", "roll", "head"))
    cp, sp, cr, sr, ch, sh = np.cos(p), np.sin(p), np.cos(r), np.sin(r), np.cos(h), -np.sin(h)
    x = np.stack([cp * ch, cp * sh, -sp], -1)
    y = np.stack([sr * sp * ch - cr * sh, sr * sp * sh + cr * ch, sr * cp], -1)
    return np.stack([x, y, np.cross(x, y)], 1)


def tag(d):
    """The axes of the world in the frame of the tag, from gravity and the compass."""
    z = d["A"] / np.linalg.norm(d["A"], axis=1)[:, None]
    m = d["M"] - (d["M"] * z).sum(1)[:, None] * z
    x = m / np.linalg.norm(m, axis=1)[:, None]
    return np.stack([x, np.cross(z, x), z], 2)


def turned(R, k, n):
    """Degrees from sample k to sample k + n."""
    return np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", R[k], R[k + n]) - 1) / 2, -1, 1)))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print("Turn of the body in 2 seconds. Median miss against the tag itself, degrees")
    print("tag        seconds  turn by the tag  published angles  new pitch and heading, old roll  whole=True")
    rows = []
    for f in sorted(Path(sys.argv[1]).glob("sw*prh*.mat")):
        d, name = loadmat(f), f.name[:9]
        if name == "sw16_115b":                                    # has no repair
            continue
        n = round(2 * float(np.ravel(d["fs"])[0]))
        new, whole = put_right(d, name), put_right(d, name, whole=True)
        moved = np.abs(np.angle(np.exp(1j * np.ravel(new["pitch"] - d["pitch"])))) > np.radians(5)
        k = np.flatnonzero((np.ravel(d["p"])[:-n] > 20) & moved[:-n])[::n // 2]
        if not len(k):
            continue
        true = turned(tag(d), k, n)
        miss = [np.nanmedian(np.abs(turned(body(x), k, n) - true)) for x in (d, new, whole)]
        rows.append(miss)
        print(f"{name}  {len(k):7d}  {np.nanmedian(true):15.2f}  {miss[0]:16.2f}  {miss[1]:31.2f}  {miss[2]:10.2f}")
    print(f"the middle of {len(rows)} tags{'':13s}  {np.median([r[0] for r in rows]):16.2f}  {np.median([r[1] for r in rows]):31.2f}  {np.median([r[2] for r in rows]):10.2f}")
