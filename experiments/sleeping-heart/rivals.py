"""After an independent check from raw data: a stricter chance level, and the tail as a rival. Exploration.

Usage: python3 -I experiments/sleeping-heart/rivals.py S06_DIR clall.txt
1. Height of the beat in every rest against copies with random phases, which keep the spectra of the axes and
   any ringing of the filter. The plan had shuffled pieces of the envelope.
2. Is the beat the stroke of the tail? Stroke rate of the same tag while it swims, against its beat asleep and in glides.
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd
import scipy.signal as sg
import scipy.stats

spec = importlib.util.spec_from_file_location("offwhale", pathlib.Path(__file__).with_name("offwhale.py"))
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)
s, rng = o.s, np.random.default_rng(8)
clicks = pd.read_csv(sys.argv[2], sep=" ", usecols=["sss", "tag"], index_col=None)


def against(a, fs, copies=200):
    hp = s.band(a, fs)
    h, t = s.beat(s.envelope(hp, fs), fs)
    null = np.array([s.beat(s.envelope(s.phases(hp, rng), fs), fs)[0] for _ in range(copies)])
    return h, 60 / t, (1 + np.sum(null >= h)) / (copies + 1), np.quantile(null, .99)


table, good, n, gl = {}, 0, 0, [0, 0]
for path in sorted(pathlib.Path(sys.argv[1]).glob("sw*prh*.mat")):
    tag = re.match(r"(sw\d\d_\d+[a-d])", path.name)[1]
    fs, A, p = s.load(sys.argv[1], tag)
    c = clicks.sss[clicks.tag == tag].values
    rise = o.final_rise(p, A, fs)
    found = o.glides(p, A, fs, c, rise[0] if rise else len(p) / fs) if len(c) else []
    if tag not in o.SLEEP and not found:
        continue
    out = [against(A[int((a + 60) * fs):int((a + k - 60) * fs)], fs) for a, k in o.SLEEP.get(tag, [])]
    if out:
        ok = sum(x[2] < .01 for x in out)
        print(f"{tag} asleep: " + ", ".join(f"{x[1]:.1f} a minute, height {x[0]:.2f} (random phases 99% {x[3]:.2f}){'' if x[2] < .01 else ' NOT ABOVE'}" for x in out))
        if tag not in s.SEEN:
            good, n = good + ok, n + len(out)
    g = [against(A[a:b], fs) for a, b in found]
    gl[0] += sum(x[2] < .01 for x in g)
    gl[1] += len(g)
    # strokes: strongest rhythm of the body between 0.08 and 0.6 Hz in minutes with much sway, before the tag comes off
    end = int((rise[0] if rise else len(p) / fs) * fs)
    lo = sg.sosfiltfilt(sg.butter(2, [.08, .6], "band", fs=fs, output="sos"), A[:end], axis=0)
    w, rates = int(60 * fs), []
    for i in range(0, end - w, w):
        q = lo[i:i + w]
        if np.sqrt((q ** 2).sum(1).mean()) > .06 and np.median(p[i:i + w]) > 50:
            f, P = sg.periodogram(q, fs, window="hann", nfft=8 * w, axis=0)
            k = (f > .1) & (f < .5)
            rates.append(60 * f[k][P[k].sum(1).argmax()])
    table[tag] = dict(stroke=np.median(rates), asleep=np.median([x[1] for x in out]) if out else np.nan, glide=np.median([x[1] for x in g if x[2] < .01] or [np.nan]), minutes=len(rates))
print(f"rests of the held-out tags above random phases (p < .01): {good} of {n}; glides {gl[0]} of {gl[1]}")
t = pd.DataFrame(table).T
print(t.round(1).to_string())
for k in ("asleep", "glide"):
    q = t[["stroke", k]].dropna()
    print(f"stroke rate against the beat {k}: tags {len(q)}, difference {np.mean(q[k] - q.stroke):+.1f} a minute (sd {np.std(q[k] - q.stroke, ddof=1):.1f}), rank correlation {scipy.stats.spearmanr(q.stroke, q[k])[0]:+.2f}")
