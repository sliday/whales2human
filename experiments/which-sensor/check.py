"""Second program for which_sensor.py, from the published axes of the whale (Aw), without its code. The posture is the same, the count is not. Usage: python3 -B experiments/which-sensor/check.py S06_DIR S06_PY

A full turn is counted at the back: the whale passes upside down between two upright moments, and has come up by the other side.
No filter: means of half a second of the axes Aw. Ends of the records are read from the table in S06_PY."""
import ast
import math
import pathlib
import re
import sys

import numpy as np
from scipy.io import loadmat

text = pathlib.Path(sys.argv[2]).read_text()
END = next(ast.literal_eval(n.value) for n in ast.parse(text).body if isinstance(n, ast.Assign) and n.targets[0].id == "END")
MIRRORED = {"sw14_106b", "sw14_114b", "sw14_119b"}
rows = {}
for f in sorted(pathlib.Path(sys.argv[1]).glob("*prh*.mat")):
    tag = re.match(r"sw\d\d_\d+[a-d]", f.name)[0]
    if tag == "sw16_133b":
        continue
    m = loadmat(f, variable_names=["Aw", "p", "fs"])
    fs = m["fs"].item()
    n = int(min(END.get(tag, 1e9) * fs, len(m["Aw"])))
    k = round(fs / 2)
    n -= n % k
    a = np.nan_to_num(m["Aw"][:n]).reshape(-1, k, 3).mean(1)
    z = np.median(m["p"].ravel()[:n].reshape(-1, k), 1)
    a /= np.linalg.norm(a, axis=1)[:, None] + 1e-12
    level = (np.abs(a[:, 0]) < math.sin(math.radians(60))) & (z > 100) & (z < 2500)
    left = right = 0
    entry, turned, last = None, 0.0, None  # turned: degrees gone round since the whale was last upright
    for (x, y, u), good in zip(a, level):
        if not good:
            entry = last = None
            continue
        if last is not None:
            turned += math.degrees(math.atan2(y * last[1] - u * last[0], u * last[1] + y * last[0]))
        last = (y, u)
        if u > math.cos(math.radians(45)) * math.hypot(y, u):  # upright
            if entry and turned > 180:
                left += round(turned / 360)
            elif entry and turned < -180:
                right += round(-turned / 360)
            entry, turned = True, 0.0
    rows[tag] = (left, right)
share = {t: 100 * a / (a + b) for t, (a, b) in rows.items() if a + b >= 10}
sound = np.array([v for t, v in share.items() if t not in MIRRORED])
print("share of full turns the positive way: " + ", ".join(f"{t[2:]} {v:.0f} ({sum(rows[t])})" for t, v in share.items()))
print(f"sound tags {len(sound)}: mean {sound.mean():.1f}, spread {sound.std(ddof=1):.1f}, lowest {sound.min():.1f}")
for t in sorted(MIRRORED):
    v = share[t]
    print(f"{t}: as published {v:.1f}, that low in {np.sum(sound <= v)} of {len(sound)} sound tags; mirrored {100 - v:.1f}, that low in {np.sum(sound <= 100 - v)}")
