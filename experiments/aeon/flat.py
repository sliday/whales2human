"""Follow whales at a recorder that heard clicks only from the horizon.

    python3 flat.py track WORK FLAT       as far.py track, with this shape of the array. FLAT is a new work folder with the same clicks
    python3 flat.py compare WORK FLAT     the whales of both side by side

far.py finds the shape of the array by laying the loud clicks of all recordings on one ellipsoid. If every whale is near the horizon, the clicks fill a ring and
not a ball, and the ellipsoid stays open at the top. The ring alone gives every bearing. Here an ellipse is laid through the ring. The size across it is set to 1.1,
the middle of the four other recorders of AEON (1.01 to 1.24). It only decides which clicks far off the horizon are kept."""
import argparse
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "adeon"))
import far as F
import lander

ACROSS = 1.1


def ring(tables, per=150, seed=0):
    rng, pts = np.random.default_rng(seed), []
    for d in tables:
        d = d[(d[:, 6] < 0.2) & (d[:, 7] > 0.65) & (d[:, 1] > 18)]
        if len(d) >= 15:
            pts.append(d[rng.permutation(len(d))[:per], 2:5])
    s = np.concatenate(pts).astype(float)
    w = np.ones(len(s))
    for _ in range(60):                                                       # plane of the horizon
        vec = np.linalg.eigh((s * w[:, None]).T @ s)[1]
        w = 1 / (1 + (s @ vec[:, 0] / 0.05) ** 2)
    flat, x = vec[:, 1:].T, s @ vec[:, 1:]
    a = np.column_stack([x[:, 0] ** 2, x[:, 1] ** 2, 2 * x[:, 0] * x[:, 1]])
    for _ in range(60):                                                       # ellipse in it
        c = np.linalg.lstsq(a * w[:, None], w, rcond=None)[0]
        w = 1 / (1 + ((a @ c - 1) / 0.04) ** 2) / (1 + (s @ vec[:, 0] / 0.05) ** 2)
    ev, q = np.linalg.eigh([[c[0], c[2]], [c[2], c[1]]])
    T = np.vstack([np.sqrt(ev)[:, None] * q.T @ flat, vec[:, 0] / ACROSS])
    on = abs(np.linalg.norm(s @ T.T, axis=1) - 1) < 0.08
    return dict(T=T, up=np.array([0.0, 0, 1]), eig=ev, on_ellipsoid=float(on.mean()), files=len(pts), clicks=len(s))


def compare(work, flat):
    a, b = (pickle.load(open(w / "far.pkl", "rb"))["found"][0] for w in (work, flat))
    at = lambda f: np.array([[w[len(w) // 2, 0], w[len(w) // 2, 1] % 360] for w in f])
    x, y, same = [], [], 0
    for k in sorted(set(a) & set(b)):
        p, q = at(a[k]), at(b[k])
        if len(p) != len(q):
            continue
        same += 1
        if len(p) == 1:
            x.append(p[0, 1])
            y.append(q[0, 1])
    x, y = np.radians(x), np.radians(y)
    best = max(((abs(np.exp(1j * (y - s * x)).mean()), s) for s in (1, -1)))
    r = np.angle(np.exp(1j * (y - best[1] * x)) / np.exp(1j * (y - best[1] * x)).mean())
    print(f"{work.name}: recordings with whales {len(a)} and {len(b)}, both {len(set(a) & set(b))}, same number of whales in {same}. "
          f"Whales {sum(map(len, a.values()))} and {sum(map(len, b.values()))}. After one common turn the bearings of {len(x)} lone whales differ by "
          f"{np.degrees(np.median(abs(r))):.1f} degrees (middle), {np.degrees(np.percentile(abs(r), 95)):.1f} (95%)")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("stage", choices=("track", "compare"))
    a.add_argument("work", type=Path)
    a.add_argument("flat", type=Path)
    a.add_argument("--jobs", type=int, default=4)
    a = a.parse_args()
    if a.stage == "compare":
        compare(a.work, a.flat)
    else:
        a.flat.mkdir()
        for n in ("clicks", "index.json"):
            (a.flat / n).symlink_to((a.work / n).resolve())
        lander.fit_array = ring
        F.make(a.flat, a.jobs)
