"""Independent reconstruction of the unadjusted S01 dive exposure table.
Run python -B verify.py INPUT for denominators only. Reading Whale is opt-in.
"""

from pathlib import Path
import argparse
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal
from itertools import permutations
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(sys.argv.pop(1))
EXP = ROOT / "experiments"
sys.dont_write_bytecode = True
sys.path.insert(0, str(EXP / "listing-share"))
from measure import clocks

TAGS = "119a 119b 078a 078b 078c 090a 090b 091a 091b".split()
PINS = {
    path: digest
    for digest, path in (
        line.split()
        for line in (EXP / "w02-companions.sha256").read_text().splitlines()
        if line.strip()
    )
}


def checked(path, key):
    with path.open("rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != PINS[key]:
            raise ValueError(path)
    return path


def timeline():
    with (DATA / "dialogues.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["REC"][2:6]
            if tag in TAGS:
                yield tag, row


def align():
    checked(DATA / "dialogues.csv", "S01/sperm-whale-dialogues.csv")
    marks = defaultdict(list)
    for tag, row in timeline():
        icis = [float(row[f"ICI{k}"] or 0) for k in range(1, 29)]
        marks[tag].append(
            (float(row["TsTo"]), float(row["Duration"]), int(float(row["nClicks"])), icis)
        )
    arrays = {
        tag: tuple(np.asarray(z) for z in zip(*sorted(values))) for tag, values in marks.items()
    }
    offsets = clocks(arrays, 4)
    for a, b in permutations(TAGS, 2):
        if a[:3] == b[:3]:
            if abs(offsets[a, b] + offsets[b, a]) > 1e-8:
                raise ValueError(("nonreciprocal", a, b))
            if a < b:
                print(f"clock B->{a}: {b} {offsets[a, b]:+.9f} s")
    return offsets


class Trace:
    def __init__(self, tag):
        (path,) = (DATA / "S06").glob("sw??_" + tag + "prh10.mat")
        mat = loadmat(
            checked(path, "S06/" + path.name), squeeze_me=True, variable_names=["p", "pitch", "fs"]
        )
        assert mat["fs"] == 10
        p = mat["p"].astype(float)
        worn = np.flatnonzero(p > 20)
        self.start, self.end = worn[0] + 64, worn[-1]
        p[0] = p[1]
        self.depth = median_filter(p, size=5, origin=2, mode="nearest")
        self.pitch = np.rad2deg(mat["pitch"].astype(float))

    def read(self, t):
        idx = np.rint(t * 10).astype(int)
        ok = (idx >= self.start) & (idx <= self.end)
        i = idx.clip(self.start, self.end)
        v = (self.depth[i - 10] - self.depth[i - 60]) / 5.0
        angle = np.nanmean(self.pitch[i[:, None] - np.arange(50, 0, -1)], axis=1)
        return (
            self.depth[i],
            ok & (v >= 0.5) & (angle <= -20),
            ok & (abs(v) < 0.3) & (abs(angle) < 20),
        )


def build(views, clock, a):
    track = views[a]
    grid = np.arange((track.start + 9) // 10, track.end // 10 + 1)
    z, down, _ = track.read(grid)
    idx = np.flatnonzero(down & (z >= 2) & (z < 200))
    # Define descents on A before looking at B. Surface returns use the same integer grid.
    seconds = grid[idx]
    surf = np.cumsum(z < 2)[idx]
    runs = np.cumsum(np.r_[True, (np.diff(seconds) > 30) | (np.diff(surf) > 0)])[: len(idx)]
    joint = np.zeros(len(idx), dtype=bool)
    level, close = joint.copy(), joint.copy()
    for b in TAGS:
        if (a, b) not in clock:
            continue
        bz, bd, bl = views[b].read(seconds - clock[a, b])
        joint |= bd
        level |= bl & (bz < 30)
        close |= bd & (abs(bz - z[idx]) <= 8.7)
    for key, keep in [("S", level & ~joint), ("J", joint)]:
        yield key, seconds[keep], runs[keep], int(close[keep].sum())


def outcomes():
    marks = defaultdict(lambda: defaultdict(lambda: np.zeros(2, dtype=int)))
    for tag, row in timeline():
        t = int(Decimal(row["TsTo"]) // 1)
        marks[tag][t][int(row["Whale"] != "1")] += 1
    return marks


def main(score):
    clock = align()
    views = {a: Trace(a) for a in TAGS}
    table = [(a, *group) for a in TAGS for group in build(views, clock, a)]
    marks = outcomes() if score else None
    header = "tag state seconds descents close_seconds"
    if score:
        header += " own other any_mark_count own_descents other_descents any_descents"
    print(header)
    sums = {k: np.zeros(len(header.split()) - 2, dtype=int) for k in "SJ"}
    for a, key, times, runs, close in table:
        line = [len(times), len(set(runs)), close]
        if score:
            hist = np.array([marks[a].get(t, (0, 0)) for t in times], dtype=int).reshape(-1, 2)
            counts = np.column_stack((hist, hist.sum(axis=1)))
            line.extend(counts.sum(axis=0))
            line.extend(len(set(runs[col > 0])) for col in counts.T)
        print(a, key, *line)
        sums[key] += line
    for key, total in sums.items():
        print("TOTAL", key, *total)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", action="store_true")
    main(parser.parse_args().score)
