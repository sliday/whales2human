"""Second calculation, no shared code with score.py. Usage: check.py DIR   (files made by reduce.py)

Also the sign: is Aw the direction up, does the second axis lie to the right, is it up when the roll is positive?
"""
import glob
import re
import sys

import numpy as np

rng = np.random.default_rng(4)
side, sign = {}, []
for path in sorted(glob.glob(sys.argv[1] + "/*.npz")):
    m = np.load(path)
    a, b, p, r, h, q = (np.nan_to_num(m[k]).astype(float) for k in ("Aw", "Mw", "p", "roll", "head", "pitch"))
    n = len(p) // 2 * 2
    a, p2 = (a[:n:2] + a[1:n:2]) / 2, p[:n:2]  # 2.5 times a second
    size = np.maximum(np.linalg.norm(a, axis=1), 1e-9)
    lean = np.degrees(np.arctan2(a[:, 1], a[:, 2]))
    good = (np.hypot(a[:, 1], a[:, 2]) / size > .5) & (p2 > 5)
    out, i = [], 1
    while i < len(lean):
        if good[i] and abs(lean[i]) > 135 and abs(lean[i - 1]) <= 135:
            j = i - 1
            total = 0.
            while j > 0 and good[j] and i - j < 150 and abs(lean[j]) > 45:  # back to upright, at most a minute
                total += (lean[j + 1] - lean[j] + 180) % 360 - 180
                j -= 1
            total += (lean[j + 1] - lean[j] + 180) % 360 - 180
            if good[j] and abs(lean[j]) <= 45 and 90 < abs(total) < 230:
                out.append(np.sign(total))
        i += 1
    side[re.search(r"oo(\d\d_\d+[a-z])", path)[1]] = np.array(out)
    up = np.nan_to_num(m["Aw"]).astype(float)
    up /= np.maximum(np.linalg.norm(up, axis=1, keepdims=True), 1e-9)
    fall = np.r_[p[10:] - p[:-10], np.zeros(10)] > 3
    north = b - (b * up).sum(1, keepdims=True) * up
    best = None
    for s in (1, -1):
        e = s * np.cross(up, north)
        x = np.arctan2(e[:, 0], north[:, 0] * np.linalg.norm(e, axis=1) / np.maximum(np.linalg.norm(north, axis=1), 1e-9))
        k = np.abs(q) < .5
        miss = np.median(np.abs(np.angle(np.exp(1j * (x - h)))[k]))
        if best is None or miss < best[0]:
            y = np.arctan2(e[:, 1], north[:, 1] * np.linalg.norm(e, axis=1) / np.maximum(np.linalg.norm(north, axis=1), 1e-9))
            lev = k & (np.abs(r) < .3)
            best = miss, np.degrees(np.median(np.angle(np.exp(1j * (y - x)))[lev]))
    dip = np.degrees(np.arcsin(np.clip((b * up).sum(1) / np.maximum(np.linalg.norm(b, axis=1), 1e-9), -1, 1)))
    sign.append((up[fall, 0].mean() if fall.any() else np.nan, np.median(dip), best[1], up[(r > .5) & (r < 2.6) & (np.abs(q) < 1), 1].mean()))
s = np.array(sign)
print(f"files {len(s)}: nose down on the way down in {(s[:, 0] < 0).sum()}, compass dips below the horizon in {(s[:, 1] < 0).sum()} (median {np.median(s[:, 1]):+.0f} degrees), second axis to the right in {(s[:, 2] > 0).sum()}, that axis up with a positive roll in {(s[:, 3] > 0).sum()}")
use = {t: e for t, e in side.items() if len(e) >= 5}
x = np.array([e.mean() for e in use.values()])
z = rng.choice([-1, 1], (20000, len(x))) @ x
if "--real" in sys.argv:
    print(f"tags {len(x)}, rolls {sum(map(len, use.values()))}: by the left side {50 + 50 * x.mean():.1f}%, {(x > 0).sum()} of {len(x)} tags, two-sided p {np.mean(np.abs(z) >= abs(x.sum()) - 1e-12):.4f}")
else:
    print(f"tags {len(x)}, rolls {sum(map(len, use.values()))}")
