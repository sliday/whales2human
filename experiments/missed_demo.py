"""Synthetic peak test of T-1045. No archive, filtering, species or source labels."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bottom_pressure import tracks
from missed_peaks import detect, strong
from missed_recount import intervene, rebuild


def example():
    # Synthetic amplitudes at 50 kHz after the bandpass stage.
    a = [[80000+42000*j+d for d in (0, 7600, 7500)] for j in range(5)]
    b = [[100000+37500*j+d for d in (0, 6500, 8800)] for j in range(6)]
    peaks = []
    for ch in range(3):
        x = np.ones(320000)
        for train, amplitude in [(a, 26), (b, 14)]:
            for triple in train:
                j = triple[ch]
                x[j-50:j+51] += amplitude*np.exp(-(np.arange(-50, 51)/10)**2)
        peaks.append(detect(x, 0, 55000, len(x)-5000))

    primary = strong(peaks)
    suppressed, = [p for p in peaks[1] if p.stronger]
    assert suppressed.t == b[4][1] and suppressed.ratio > 2.8
    assert suppressed.t+suppressed.stronger == a[4][1]
    wide = [{p.t: p.ratio < 5 for p in c} for c in primary]
    counts, rows, _ = rebuild(wide)
    r, = [row for row in rows if row["t"] == b[3][0]]
    assert r["m"] == 37500 and r["end"] == b[5] and r["next_a"] == a[4]
    assert intervene([list(c) for c in wide], r, 1, suppressed.t) == (True, b[4], True)

    # Also test the original tracker before and after the same edit.
    for end in (b[5], b[4]):
        seen = Counter()
        paths = {key: seq[key] for _, key, seq in tracks(primary, seen)}
        assert [list(q.times) for q in paths[r["a"]]] == a
        assert [list(q.times) for q in paths[r["b"]][:5]] == b[:4]+[end]
        print("gap ms", (end[0]-r["t"])/50, "same A", a[4])
        if end == b[5]:
            for k in seen:
                assert counts[k] == seen[k]
            primary[1] = sorted([*primary[1], suppressed], key=lambda p: p.t)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable all checks")
    example()
