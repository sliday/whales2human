"""Fetch the two GPS-locked WhaleSonic channels and check their decoded hashes."""
import argparse
from datetime import datetime
import hashlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from lead_download import Archive

RATE = 100_000
SECONDS = 600
CHANNELS = ("Tetra-Top", "Tetra-A")
FILES = {
    "2023-12-15--21-24-43--00-50-34.hdf5": 720,
    "2023-12-29--17-12-53--01-55-12.hdf5": 1920,
    "2024-01-01--17-01-42--00-25-39.hdf5": 720,
    "2024-01-11--08-00-48--04-35-27.hdf5": 1800,
}


def slice_name(filename, channel):
    return f"{filename[:10]}-Rec-C-{channel}.f32"


def verify(path, expected):
    if path.stat().st_size != RATE * SECONDS * 4:
        raise ValueError(f"Wrong sample count in {path.name}")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong digest for {path.name}")


def hashes():
    lines = (HERE / "pair.sha256").read_text().splitlines()
    return {name: digest for digest, name in (line.split() for line in lines)}


def check_metadata(recording, filename, channels=CHANNELS, start=None, seconds=SECONDS):
    if start is None:
        start = FILES[filename]
    group = recording["recorders/Rec-C"]
    stamp = datetime.strptime(filename[:20], "%Y-%m-%d--%H-%M-%S")
    if (recording.attrs["sample_rate_hz"] != RATE
            or datetime.fromisoformat(recording.attrs["start_time"]) != stamp
            or float(group.attrs["array_side_length (m)"]) != .5
            or group.attrs["array_depth_m"] != 19.4):
        raise ValueError(f"Unexpected array or time in {filename}")
    serials = set()
    for key in channels:
        channel = group["channels"][key]
        attrs = channel.attrs
        serials.add(attrs["hydrophone_serial_number"])
        for field in ("start_time", "end_time"):
            if attrs[field] != recording.attrs[field]:
                raise ValueError(f"Channel {field} mismatch in {filename}")
        if (attrs["sample_rate"] != RATE or attrs["sample_period"] != 10_000_000
                or attrs["sample_period_unit"] != "ps" or attrs["signal_unit"] != "Pa"
                or channel.chunks != (RATE,) or len(channel) < (start + seconds) * RATE):
            raise ValueError(f"Unexpected channel format in {filename}")
    if len(serials) != len(channels):
        raise ValueError(f"Duplicate hydrophone in {filename}")


def fetch(filename, directory, digests):
    start = FILES[filename]
    missing = []
    for key in CHANNELS:
        path = directory / slice_name(filename, key)
        if path.exists():
            verify(path, digests[path.name])
        else:
            missing.append((key, path))
    if not missing:
        return
    archive = Archive(filename)
    with h5py.File(archive, "r") as recording, TemporaryDirectory(dir=directory) as tmp:
        check_metadata(recording, filename)
        for key, path in missing:
            channel = recording["recorders/Rec-C/channels"][key]
            part = Path(tmp) / path.name
            with part.open("wb") as output:
                for offset in range(start, start + SECONDS, 120):
                    values = archive.piece(channel, offset, 120)
                    output.write(np.asarray(values, dtype="<f4").tobytes())
            verify(part, digests[path.name])
            part.replace(path)
            print("Verified", path.name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    args.directory.mkdir(exist_ok=True, parents=True)
    digests = hashes()
    for filename in FILES:
        fetch(filename, args.directory, digests)
