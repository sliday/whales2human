"""Reproduce the two exploratory S04 contrasts. See plan.md for selection."""
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt


FS = 60000
CASES = [
    ("sw140a_Coda_3.flac",
     "589fc7c78ce21e9e23f62784ccf7983f14803d216049e96a201e6a5980c6ce4d",
     [41.306, 41.894, 46.603, 47.371]),
    ("sw143a_Coda_8.flac",
     "3aecb39d9218477a42153c017d31fa514a5a0923df82f20452b76c459148277d",
     [55.571, 59.679, 61.428, 65.022]),
]


def groups(x, anchors):
    y = sosfiltfilt(butter(3, [2000, 25000], fs=FS, btype="band", output="sos"), x)
    env = np.sqrt(np.maximum(0, uniform_filter1d(y*y, 3)))
    floor = median_filter(env[:len(env)//60*60].reshape(-1, 60).max(1), 1001)
    p = find_peaks(env, distance=2400)[0]
    p = p[(p > 1700) & (p < len(x)-800)]
    p = p[env[p] >= 8*np.maximum(1/32768, floor[p//60])]
    y = sosfiltfilt(butter(3, [3000, 24000], fs=FS, btype="band", output="sos"), x)
    bins = {}
    for k in p:
        ref = y[k+270:k+720]
        windows = np.lib.stride_tricks.sliding_window_view(y[k-30:k+570], 450)[::-1]
        norm = np.linalg.norm(ref)*np.linalg.norm(windows, axis=1)
        scores = abs(windows @ ref)/np.maximum(norm, 1e-18)
        lag = scores.argmax()
        if scores[lag] >= .7:
            bins.setdefault((lag+150)//4, []).append(k)
    runs = []
    for key, times in bins.items():
        for r in np.split(times, np.flatnonzero(np.diff(times) > FS//2)+1):
            if 3 <= len(r) <= 20 and r[-1]-r[0] <= 3*FS:
                runs.append((r[0], key, r))
    runs.sort(key=lambda row: row[0])
    selected = []
    for t in anchors:
        found = [i for i, row in enumerate(runs) if abs(row[0]/FS-t) <= .002]
        if len(found) != 1:
            return None
        selected.append(found[0])
    keys = [runs[i][1] for i in selected]
    if keys[:2] != keys[2:] or keys[0] == keys[1] or any(np.diff(selected) != 1):
        return None
    return [runs[i][2] for i in selected]


def replay(folder, name, digest, anchors):
    raw = (folder/name).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected audio for {name}")
    pcm = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", "pipe:0", "-f", "f32le", "-"],
        input=raw,
    )
    x = np.frombuffer(pcm, "<f4").astype(float)
    runs = groups(x, anchors)
    if runs is None:
        print(name, "abstain: missing or ambiguous runs")
        return
    chosen = [r[:2] if i < 2 else r[-2:] for i, r in enumerate(runs)]
    if min(np.concatenate(chosen[2:]))-max(np.concatenate(chosen[:2])) < 3000:
        print(name, "abstain: stages too close")
        return
    cuts = {k: x[k-120:k+480] for k in np.concatenate(runs)}
    good = {k for k, cut in cuts.items() if abs(cut).max() < .999}
    kept = [[k for k in r if k in good] for r in runs]
    ok = all(k in good for k in np.concatenate(chosen))
    print(name, "runs", list(map(len, runs)), "clean", list(map(len, kept)))
    print("primary" if ok else "abstain: clipped, descriptive scores only")
    for label, shift in [("spectrum", 0), ("level", 0), ("background", -1800),
                         ("minus1", -60), ("plus1", 60)]:
        values = {}
        for k in cuts:
            z = x[k-120+shift:k+480+shift]
            z = z-z.mean()
            if label == "level":
                values[k] = np.array([np.log(np.sqrt(np.mean(z*z)))])
            else:
                mag = abs(np.fft.rfft(z*np.hanning(600)))[30:201]
                values[k] = mag/np.linalg.norm(mag)
        a, b, c, d = [np.mean([values[k] for k in r], axis=0) for r in chosen]
        dot = (a-b) @ (c-d)
        cosine = dot/(np.linalg.norm(a-b)*np.linalg.norm(c-d))
        print(label, f"dot={dot:.6f} cosine={cosine:.6f}")
        if label == "spectrum" and min(map(len, kept)) >= 2:
            pairs = [[(values[i]+values[j])/2 for i, j in combinations(r, 2)] for r in kept]
            signs = [(u-v) @ (w-z) > 0 for u,v,w,z in product(*pairs)]
            print("clean positive", int(sum(signs)), "of", len(signs))


if __name__ == "__main__":
    for case in CASES:
        replay(Path(sys.argv[1]), *case)
