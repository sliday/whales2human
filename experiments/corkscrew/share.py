"""The interval asked for by the plan, and the lean of the tag. Usage: share.py S06_DIR S06_NEW_DIR"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(3)
data, _ = s.load()
for w in ("down", "up"):
    for word, least in (("all ways", 0), ("net spin of half a turn and more", .5)):
        v = {}
        for t, x in data.items():
            a = [np.sign(y[2]) for y in x if y[0] == w and abs(y[2]) >= least]
            if a:
                v.setdefault(s.WHALE.get(t, t), []).append(np.mean(a))
        x = np.array([np.mean(y) for y in v.values()])
        b = x[rng.integers(len(x), size=(5000, len(x)))].mean(1)
        n = sum(abs(y[2]) >= least for z in data.values() for y in z if y[0] == w)
        print(f"way {w}, {word}: {n} ways, to the left {50 + 50 * x.mean():.0f}% (95% {50 + 50 * np.quantile(b, .025):.0f} to {50 + 50 * np.quantile(b, .975):.0f}), whales the same weight")
lean, net = [], []
for d in sys.argv[1:3]:
    for f in sorted(pathlib.Path(d).glob("sw*prh*.mat")):
        t = f.name[2:9]
        if t in data:
            m = scipy.io.loadmat(f, variable_names=["A", "Aw", "p", "fs"])
            k = int(round(float(m["fs"].squeeze()) * 5))
            a, b, z = np.nan_to_num(m["A"][::k]), np.nan_to_num(m["Aw"][::k]), np.nan_to_num(m["p"].ravel()[::k])
            u, _, v = np.linalg.svd(a[z > 100].T @ b[z > 100])
            r = u @ v
            lean.append(np.clip(np.degrees(np.arctan2(r[2, 1], r[2, 2])), -90, 90))
            net.append(np.mean([y[2] for y in data[t] if y[0] == "down"]))
c = np.corrcoef(lean, net)[0, 1]
z = np.array([np.corrcoef(lean, rng.permutation(net))[0, 1] for _ in range(10000)])
print(f"lean of the tag against the spin on the way down: r {c:+.2f}, two-sided p {np.mean(np.abs(z) >= abs(c)):.2f}")
