"""T-1045. Stream both #70 peak lists for seven receivers in one FLAC pass."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage, signal
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bottom_pressure import MS, RATE, Peak

STEP = RATE // 10
BAND = signal.butter(4, (4000, 20000), "bandpass", fs=4*RATE, output="sos")
DEC19 = "2023-12-19--22-00-00.flac"
DEC21 = "2023-12-21--22-00-00.flac"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def detect(s, start, lo, hi):
    """50 kHz ticks. The padding supplies background, centered RMS and peak support."""
    r = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(s*s, 25)))
    j = np.flatnonzero(ndimage.maximum_filter1d(r, 6*MS+1) == r)
    j = j[(j >= lo) & (j < hi) & (r[j] > 0)]
    if not len(j):
        return []
    bg_idx, which = np.unique((j-RATE-13)//STEP, return_inverse=True)
    windows = np.lib.stride_tricks.sliding_window_view(r, RATE)[::STEP]
    bg = np.median(windows[bg_idx], axis=1)[which]
    width = 25*MS
    found = []
    for i in np.flatnonzero((r[j] >= 2.3*bg) & (bg > 0)):
        t = int(j[i])
        off = int(np.argmax(r[t-width:t+width+1])) - width
        if r[t+off] == r[t]:
            off = 0
        found.append(Peak(t+start, float(r[t]), float(r[t]/bg[i]), off))
    return found


def extract(path, start):
    """Filter continuously. Analyze 10 s pieces, carrying two seconds across seams."""
    out = [[] for _ in range(7)]
    state = np.zeros((len(BAND), 7, 2))
    tail = np.empty((7, 0))
    with sf.SoundFile(path) as f, ThreadPoolExecutor(4) as workers:
        if (f.samplerate, f.channels, len(f)) != (4*RATE, 7, 600*4*RATE):
            raise ValueError(path.name)
        f.seek(start*f.samplerate)
        for sec in range(start, 600, 10):
            block = np.empty((7, 10*RATE))
            for i in range(10):
                x = f.read(4*RATE, dtype="float32")
                z, state = signal.sosfilt(BAND, x.T, zi=state)
                block[:, i*RATE:(i+1)*RATE] = z[:, ::4]
            data = np.hstack((tail, block))
            first = sec*RATE-tail.shape[1]
            lo = tail.shape[1]-STEP if sec > start else 11*STEP
            hi = data.shape[1]-STEP
            jobs = [workers.submit(detect, s, first, lo, hi) for s in data]
            for channel, job in zip(out, jobs):
                channel.extend(job.result())
            tail = data[:, -2*RATE:].copy()
    return out


def strong(channels):
    return [[p for p in c if p.ratio >= 2.8 and not p.stronger] for c in channels]
