"""After review: do the clocks of the new records hold? Usage: review.py SW17_DIR clall.txt S06_DIR S06_NEW_DIR

1. Lag at which the depth listed with each click fits the pressure of the tag file, for the four tags of set B and 134ad.
2. Moment of the wave in the Azores whale by dive, early to late. 3. Set B without sw16_134a, whose clicks fit no lag.
"""
import contextlib
import importlib.util
import io
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io

sys.argv.append("--count")
spec = importlib.util.spec_from_file_location("new", pathlib.Path(__file__).with_name("new.py"))
n = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(n)
d = pd.read_csv(sys.argv[2], sep=" ", index_col=None)
LAG = {}
for tag, file in (("sw15_061a", "sw15_061a"), ("sw15_061c", "sw15_061c"), ("sw16_115b", "sw16_115b"), ("sw16_134a", "sw16_134a"), ("sw16_134ad", "sw16_134a")):
    path = [p for k in sys.argv[3:5] for p in pathlib.Path(k).glob(f"{file}prh*.mat")][0]
    m = scipy.io.loadmat(path, variable_names=["p", "fs"])
    f, p = float(m["fs"].squeeze()), np.nan_to_num(m["p"].ravel())
    q = d[d.tag == tag].iloc[::5]

    def error(lag, free):
        """Median depth error; free: after taking out a constant offset between the two depths"""
        e = p[np.clip(((q.sss.values + lag) * f).astype(int), 0, len(p) - 1)] - q.z.values
        return np.median(np.abs(e - (np.median(e) if free else 0))), np.median(e)

    out = []
    for free in (False, True):
        rough = min(np.arange(-3000, 3001, 5), key=lambda x: error(x, free)[0])
        best = min(np.arange(rough - 6, rough + 6, .25), key=lambda x: error(x, free)[0])
        out.append((best, *error(best, free)))
    LAG[tag] = out[1][0]
    print(f"clicks of {tag} on the file of {file}: lag alone {out[0][0]:+.2f} s (error {out[0][1]:.2f} m); lag and offset {out[1][0]:+.2f} s, offset {out[1][2]:+.1f} m (error {out[1][1]:.2f} m), at lag 0 {error(0, True)[0]:.2f} m")
w = scipy.io.loadmat(sys.argv[1] + "/sw17_196a_dive.mat", squeeze_me=True)["diving"]
sets = n.norway()
start = [float(x["dive_start"]) / 3600 for x in w][:len(sets)]
groups = [("0 to 6 h", 0, 6), ("7 to 18 h", 6, 19), ("20 h on", 19, 99)]
for word, a, b in groups:
    r = [n.rows(q) for q, t in zip(sets, start) if a <= t < b]
    v = n.wave(np.concatenate([x[0] for x in r]), np.concatenate([x[1] for x in r]))[0][0]
    print(f"Azores whale, dives begun {word}: {len(r)} dives, wave {100 * abs(v):.1f}%, longest at {np.degrees(-np.angle(v)) % 360:.0f} degrees")
b = n.dominica()
for word, keep in (("all four", [0, 1, 2, 3]), ("without 134a", [0, 1, 2]), ("061a and 061c alone", [0, 1])):
    s = [b[k] for k in keep]
    null = np.array([(n.mean_wave(s, False, True) * np.conj(n.AIM)).real[0] for _ in range(400)])
    r = (n.mean_wave(s, False) * np.conj(n.AIM)).real[0]
    print(f"set B, {word}: {sum(len(n.rows(q)[0]) for q in s)} gaps, along the prediction {100 * r:+.2f}%, p {(1 + (null >= r).sum()) / 401:.2f}, chance limit {100 * np.quantile(null, .975):.2f}%")
# set B with 134ad in place of 134a: no lags, lags fitted together with an offset of depth, and the first repair, which took
# the offset for a lag and is wrong
def build(lags):
    out = []
    for tag, file in (("sw15_061a", "sw15_061a"), ("sw15_061c", "sw15_061c"), ("sw16_115b", "sw16_115b"), ("sw16_134ad", "sw16_134a")):
        path = [p for k in sys.argv[3:5] for p in pathlib.Path(k).glob(f"{file}prh*.mat")][0]
        m = scipy.io.loadmat(path, variable_names=["pitch", "fs"])
        f = float(m["fs"].squeeze())
        k = max(1, int(round(f / 5)))
        q = d[d.tag == tag].sort_values("sss")
        t = q.sss.values + lags[tag]
        keep, y, g = n.gaps(t, q.z.values)
        out.append((*n.swing(np.degrees(np.nan_to_num(m["pitch"].ravel()[::k])), f / k), f / k, (t[:-1] + np.diff(t) / 2)[keep], y[keep], g[keep], np.zeros(keep.sum())))
    return out


wrong = {"sw15_061a": -.25, "sw15_061c": 0., "sw16_115b": 3.75, "sw16_134ad": 4.75}
good = build(LAG)
for word, s in [("four tags, lag and offset fitted", good), ("four tags, no lags", build(dict.fromkeys(wrong, 0.))), ("four tags, first repair, wrong", build(wrong))] + [(t, [q]) for t, q in zip(wrong, good)]:
    v = n.mean_wave(s, False)
    null = np.array([(n.mean_wave(s, False, True) * np.conj(n.AIM)).real for _ in range(600 if len(s) > 1 else 200)])
    r = (v * np.conj(n.AIM)).real
    print(f"{word}: {sum(len(n.rows(q)[0]) for q in s)} gaps, once {100 * abs(v[0]):.2f}% longest at {np.degrees(-np.angle(v[0])) % 360:.0f}, along the prediction {100 * r[0]:+.2f}% (chance limit {100 * np.quantile(null[:, 0], .975):.2f}%), p {(1 + (null[:, 0] >= r[0]).sum()) / (1 + len(null)):.4f}")
