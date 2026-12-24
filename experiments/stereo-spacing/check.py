"""Check printed decisions independently. The suffix test alone reuses score.py."""
import contextlib
import hashlib
import io
import runpy
import sys
import wave
import zipfile
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent


def read(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            buf = z.read("webTutorialDataset/SpermSurvey.wav")
    else:
        buf = path.read_bytes()
    assert hashlib.sha256(buf).hexdigest() == (
        "3b10094ad7d7c6a5a2656f8bf2f04026882e8e147b92892e1994880b814286e5")
    with wave.open(io.BytesIO(buf)) as wav:
        return np.frombuffer(wav.readframes(17216000), dtype="<i2").reshape(-1, 2)


def split_delays(data, t):
    x = np.diff(data[t-73:t+72, 0].astype(float))
    y = np.diff(data[t-173:t+172, 1].astype(float))
    parts = np.vstack([x, np.lib.stride_tricks.sliding_window_view(y, 144)])
    freq = np.fft.rfft(parts, axis=1)
    delays = []
    for sl in [slice(9, 24), slice(24, 39)]:
        spec = freq[:, sl]
        unit = spec / np.linalg.norm(spec, axis=1)[:, None]
        delays.append(int(np.argmax((unit[1:] @ unit[0].conj()).real))-100)
    return delays


def audit(rows, data):
    loss, shifts, counts = [], [], Counter()
    spans, separations, agree = [], [], []
    print("B frame P follow target gain (ms) / both frequencies agree on six")
    for row in rows:
        band, t, _, age, a0, a, b0, b, y = row
        cue = max(-F(1, 50), min(F(1, 50), F(a-a0, 10*a0)))
        pred = b + max(-960, min(960, F(b-b0, 4)))
        following = pred + b*cue
        aa = [t-age-a-a0, t-age-a, t-age]
        bb = [t-b-b0, t-b, t]
        delta = [i-j for i, j in zip(bb, aa)]
        spans.append(max(delta)-min(delta))
        ds = np.array([split_delays(data, p) for p in aa+bb])
        left, right = (ds[3:], ds[:3]) if band == "L" else (ds[:3], ds[3:])
        ok = bool(np.all((-73 <= left) & (left <= -54)) and
                  np.all((-36 <= right) & (right <= -12)))
        separations.append(min(abs((right-left).mean(axis=0))))
        agree.append(ok)
        counts[("long" if a > a0 else "short", "seen" if y else "missing")] += 1
        if not y:
            shifts.append(abs(b*cue)/48)
            print(band, t, "missing", ok)
            continue
        peers = [r for r in rows if r[0] == band and r[-1]]
        prev = peers[(peers.index(row)-len(peers)//2) % len(peers)]
        displaced = min(F(1, 50), max(-F(1, 50), F(prev[5]-prev[4], 10*prev[4])))
        preds = [b, pred, following, pred-b*cue, pred+b*displaced]
        errors = [F(abs(y-v), 48) for v in preds]
        loss.append(errors)
        print(band, t, *("%.6f" % (v/48) for v in (pred, following, y)),
              "%+.6f" % (errors[1]-errors[2]), ok)
    print(sorted(counts.items()))
    print("MAE", *("%.6f" % mean(col) for col in zip(*loss)))
    total = sum(v[1]-v[2] for v in loss)
    print("completed gain bounds ms", *("%.6f" % ((total+k*sum(shifts))/len(rows))
                                         for k in (-1, 1)))
    print("six agree", sum(agree), "/", len(rows),
          "min separation samples %.3f" % min(separations),
          "copy span ms %.3f to %.3f" % (min(spans)/48, max(spans)/48))


def suffix(data, rows):
    funcs = runpy.run_path(str(HERE/"score.py"))
    for row in rows:
        t = row[1]-150*48000
        # The decision needs only the prefix. Include at least 1.55 s of
        # zeros after it for the original detector's recording-edge screen.
        n = (t//480 + 160)*480
        raw = np.zeros((n, 2), dtype=data.dtype)
        raw[:t+1201] = data[150*48000:150*48000+t+1201]
        with contextlib.redirect_stdout(io.StringIO()):
            found = funcs["events"](funcs["detect"](raw, .70), 150, 150+n/48000)
        assert row[:-1] in [r[:-1] for r in found]
    print("suffix histories preserved", len(rows))


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    report = (HERE/"output.txt").read_text(encoding="utf-8")
    for start in [0, 150]:
        lines = report.split(f"{start} {start+150 if not start else 358} primary\n")[1]
        lines = lines.split("[frames]\n")[1].split("group n")[0].splitlines()
        rows = [(s[0], *map(int, s.split()[1:])) for s in lines]
        audit(rows, data)
        if start:
            suffix(data, rows)
