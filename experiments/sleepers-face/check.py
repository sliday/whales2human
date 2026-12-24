"""Second calculation, no shared code. Usage: check.py S06_DIR [--awake]  (NumPy, SciPy)

Up from the accelerometer, north from the magnetometer, back = the axis that reads +1 g when the whale is level.
--awake compares the direction of the nose with the heading of the file while the whale swims level.
"""
import glob
import itertools
import sys

import numpy as np
import scipy.io

R = {"15_090a": [(13494, 1130), (15104, 987), (16542, 964), (18086, 1127), (19728, 809)], "15_090b": [(12053, 1104), (13652, 884), (15099, 959), (16636, 1126), (18272, 796)],
     "15_100a": [(13440, 1459), (15487, 1114), (17188, 1166), (19070, 1102)], "15_100b": [(10683, 1472), (12748, 1170), (14429, 1131), (16324, 1084)]}
more = {"15_078a": [(4039, 1040), (5667, 986), (7292, 903)], "14_114a": [(6263, 1028)], "15_078b": [(4506, 1168), (6366, 1013), (8561, 603)], "15_085a": [(5839, 929), (7282, 694), (15190, 579), (16251, 543)]}


def axes(tag):
    m = scipy.io.loadmat(glob.glob(f"{sys.argv[1]}/sw{tag}prh*.mat")[0], variable_names=["Aw", "Mw", "head", "pitch", "roll", "fs"])
    fs = float(m["fs"][0][0])
    n = int(len(m["Aw"]) / fs)
    cut = (np.arange(n + 1) * fs).astype(int)
    a, b = (np.add.reduceat(np.nan_to_num(m[k]), cut[:-1], 0)[:n] for k in ("Aw", "Mw"))
    up = a / np.linalg.norm(a, axis=1, keepdims=True)
    north = b - (b * up).sum(1, keepdims=True) * up
    north /= np.linalg.norm(north, axis=1, keepdims=True)
    east = np.cross(up, north) if SIGN > 0 else np.cross(north, up)
    point = lambda k: np.arctan2(east[:, k], north[:, k])
    return point(0), point(2), m["head"].ravel()[cut[:-1]], m["pitch"].ravel()[cut[:-1]], m["roll"].ravel()[cut[:-1]]


SIGN = 1
if "--awake" in sys.argv:
    for SIGN in (1, -1):
        out = []
        for tag in [*R, *more]:
            nose, back, head, pitch, roll = axes(tag)
            level = np.abs(np.degrees(pitch)) < 60
            # the back from the angles of the file, as in score.py
            n = -np.sin(pitch) * np.cos(roll) * np.cos(head) + np.sin(roll) * np.sin(head)
            e = -np.sin(pitch) * np.cos(roll) * np.sin(head) - np.sin(roll) * np.cos(head)
            k = level & (np.hypot(n, e) > .5)
            gap = lambda x, y: np.degrees(np.median(np.abs(np.angle(np.exp(1j * (x - y))))))
            out.append(f"{tag} nose {gap(nose[level], head[level]):.0f} back {gap(back[k], np.arctan2(e, n)[k]):.0f}")
        print(f"sign {SIGN:+d}, median difference in degrees:", ", ".join(out))
    sys.exit()
SIGN = 1
back = {t: axes(t)[1] for t in [*R, *more]}
mid = lambda t, s, d: np.angle(np.exp(1j * back[t][s + 60:s + d - 60]).mean())
total, ways = 0, []
for p, q in (("15_090a", "15_090b"), ("15_100a", "15_100b")):
    x, y = (np.array([mid(t, *r) for r in R[t]]) for t in (p, q))
    f = lambda o: abs(np.exp(1j * (x - y[list(o)])).sum())
    total += f(range(len(x)))
    ways.append([f(o) for o in itertools.permutations(range(len(x)))])
null = np.add.outer(*map(np.array, ways)).ravel() / 9
print(f"companion: likeness {total / 9:.2f}, other matchings {null.mean():.2f}, p {np.mean(null >= total / 9 - 1e-9):.4f}")
d = np.array([np.exp(1j * np.angle(sum(np.exp(1j * mid(t, *r)) for r in rs))) for t, rs in {**R, **more}.items()])
rng = np.random.default_rng(2)
z = np.exp(2j * np.pi * rng.random((20000, len(d))))
print(f"compass over tags: one way {abs(d.mean()):.2f}, one axis {abs((d ** 2).mean()):.2f}, p {np.mean(np.maximum(abs(z.mean(1)), abs((z ** 2).mean(1))) >= max(abs(d.mean()), abs((d ** 2).mean()))):.4f}")
