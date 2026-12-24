"""After the score: does the place of the tag make the side of a killer whale? Usage: place.py DIR

DIR holds the files made by reduce.py and those made by lean.py.
"""
import importlib.util
import json
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("own", pathlib.Path(__file__).with_name("own.py"))
own = importlib.util.module_from_spec(spec)
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(own)
rng = np.random.default_rng(8)
D = pathlib.Path(sys.argv[1])
lean = {}
for f in sorted(D.glob("oo*.lean.json")):
    r = np.array(json.load(open(f)))
    lean[f.name[2:9]] = np.median(r[:, 0]), np.ptp(r[:, 0]), r[:, 2].min()
print("lean of the tag, degrees, plus to the right flank (how far it moved): " + ", ".join(f"{t} {a:+.0f} ({b:.0f})" for t, (a, b, _) in lean.items()))
print(f"frames that are not mirrored between tag and whale: {sum(d > 0 for *_, d in lean.values())} of {len(lean)}")
for high in (135, 90):
    data = {f.name[2:9]: own.rolls(f, high) for f in sorted(D.glob("oo*.npz"))}
    data = {t: e for t, e in data.items() if len(e) >= 5}
    miss = [t for t in data if t not in lean]
    t = [k for k in data if k in lean]
    x = np.clip([lean[k][0] for k in t], -90, 90)
    y = np.array([data[k][:, 2].mean() for k in t])
    r = np.corrcoef(x, y)[0, 1]
    z = np.array([np.corrcoef(x, rng.permutation(y))[0, 1] for _ in range(20000)])
    print(f"beyond {high} degrees, {len(t)} tags (no lean for {miss}): lean against the share by the left side r {r:+.2f}, two-sided p {np.mean(np.abs(z) >= abs(r)):.3f}")
    for word, k in (("left flank", x < 0), ("right flank", x > 0)):
        print(f"   tags on the {word}: {k.sum()}, by the left side {50 + 50 * y[k].mean():.0f}%, from {50 + 50 * y[k].min():.0f} to {50 + 50 * y[k].max():.0f}")
    # what is left between tags once the lean is taken out, against whole dives dealt anew
    n = np.array([len(data[k]) for k in t])

    def left(y):
        c = np.linalg.lstsq(np.c_[np.ones(len(x)), x] * np.sqrt(n)[:, None], y * np.sqrt(n), rcond=None)[0]
        return np.average((y - c[0] - c[1] * x) ** 2, weights=n)

    dives = [[data[k][data[k][:, 0] == d, 2] for d in np.unique(data[k][:, 0])] for k in t]
    flat, cut = [d for v in dives for d in v], np.cumsum([0] + [len(v) for v in dives])
    null = []
    for _ in range(3000):
        o = [flat[i] for i in rng.permutation(len(flat))]
        null.append(left(np.array([np.concatenate(o[a:b]).mean() for a, b in zip(cut, cut[1:])])))
    print(f"   spread of the tags with the lean taken out {50 * np.sqrt(left(y)):.1f} points, dives dealt anew {50 * np.sqrt(np.mean(null)):.1f}, p {(1 + (np.array(null) >= left(y)).sum()) / 3001:.4f}")
