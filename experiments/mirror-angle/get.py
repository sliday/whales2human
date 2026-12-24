"""Check the complete Rec-C geometry screen; fetch only three 21-second records."""

import hashlib
import sys
from datetime import datetime
from pathlib import Path

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
FILE = "2024-01-12--09-40-29--01-18-54.hdf5"
PHONES = ("Top", "A", "B", "C")
SERIALS = ("1205018", "1205017", "1205021", "1205019")
IDS = (0, 1, 4)
RATE = 100000


def geometry(r, h, z):
    d = np.hypot(r, h - z) * RATE / 1450
    g = np.hypot(r, h + z) * RATE / 1450 - d
    if not np.isfinite([d, g]).all():
        raise ValueError("missing geometry")
    return d, g


def names(i):
    return [f"{i}-{k}.f32" for k in (*PHONES, "speaker")] + [f"{i}-geometry.f64"]


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def validate(path, sha):
    if digest(path) != sha:
        raise ValueError(f"wrong digest for {path.name}")
    return path


def files(root, i):
    pins = {
        name: sha
        for sha, name in (
            s.split() for s in (HERE / "slices.sha256").read_text().splitlines()
        )
    }
    return [validate(root / name, pins[name]) for name in names(i)]


def expected_edge(value):
    return float(value) == 0.5


def tracks(f):
    group = f["recorders/Rec-C"]
    t0 = datetime.fromisoformat(f.attrs["start_time"])
    assert (
        f.attrs["sample_rate_hz"] == RATE
        and expected_edge(group.attrs["array_side_length (m)"])
        and group.attrs["array_depth_m"] == 19.4
    )
    buoy = group["track"]
    assert len(f["emissions"]) == 17
    choices = {}
    for i, key in enumerate(sorted(f["emissions"])):
        e = f["emissions"][key]
        tx = e["channels/speaker"]
        t = datetime.fromisoformat(tx.attrs["start_time"])
        start = (t - t0).total_seconds()
        assert start.is_integer() and t.strftime("%Y-%m-%d--%H-%M-%S") == key
        sec = int(start)
        assert (
            tx.shape == (21 * RATE,)
            and tx.chunks is None
            and tx.dtype == np.dtype("<f4")
        )
        assert tx.attrs["sample_rate"] == RATE and tx.attrs["signal_unit"] == "V"
        source = e["track"]
        assert source.attrs["sample_rate"] == buoy.attrs["sample_rate"] == 1
        section = slice(sec, sec + 21)
        dist = np.sqrt(sum((buoy[k][section] - source[k][:]) ** 2 for k in "xy"))
        xyz = np.array([dist, buoy["depth"][section], source["depth"][:]], dtype="<f8")
        assert xyz.shape == (3, 21)
        gap = geometry(*xyz)[1][6]
        print(i, key, sec, f"{gap:.3f}", int(gap >= 60), flush=True)
        if gap >= 60:
            choices[i] = (sec, tx, xyz)
    assert tuple(choices) == IDS
    return choices


def fetch(root, archive):
    root.mkdir(exist_ok=True)
    with h5py.File(archive, "r") as f:
        selection = tracks(f)
        for i, (sec, tx, xyz) in selection.items():
            paths = [root / name for name in names(i)]
            for k, serial, p in zip(PHONES, SERIALS, paths[:4], strict=True):
                c = f["recorders/Rec-C/channels/Tetra-" + k]
                a = c.attrs
                assert (
                    a["hydrophone_serial_number"] == serial and a["signal_unit"] == "Pa"
                )
                assert all(
                    a[field] == f.attrs[field] for field in ("start_time", "end_time")
                )
                assert (
                    a["sample_rate"] == RATE
                    and a["sample_period"] == 10000000
                    and a["sample_period_unit"] == "ps"
                )
                assert c.chunks == (RATE,) and len(c) >= (sec + 21) * RATE
                if not p.exists():
                    samples = archive.piece(c, sec, 21)
                    assert len(samples) == 21 * RATE and np.isfinite(samples).all()
                    with p.open("xb") as stream:
                        stream.write(np.asarray(samples, dtype="<f4").tobytes())
                    print("decoded", p.name, flush=True)
            if not paths[-2].exists():
                data = archive.fetch(tx.id.get_offset(), tx.size * 4)
                with paths[-2].open("xb") as stream:
                    stream.write(data)
            if not paths[-1].exists():
                with paths[-1].open("xb") as stream:
                    stream.write(xyz.tobytes())


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent))
    from lead_download import Archive

    destination = Path(sys.argv[1])
    fetch(destination, Archive(FILE))
    for idx in IDS:
        files(destination, idx)
    print("verified all slices")
