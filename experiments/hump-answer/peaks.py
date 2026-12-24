"""Arrival lag and loudness of each call on two tags.

Usage: python3 -I peaks.py DIR ZIP_A ZIP_B OUT.csv      (NumPy, SciPy, pandas)
For each call held by both tags: time on each tag, the four highest peaks of the correlation of the two sounds (150 to 2,000 Hz, spectra divided
by the 0.7th power of their size), lags in ms within 100 ms, heights relative to the highest, and the level on A minus the level on B in dB.
The level is the 90th percentile of the power in pieces of 20 ms minus the 10th, so that steady noise of the water counts less.
"""
import importlib.util
import io
import pathlib
import re
import sys
import zipfile

import numpy as np
import pandas as pd
import scipy.io.wavfile
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def sounds(path):
    z, out = zipfile.ZipFile(path), {}
    for i in z.infolist():
        m = re.search(r"mn\d\d_\d+[a-c]_([\d.]+)_([\d.]+)_.*\.wav$", i.filename)
        if m and "MACOSX" not in i.filename:
            out[float(m[1])] = i
    return z, np.array(sorted(out)), out


def read(z, i):
    fs, x = scipy.io.wavfile.read(io.BytesIO(z.read(i)))
    x = (x[:, 0] if x.ndim > 1 else x) / 2 ** 15
    q = fs // 8000
    x = sg.resample_poly(x - x.mean(), 1, q)
    y = sg.sosfiltfilt(sg.butter(4, [150, 2000], "band", fs=fs / q, output="sos"), x)
    w = int(.02 * fs / q)
    e = (y[:len(y) // w * w].reshape(-1, w) ** 2).mean(1)
    return x, fs / q, 10 * np.log10(max(np.percentile(e, 90) - np.percentile(e, 10), 1e-14))


if __name__ == "__main__":
    a, b = (re.search(r"mn\d\d_\d+[a-c]", v)[0] for v in sys.argv[2:4])
    d = s.table(sys.argv[1])
    off = s.offset(d[d.tag == a].t.to_numpy(), d[d.tag == b].t.to_numpy())[0]
    (za, ta, fa), (zb, tb, fb) = sounds(sys.argv[2]), sounds(sys.argv[3])
    rows = []
    for t in ta:
        k = np.argmin(np.abs(tb - t - off))
        if abs(tb[k] - t - off) > .4:
            continue
        (x, fs, la), (y, _, lb) = read(za, fa[t]), read(zb, fb[tb[k]])
        n = 2 * max(len(x), len(y))
        f = np.fft.rfftfreq(n, 1 / fs)
        g = np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)) * ((f > 150) & (f < 2000))
        e = np.abs(sg.hilbert(np.fft.irfft(g / (np.abs(g) ** .7 + 1e-30), n)))
        row, first = [t, tb[k], round(la - lb, 1)], e.max()
        for _ in range(4):
            i = int(e.argmax())
            lag = (i if i < n / 2 else i - n) / fs
            row += [round(1000 * ((tb[k] - t + lag) % .1), 3), round(e[i] / first, 2)]
            e[np.arange(i - 8, i + 9) % n] = 0
        rows.append(row)
    pd.DataFrame(rows, columns=["t_a", "t_b", "louder_a", "lag1", "h1", "lag2", "h2", "lag3", "h3", "lag4", "h4"]).to_csv(sys.argv[4], index=False)
    print(a, b, len(rows))
