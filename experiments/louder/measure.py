"""Level of every annotated coda on the tags with public sound. Knows nothing of who called before. See plan.md.

Usage: python3 -I experiments/louder/measure.py S19A.csv S07_DIR S04_DIR OUT.csv
With - in place of S07_DIR only the files of S04_DIR are measured.
Needs NumPy, SciPy, pandas, xlrd and soundfile.
"""
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io.wavfile
import scipy.signal
import soundfile

table, clips, sheets = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])


def band(x, fs):
    return scipy.signal.sosfiltfilt(scipy.signal.butter(4, (2000, 20000), "bandpass", fs=fs, output="sos"), x, axis=0)


def level(raw, y, fs, clicks, others):
    """Median level of clicks in dB re full scale and the share of clipped ones. Clicks within 20 ms of another train are skipped."""
    v, cut, tail, tailcut, used = [], [], [], [], 0
    for t in clicks:
        if len(others) and np.abs(others - t).min() < .020:
            continue
        i = int(t * fs)
        a, b = max(i - int(.003 * fs), 0), min(i + int(.003 * fs), len(y))
        if b - a < .004 * fs:
            continue
        top = a + int(np.argmax(np.abs(y[a:b]).max(1)))
        s, e = max(top - int(.001 * fs), 0), min(top + int(.004 * fs), len(y))
        v.append(10 * np.log10((y[s:e] ** 2).mean() + 1e-12))
        cut.append(np.abs(raw[s:e]).max() >= .999)
        # the later pulses of the same click, 5 to 14 ms after the loudest one, clip far less often
        s, e = top + int(.005 * fs), min(top + int(.014 * fs), len(y))
        tail.append(10 * np.log10((y[s:e] ** 2).mean() + 1e-12) if e - s > .005 * fs else np.nan)
        tailcut.append(e > s and np.abs(raw[s:e]).max() >= .999)
        used += 1
    if used < 2:
        return np.nan, np.nan, np.nan, np.nan, used
    v = np.where(cut, np.inf, v)  # a clipped click is louder than we can tell
    return np.median(v), np.mean(cut), np.nanmedian(np.where(tailcut, np.inf, tail)), np.mean(tailcut), used


rows = []
d = pd.read_csv(table).iloc[:218]
# Clips follow the recording, then the caller, then the line, as @egbred found in #748 and #914. Clip 1390 has no row.
order = d.assign(line=np.arange(218), part=d.REC.map({r: i for i, r in enumerate(d.REC.unique())})).sort_values(["part", "Whale", "line"]).line.values
number = dict(zip(order, [c for c in range(1204, 1423) if c != 1390]))
gaps = d[[f"ICI{k}" for k in range(1, 41)]].fillna(0).values
trains = [t + np.r_[0, np.cumsum(g[g > 0])] for t, g in zip(d.TsTo.values, gaps)]
fits = []
for i, train in enumerate(trains if sys.argv[2] != "-" else []):
    # clips begin 0.5 s before the first click (T-1011)
    fs, x = scipy.io.wavfile.read(clips / f"{number[i]}.wav")
    x = x / 32768
    y = band(x, fs)
    loud = scipy.ndimage.maximum_filter1d(np.log10(np.abs(y).max(1) + 1e-6), int(.002 * fs))
    at = np.round((train - train[0]) * fs).astype(int)
    tries = np.arange(int(.490 * fs), int(.510 * fs))
    fit = np.mean([loud[np.minimum(k + tries, len(y) - 1)] for k in at], 0)
    s = int(tries[np.argmax(fit)])
    fits.append(fit.max() - np.median(loud))
    zero = train[0] - s / fs
    others = np.concatenate([t for j, t in enumerate(trains) if j != i]) - zero
    v = level(x, y, fs, train - zero, others[(others > -1) & (others < len(y) / fs + 1)])
    rows.append(("sw061b", "table", train[0], train[-1], int(d.Focal.iloc[i] == 1), *v, round(s / fs, 4)))
if fits:
    print(f"sw061b: codas {len(fits)}, clicks stand {10 * np.median(fits) * 2:.0f} dB above the middle of the clip (lowest {20 * min(fits):.0f})")
for path in sorted(sheets.glob("*.flac")):
    t = pd.read_excel(path.with_suffix(".xls"), sheet_name=0)
    t.columns = [str(c).strip() for c in t.columns]
    first = list(t.columns).index("ToA [sec]")
    n = t["Coda size"].astype(int).values
    times = [t.iloc[k, first:first + n[k]].astype(float).values for k in range(len(t))]
    x, fs = soundfile.read(path, always_2d=True)
    y = band(x, fs)
    for k, train in enumerate(times):
        others = np.concatenate([q for j, q in enumerate(times) if j != k] or [np.zeros(0)])
        rows.append((path.stem[:6], path.stem, train[0], train[-1], int(t["Focal"].iloc[k] == 1), *level(x, y, fs, train, others), 0))
r = pd.DataFrame(rows, columns=["tag", "clip", "on", "off", "wearer", "peak", "clipped", "tail", "tail_clipped", "clicks", "start"]).round({"on": 3, "off": 3, "peak": 2, "clipped": 3, "tail": 2, "tail_clipped": 3})
r.to_csv(sys.argv[4], index=False)
print(r[r.wearer == 1].groupby("tag").agg(codas=("peak", "size"), measured=("peak", "count"), peak_clipped=("peak", lambda v: int(np.isinf(v).sum())), tail_clipped=("tail", lambda v: int(np.isinf(v).sum()))))
