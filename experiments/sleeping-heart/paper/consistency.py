"""Consistency checks made while drafting the paper. Nothing here was planned before the data were seen.

Usage: python3 -I consistency.py S06_DIR
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np

E = str(pathlib.Path(__file__).resolve().parents[1]) + "/"
spec = importlib.util.spec_from_file_location("offwhale", E + "offwhale.py")
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)
s = o.s
D = sys.argv[1]

a = {(m[1], int(m[2])): float(m[3]) for m in re.finditer(r"(sw\S+) rest at\s+(\d+) s: beat\s+([\d.]+)", open(E + "results/real.txt").read())}
b = {(m[1], int(m[2])): (float(m[3]), float(m[4])) for m in re.finditer(r"(sw\S+) rest at\s+(\d+):\s+([\d.]+) a minute.*p ([\d.]+)", open(E + "results/check.txt").read())}
print("second program against the first, printed rates")
both = only = agree = 0
for k in a:
    near, seen = abs(a[k] - b[k][0]) <= 1.0001, b[k][1] <= .01
    agree += near
    both += near and seen
    only += seen and not near
    if not near or not seen:
        print("  ", k, "first", a[k], "second", b[k][0], "p", b[k][1], "agrees" if near else "DIFFERS", "detected" if seen else "not detected")
print(f"rests {len(a)}, rates within 1 a minute {agree}, detected {both + only}, detected and within 1 a minute {both}, detected at another rate {only}")

rng = np.random.default_rng(11)
print("windows of 240 s asleep, same grid as after.py, same rule as off the whale (higher than all 100 shuffled copies)")
total = hits = near = 0
for tag, rests in {**s.SEEN, **s.HELD}.items():
    fs, A, p = s.load(D, tag)
    w = int(240 * fs)
    m = np.zeros(len(p), bool)
    dep, push, dur = [], [], 0
    rates = []
    for x, d in rests:
        m[int(x * fs):int((x + d) * fs)] = True
        q = slice(int((x + 60) * fs), int((x + d - 60) * fs))
        hp = s.band(A[q], fs)
        e = s.envelope(hp, fs)
        t = s.beat(e, fs)[1]
        rates.append(60 / t)
        dep.append(np.median(p[q]))
        dur += d
        sh = s.shape(hp, e, fs, t)
        if sh:
            push.append(1000 * np.linalg.norm(sh[0], axis=1).max())
    r = np.median(rates)
    n = h = c = 0
    for i in range(0, len(p) - w, w):
        if m[i:i + w].all():
            e = s.envelope(s.band(A[i:i + w], fs), fs)
            H, t = s.beat(e, fs)
            ok = H > max(s.beat(s.shuffled(e, fs, rng), fs)[0] for _ in range(100))
            n, h, c = n + 1, h + ok, c + (ok and abs(60 / t / r - 1) < .1)
    total, hits, near = total + n, hits + h, near + c
    print(f"   {tag}: {h} of {n}, within 10% of the usual rate {c} | median depth of rests {min(dep):.0f} to {max(dep):.0f} m, time in rests {dur} s, peak of the mean push {min(push):.2f} to {max(push):.2f} mg")
print(f"   all: {hits} of {total}, within 10% {near}")
