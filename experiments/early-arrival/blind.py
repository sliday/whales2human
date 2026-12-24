"""Make a local blind pass over a recording or the full 23 May panel. Never write audio to Git."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import secrets
import sys
import wave
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import checked, manifest, P
from acoustics import decode

NOTE = """# Independent listening and marking

Anonymized windows in randomized order. Wear headphones in a quiet room.
Do not play sound to animals. Keep all materials local.
No cue type, number of candidate locations or time hints are provided.

* Each file contains 12 seconds, with context at both ends. Record a train only if
  it begins from 2.000 s inclusive to 10.000 s exclusive in this file. A train
  continuing beyond that boundary may use the trailing context. Mark uncertain
  cases as uncertain. Do not force individual identities. At a recording edge
  left or right context can include zero padding.
* In marks.csv enter one row per train. Fields are the item, your local train ID,
  confidence (clear or uncertain), and ascending click times in seconds since the
  start of the file, separated by spaces. Include doubtful sounds separately. Use
  the waveform and a spectrogram at original sample rate, not just playback.
* In review.csv complete every status with reviewed, none or unusable. Mark none
  only after checking the entire central interval. Optional comments may record
  clipping, echoes, a possible continuation or a competing assignment.
* Finish independently. Seal both tables before opening another person's answers
  or comparing to the original annotations. The coordinator keeps the time key.
  No field data or individual time tables may be uploaded as part of the study.
"""


def filehash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def slices(audio, rate):
    n = 8 * rate
    items = []
    for j in range(0, len(audio), n):
        lo, hi = max(0, j - 2 * rate), min(len(audio), j + 10 * rate)
        dst = np.zeros(12 * rate, dtype="<i2")
        start = lo - j + 2 * rate
        dst[start : start + hi - lo] = audio[lo:hi]
        items.append((j, min(n, len(audio) - j), dst))
    return items


def prepare(root, dest, recording):
    if dest.is_relative_to(P.parent) or dest.is_relative_to(root):
        raise ValueError(
            "Use a fresh private directory outside the repository and input collection"
        )
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    names = (
        [f"sw143a_Coda_{i}" for i in (1, 2, 3, 4, 5, 6, 7, 9)]
        if recording == "may23"
        else [recording]
    )
    pins = manifest("may-audio.sha256")
    pins.update(manifest("third-pulse-views.sha256"))
    waiting = []
    raw = {}
    for stem in names:
        name = "S04/" + stem + ".flac"
        fs, x = decode(checked(root / name, pins[name]))
        assert fs == 60000
        pcm = np.rint(x * 32768).astype("<i2")
        assert np.array_equal(pcm.astype(float) / 32768, x)
        raw[name] = pcm
        waiting.extend(
            (name, start, n, samples) for start, n, samples in slices(pcm, fs)
        )
    dest.mkdir(mode=0o700, exist_ok=False)
    key = dest / "coordinator"
    key.mkdir(mode=0o700)
    prev = []
    for code in ("R1", "R2"):
        path = dest / code
        path.mkdir(mode=0o700)
        bag = list(waiting)
        secrets.SystemRandom().shuffle(bag)
        now = [(name, start) for name, start, n, y in bag]
        assert now != prev
        prev = now
        record = {}
        for i, (name, start, n, y) in enumerate(bag, 1):
            item = f"{code}-{i:03d}"
            file = path / (item + ".wav")
            with wave.open(str(file), "wb") as f:
                f.setparams((1, 2, fs, 0, "NONE", "not compressed"))
                f.writeframes(y.tobytes())
            record[item] = [name, start, n, filehash(file)]
        (path / "INSTRUCTIONS.md").write_text(NOTE, encoding="utf-8")
        with (path / "marks.csv").open("x", newline="") as f:
            csv.writer(f).writerow(
                ["item", "local_id", "confidence", "times_s", "comment"]
            )
        with (path / "review.csv").open("x", newline="") as f:
            w = csv.writer(f)
            w.writerow(["item", "status", "comment"])
            w.writerows([label, "", ""] for label in record)
        (key / (code + ".json")).write_text(json.dumps(record, indent=2) + "\n")
        current = {s: 0 for s in raw}
        for item, (name, start, n, h) in sorted(record.items(), key=lambda q: q[1][:2]):
            file = path / (item + ".wav")
            assert start == current[name] and filehash(file) == h
            with wave.open(str(file), "rb") as f:
                assert f.getnframes() == 12 * fs and f.getframerate() == fs
                f.setpos(2 * fs)
                assert f.readframes(n) == raw[name][start : start + n].tobytes()
            current[name] += n
        assert all(current[k] == len(y) for k, y in raw.items())
        print(
            code,
            len(record),
            "windows",
            len(current),
            "recordings",
            sum(current.values()),
            "central samples verified",
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("dest", type=Path)
    cli.add_argument(
        "--recording",
        choices=["sw140b_Coda_19", "sw143a_Coda_2", "may23"],
        default="sw140b_Coda_19",
    )
    args = cli.parse_args()
    prepare(args.root.resolve(), args.dest.resolve(), args.recording)
