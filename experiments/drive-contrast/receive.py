"""Replay the schedule and check both ranges before taking any Rec-C pair."""

import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choose import HERE, catalog, cuts, require

FILES = [
    "2023-11-30--04-00-37--00-40-15.hdf5",
    "2023-11-30--10-33-40--00-27-03.hdf5",
    "2024-01-12--07-45-06--01-33-37.hdf5",
    "2024-01-12--11-16-58--01-20-09.hdf5",
]
KEPT = [82, 83, 137, 138, 139, 141, 142, 163, 164, 165, 169, 170]
SECONDS = (7, 12)
AXES = ("x", "y", "depth")


def near(ds):
    require(len(ds) == 2 and np.all(np.isfinite(ds)), "missing range")
    return all(0 < d < 150 for d in ds)


def schedule(name, utc):
    t0 = datetime.strptime(name[:20], cuts.FMT)
    h, m, s = map(int, name[:-5].split("--")[-1].split("-"))
    offsets = [int((datetime.strptime(k, cuts.FMT) - t0).total_seconds()) for k in utc]
    return {j: v for j, v in enumerate(offsets) if 0 <= v < h * 3600 + m * 60 + s}


def start(obj):
    return datetime.fromisoformat(obj.attrs["start_time"])


def track(obj, t):
    r = obj["track"]
    require(
        start(r) == t
        and r.attrs["sample_rate"] == 1
        and r.attrs["sample_rate_unit"] == "Hz",
        "track time",
    )
    require(all(r[k].attrs["unit"] == "m" for k in AXES), "track units")
    return r


def fetch(args):
    root, name, utc = args
    offsets = schedule(name, utc)
    ar = cuts.Archive(name)
    retained = []
    with h5py.File(ar, "r") as f:
        require(start(f) == datetime.strptime(name[:20], cuts.FMT), "file clock")
        require(sorted(f["emissions"]) == [utc[j] for j in offsets], "schedule")
        rc = f["recorders/Rec-C"]
        buoy = track(rc, start(f))
        channels = [rc[f"channels/Tetra-{k}"] for k in cuts.PHONES]
        require(
            len({c.attrs["hydrophone_serial_number"] for c in channels}) == 4, "sensors"
        )
        for c in channels:
            require(
                start(c) == start(f)
                and c.attrs["end_time"] == f.attrs["end_time"]
                and c.attrs["sample_rate"] == cuts.RATE
                and c.attrs["signal_unit"] == "Pa"
                and c.chunks == (cuts.RATE,),
                "channel clock or units",
            )
        for j, offset in offsets.items():
            e = f["emissions"][utc[j]]
            t = datetime.strptime(utc[j], cuts.FMT)
            require(start(e["channels/speaker"]) == t, "speaker clock")
            src = track(e, t)
            proj = "local_coordinate_system_proj4_string"
            require(buoy.attrs[proj] == src.attrs[proj], "track projection")
            ds = [
                np.sqrt(sum((buoy[k][offset + s] - src[k][s]) ** 2 for k in AXES))
                for s in SECONDS
            ]
            inside = near(ds)
            require(inside == (j in KEPT), f"panel changed at {j}")
            if not inside:
                continue
            retained.append(j)
            for s, d in zip(SECONDS, ds, strict=True):
                cuts.save(root / f"{j}-{s}.f64", np.asarray([d], "<f8").tobytes())
                for i, c in enumerate(channels):
                    cuts.save(
                        root / f"{j}-{s}-{i}.f32",
                        cuts.trace(ar.piece(c, offset + s, 1)),
                    )
            print("paired", j, file=sys.stderr, flush=True)
    return retained


def manifest(root):
    names = [
        f"{j}-{s}{ext}"
        for j in KEPT
        for s in SECONDS
        for ext in (".f64", "-0.f32", "-1.f32", "-2.f32", "-3.f32")
    ]
    return "".join(
        f"{sha256((root / p).read_bytes()).hexdigest()}  {p}\n" for p in names
    )


def check_panel(utc):
    rows = {j: v for name in FILES for j, v in schedule(name, utc).items()}
    require(len(rows) == 36 and set(KEPT) <= rows.keys(), "incomplete schedule")
    return rows


def main(root):
    utc = catalog(root)
    check_panel(utc)
    dst = root / "pressure"
    dst.mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        retained = [
            j
            for group in pool.map(fetch, [(dst, n, utc) for n in FILES])
            for j in group
        ]
    require(retained == KEPT, "changed panel")
    pins = manifest(dst)
    if sys.argv[2:] == ["pins"]:
        print(pins, end="")
    else:
        require(pins == (HERE / "pressure.sha256").read_text(), "pressure digests")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
