"""Clicks with a direction from ADEON's four-channel recordings, and dates joined into encounters. No command line.

Copied unchanged from the corrected adeon_codas.py of #1524 (commit 5c422de72), so that nothing here waits for that pull
request: get, clicks, angle, encounters, mixed, unshare. The detector itself is adeon-onsets/acoustic.py (T-1152).
"""

import sys
import time
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "adeon-onsets"))

BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FS = 16000
ARM, RMS, CC = (4.6, 5.9), 0.2, 0.45  # samples, samples, correlation: a plane wave across the four channels
SAME = 8.0  # degrees between clicks of one run
MERGE = 0.025  # s; later clicks this close from one direction are repeats


def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as f:
                return f.read()
        except OSError:
            if k == tries - 1:
                raise
            time.sleep(2**k)


def angle(a, b):
    return np.degrees(np.arccos(np.clip(np.sum(np.asarray(a) * b, axis=-1), -1, 1)))


def clicks(x):
    """Rows of time (s), level (dB over the noise), middle over high band (dB), low over middle (dB), direction."""
    import acoustic  # needs scipy and soundfile, which the scorer does not

    d = acoustic.detect(x)
    d = d[(d[:, 4] > ARM[0]) & (d[:, 4] < ARM[1]) & (d[:, 5] <= RMS) & (d[:, 6] >= CC)]
    u = d[:, 1:4] / d[:, 4:5]
    rows = np.column_stack([d[:, 0] / FS, 20 * np.log10(d[:, 7]), d[:, 8], d[:, 9], u])
    keep, kept = [], []
    for i, r in enumerate(rows):  # later pulses and near reflections of a click come from its direction at once
        kept = [j for j in kept if r[0] - rows[j, 0] < MERGE]
        if not any(angle(r[4:], rows[j, 4:]) <= SAME for j in kept):
            keep.append(i)
            kept.append(i)
    return rows[keep]


def encounters(days):
    """Dates at most two days apart are one encounter, whichever recorder heard it. {date: first date}"""
    out, first, last = {}, None, None
    for day in sorted(days):
        d = datetime.fromisoformat(day)
        first = day if last is None or (d - last).days > 2 else first
        out[day], last = first, d
    return out


def mixed(split):
    """Encounters of one site that have both development and held-out dates. split: {date: part}"""
    met, parts = encounters(split), defaultdict(set)
    for day, part in split.items():
        parts[met[day]].add(part)
    return {e for e, p in parts.items() if {"dev", "held"} <= p}


def unshare(split):
    """Held-out dates of an encounter that also has a development date become "shared". They are not scored."""
    met, bad = encounters(split), mixed(split)
    return {d: "shared" if part == "held" and met[d] in bad else part for d, part in split.items()}
