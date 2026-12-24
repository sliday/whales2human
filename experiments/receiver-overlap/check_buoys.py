"""Audit the four primary S09 cases offline, from a full replay or using ETH ranges."""
import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open(newline="") as stream:
        return [r for r in csv.DictReader(stream) if r["rule"] == "primary"]


def check_picks(rows):
    import runpy
    import h5py

    archive = runpy.run_path(str(HERE.parent / "array_download.py"))["Archive"]
    interval = runpy.run_path(str(HERE / "transfer_check.py"))["interval"]
    keys = [line.split()[1] for line in (HERE.parent / "array-pace.sha256").read_text().splitlines()]
    digests = {k: h for h, k in (s.split() for s in (HERE / "buoy-slices.sha256").read_text().splitlines())}
    for r in rows:
        minute = int(r["start"])
        names = sorted(k for k in keys if k.startswith(r["day"] + "--")
                       and k.endswith(f"_{minute}_60"))
        if int(r["side"]):
            names.reverse()
        for view, key in zip(("near", "far"), names, strict=True):
            stem, buoy, _, _ = key.split("_")
            index = int(r[view])
            center = 100000 * minute + index
            with h5py.File(archive(stem + ".hdf5"), "r") as f:
                ch = f[f"recorders/Rec-{buoy}/channels/Tetra-A"]
                samples = ch[center - 3200:center + 3201].astype("<f4")
            if hashlib.sha256(samples.tobytes()).hexdigest() != digests[f"{key}_Tetra-A_{index}"]:
                raise ValueError(f"{key} sample digest differs")
            picks = interval(samples, 3200)
            if picks != [int(r[view + w]) for w in ("12", "6")]:
                raise ValueError(f"{key} picks differ")
            print(key, view, "verified", *picks, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", type=Path, help="buoy-cases.csv from buoys.py")
    parser.add_argument("--source", action="store_true", help="read eight Tetra-A windows from ETH")
    args = parser.parse_args()
    for line in (HERE / "buoy-cases.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} checksum differs")
    rows = read(HERE / "buoy-cases.csv")
    if args.replay and read(args.replay) != rows:
        raise ValueError("Primary rows differ from full replay")
    by_date = defaultdict(list)
    for r in rows:
        near, far = int(r["near12"]), int(r["far12"])
        by_date[r["day"]].append((near - far) / 100)
        gaps = [abs(int(r[k+"2"]) - int(r[k])) / 100 for k in ("near", "far")]
        print(r["day"], r["start"], "gaps (ms)", *gaps, "picks (ms)", near / 100, far / 100)
    print("Picks above 7 ms, close and far", *(sum(int(r[k]) > 700 for r in rows)
                                               for k in ("near12", "far12")))
    print("Equal-date difference (ms)", round(mean(map(mean, by_date.values())), 6))
    if args.source:
        check_picks(rows)


if __name__ == "__main__":
    main()
