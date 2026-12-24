"""Fetch the scheduled seconds. See evidence/ for the two licensed examples."""

import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from lead_download import URL, Archive

FILES = {
    67: ("2023-11-26--11-28-02--00-24-58.hdf5", (284, 832, 962, 1095, 1247)),
    78: ("2023-11-27--21-35-43--00-27-37.hdf5", (522, 825, 1012, 1174)),
}
FMT = "%Y-%m-%d--%H-%M-%S"
RATE = 100000
PHONES = ("Top", "A", "B", "C")


def clock(index):
    for base, (name, sec) in FILES.items():
        if base <= index < base + len(sec):
            return (
                datetime.strptime(name[:20], FMT) + timedelta(seconds=sec[index - base])
            ).strftime(FMT)
    raise ValueError("unknown event")


def pairs(stage):
    for base, (_, secs) in FILES.items():
        receivers = {"search": ("C", "BC"), "check": ("D", "AD")}[stage][base == 78]
        for i in range(base, base + len(secs)):
            for r in receivers:
                yield i, r


def trace(y):
    y = np.asarray(y, dtype="<f4")
    if y.shape != (RATE,) or not np.isfinite(y).all() or not y.any():
        raise ValueError("invalid trace")
    return y.tobytes()


def save(path, b):
    if path.exists():
        if path.read_bytes() != b:
            raise ValueError("changed input " + path.name)
    else:
        with path.open("xb") as f:
            f.write(b)


class Catalog(Archive):
    def fetch(self, pos, size):
        self.url = URL.removesuffix("Recordings/") + "emissions.hdf5"
        return super().fetch(pos, size)


def library(root):
    ar = Catalog("emissions.hdf5")
    with h5py.File(ar, "r") as f:
        g = f["emissions"]
        keys = sorted(g)
        assert len(keys) == 180
        for i, r in pairs("search"):
            assert keys[i] == clock(i)
        save(root / "utc.txt", ("\n".join(keys) + "\n").encode())
        todo = []
        for j, k in enumerate(keys):
            v = g[k]["channels/speaker"]
            a = v.attrs
            assert datetime.fromisoformat(a["start_time"]) == datetime.strptime(k, FMT)
            assert (
                a["signal_unit"] == "V"
                and a["sample_rate"] == RATE
                and v.shape == (21 * RATE,)
            )
            assert (
                v.dtype == np.dtype("<f4")
                and v.chunks is None
                and v.id.get_offset() is not None
            )
            todo.append((j, v.id.get_offset() + 12 * RATE * 4))

        def get(item):
            j, p = item
            path = root / f"v{j:03}.f32"
            if not path.exists():
                save(path, trace(np.frombuffer(ar.fetch(p, 4 * RATE), "<f4")))
            return j

        with ThreadPoolExecutor(4) as pool:
            for j in pool.map(get, todo):
                if (j + 1) % 20 == 0:
                    print("voltage", j + 1, flush=True, file=sys.stderr)
        for j in (0, 78, 81, 179):
            v = g[keys[j]]["channels/speaker"]
            save(root / f"v{j:03}.f32", trace(v[12 * RATE : 13 * RATE]))


def receive(root, stage):
    for base, (name, secs) in FILES.items():
        ar = Archive(name)
        with h5py.File(ar, "r") as f:
            assert sorted(f["emissions"]) == [clock(base + j) for j in range(len(secs))]
            t0 = datetime.fromisoformat(f.attrs["start_time"])
            for j, r in pairs(stage):
                if not base <= j < base + len(secs):
                    continue
                t = secs[j - base] + 12
                s = f["emissions"][clock(j)]
                b = f["recorders"]["Rec-" + r]
                assert (
                    datetime.fromisoformat(s["channels/speaker"].attrs["start_time"])
                    == t0 + timedelta(seconds=t - 12)
                    == datetime.strptime(clock(j), FMT)
                )
                assert (
                    b["track"].attrs["sample_rate"]
                    == s["track"].attrs["sample_rate"]
                    == 1
                )
                d = np.sqrt(
                    sum(
                        (b["track"][k][t] - s["track"][k][12]) ** 2
                        for k in ("x", "y", "depth")
                    )
                )
                assert 0 < d < 150
                save(root / f"{j}{r}.f64", np.asarray([d], "<f8").tobytes())
                phones = [b["channels/Tetra-" + k] for k in PHONES]
                assert len({c.attrs["hydrophone_serial_number"] for c in phones}) == 4
                for k, c in enumerate(phones):
                    assert all(
                        c.attrs[x] == f.attrs[x] for x in ("start_time", "end_time")
                    )
                    assert (
                        c.attrs["sample_rate"] == RATE
                        and c.attrs["signal_unit"] == "Pa"
                        and c.chunks == (RATE,)
                    )
                    path = root / f"{j}{r}-{k}.f32"
                    if not path.exists():
                        save(path, trace(ar.piece(c, t, 1)))
                print("pressure", j, r, file=sys.stderr, flush=True)


def manifest(root, stage):
    names = (
        (["utc.txt"] + [f"v{i:03}.f32" for i in range(180)])
        if stage == "library"
        else [
            f"{j}{r}" + suffix
            for j, r in pairs(stage)
            for suffix in (".f64", "-0.f32", "-1.f32", "-2.f32", "-3.f32")
        ]
    )
    lines = [
        sha256((root / n).read_bytes()).hexdigest() + "  " + n + "\n" for n in names
    ]
    return "".join(lines)


def verify(root, stage):
    if manifest(root, stage) != (HERE / f"{stage}.sha256").read_text():
        raise ValueError(stage + " digest")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    stage = sys.argv[2]
    root.mkdir(exist_ok=True)
    if stage == "library":
        library(root)
    else:
        receive(root, stage)
    if sys.argv[3:] == ["pins"]:
        print(manifest(root, stage), end="")
    else:
        verify(root, stage)
