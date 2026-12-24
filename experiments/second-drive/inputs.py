"""Read only the scheduled six-second cuts from the S09 archives."""

import sys
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
R = 100000
PHONES = ("Top", "A", "B", "C")
DATES = ("jan", "nov26", "nov27")


def schedule(day):
    return {
        "jan": ("2024-01-12--09-40-29--01-18-54.hdf5", (1423, 1586, 2063)),
        "nov26": ("2023-11-26--11-28-02--00-24-58.hdf5", (284, 832, 962, 1095, 1247)),
        "nov27": ("2023-11-27--21-35-43--00-27-37.hdf5", (522, 825, 1012, 1174)),
    }[day]


def save(path, data):
    with path.open("xb") as out:
        out.write(data)


def verify(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("digest " + path.name)
    return path


def names(day, i):
    return [f"{day}-{i}-{k}.f32" for k in (*PHONES, "drive")] + [f"{day}-{i}-r.f64"]


def download(day, root, ar, receiver="Rec-C"):
    _, secs = schedule(day)
    root.mkdir(exist_ok=True)
    with h5py.File(ar, "r") as f:
        b = f["recorders"][receiver]
        t0 = datetime.fromisoformat(f.attrs["start_time"])
        em = {}
        for e in f["emissions"].values():
            dt = (
                datetime.fromisoformat(e["channels/speaker"].attrs["start_time"]) - t0
            ).total_seconds()
            assert dt.is_integer() and dt not in em
            em[int(dt)] = e
        assert sorted(em) == list(secs) if day != "jan" else len(em) == 17
        phones = [b["channels/Tetra-" + k] for k in PHONES]
        assert len({c.attrs["hydrophone_serial_number"] for c in phones}) == 4
        for c in phones:
            assert all(c.attrs[k] == f.attrs[k] for k in ("start_time", "end_time"))
            assert (
                c.attrs["sample_rate"] == R
                and c.attrs["signal_unit"] == "Pa"
                and c.chunks == (R,)
            )
        for i, t in enumerate(secs):
            source = em[t]
            v = source["channels/speaker"]
            assert v.attrs["signal_unit"] == "V" and v.attrs["sample_rate"] == R
            assert (
                v.shape == (21 * R,) and v.dtype == np.dtype("<f4") and v.chunks is None
            )
            assert (
                source["track"].attrs["sample_rate"]
                == b["track"].attrs["sample_rate"]
                == 1
            )
            rng = np.sqrt(
                sum(
                    (b["track"][k][t + 6 : t + 10] - source["track"][k][6:10]) ** 2
                    for k in ("x", "y", "depth")
                )
            ).astype("<f8")
            assert rng.shape == (4,) and (rng > 0).all() and (rng < 250).all()
            paths = [root / n for n in names(day, i)]
            if not paths[5].exists():
                save(paths[5], rng.tobytes())
            if not paths[4].exists():
                save(paths[4], ar.fetch(v.id.get_offset() + 5 * R * 4, 6 * R * 4))
            for p, c in zip(paths[:4], phones, strict=True):
                if not p.exists():
                    save(p, np.asarray(ar.piece(c, t + 5, 6), dtype="<f4").tobytes())
            print("decoded", day, t, flush=True)


def files(root, day, i, *, include_drive=True):
    pins = {
        name: h
        for h, name in (
            s.split() for s in (HERE / "cuts.sha256").read_text().splitlines()
        )
    }
    selected = names(day, i)
    if not include_drive:
        *phones, _, ranges = selected
        selected = [*phones, ranges]
    return [verify(root / n, pins[n]) for n in selected]


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent))
    from lead_download import Archive

    for day in DATES:
        root = Path(sys.argv[1])
        name, secs = schedule(day)
        download(day, root, Archive(name))
        for i in range(len(secs)):
            files(root, day, i)
