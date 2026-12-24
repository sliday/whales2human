"""Second calculation for the fourth plan, no shared code. Usage: unwind_check.py S06_DIR S06_NEW_DIR"""
import glob
import re
import sys

import numpy as np
import scipy.io

rng = np.random.default_rng(5)
rows = []
for path in sorted(glob.glob(sys.argv[1] + "/*.mat") + glob.glob(sys.argv[2] + "/*.mat")):
    tag = re.search(r"sw(\d\d_\d+[a-d])", path)[1]
    m = scipy.io.loadmat(path, variable_names=["Aw", "p", "fs"])
    fs = float(m["fs"][0][0])
    n = int(len(m["p"]) / fs)
    cut = (np.arange(n + 1) * fs).astype(int)
    a = np.add.reduceat(np.nan_to_num(m["Aw"]), cut[:-1], 0)[:n]
    p = np.nan_to_num(m["p"].ravel())[cut[:-1]]
    lean = np.arctan2(a[:, 1], a[:, 2])
    d = np.angle(np.exp(1j * np.diff(lean)))
    flat = np.hypot(a[:, 1], a[:, 2]) / np.maximum(np.linalg.norm(a, axis=1), 1e-9) > .5
    ok = flat[1:] & flat[:-1] & (p[1:] > 100)
    turn = np.where(ok, d, 0) / (2 * np.pi)
    deep = np.flatnonzero(np.diff(np.r_[0, (p > 100).astype(int), 0]))
    for i, j in zip(deep[::2], deep[1::2]):
        b = [turn[k:k + 180].sum() for k in range(i, min(j, len(turn)) - 180, 180)]
        if len(b) >= 4:
            rows.append((tag, np.array(b)))
tags = sorted({t for t, _ in rows})
level = {t: np.concatenate([b for a, b in rows if a == t]).mean() for t in tags}
f = lambda rs: np.corrcoef(np.concatenate([b[:-1] - level[t] for t, b in rs]), np.concatenate([b[1:] - level[t] for t, b in rs]))[0, 1]


def deal(rs):
    out = []
    for t in tags:
        mine = [b for a, b in rs if a == t]
        x = rng.permutation(np.concatenate(mine))
        out += [(t, y) for y in np.split(x, np.cumsum([len(b) for b in mine])[:-1])]
    return out


r, z = f(rows), np.array([f(deal(rows)) for _ in range(2000)])
print(f"{len(rows)} dives, {sum(len(b) for _, b in rows)} blocks of 3 minutes, net turning {np.mean(np.concatenate([b for _, b in rows])):+.2f} turns to the left in a block; block against the next: r {r:+.3f}, dealt anew {z.mean():+.3f}, two-sided p {np.mean(np.abs(z - z.mean()) >= abs(r - z.mean())):.4f}")
