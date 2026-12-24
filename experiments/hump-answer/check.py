"""Second program, no shared code: does the source of the sound move when the marked caller changes?

Usage: python3 -I check.py DIR ZIP_A ZIP_B      (NumPy, SciPy)
Two neighbouring files of tag A, less than 4 s apart, and their partners on tag B. The sound of both tags is laid on top of each other in the band
200 to 1,200 Hz by plain correlation, without any division of the spectrum. Compared: the lag of the first call and of the second, within 100 ms.
Partners are found by the nearest start after the most common difference of the start times.
"""
import csv
import io
import re
import sys
import wave
import zipfile

import numpy as np
from scipy.signal import butter, correlate, decimate, sosfilt


def tag(path):
    name = re.search(r"mn\d\d_\d+[a-c]", path)[0]
    with open(f"{sys.argv[1]}/{name}_focal_classification_final.csv") as f:
        mark = {round(float(r[1]), 1): r[4].strip() for r in list(csv.reader(f))[1:]}
    z = zipfile.ZipFile(path)
    files = {}
    for n in z.namelist():
        m = re.search(name + r"_([\d.]+)_[\d.]+_.*wav$", n)
        if m and "__MACOSX" not in n:
            files[round(float(m[1]), 1)] = n
    return z, files, mark


def sound(z, n):
    w = wave.open(io.BytesIO(z.read(n)))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels())[:, 0].astype(float)
    return sosfilt(BAND, decimate(x, 8, ftype="fir")), w.getframerate() / 8


BAND = butter(3, [200, 1200], "band", fs=8000, output="sos")
(za, fa, ma), (zb, fb, mb) = tag(sys.argv[2]), tag(sys.argv[3])
A, B = np.array(sorted(fa)), np.array(sorted(fb))
diff = np.round((B[None] - A[:, None]).ravel(), 1)
v, n = np.unique(diff, return_counts=True)
top = v[np.argmax(np.convolve(n, np.ones(3), "same") * (np.convolve(np.diff(v, prepend=v[0]) < .15, np.ones(3), "same") > 0))]
lag, who = {}, {}
for t in A:
    u = B[np.argmin(np.abs(B - t - top))]
    if abs(u - t - top) > .35:
        continue
    (x, fs), (y, _) = sound(za, fa[t]), sound(zb, fb[u])
    c = correlate(y, x) / np.sqrt((x @ x) * (y @ y))
    i = int(np.argmax(c))
    if c[i] > .45:
        lag[t] = 1000 * (u - t + (i - len(x) + 1) / fs)
        own = {"a" if ma.get(t) in ("focal", "pfocal") else "", "b" if mb.get(u) in ("focal", "pfocal") else ""} - {""}
        who[t] = own.pop() if len(own) == 1 else "?"
T = np.array(sorted(lag))
same, change = [], []
for t, u in zip(T[:-1], T[1:]):
    if u - t < 4 and "?" not in (who[t], who[u]):
        d = abs((lag[u] - lag[t] + 50) % 100 - 50)
        (same if who[t] == who[u] else change).append(d)
f = lambda v: f"{np.sum(np.array(v) < 1.5)} of {len(v)}"
print(f"{sys.argv[2].split('/')[-1][:9]} {sys.argv[3].split('/')[-1][:9]}: marked caller the same, lag kept {f(same)}; marked caller changes, lag kept {f(change)}")
