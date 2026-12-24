"""After the score: does the body swing at the beat? Usage: swing.py S06_DIR

Low-frequency motion (0.08 to 0.6 Hz) of acceleration, pitch, roll and depth: its power at the beat frequency against
the frequencies around it, before and after the turn, and whether its own strongest frequency follows the beat.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

sys.argv.append("--none")
spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(8)
rows = []
for r in [r for r in s.rests(s.TURN) if r[2] not in s.WEAK]:
    fs, hp, tag, u, a, d, t = r
    m = scipy.io.loadmat(next(pathlib.Path(sys.argv[1]).glob(f"{tag}prh*.mat")), variable_names=["Aw", "p", "Mw"])
    A, p, M = np.nan_to_num(m["Aw"]), np.nan_to_num(m["p"].ravel()), np.nan_to_num(m["Mw"])
    for side, (lo, hi) in enumerate(((max(a + 30, t - 200), t - 30), (t + 30, t + 200))):
        i = slice(int(lo * fs), int(hi * fs))
        beat = s.rate(hp[i], fs, u) / 60
        n = int(60 * fs)
        rel = []
        for x in (*A[i].T, p[i], *M[i].T):
            f, w = sg.welch(sg.detrend(x), fs, nperseg=n, noverlap=n // 2, nfft=4 * n)
            around = (np.abs(f - beat) < .09) & (np.abs(f - beat) > .03)
            rel.append(10 * np.log10(w[np.argmin(np.abs(f - beat))] / np.median(w[around])))
        f, w = sg.welch(sg.detrend(A[i], axis=0), fs, nperseg=n, noverlap=n // 2, nfft=4 * n, axis=0)
        k = (f > .08) & (f < .5)
        flat = np.log(w[k].sum(1))
        flat = flat - np.polyval(np.polyfit(np.log(f[k]), flat, 2), np.log(f[k]))
        rows.append((tag, a, side, 60 * beat, *rel, 60 * f[k][np.argmax(flat)]))
rows = np.array([x[2:] for x in rows], float)
names = ["ax", "ay", "az", "depth", "mx", "my", "mz"]
for side, word in ((0, "head down"), (1, "head up")):
    q = rows[rows[:, 0] == side]
    print(f"{word}: power of slow motion at the beat frequency over its surroundings, dB: " + ", ".join(f"{n} {v:+.1f}" for n, v in zip(names, np.nanmean(q[:, 2:9], 0))))
q0, q1 = rows[rows[:, 0] == 0], rows[rows[:, 0] == 1]
print("beat before and after:", np.round(np.c_[q0[:, 1], q1[:, 1]], 1).tolist())
print("strongest slow motion before and after, a minute:", np.round(np.c_[q0[:, -1], q1[:, -1]], 1).tolist())
change = np.log(q1[:, 1] / q0[:, 1]), np.log(q1[:, -1] / q0[:, -1])
print(f"change of the slow motion {100 * change[1].mean():+.0f}% (median {100 * np.median(change[1]):+.0f}%), correlation with the change of the beat {np.corrcoef(*change)[0, 1]:+.2f}")
