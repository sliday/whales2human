"""A second program for one question: is the nose fixed on the tag, or does it move over the tag as the files say?

second.py S06     prints the answer dive by dive and in all. Needs NumPy and SciPy. Under a minute.

It shares no code with axis.py and slide.py and has no halves, no readable dives and no list of corners. In each dive the
speed of ascent is explained twice by gravity and a constant, with four free numbers each time:
  on the tag    gravity in the frame of the tag (A): right if the tag sat still
  in the file   gravity in the published frame of the whale (Aw): right if the tag slid as the file says
The smaller mean miss wins. The control plants a slide in the 16 files with one turn: there the frame that knows of it must win.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

SEC = 5                                 # length of a block, s


def miss(g, u):
    """Mean absolute miss in m/s of the best line, by least absolute deviations (reweighted least squares)."""
    X, w = np.column_stack([g, np.ones(len(g))]), np.ones(len(g))
    for _ in range(60):
        b = np.linalg.lstsq(X * w[:, None], u * w, rcond=None)[0]
        w = 1 / np.sqrt(np.maximum(np.abs(u - X @ b), 1e-3))
    return float(np.abs(u - X @ b).mean())


def one(job):
    file, off = job
    d = loadmat(file, variable_names=["p", "A", "Aw", "fs"])
    n = int(round(SEC * float(d["fs"].squeeze())))
    k = len(d["p"]) // n
    mean = lambda x: x[:k * n].reshape(k, n, -1).mean(1)
    p, A, W = mean(d["p"].astype(float)).ravel(), mean(d["A"].astype(float)), mean(d["Aw"].astype(float))
    t = np.arange(k) * SEC
    near = np.median(np.stack([np.roll(p, s) for s in range(-3, 4)]), 0)
    p = np.where(np.abs(p - near) > 15, np.nan, p)        # no whale does 15 m in 15 s
    u = np.full(k, np.nan)
    u[1:-1] = (p[:-2] - p[2:]) / (2 * SEC)
    unit = lambda x: x / np.linalg.norm(x, axis=1, keepdims=True)
    A, W = unit(A), unit(W)
    good = np.isfinite(u) & np.isfinite(A).all(1) & np.isfinite(W).all(1) & (np.abs(u) < 5) & (t < off)
    deep = near > 20
    edge = np.flatnonzero(np.diff(np.r_[0, deep, 0]))
    dives = [(a, b) for a, b in zip(edge[::2], edge[1::2]) if near[a:b].max() > 200 and good[a:b].sum() * SEC >= 600]
    turn = lambda i: Rotation.align_vectors(W[i], A[i])[0]
    out, rng = [], np.random.default_rng(int(file.stem[2:4] + file.stem[5:8]))
    for a, b in dives:
        i = a + np.flatnonzero(good[a:b])
        head, tail = i[:24], i[-24:]                        # two minutes at each end
        moved = np.degrees((turn(tail) * turn(head).inv()).magnitude())
        planted = []
        for size in (5, 10, 20, 40):                        # degrees from the start to the end of the dive
            axis = rng.normal(size=3)
            slide = Rotation.from_rotvec(np.outer(np.radians(size) * np.linspace(0, 1, len(i)), axis / np.linalg.norm(axis)))
            planted.append((size, miss(slide.apply(A[i]), u[i]), miss(W[i], u[i])))
        out.append((file.stem[:9], t[a], t[b - 1], moved, miss(A[i], u[i]), miss(W[i], u[i]), planted))
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(Path(__file__).resolve().parent.parent / "behaviour-labels" / "deployments.csv", newline="") as f:
        off = {r["tag"]: float(r["off_whale_s"] or "inf") for r in csv.DictReader(f)}
    files = sorted(Path(sys.argv[1]).rglob("sw*prh1*.mat"))
    with ProcessPoolExecutor(3) as pool:
        done = list(pool.map(one, [(f, off.get(f.stem[:9], np.inf)) for f in files]))
    drift = [x for part in done for x in part if max(y[3] for y in part) >= 1]
    fixed = [x for part in done for x in part if max(y[3] for y in part) < 1]
    print(f"{len(files)} files, {len(drift) + len(fixed)} dives; {len({x[0] for x in drift})} files with a turn that moves inside a dive, {len(drift)} dives in them\n")
    print("published frame moves by   dives  tags  nose fixed on the tag fits better  mean miss: on the tag, in the file (m/s)")
    for low, high in ((0, 5), (5, 10), (10, 20), (20, 181)):
        x = [y for y in drift if low <= y[3] < high]
        print(f"{low:>4} to {high:<4} degrees {len(x):13d} {len({y[0] for y in x}):5d} {sum(y[4] < y[5] for y in x):20d} of {len(x):<3d}"
              f"{np.mean([y[4] for y in x]):33.3f} {np.mean([y[5] for y in x]):.3f}")
    print("\ncontrol, slides planted in the other files: the frame that knows of the slide fits better")
    for j, size in enumerate((5, 10, 20, 40)):
        x = [y[6][j] for y in fixed]
        print(f"{size:>4} degrees {sum(b < a for _, a, b in x):4d} of {len(x)}")
    print("\ndives in which the published frame moves by 10 degrees or more\ntag          start    end  moves  miss on the tag  in the file")
    for y in drift:
        if y[3] >= 10:
            print(f"{y[0]} {y[1]:8d} {y[2]:6d} {y[3]:6.0f} {y[4]:16.3f} {y[5]:12.3f}{'' if y[4] < y[5] else '   the file fits better'}")
