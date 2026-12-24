"""T-2121. Localize arrivals from the pinned files without selecting an event."""
import csv
import gzip
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
LANDER = HERE.parent / "adeon" / "lander.py"
FS = 16000


def verify(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch for {path.name}")


verify(LANDER, "05c8b96bbc307f11a2cdb5f7b092a93283eb67accde51f1aeabd9d45162df556")
sys.path.insert(0, str(LANDER.parent))
import lander


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def inputs(root):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        verify(root / name, digest)
    with gzip.open(root / "inputs-recordings.txt.gz", "rt") as f:
        parent = {tuple(row.split()) for row in f}
    folders = {r["recorder"]: r["folder"].split("|") for r in rows(root / "inputs.csv")}
    inventory = {r["recording"]: r for r in rows(HERE / "recordings.csv")}
    targets = {name: r["deployment"] for name, r in inventory.items()}
    sources = defaultdict(list)
    for r in rows(HERE / "audio.csv"):
        name, dep, key = r["recording"], r["deployment"], r["object"]
        if targets[name] != dep or (dep, name) not in parent or not any(
                key.startswith(p) for p in folders[dep]):
            raise ValueError(f"unrecognized source for {name}")
        path = root / "audio" / Path(key).name
        if path.stat().st_size != int(r["bytes"]):
            raise ValueError(f"wrong byte count for {path.name}")
        verify(path, r["sha256"])
        info = sf.info(path)
        fields = ("frames_per_channel", "native_hz", "channels_per_file")
        if (info.frames, info.samplerate, info.channels) != tuple(int(inventory[name][k]) for k in fields):
            raise ValueError(f"unexpected audio header for {name}")
        sources[name].append(path)
    if sources.keys() != targets.keys():
        raise ValueError("incomplete inventory")
    for name, paths in sources.items():
        prefix, suffix = name.split(".")
        expected = [f"{prefix}.{i}.{suffix}.flac" for i in range(1, 5)]
        if not (len(paths) == 1 and paths[0].stem == name or
                [f.name for f in paths] == expected):
            raise ValueError(f"wrong audio files or order for {name}")
    return sources, targets


def calibration(root):
    raw = json.loads((root / "array.json").read_text())
    raw.update(json.loads((root / "others-array.json").read_text()))
    return {d: {key: np.array(v) for key, v in a.items()} for d, a in raw.items()}


def sound(paths):
    if len(paths) == 1:
        x, rate = sf.read(paths[0], dtype="float32", always_2d=True)
        if rate != FS or x.shape[1] != 4:
            raise ValueError("expected four channels at 16 kHz")
        return x.T
    channels = []
    for path in paths:
        x, rate = sf.read(path, dtype="float32")
        if rate != FS // 2 or x.ndim != 1:
            raise ValueError("expected four separate 8 kHz channels")
        channels.append(x)
    return resample_poly(np.stack(channels), 2, 1, axis=1).astype("f4")


def localize(x, cal, low, relaxed, trace=None):
    settings = dict(lander.LOW_KHZ) if low else {}
    if relaxed:
        settings["thr"] = 4.0
    d, noise = lander.detect(x, **settings)
    if trace is not None:
        trace.append(d[:, 0])
    d = lander.usable(d).astype("f4")
    if trace is not None:
        trace.append(d[:, 0])
    d, u = lander.directions(d, cal, 6.0 if relaxed else 11.8)
    az, el = lander.azel(u, cal["up"])
    # Match the parent float32 timestamps before widening to float64.
    return np.column_stack((d[:, 0], az, el, d[:, 1])), noise


def extract(root):
    sources, targets = inputs(root)
    cal = calibration(root)
    out = root / "arrivals"
    out.mkdir(exist_ok=True)
    for i, (name, paths) in enumerate(sorted(sources.items()), 1):
        x = sound(paths)
        if not np.isfinite(x).all():
            raise ValueError(f"non-finite sample in {name}")
        args = x, cal[targets[name]], len(paths) == 4
        strong, noise = localize(*args, relaxed=False)
        relaxed, _ = localize(*args, relaxed=True)
        clip = np.flatnonzero(np.max(np.abs(x), axis=0) >= .999) / FS
        np.savez(out / name, strong=strong, relaxed=relaxed, clip=clip,
                 seconds=x.shape[1] / FS, noise=10 * np.log10(noise + 1e-20))
        del x, args
        if i == 1 or i % 10 == 0 or i == len(sources):
            print("localized", i, "of", len(sources), file=sys.stderr, flush=True)


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
