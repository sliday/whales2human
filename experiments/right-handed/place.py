"""After the score: does the place of the tag on the back make the side? Usage: place.py S06_DIR S06_NEW_DIR

`A` is the pull in the frame of the tag, `Aw` in that of the whale. The rotation between them shows how the tag sat: leaning
to the left flank, to the right one or on the midline.
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(3)
rows = []
for d in sys.argv[1:3]:
    for f in sorted(pathlib.Path(d).glob("sw*prh*.mat")):
        tag = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
        e = s.overs(f)
        if len(e) < 10:
            continue
        m = scipy.io.loadmat(f, variable_names=["A", "Aw", "p", "fs"])
        k = int(round(float(m["fs"].squeeze()) * 5))
        a, w, z = np.nan_to_num(m["A"][::k]), np.nan_to_num(m["Aw"][::k]), np.nan_to_num(m["p"].ravel()[::k])
        part = []
        for c in np.array_split(np.flatnonzero(z > 100), 12):  # the tag may slide, so in twelve pieces
            u, _, v = np.linalg.svd(a[c].T @ w[c])
            r = u @ v  # w = a r; third row: the axis out of the tag, in the frame of the whale
            part.append((np.degrees(np.arctan2(r[2, 1], r[2, 2])), np.linalg.norm(a[c] @ r - w[c]) / np.linalg.norm(w[c])))
        part = np.array(part)
        rows.append((tag, np.median(part[:, 0]), np.ptp(part[:, 0]), np.median(part[:, 1]), np.mean([x[1] for x in e])))
lean = np.array([r[1] for r in rows])
side = np.array([r[4] for r in rows])
print("tag leans, degrees (positive: to the right flank): " + ", ".join(f"{r[0][3:]} {r[1]:+.0f}" for r in rows))
print(f"largest misfit of the rotation {max(r[3] for r in rows):.3f}; tags leaning right {(lean > 0).sum()}, left {(lean < 0).sum()}, median {np.median(lean):+.0f}")
c = np.corrcoef(np.clip(lean, -90, 90), side)[0, 1]
z = np.array([np.corrcoef(np.clip(lean, -90, 90), rng.permutation(side))[0, 1] for _ in range(20000)])
print(f"lean of the tag against the share of rolls to the positive side: r {c:+.2f}, two-sided p {np.mean(np.abs(z) >= abs(c)):.3f}")
for word, k in (("tags on the left flank", lean < 0), ("tags on the right flank", lean > 0), ("tags within 15 degrees of the midline", np.abs(lean) < 15)):
    if k.sum() > 1:
        x = side[k]
        q = rng.choice([-1, 1], (20000, len(x))) @ x
        print(f"{word}: {k.sum()} tags, {50 + 50 * x.mean():.1f}% positive, {(x > 0).sum()} of {len(x)}, p {np.mean(np.abs(q) >= abs(x.sum()) - 1e-12):.4f}")
b = np.polyfit(np.clip(lean, -90, 90), side, 1)
print(f"share expected for a tag on the midline: {50 + 50 * b[1]:.1f}%")
