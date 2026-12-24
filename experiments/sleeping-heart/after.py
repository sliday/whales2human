"""Attempts to break the result, chosen after the score. Usage: after.py S06_DIR S19A.csv

The tag itself: does the beat go on when the whale is awake, and is it in the compass as well? Size: is the
heart of a larger whale slower? Course: how does the rate move through a rest?
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.stats

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
folder, rng = sys.argv[1], np.random.default_rng(4)
every = {**s.SEEN, **s.HELD}
own, course = {}, []
print("windows of 240 s: share with a beat (p < .01) and, of these, share within 10% of the rate asleep")
for tag, rests in every.items():
    fs, A, p = s.load(folder, tag)
    M = np.nan_to_num(scipy.io.loadmat(next(pathlib.Path(folder).glob(f"{tag}prh*.mat")), variable_names=["Mw"])["Mw"])
    w = int(240 * fs)
    asleep = np.zeros(len(p), bool)
    for a, d in rests:
        asleep[int(a * fs):int((a + d) * fs)] = True
    rate = np.median([60 / s.beat(s.envelope(s.band(A[int((a + 60) * fs):int((a + d - 60) * fs)], fs), fs), fs)[1] for a, d in rests])
    own[tag] = rate
    got = {"asleep": [], "awake above 30 m": [], "awake below 200 m": []}
    compass = []
    for i in range(0, len(p) - w, w):
        q = slice(i, i + w)
        share, deep = asleep[q].mean(), np.median(p[q])
        kind = "asleep" if share == 1 else None if share else "awake above 30 m" if deep < 30 else "awake below 200 m" if deep > 200 else None
        if kind is None:
            continue
        e = s.envelope(s.band(A[q], fs), fs)
        h, t = s.beat(e, fs)
        got[kind].append((h > np.quantile([s.beat(s.shuffled(e, fs, rng), fs)[0] for _ in range(100)], .99), 60 / t))
        if kind == "asleep":
            e = s.envelope(s.band(M[q], fs), fs)
            h, t = s.beat(e, fs)
            compass.append((h > np.quantile([s.beat(s.shuffled(e, fs, rng), fs)[0] for _ in range(100)], .99), 60 / t))
    f = lambda v: f"{100 * np.mean([x[0] for x in v]):.0f}%, {100 * np.mean([abs(x[1] / rate - 1) < .1 for x in v if x[0]] or [0]):.0f}% (n {len(v)})" if v else "none"
    print(f"   {tag}: asleep {rate:.1f} a minute | " + " | ".join(f"{k} {f(v)}" for k, v in got.items()) + f" | compass while asleep {f(compass)}", flush=True)
    for a, d in rests:
        x = [60 / s.beat(s.envelope(s.band(A[int((a + b) * fs):int((a + b + 180) * fs)], fs), fs), fs)[1] / rate for b in np.linspace(30, d - 210, 5)]
        course.append([v if .7 < v < 1.4 else np.nan for v in x])
print("rate through a rest in five steps, against the usual of the tag:", np.round(np.nanmean(course, 0), 3), "standard error", np.round(np.nanstd(course, 0) / np.sqrt(np.isfinite(course).sum(0)), 3))
d = pd.read_csv(sys.argv[2])
d = d[d.Focal == 1]
ipi = d[[f"IPI{k}" for k in range(1, 41)]].where(lambda x: x > 0).median(axis=1)
t = pd.DataFrame(dict(rate=own)).join(pd.DataFrame(dict(tag=d.Tag, ipi=ipi, name=d.Name)).groupby("tag").agg(ipi=("ipi", "median"), name=("name", "first")).rename(index=lambda x: next((k for k in own if k.endswith(x[2:])), x)))
print(t.round(2).to_string())
u = t.dropna().groupby("name").mean()
print(f"rate against the pulse interval (size), {len(u)} whales: rank correlation {scipy.stats.spearmanr(u.rate, u.ipi)[0]:+.2f}, p {scipy.stats.spearmanr(u.rate, u.ipi)[1]:.2f}")
