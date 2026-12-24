"""Second program, no shared code, and two looks after the score. Usage: check.py S06_DIR

The turn from the change of the rotation matrix of the body, 10 s to the next 10 s: the part of the turn that lies along the nose.
Then: do rests of one tag turn alike? Does the lean of the tag on the back go with the side?
"""
import glob
import importlib.util
import os
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)  # only its list of rests
rng = np.random.default_rng(4)
rest, lean = {}, {}
for tag, rests in s.RESTS.items():
    m = scipy.io.loadmat(glob.glob(os.path.join(sys.argv[1], tag + "prh*.mat"))[0], variable_names=["A", "Aw", "Mw", "fs"])
    fs = int(round(float(np.squeeze(m["fs"]))))
    a, b, raw = (np.nan_to_num(m[k].astype(float)) for k in ("Aw", "Mw", "A"))
    for t0, d in rests:
        n = (d - 120) // 10
        c = lambda x: x[(t0 + 60) * fs:(t0 + 60 + 10 * n) * fs].reshape(n, 10 * fs, 3).mean(1) * [1, -1, 1]  # to a right-handed frame: nose, left, back
        up, mag = c(a), c(b)
        up /= np.linalg.norm(up, axis=1, keepdims=True)
        e = np.cross(mag, up)
        e /= np.linalg.norm(e, axis=1, keepdims=True)
        R = np.stack([np.cross(up, e), e, up], 1)  # rows: north, east and up of the world in the frame of the body
        turn = []
        for i in range(n - 1):
            if min(abs(up[i, 0]), abs(up[i + 1, 0])) < .87 or up[i, 0] * up[i + 1, 0] < 0:
                continue
            Q = R[i].T @ R[i + 1]  # small rotation seen from the body, plus: left goes to the back, right to the belly
            turn.append(np.degrees(np.arctan2(Q[2, 1] - Q[1, 2], Q[1, 1] + Q[2, 2])))
        rest.setdefault(tag, []).append((6 * np.sum(turn) / max(1, len(turn)), len(turn)))
    u, _, v = np.linalg.svd(raw[::50].T @ a[::50])
    q = u @ v
    lean[tag] = np.degrees(np.arctan2(q[2, 1], q[2, 2]))
x = {t: np.average([r for r, _ in v], weights=[w for _, w in v]) for t, v in rest.items()}
print(f"second program: {np.mean(list(x.values())):+.1f} degrees a minute, plus on {sum(e > 0 for e in x.values())} of 8, p {s.flips(list(x.values())):.3f}; " + ", ".join(f"{t[2:]} {e:+.1f}" for t, e in x.items()))
one = {t: np.array([60 * v[v[:, 4] == r, 1].sum() / v[v[:, 4] == r, 0].sum() for r in np.unique(v[:, 4])]) for t, v in s.turns(sys.argv[1]).items()}
print("   by rest, first program: " + "; ".join(f"{t[2:]} " + " ".join(f"{r:+.0f}" for r in v) for t, v in one.items()))
many = [v for v in one.values() if len(v) > 1]
flat, cut = np.concatenate(many), np.cumsum([0] + [len(v) for v in many])
w = lambda f: sum(((f[a:b] - f[a:b].mean()) ** 2).sum() for a, b in zip(cut, cut[1:]))
z = [w(flat[rng.permutation(len(flat))]) for _ in range(10000)]
print(f"   rests of one tag alike? one-sided p {np.mean(np.array(z) <= w(flat)):.3f}")
l, y = np.array([lean[t] for t in x]), np.array([np.mean(one[t]) for t in x])
print("   lean of the tag, plus to the right flank: " + ", ".join(f"{t[2:]} {v:+.0f}" for t, v in lean.items()) + f"; against the turn r {np.corrcoef(l, y)[0, 1]:+.2f}, p {np.mean([abs(np.corrcoef(l, rng.permutation(y))[0, 1]) >= abs(np.corrcoef(l, y)[0, 1]) for _ in range(10000)]):.2f}")
