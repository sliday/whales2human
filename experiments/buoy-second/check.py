"""Recount gates from integer PCM with explicit circular distances."""
import hashlib
import sys
from pathlib import Path

import numpy as np
import soundfile as sf


def detect(seconds):
    bins = []
    for w in seconds:
        # float64 differences of int32 PCM are exact, and the scale is common.
        d = w[1:].astype(float) - w[:-1]
        strength = d[:, 0]**2 + d[:, 1]**2 + d[:, 2]**2 + d[:, 3]**2
        i = np.flatnonzero(strength == max(strength))[0] + 1
        bins.append(int(i)//160)
    return bins


def tally(bins):
    def near(a, b):
        return (a-b) % 100 in (0, 1, 99)

    phase = max(range(100), key=lambda k: sum(near(t, k) for t in bins[:60]))
    fixed = sum(near(t, phase) for t in bins[60:])
    shifted = sum(near(t, phase+i) for i, t in enumerate(bins[60:], 1))
    return phase, fixed, shifted


def main():
    reference = {
        "20200929T224101": (0, 1, 1), "20201211T044101": (56, 7, 4),
        "20190328T134139": (63, 5, 6), "20190524T234139": (60, 2, 1),
        "20200413T024211": (27, 6, 4), "20181208T210618": (30, 5, 4),
        "20191028T180618": (30, 4, 5), "20191028T184618": (2, 2, 3),
        "20190715T155454": (94, 5, 4), "20200322T043958": (48, 4, 4),
        "20200706T055956": (49, 5, 5)}
    manifest = Path(__file__).resolve().parents[1] / "adeon-onsets/audio.sha256"
    files = {f.split(".")[1][:-1]: (f, sha) for sha, f in map(str.split, manifest.read_text().splitlines())}
    for stamp, expected in reference.items():
        stem, sha = files[stamp]
        path = Path(sys.argv[1]) / stem
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
        with sf.SoundFile(path) as stream:
            assert stream.samplerate == 16000 and stream.channels == 4
            stream.seek(160000)
            phases = detect(stream.read(16000, dtype="int32") for _ in range(180))
        result = tally(phases)
        print(stem, result)
        assert result == expected
    # Post-score implementation control for a stationary train crossing bin zero.
    dummy = np.zeros((16000, 4), dtype=np.int32)
    dummy[15900, :] = 100
    assert tally(detect([dummy])*180) == (0, 120, 3)


if __name__ == "__main__":
    main()
