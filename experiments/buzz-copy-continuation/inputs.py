"""Pinned input and nominal coverage for the T-243 continuation audit."""
import csv
import hashlib
import io
import runpy
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.io import loadmat

US = 1_000_000
MARGIN = 120 * US
MINUTE = 60 * US
DIGESTS = {
    "buzz.zip": "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "data_sheet_2.zip": "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "data_sheet_3.zip": "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
    "mtab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
}
GROUPS = (
    ("2005-07-18", ("sw05_199a", "sw05_199b", "sw05_199c"), (39947, 45795, 53832), None),
    ("2017-07-01", ("sw17_182a", "sw17_182b"), (60953, 62236), 80280),
    ("2017-07-05", ("sw17_186a", "sw17_186b"), (61431, 83338), 101520),
)
TAGS = {tag for _, tags, _, _ in GROUPS for tag in tags}


@dataclass(frozen=True)
class Buzz:
    key: str
    tag: str
    start: int
    duration: int
    time: np.ndarray
    clip: np.ndarray
    level: np.ndarray

    @property
    def count(self):
        return int(np.count_nonzero((self.time < 2 * US) & ~self.clip))


def epoch(date):
    return int(datetime.fromisoformat(date).replace(tzinfo=timezone.utc).timestamp()) * US


def load(folder):
    for name, digest in DIGESTS.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected release of {name}")
    parser = runpy.run_path(str(Path(__file__).resolve().parents[1] / "continuous_pos_control.py"))
    table = parser["_unpack_df"](parser["_read_rdata"](folder / "mtab.Rd")["mtab"])
    fields = ("Tag_ID", "Start_UTC", "sfromtot", "Session", "UPAS_tsince")
    origins, minutes, observed = {}, defaultdict(set), defaultdict(set)
    for tag, start, elapsed, session, upas in zip(*(table[k] for k in fields)):
        if tag not in TAGS:
            continue
        tick = round(start * US)
        origin = tick - round(elapsed * US)
        if tag in origins and origins[tag] != origin:
            raise ValueError(f"Inconsistent recording origin on {tag}")
        origins[tag] = origin
        if tick in observed[tag]:
            raise ValueError(f"Repeated minute on {tag}")
        observed[tag].add(tick)
        if session == "Baseline" and (not tag.startswith("sw05") or (np.isfinite(upas) and upas != 0)):
            minutes[tag].add(tick)
    for date, tags, clock, _ in GROUPS:
        for tag, start in zip(tags, clock):
            if origins[tag] != epoch(date) + start * US:
                raise ValueError(f"Wrong origin for {tag}")
            first = min(observed[tag])
            if any((tick - first) % MINUTE for tick in observed[tag]):
                raise ValueError(f"Inconsistent minute phase on {tag}")

    detections = {}
    for archive in ("data_sheet_2.zip", "data_sheet_3.zip"):
        with ZipFile(folder / archive) as file:
            for tag in sorted(TAGS):
                name = f"C_table_{tag}.mat"
                if name not in file.namelist():
                    continue
                if tag in detections:
                    raise ValueError(f"Repeated detection table for {tag}")
                data = loadmat(io.BytesIO(file.read(name)), squeeze_me=True,
                               variable_names=("sfromtot", "clipped", "ppeak"))
                if not np.isfinite(data["sfromtot"]).all():
                    raise ValueError(f"Missing detection times on {tag}")
                times = np.rint(data["sfromtot"] * US).astype(np.int64)
                if np.any(np.diff(times) <= 0):
                    raise ValueError(f"Detection times not strictly increasing on {tag}")
                detections[tag] = times, data["clipped"].astype(bool), data["ppeak"]

    buzzes = defaultdict(list)
    with ZipFile(folder / "buzz.zip") as file:
        with file.open("IsojunnoMiller_2018_btab.csv") as csvfile:
            for row in csv.DictReader(io.TextIOWrapper(csvfile, newline="")):
                tag = row["ind"]
                if tag not in TAGS:
                    continue
                start = round(float(row["sfromtot"]) * US)
                duration = round(float(row["duration"]) * US)
                if duration < 4 * US:
                    continue
                time, clip, level = detections[tag]
                a, b = np.searchsorted(time, [start, start + duration])
                buzzes[tag].append(Buzz(row[""], tag, origins[tag] + start, duration,
                                        time[a:b] - start, clip[a:b], level[a:b]))
    return buzzes, minutes


def pair_views(buzzes, minutes, shift):
    for date, tags, _, cutoff in GROUPS:
        end = None if cutoff is None else epoch(date) + cutoff * US
        for a, b in combinations(tags, 2):
            beta = shift * US
            phases = {tag: min(minutes[tag]) for tag in (a, b)}
            def covered(mark, delta):
                low = mark.start + delta - MARGIN
                high = mark.start + delta + mark.duration + MARGIN
                if end is not None and high > end:
                    return False
                for peer, dt in ((a, 0), (b, beta)):
                    phase = phases[peer]
                    first = phase + (low - dt - phase) // MINUTE * MINUTE
                    if any(t not in minutes[peer] for t in range(first, high - dt, MINUTE)):
                        return False
                return True
            yield date, a, b, [x for x in buzzes[a] if covered(x, 0)], [
                x for x in buzzes[b] if covered(x, beta)]
