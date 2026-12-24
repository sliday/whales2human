"""The published turn from tag to whale in S06 as a broken line in three angles: where are its corners?

corners.py S06      writes corners.csv, checks it against the files, and lists the dives in which the turn moves
Needs NumPy and SciPy. Ten seconds.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from axis import mend, parts  # noqa: E402
from slide import basis  # noqa: E402


def angles(C):
    """Pitch, roll and heading of the tag on the whale, in degrees."""
    return np.degrees(np.stack([np.arcsin(np.clip(-C[:, 2, 0], -1, 1)), np.arctan2(C[:, 2, 1], C[:, 2, 2]), np.arctan2(C[:, 1, 0], C[:, 0, 0])], -1))


def matrix(e):
    p, r, h = np.radians(np.atleast_2d(e)).T
    cp, sp, cr, sr, ch, sh = np.cos(p), np.sin(p), np.cos(r), np.sin(r), np.cos(h), np.sin(h)
    return np.array([[ch * cp, ch * sp * sr - sh * cr, ch * sp * cr + sh * sr],
                     [sh * cp, sh * sp * sr + ch * cr, sh * sp * cr - ch * sr], [-sp, cp * sr, cp * cr]]).transpose(2, 0, 1)


def apart(C, D):
    return np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", C, D) - 1) / 2, -1, 1)))


def study(path):
    d = loadmat(path, variable_names=["p", "fs", "A", "M", "Aw", "Mw"])
    fs, tag = float(d["fs"].item()), Path(path).name[:9]
    A, M, Aw, Mw = (d[k].astype(float)[::int(fs)] for k in ("A", "M", "Aw", "Mw"))
    t = np.arange(len(A)) * int(fs) / fs
    C = np.einsum("nij,nkj->nik", basis(Aw, Mw), basis(A, M))
    ok = np.isfinite(C).all(axis=(1, 2)) & (np.linalg.norm(np.cross(A, M), axis=1) > 0.02 * np.linalg.norm(A, axis=1) * np.linalg.norm(M, axis=1))
    t, C = t[ok], C[ok]
    e = np.degrees(np.unwrap(np.radians(angles(C)), axis=0))
    v = np.diff(e, axis=0) / np.diff(t)[:, None]
    same = np.abs(np.diff(v, axis=0)).max(axis=1) < 1e-6
    edge = np.flatnonzero(np.diff(np.r_[False, same, False].astype(int))).reshape(-1, 2)
    lines = [(t[a], e[a], v[a:b + 1].mean(axis=0), t[b + 1]) for a, b in edge if b - a >= 10]
    points = [(t[0], e[0])]
    for (t0, e0, v0, end), (t1, e1, v1, _) in zip(lines, lines[1:]):
        if np.abs(v0 - v1).max() < 1e-7 and np.abs(e0 + v0 * (t1 - t0) - e1).max() < 1e-3:
            continue
        j = np.abs(v0 - v1).argmax()                 # two lines meet where the angle that bends most agrees
        x = t0 + (e1[j] - e0[j] - v1[j] * (t1 - t0)) / (v0[j] - v1[j]) if np.abs(v0 - v1).max() > 1e-7 else (end + t1) / 2
        x = min(max(x, end - 2), t1 + 2)
        points.append((x, e0 + v0 * (x - t0)))
        if np.abs(points[-1][1] - (e1 + v1 * (x - t1))).max() > 0.05:   # a sudden change
            points.append((x, e1 + v1 * (x - t1)))
    t0, e0, v0, _ = lines[-1]
    points.append((t[-1], e0 + v0 * (t[-1] - t0)))
    T, E = np.array([x for x, _ in points]), np.array([y for _, y in points])
    if np.abs(E - E[0]).max() < 0.05:
        T, E = T[[0, -1]], E[[0, -1]]
    line = np.stack([np.interp(t, T, E[:, i]) for i in range(3)], -1)
    miss = apart(matrix(line), C)
    p, out = mend(d["p"], fs), []
    ends = np.array([x / fs for part in parts(p, fs, tag) for x in part])
    for a, b in parts(p, fs, tag):
        k = (t >= a / fs) & (t < b / fs)
        if k.any():
            D = C[k]
            out.append((tag, round(a / fs), round(b / fs), float(apart(D, np.repeat(D[:1], len(D), 0)).max()), float(apart(D[:1], D[-1:])[0])))
    inner = T[1:-1] if len(T) > 2 else np.zeros(0)
    return tag, np.c_[T, E], float(np.percentile(miss, 99.9)), float(miss.max()), [float(np.abs(ends - x).min()) for x in inner], out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    with ProcessPoolExecutor(3) as pool:
        done = list(pool.map(study, sorted(Path(sys.argv[1]).glob("sw*prh*.mat"))))
    with open(HERE / "corners.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("tag time_s pitch roll heading".split())
        for tag, rows, *_ in done:
            w.writerows((tag, f"{x[0]:.1f}", *(f"{y:.3f}" for y in x[1:])) for x in rows)
    print("tag        corners  broken line misses the file by at most   corners to the nearest end of a dive, seconds")
    for tag, rows, most, worst, near, _ in done:
        print(f"{tag} {max(0, len(rows) - 2):8d}  {worst:.4f} degrees{'':26s}" + (f"middle {np.median(near):.0f}, within 30 s {sum(x <= 30 for x in near)} of {len(near)}" if near else "one turn for the whole record"))
    change = [d for d in done if len(d[1]) > 2]
    drift = [d for d in change if max(x[3] for x in d[5]) >= 5]        # moves within a dive, not only between dives
    out = [x for d in drift for x in d[5]]
    print(f"\n{len(change)} files whose turn changes. Only between dives: " + ", ".join(f"{d[0]}, at most {max(x[3] for x in d[5]):.1f} degrees in its {len(d[5])} dives" for d in change if d not in drift))
    near = [x for d in drift for x in d[4]]
    print(f"{len(drift)} files in which it moves within dives, {len(out)} dives, {sum(x <= 30 for x in near)} of {len(near)} corners within 30 s of the start or the end of a dive. The turn moves within the dive by " +
          ", ".join(f"{q} degrees or more in {sum(x[3] >= q for x in out)}" for q in (5, 10, 20, 30, 90)))
    print("by 20 or more:", "; ".join(f"{x[0]} {x[1]}-{x[2]} s {x[3]:.0f}" for x in out if x[3] >= 20))
