"""After the score: zero of the roll, single whales, dives as units, the lean of the tag, depth. Usage: attack.py DIR case_study_2_data.csv case_study_1_data.csv"""
import contextlib
import importlib.util
import io
import json
import pathlib
import sys

import numpy as np

D, table, names = sys.argv[1:4]


def load(name, *argv):
    spec = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).with_name(name + ".py"))
    m, old = importlib.util.module_from_spec(spec), sys.argv
    sys.argv = [name, *argv]
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    sys.argv = old
    return m


a, b = load("first", D), load("score")
rng = np.random.default_rng(6)
W = {t: a.windows(t) for t in a.T}
new = {}
for w, d, z, r in b.load(table, names):
    new.setdefault(w, []).append((d, z, r))
new = {w: np.array(v) for w, v in new.items()}
wrap = lambda r: (r + 180) % 360 - 180
old = {t: np.c_[np.zeros(len(w)), w[:, 0], -w[:, 1]] for t, w in W.items()}  # plus = on the right side in both from here on
p1 = lambda x: b.flips(x) if len(x) <= 18 else np.nan


def line(word, data, lo=45, hi=135, deep=(30, 1e9), shift=0., least=10):
    s = {}
    for t, w in data.items():
        r = wrap(w[:, 2] - (shift[t] if isinstance(shift, dict) else shift))
        k = (w[:, 1] > deep[0]) & (w[:, 1] <= deep[1]) & (np.abs(r) > lo) & (np.abs(r) < hi)
        if k.sum() >= least:
            s[t] = np.mean(r[k] > 0)
    x = list(s.values())
    print(f"   {word}: {100 * np.mean(x):.0f}% on the right, {sum(v > .5 for v in x)} of {len(x)}, one-sided p {p1(x):.4f}")
    return s


for word, data, least in (("2009 to 2014, tags", old, 20), ("2020, whales", new, 10)):
    print(word)
    s = line("as scored", data, least=least)
    for d in (-20, -10, 10, 20):
        line(f"zero of the roll moved by {d:+d} degrees", data, shift=d, least=least)
    zero = {}
    for t, w in data.items():
        k = (w[:, 1] < 30) & (np.abs(w[:, 2]) < 45)
        zero[t] = np.median(w[k, 2]) if k.sum() > 10 else 0.
    print("   roll while upright and above 30 m, median: " + ", ".join(f"{t} {v:+.0f}" for t, v in zero.items()))
    line("that taken as the zero", data, shift=zero, least=least)
    print("   one left out, largest p " + f"{max(p1([v for u, v in s.items() if u != t]) for t in s):.4f}")
    for deep in ((5, 30), (30, 60), (60, 100), (100, 400)):
        line(f"{deep[0]} to {deep[1]} m", data, deep=deep)
    for lo, hi in ((20, 45), (45, 90), (90, 135), (135, 180)):
        line(f"roll {lo} to {hi} degrees, below 30 m", data, lo=lo, hi=hi)
    share = [np.mean((np.abs(w[:, 2]) > 45) & (np.abs(w[:, 2]) < 135) & (w[:, 1] > 30)) / max(np.mean(w[:, 1] > 30), 1e-9) for w in data.values() if (w[:, 1] > 30).sum() > 100]
    print(f"   of the time below 30 m on either side: median {100 * np.median(share):.0f}%")
print("lean of the tag against the share, 2009 to 2014:")
lean = {f.name[2:9]: np.median(np.array(json.load(open(f)))[:, 0]) for f in pathlib.Path(D).glob("oo*.lean.json")}
s = {t: a.share(W[t])[0] for t in W if a.share(W[t]) and t in lean}
x, y = np.array([lean[t] for t in s]), np.array(list(s.values()))
z = [np.corrcoef(x, rng.permutation(y))[0, 1] for _ in range(20000)]
r = np.corrcoef(x, y)[0, 1]
print(f"   {len(s)} tags, r {r:+.2f}, two-sided p {np.mean(np.abs(z) >= abs(r)):.2f}; tags on the left flank {100 * y[x < 0].mean():.0f}% ({(x < 0).sum()}), on the right {100 * y[x > 0].mean():.0f}% ({(x > 0).sum()})")
print("2020, a dive has one voice (3 windows or more on a side), whales with 3 such dives or more:")
v = {}
for w, q in new.items():
    k = (q[:, 1] > 30) & (np.abs(q[:, 2]) > 45) & (np.abs(q[:, 2]) < 135)
    e = [np.mean(q[k & (q[:, 0] == d), 2] > 0) for d in np.unique(q[k, 0]) if (k & (q[:, 0] == d)).sum() >= 3]
    if len(e) >= 3:
        v[w] = np.mean(e), len(e)
x = [m for m, _ in v.values()]
print(f"   {100 * np.mean(x):.0f}% on the right, {sum(m > .5 for m in x)} of {len(x)}, one-sided p {p1(x):.4f}; " + ", ".join(f"{w} {100 * m:.0f} ({n})" for w, (m, n) in v.items()))
