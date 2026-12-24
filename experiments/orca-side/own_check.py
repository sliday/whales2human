"""Second calculation of the side of each tag, no shared code with own.py. Usage: own_check.py DIR   (files made by reduce.py)

The lean from the raw axes five times a second. A roll over starts at the last upright moment before the back turns down and is
counted once, until the whale is upright again.
"""
import glob
import re
import sys

import numpy as np

rng = np.random.default_rng(7)
E = {}
for path in sorted(glob.glob(sys.argv[1] + "/oo*.npz")):
    m = np.load(path)
    a, p = m["Aw"].astype(float), m["p"].astype(float)
    a = np.stack([np.convolve(a[:, j], np.ones(5) / 5, "same") for j in range(3)], 1)  # means of one second
    lean = np.degrees(np.arctan2(a[:, 1], a[:, 2]))
    good = (np.hypot(a[:, 1], a[:, 2]) > .5 * np.maximum(np.linalg.norm(a, axis=1), 1e-9)) & (p >= 5)
    up = np.abs(lean) < 45
    out, i, n = [], 0, len(lean)
    while i < n:
        if not (good[i] and up[i]):
            i += 1
            continue
        while i + 1 < n and good[i + 1] and up[i + 1]:
            i += 1
        j, total = i, 0.  # leaves upright here
        while j + 1 < n and good[j + 1] and not up[j + 1] and abs(total) < 400:
            total += (lean[j + 1] - lean[j] + 180) % 360 - 180
            j += 1
            if abs(lean[j]) > 135:
                out.append((i, np.sign(total)))
                while j + 1 < n and good[j + 1] and not up[j + 1]:
                    j += 1
                break
        i = j + 1
    surface = np.cumsum(np.r_[0, np.diff((p > 1).astype(int)) == 1])
    E[re.search(r"oo(\d\d_\d+[a-z])", path)[1]] = np.array([(surface[k], s) for k, s in out]).reshape(-1, 2)
E = {t: e for t, e in E.items() if len(e) >= 5}
x = np.array([e[:, 1].mean() for e in E.values()])
z = rng.choice([-1, 1], (20000, len(x))) @ x
print(f"{len(E)} tags, {sum(map(len, E.values()))} rolls: by the left side {50 + 50 * x.mean():.1f}%, {(x > 0).sum()} of {len(x)} tags, two-sided p {np.mean(np.abs(z) >= abs(x.sum()) - 1e-12):.3f}")
chi = lambda sets: sum(len(s) * (np.mean(s) - np.mean(np.concatenate(sets))) ** 2 for s in sets)
dives = [[e[e[:, 0] == d, 1] for d in np.unique(e[:, 0])] for e in E.values()]
flat, cut = [d for v in dives for d in v], np.cumsum([0] + [len(v) for v in dives])
get = lambda o: chi([np.concatenate([flat[k] for k in o[a:b]]) for a, b in zip(cut, cut[1:])])
v = get(np.arange(len(flat)))
null = np.array([get(rng.permutation(len(flat))) for _ in range(3000)])
print(f"tags against each other, whole dives dealt anew: {v / null.mean():.2f} times the spread by chance, p {(1 + (null >= v).sum()) / 3001:.4f}")
print(", ".join(f"{t} {50 + 50 * e[:, 1].mean():.0f} ({len(e)})" for t, e in E.items()))
