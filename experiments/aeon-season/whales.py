"""Clicks, trains of one whale and the species rule for AEON's four-channel files. No part of it compares two whales.

Clicks and directions: adeon-onsets/acoustic.py (T-1152). A train: clicks from one direction, with the regular intervals of
beat_pace.py (T-1171). Species, from the one-minute 512 kHz files just before and just after a file:
clear:  at least 12 evenly spaced clicks (0.3 to 1.5 s) are strongest below 16.5 kHz, stand 8 dB over the noise there and lose
        15 dB or more towards 24-40 kHz, where dolphins, pilot and beaked whales are strongest
likely: such clicks are too faint for the last two limits, or the file holds 100 clicks in trains
thin:   neither
"""

import base64
import hashlib
import io
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

UP = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(UP), str(UP / "adeon-onsets")]
import beat_pace as bp

BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FS = 16000
ARM, RMS, CC = (4.6, 5.9), 0.2, 0.45  # samples, samples, correlation: a plane wave across the four channels
SAME, MERGE = 8.0, 0.025  # degrees and s: later clicks this close from one direction are repeats
GATE, KEEP = 6.5, 0.85  # degrees to a track's running direction, and the weight of its past (both as in T-1060)
SPERM = 6.0  # dB, least median of 1-4.5 over 6.5-7.8 kHz for a track, the sperm whale rule of T-1060
ECHO, REACH, SHARE = 0.005, 3.0, 0.2  # s, s, share of clicks: a track that repeats another at one lag is its echo,
SLOPES = np.arange(-2.0, 2.01, 0.1) / 1000  # also if the lag drifts by up to 2 ms/s, as it can when a whale dives
API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
LOW, HIGH = (3000, 16000), (22000, 120000)  # Hz
EVEN, STEP, LIKE = 0.08, (0.3, 1.5), 10.0  # share of the step; s; dB between clicks of one train
CHAIN, PEAK, OVER, DROP, TRACKED = 12, 16.5, 8.0, 15.0, 100  # clicks; kHz; dB; dB; clicks
DOLPHINS = 100  # high clicks in the two minutes


def angle(a, b):
    return np.degrees(np.arccos(np.clip(np.sum(np.asarray(a) * b, axis=-1), -1, 1)))


def follow(time, u):
    """Chain clicks by direction alone."""
    alive, done = [], []
    for i, t in enumerate(time):
        done += [k for k in alive if t - k[0] > bp.FORGET]
        alive = [k for k in alive if t - k[0] <= bp.FORGET]
        off = angle(np.array([k[1] for k in alive]), u[i]) if alive else np.array([np.inf])
        j = int(np.argmin(off))
        if off[j] < GATE:
            k = alive[j]
            v = KEEP * k[1] + (1 - KEEP) * u[i]
            k[0], k[1] = t, v / np.linalg.norm(v)
            k[2].append(i)
        else:
            alive.append([t, u[i], [i]])
    return [np.array(k[2]) for k in done + alive if len(k[2]) >= bp.LEAST]


