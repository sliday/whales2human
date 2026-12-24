"""Independent buoy and external catalog audit; no changes to the locked decisions."""

import sys
from datetime import datetime
from itertools import pairwise
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs
from detect import band, starts
from offset import group

KEYS = range(76, 84)


def good(row, i):
    return row[i + 4] >= 12 and all(z <= 1 for j, z in enumerate(row) if j != i + 4)


def catalog(root, ar):
    root.mkdir(exist_ok=True)
    with h5py.File(ar, "r") as f:
        g = f["emissions"]
        keys = sorted(g)
        dates = [datetime.strptime(k, "%Y-%m-%d--%H-%M-%S") for k in keys]
        assert (
            len(dates) == 180
            and min((b - a).total_seconds() for a, b in pairwise(dates)) == 27
        )
        for i in KEYS:
            v = g[keys[i]]["channels/speaker"]
            assert datetime.fromisoformat(v.attrs["start_time"]) == dates[i]
            assert (
                v.shape == (2100000,)
                and v.attrs["signal_unit"] == "V"
                and v.attrs["sample_rate"] == 100000
            )
            p = root / f"v{i}.f32"
            if not p.exists():
                inputs.save(p, np.asarray(v[500000:1100000], dtype="<f4").tobytes())
            print(i, keys[i], flush=True)


def buoy(root, ar):
    inputs.download("nov27", root, ar, "Rec-B")
    with h5py.File(ar, "r") as f:
        c = f["recorders/Rec-C/channels/Tetra-Top"]
        for i, sec in enumerate(inputs.schedule("nov27")[1]):
            k = (sec + 6) * 100000
            raw = inputs.files(root.parent, "nov27", i)[0]
            assert (
                np.asarray(c[k : k + 100000], dtype="<f4").tobytes()
                == raw.read_bytes()[400000:800000]
            )
            key = sorted(f["emissions"])[i]
            assert key == (
                "2023-11-27--" + ("21-44-25", "21-49-28", "21-52-35", "21-55-17")[i]
            )
        print("Rec-C raw slices match 4/4")


def check(root):
    path = root / "extra"
    for line in (inputs.HERE / "extra.sha256").read_text().splitlines():
        pin, name = line.split()
        inputs.verify(path / name, pin)
    signals = [path / f"v{i}.f32" for i in KEYS]
    drives = [band(np.fromfile(p, "<f4")) for p in signals]
    print("external drive keys 76..83; rows 78..81. Support out of 16.")
    records = [inputs.files(root, "nov27", i) for i in range(4)]
    alternate = [[path / n for n in inputs.names("nov27", i)] for i in range(4)]
    print(
        "identical drive cuts at listed keys",
        *[
            int(signals[2 + i].read_bytes() == p[4].read_bytes())
            for i, p in enumerate(records)
        ],
    )
    ok = True
    for label, paths in [("C", records), ("B", alternate)]:
        for i, files in enumerate(paths):
            x = [band(np.fromfile(p, "<f4")) for p in files[:4]]
            times = starts(np.fromfile(files[5], "<f8"))
            row = [group(w, x, times, 0, 400)[0] for w in drives]
            passed = good(row, i)
            ok &= passed
            print(
                label,
                78 + i,
                *row,
                "shift",
                passed,
                "multiple>=12",
                sum(z >= 12 for z in row) > 1,
            )
    print("full shift", ok)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    if sys.argv[2:] == ["fetch"]:
        sys.path.insert(0, str(inputs.HERE.parent))
        from lead_download import URL, Archive

        class Reader(Archive):
            def readinto(self, buf):
                if len(buf) >= 300000 and not self.audio:
                    buf[:] = self.fetch(self.pos, len(buf))
                    self.pos += len(buf)
                    return len(buf)
                return super().readinto(buf)

        class Catalog(Reader):
            def fetch(self, pos, size):
                self.url = URL.removesuffix("Recordings/") + "emissions.hdf5"
                return super().fetch(pos, size)

        catalog(root / "extra", Catalog("emissions.hdf5"))
        buoy(root / "extra", Reader(inputs.schedule("nov27")[0]))
    else:
        check(root)
