"""Measure retained energy using a shift inferred from a preceding transient."""
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import soundfile as sf


def peaks(x):
    power = (x*x).sum(1)
    for start in range(0, len(x)-5999, 6000):
        p = power[start:start+6000]
        k = np.argmax(p)
        t = start+k
        if p[k] <= 0 or p[k] < 12*np.median(p) or t < 360 or t+360 > len(x):
            continue
        if np.max(abs(x[t-360:t+360])) >= .999 or np.min(np.ptp(x[t-120:t+120], axis=0)) <= 0:
            continue
        yield t


def samples(x, t, j, lag=0):
    y = x[t+lag-120:t+lag+120, j]
    return y-y.mean()


def shift(x, t):
    left = samples(x, t, 0)
    ranks = []
    for d in range(-6, 7):
        right = samples(x, t, 1, d)
        denom = np.linalg.norm(left)*np.linalg.norm(right)
        if denom == 0:
            return None
        ranks.append((left @ right/denom, -abs(d), -d))
    r, _, neg_d = max(ranks)
    return -neg_d if r >= .6 else None


def energy(x, t, d):
    z = samples(x, t, 0)+samples(x, t, 1, d)
    return z @ z


def main():
    ids = [n for a, b in ((1258, 1273), (1277, 1284), (1336, 1344), (1349, 1352),
                          (1396, 1400), (1414, 1418)) for n in range(a, b+1)]
    manifest = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
    lookup = {Path(n).name: h for h, n in map(str.split, manifest.read_text().splitlines())}
    seen = set()
    ledger = []
    counts = Counter()
    for n in ids:
        p = Path(sys.argv[1], f"{n}.wav")
        if hashlib.sha256(p.read_bytes()).hexdigest() != lookup[p.name]:
            raise ValueError(n)
        x, rate = sf.read(p)
        assert rate == 120000 and x.shape[1] == 2
        marks = list(peaks(x))
        counts["blocks"] += len(x)//6000
        counts["marks"] += len(marks)
        before = len(ledger)
        for u, t in zip(marks, marks[1:]):
            if not 4800 <= t-u <= 54000:
                counts["gap"] += 1
                continue
            d = shift(x, u)
            if d is None:
                counts["prior"] += 1
                continue
            e = np.array([energy(x, t, j) for j in (0, d, -d)])
            if min(e) <= 0:
                counts["energy"] += 1
                continue
            key = hashlib.sha256(x[t-360:t+360].tobytes()).digest()
            if key in seen:
                counts["duplicate"] += 1
                continue
            seen.add(key)
            gain = 10*np.log10(e[1:]/e[0])
            points = (gain >= 1).astype(int)-(gain <= -1).astype(int)
            ledger.append((n, *points))
            print("target", n, t, "prior", u, "delay", d, "dB", *gain, "score", *points)
        print("file", n, len(marks), "scored", len(ledger)-before)
    print("screens", counts)
    a = np.array(ledger)
    print("scores", len(a), "files", len(set(a[:, 0])))
    for col in (1, 2):
        print(col, Counter(a[:, col].tolist()), "utility", a[:, col].mean())
    for n in sorted(set(a[:, 0])):
        print("omit", n, a[a[:, 0] != n, 1].mean())


if __name__ == "__main__":
    main()