def train(name, c, start=0.0):
    """A bp.Train whose direction is a unit vector per bin."""
    x = bp.Train(name, c[:, 0] + start, np.zeros(len(c)))
    bins = ((c[:, 0] + start) // bp.BIN).astype(int)
    x.way = {int(b): (m := np.median(c[bins == b, 4:], 0)) / np.linalg.norm(m) for b in np.unique(bins)}
    x.up, x.level, x.ratio = float(np.median(c[:, 6])), float(np.median(c[:, 1])), float(np.median(c[:, 2]))
    return x


def share(a, b):
    """Largest share of the clicks of the sparser train that have a click of the other at one, steadily drifting lag."""
    if min(len(a), len(b)) < 5:
        return 0.0
    lag, at = (b[:, None] - a[None]).ravel(), np.repeat(b - b.mean(), len(a))
    near = np.abs(lag) <= REACH
    lag = np.sort(lag[near][None] - SLOPES[:, None] * at[near][None], axis=1)
    most = max((np.searchsorted(x, x + ECHO, "right") - np.arange(len(x))).max(initial=0) for x in lag)
    return float(most / min(len(a), len(b)))


def echoes(A, B, w):
    """Does one of two tracks repeat the other in this window?"""
    lo, hi = w * bp.WINDOW * bp.BIN, (w + 1) * bp.WINDOW * bp.BIN
    return share(A.t[(A.t >= lo) & (A.t < hi)], B.t[(B.t >= lo) & (B.t < hi)]) >= SHARE


def without_echoes(x):
    """Drop every track that repeats a longer one in at least half of the windows they share."""
    kept = []
    for B in sorted(x, key=lambda q: -len(q.t)):
        for A in kept:
            both = sorted({w[0] for w in A.windows} & {w[0] for w in B.windows})
            if both and np.mean([echoes(A, B, w) for w in both]) >= 0.5:
                break
        else:
            kept.append(B)
    return kept


def tracks(c, start=0.0):
    out = [train(n, c[i], start) for n, i in enumerate(follow(c[:, 0], c[:, 4:]))]
    return without_echoes([x for x in out if x.ratio >= SPERM and x.windows])


def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as f:
                return f.read()
        except OSError:
            if k == tries - 1:
                raise
            time.sleep(2**k)


def clicks(x):
    """Rows of time (s), level (dB over the noise), middle over high band (dB), low over middle (dB), direction."""
    import acoustic

    d = acoustic.detect(x)
    d = d[(d[:, 4] > ARM[0]) & (d[:, 4] < ARM[1]) & (d[:, 5] <= RMS) & (d[:, 6] >= CC)]
    rows = np.column_stack([d[:, 0] / FS, 20 * np.log10(d[:, 7]), d[:, 8], d[:, 9], d[:, 1:4] / d[:, 4:5]])
    keep, kept = [], []
    for i, r in enumerate(rows):
        kept = [j for j in kept if r[0] - rows[j, 0] < MERGE]
        if not any(angle(r[4:], rows[j, 4:]) <= SAME for j in kept):
            keep.append(i)
            kept.append(i)
    return rows[keep]


def audio(row):
    import soundfile as sf

    raw = get(BUCKET + urllib.parse.quote(row["path"]))
    if base64.b64encode(hashlib.md5(raw).digest()).decode() != row["md5"]:
        raise ValueError(f"MD5 mismatch {row['path']}")
    x, fs = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
    if fs != FS or x.shape[1] != 4:
        raise ValueError(f"format {row['path']}")
    return x


def peaks(x, fs, band, up, dead):
    """Samples and levels (dB over the median) of clicks in a band."""
    from scipy.signal import butter, find_peaks, sosfiltfilt

    y, k = sosfiltfilt(butter(3, band, "bandpass", fs=fs, output="sos"), x), int(fs * 0.0002)
    e = (y[: len(y) // k * k].reshape(-1, k) ** 2).mean(1)
    floor = np.median(e) / 0.7
    p = find_peaks(e, height=floor * up, distance=int(dead * fs / k))[0]
    return p * k + k // 2, 10 * np.log10(e[p] / floor)


def chained(t, level):
    """Which clicks belong to four evenly spaced ones of like level?"""
    mark = np.zeros(len(t), bool)
    for i in range(len(t)):
        for j in range(i + 1, len(t)):
            step = t[j] - t[i]
            if step > STEP[1]:
                break
            if step < STEP[0] or abs(level[j] - level[i]) > LIKE:
                continue
            got = [i, j]
            while len(got) < 4:
                due = 2 * t[got[-1]] - t[got[-2]]
                near = [q for q in range(*np.searchsorted(t, [due - EVEN * step, due + EVEN * step])) if q > got[-1] and abs(level[q] - level[i]) < LIKE]
                if not near:
                    break
                got.append(min(near, key=lambda q: abs(t[q] - due)))
            if len(got) == 4:
                mark[got] = True
    return mark


def minute(x, fs):
    """Counts and levels of one minute, in the order of NAMES without the first."""
    x = x - x.mean()
    p, level = peaks(x, fs, LOW, 15, 0.03)
    many = len(peaks(x, fs, HIGH, 40, 0.002)[0])
    good = (p > 0.05 * fs) & (p < len(x) - 0.05 * fs)
    p, level = p[good], level[good]
    m = chained(p / fs, level) if 4 <= len(p) <= 3000 else np.zeros(len(p), bool)
    if m.sum() < 8:
        return len(p), int(m.sum()), np.nan, np.nan, np.nan, many
    q = p[m][np.argsort(-level[m])[: max(8, int(0.7 * m.sum()))]]
    n, w, before = 4096, np.hanning(4096), int(0.012 * fs)
    s, o = (np.mean([abs(np.fft.rfft(x[i - n // 4 - b : i - n // 4 - b + n] * w)) ** 2 for i in q], 0) for b in (0, before))
    f = np.fft.rfftfreq(n, 1 / fs) / 1000
    thirds = 2 ** (np.arange(0, 22) / 3)
    net = [(s - o)[(f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))].sum() for c in thirds]
    db = [10 * np.log10(max(s[k].sum() / o[k].sum() - 1, 1e-3)) for a, b in ((4, 8), (8, 16), (24, 40)) for k in [(f >= a) & (f < b)]]
    return len(p), int(m.sum()), float(thirds[int(np.argmax(net))]), max(db[:2]), db[2], many


def grade(minutes, tracked):
    low = [m for m in minutes if m[2] >= CHAIN and m[3] < PEAK]
    if any(m[4] >= OVER and m[4] - m[5] >= DROP for m in low):
        return "clear"
    return "likely" if low or tracked >= TRACKED else "thin"


def neighbours(path, seconds):
    """The last 512 kHz file that starts in the 130 s before the file, and the first in the 130 s after its end."""
    head, name = path.split("/audio/AMAR")
    head, (recorder, at) = head.replace(".1-2-3-4.16000", ".1.512000") + "/audio/", ("AMAR" + name).split(".")[:2]
    at, found = datetime.strptime(at, "%Y%m%dT%H%M%SZ"), []
    for hour in sorted({f"{at + timedelta(seconds=s):%Y%m%dT%H}" for s in (-130, seconds + 130)}):
        q = {"prefix": f"{head}{recorder}.{hour}", "fields": "items(name)"}
        found += [i["name"] for i in json.loads(get(API + urllib.parse.urlencode(q))).get("items", [])]
    off = sorted(((datetime.strptime(n.split(".")[-2], "%Y%m%dT%H%M%SZ") - at).total_seconds(), n) for n in found)
    return [q for q in off if -130 <= q[0] < 0][-1:] + [q for q in off if 0 < q[0] < seconds + 130][:1]
