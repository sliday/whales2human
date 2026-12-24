"""The programs as they stand, on tags not opened before. See plan-3.md.

Usage: python3 -I experiments/sleeping-heart/new.py DIR clall.txt
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd

here = pathlib.Path(__file__)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


o, rest = module("offwhale", here.with_name("offwhale.py")), module("rest", here.parent.parent / "asleep" / "rest.py")
s, rng = o.s, np.random.default_rng(11)
clicks = pd.read_csv(sys.argv[2], sep=" ", usecols=["sss", "tag"], index_col=None)
total = {k: [] for k in ("rest", "short rest", "glide", "off")}
faster = []


def look(a, fs, copies=200):
    e = s.envelope(s.band(a, fs), fs)
    h, t = s.beat(e, fs)
    null = np.sort([s.beat(s.shuffled(e, fs, rng), fs)[0] for _ in range(copies)])
    return h, 60 / t, h > null[-max(1, copies // 100)]


for path in sorted(pathlib.Path(sys.argv[1]).glob("sw*prh*.mat")):
    tag = re.match(r"(sw\d\d_\d+[a-d])", path.name)[1]
    fs, A, p = s.load(sys.argv[1], tag)
    z, pitch = rest.load(path)
    c = clicks.sss[clicks.tag == tag].values
    rise = o.final_rise(p, A, fs)
    stop = rise[0] if rise else len(p) / fs
    print(f"{tag}: {len(p) / fs / 3600:.1f} h, clicks listed {len(c)}, off the whale {'from %d s' % stop if rise else 'not seen'}")
    for r in rest.rests(z, pitch).itertuples():
        n = r.end - r.start
        if r.start > stop or n < 180:
            continue
        h, rate, yes = look(A[int((r.start + 60) * fs):int((r.end - 60) * fs)], fs)
        total["rest" if n >= 500 else "short rest"].append((yes, rate))
        print(f"   rest at {r.start:6.0f} s, {n:5.0f} s, {np.median(z[int(r.start):int(r.end)]):4.0f} m: {rate:5.1f} a minute, height {h:.2f}{' beat' if yes else ''}")
    for a, b in o.glides(p, A, fs, c, stop) if len(c) else []:
        h, rate, yes = look(A[a:b], fs)
        total["glide"].append((yes, rate))
        note, w = "", int(60 * fs)
        if yes and b - a >= 240 * fs:
            q = []
            for i in range(a, b - w + 1, w // 2):
                hh, tt = s.beat(s.envelope(s.band(A[i:i + w], fs), fs), fs)
                if hh > .2 and .6 < 60 / tt / rate < 1.6:
                    q.append((np.median(p[i:i + w]), 60 / tt))
            if len(q) >= 4:
                q.sort()
                k = max(1, len(q) // 3)
                up, down = np.median([x[1] for x in q[:k]]), np.median([x[1] for x in q[-k:]])
                faster.append(up > down)
                note = f", upper third {up:.1f}, lower {down:.1f}"
        print(f"   glide at {a / fs:6.0f} s, {(b - a) / fs:4.0f} s, {np.median(p[a:b]):4.0f} m: {rate:5.1f} a minute, height {h:.2f}{' beat' if yes else ''}{note}")
    if rise:
        for a in np.arange(rise[0] + 120, rise[1] - 240, 240):
            h, rate, yes = look(A[int(a * fs):int((a + 240) * fs)], fs, 100)
            total["off"].append((yes, rate))
for k, v in total.items():
    print(f"{k}: a beat in {sum(x[0] for x in v)} of {len(v)}" + (f", between 8 and 20 a minute {sum(x[0] and 8 <= x[1] <= 20 for x in v)}" if v else ""))
print(f"long glides faster near the surface: {sum(faster)} of {len(faster)}")
