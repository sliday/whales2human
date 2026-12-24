"""Range-download four synchronous S09 channels and one calibration transmission."""
import argparse
from datetime import datetime
import hashlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pair_inputs import Archive, FILES as PREVIOUS, RATE, SECONDS, check_metadata, hashes, slice_name

FILES = {
    "2023-12-07--08-22-00--01-15-10.hdf5": 3240,
    "2023-12-11--22-17-30--02-03-33.hdf5": 5880,
    "2023-12-19--21-55-13--01-42-19.hdf5": 1560,
    "2023-12-24--23-05-40--01-02-52.hdf5": 2880,
}
CONTROL = "2024-01-12--09-40-29--01-18-54.hdf5"
EMISSION = "2024-01-12--10-04-12"
CHANNELS = ("Tetra-Top", "Tetra-A", "Tetra-B", "Tetra-C")
SERIALS = ("1205018", "1205017", "1205021", "1205019")


def names(filename):
    if filename == CONTROL:
        return [f"cal-{key[6:]}.f32" for key in CHANNELS] + ["cal-speaker.f32", "cal-geometry.f64"]
    return [slice_name(filename, key) for key in CHANNELS]


def verify(path):
    digests = hashes()
    for line in (HERE / "array.sha256").read_text().splitlines():
        digest, name = line.split()
        digests[name] = digest
    size = (21 if path.name.startswith("cal-") else SECONDS) * RATE * 4
    if path.name == "cal-geometry.f64":
        size = 3 * 21 * 8
    with path.open("rb") as f:
        if path.stat().st_size != size or hashlib.file_digest(f, "sha256").hexdigest() != digests[path.name]:
            raise ValueError(f"Check length and SHA-256 for {path.name}")
    return path


def control_data(recording, archive, start):
    emission = recording["emissions"][EMISSION]
    speaker = emission["channels/speaker"]
    t0 = datetime.fromisoformat(recording.attrs["start_time"])
    t1 = datetime.fromisoformat(speaker.attrs["start_time"])
    if ((t1 - t0).total_seconds() != start or speaker.attrs["sample_rate"] != RATE
            or speaker.shape != (21 * RATE,) or speaker.dtype != np.dtype("<f4")
            or speaker.chunks is not None or speaker.attrs["signal_unit"] != "V"):
        raise ValueError("Unexpected speaker signal or timestamp")
    raw = archive.fetch(speaker.id.get_offset(), speaker.size * 4)
    buoy = recording["recorders/Rec-C/track"]
    source = emission["track"]
    if any(t.attrs["sample_rate"] != 1 for t in (buoy, source)):
        raise ValueError("Expected one position per second")
    span = slice(start, start + 21)
    separation = np.sqrt(sum((buoy[k][span] - source[k][:]) ** 2 for k in "xy"))
    geometry = np.array([separation, buoy["depth"][span], source["depth"][:]], dtype="<f8")
    return raw, geometry.tobytes()


def fetch(directory, filename):
    control = filename == CONTROL
    start, seconds = (1423, 21) if control else ((FILES | PREVIOUS)[filename], SECONDS)
    paths = [directory / name for name in names(filename)]
    for path in paths:
        if path.exists():
            verify(path)
    if all(p.exists() for p in paths):
        return
    archive = Archive(filename)
    with h5py.File(archive, "r") as f, TemporaryDirectory(dir=directory) as tmp:
        check_metadata(f, filename, CHANNELS, start, seconds)
        g = f["recorders/Rec-C/channels"]
        if tuple(g[k].attrs["hydrophone_serial_number"] for k in CHANNELS) != SERIALS:
            raise ValueError(f"Unexpected serials for {filename}")
        if not control and "emissions" in f:
            raise ValueError(f"Unexpected transmission in {filename}")
        for key, path in zip(CHANNELS, paths[:4]):
            if path.exists():
                continue
            temp = Path(tmp) / path.name
            with temp.open("wb") as output:
                for t in range(start, start + seconds, 120):
                    part = archive.piece(g[key], t, min(120, start + seconds - t))
                    output.write(np.asarray(part, dtype="<f4").tobytes())
            verify(temp).replace(path)
            print("Verified", path.name, flush=True)
        if control:
            for data, path in zip(control_data(f, archive, start), paths[4:]):
                if not path.exists():
                    temp = Path(tmp) / path.name
                    temp.write_bytes(data)
                    verify(temp).replace(path)
                    print("Verified", path.name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--previous", action="store_true", help="Add B and C to the earlier Top/A dates")
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    for filename in (PREVIOUS if args.previous else (CONTROL, *FILES)):
        fetch(args.directory, filename)
