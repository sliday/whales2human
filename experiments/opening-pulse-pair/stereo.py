"""Local-window delay check on the reused 120 kHz block. Called by run.py."""
import hashlib
import importlib.util
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt

ROOT = Path(__file__).resolve().parents[1]
for name, expected in {
    "stereo-caller-label.sha256": "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383",
    "stereo_caller_label.py": "6a23ae40261df1416f4505115b59b20ef56d7f2b719966d8f25501ace8d8d95e",
    "stereo_caller_label_posthoc.py": "83014911c77ec0bd382ba690b45c0f65700449d8ae320a3332edeef514a5b502",
}.items():
    if hashlib.sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != expected:
        raise ValueError(f"Changed T-914 input: {name}")
spec = importlib.util.spec_from_file_location("posthoc", ROOT / "stereo_caller_label_posthoc.py")
post = importlib.util.module_from_spec(spec)
spec.loader.exec_module(post)
s = post.S
SOS = butter(4, [2000, 45000], fs=s.FS, btype="bandpass", output="sos")


def measure(raw):
    x = raw / 32768.
    y = sosfiltfilt(SOS, x, axis=0)
    level = np.abs(y).sum(axis=1)
    p = 960 + np.argmax(level[960:1441])
    if np.abs(x[p-60:p+61]).max() >= .999:
        return "clipped"
    if (np.abs(y[p-3:p+4]).max(axis=0) <= 10*np.median(np.abs(y), axis=0)).any():
        return "weak"
    m1, corr, edge = s.delay_m1(y[p-60:p+60])
    if edge or not np.isfinite(corr) or corr < .7:
        return "M1"
    m2 = post.m2_delay(y, p)
    if m2 is None or not np.isfinite(m2):
        return "M2"
    return m1, m2, level[p]


def compare(a, b):
    """First clicks are excluded even if the first usable click comes later."""
    if isinstance(a[0], str) or isinstance(b[0], str):
        return "opening"
    tails = [[z[:2] for z in r[1:] if not isinstance(z, str)] for r in (a, b)]
    if min(map(len, tails)) < 2:
        return "tail"
    first = np.array([a[0][:2], b[0][:2]])
    later = np.array([np.median(v, axis=0) for v in tails])
    if not (np.abs(later[0]-later[1]) > 4).all():
        return "close_tail"
    if not (np.abs(first[0]-first[1]) > 4).all():
        return "close_opening"
    if (np.abs(first-later) <= 2).all():
        return "support"
    if (np.abs(first-later[::-1]) <= 2).all():
        return "swapped"
    return "unstable"


def show(label, rows):
    totals = Counter(r[1] for r in rows)
    valid = [r for r in rows if r[1] not in ("opening", "tail")]
    scored = [r for r in valid if r[3] is not None]
    print(label, len(rows), dict(totals), "measurable", len(valid),
          "louder", sum(r[2] for r in valid)/2, "pulse", sum(r[3] for r in scored)/2,
          "of", len(scored), "scored")


def audit(data, cases, tag, isolated, rank, details):
    s.verify(data)
    rows = {r["line"]: r for r in tag["group"]}
    clusters = {r["line"]: i for i, (_, _, group) in enumerate(tag["clusters"], 1)
                for r in group}
    readings, stats = {}, Counter()
    for clip, c in s.join_clips(s.load_rows(data / s.S19A_NAME)):
        fs, raw = wavfile.read(data / "S07" / f"{clip}.wav")
        if fs != s.FS or raw.shape[1:] != (2,) or raw.dtype != np.int16:
            raise ValueError(f"Unexpected PCM {clip}")
        if abs(len(raw) - fs*(c["duration"] + 1)) > 2.5:
            raise ValueError(f"Bad placement {clip}")
        r = rows[c["line"]]
        out = []
        for mark in r["clicks"]:
            k = round(Fraction(mark - r["start"], 10**22)*fs) + fs//2
            if not isolated(tag["marks"], mark):
                z = "collision"
            elif k < 1200 or k+1200 >= len(raw):
                z = "edge"
            else:
                z = measure(raw[k-1200:k+1201])
            out.append(z)
            stats[z if isinstance(z, str) else "accepted"] += 1
        readings[c["line"]] = out
    print("stereo marks", dict(stats))
    ledger = []
    for p in sorted(cases, key=lambda case: case["b"]):
        if len(p["a"]) != 1 or p["b"] not in readings or p["a"][0] not in readings:
            continue
        i, j = p["a"][0], p["b"]
        a, b = readings[i], readings[j]
        result = compare(a, b)
        loud = None if result in ("opening", "tail") else rank(a[0][2], b[0][2])
        prior = p["scores"][0] if "scores" in p else None
        ledger.append((clusters[j], result, loud, prior))
        if details:
            print("stereo", i, j, clusters[j], result, loud, prior)
    for label, group in (("block", ledger), ("primary", [r for r in ledger if r[3] is not None])):
        show(label, group)
        counts = Counter(r[0] for r in group)
        if not counts:
            continue
        for cid in sorted(counts):
            show(f"cluster {cid}", [r for r in group if r[0] == cid])
        largest = min(counts, key=lambda cid: (-counts[cid], cid))
        show(f"omit {largest}", [r for r in group if r[0] != largest])
        print("doubled pulse credits by support", dict(Counter((r[1], r[3]) for r in group)))


def test():
    a, b = (0., 0., 1.), (6., 6., .5)
    assert compare([a]*3, [b]*3) == "support"
    assert compare([b, a, a], [a, b, b]) == "swapped"
    assert compare(["collision", a, a, a], [b]*3) == "opening"
    assert compare([a, a], [b]*3) == "tail"
    assert compare([(2., 2., 1.), a, a], [b]*3) == "close_opening"
    assert compare([a]*3, [(4., 7., 1.)]*3) == "close_tail"
    raw = np.zeros((2401, 2), dtype=np.int16)
    raw[1200, 0] = raw[1201, 1] = 10000
    z = measure(raw)
    assert max(abs(v-1e6/s.FS) for v in z[:2]) < .3
    raw[1200, 0] = 32767
    assert measure(raw) == "clipped"
    print("stereo tests passed")
