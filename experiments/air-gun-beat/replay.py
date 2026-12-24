"""Recomputes the result from the two tables in this folder, without any sound: python3 replay.py [FOLDER]. About two minutes.

heard.csv.gz  one row per recording with shots and a whale. Shots in ms and clicks in tenths of a ms, each counted from the one before
deaf.csv.gz   one row per deaf whale: its scores as it was, with the next click 20 ms later, and with a pause after one shot in ten
"""

import csv
import gzip
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import air_gun_beat as a


def table(path):
    with gzip.open(path, "rt", newline="") as f:
        return list(csv.DictReader(f))


def heard(folder):
    """The scan records of whales that heard shots. The scan has already chosen them."""
    passed = {"clear": 1, "least": 1, "rise": 99, "leak": 0}
    out = []
    for r in table(folder / "heard.csv.gz"):
        shots, clicks = np.cumsum([int(v) for v in r["shots"].split()]) / 1000, np.cumsum([int(v) for v in r["clicks"].split()]) / 10000
        out.append({"station": r["station"], "day": r["day"], "period": float(r["interval"]), "shots": shots, "tc": clicks, **passed})
    return out


def deaf(folder):
    """The scores of deaf whales with the station days of shots and whale: as they were, later, with pauses."""
    cases = ("plain", "later", "pauses")
    return [((r["shots_from"], r["whale_from"]), [tuple(map(float, r[k].split())) or None for k in cases]) for r in table(folder / "deaf.csv.gz")]


def replay(folder, say=print):
    stored = deaf(folder)
    a.deaf = lambda job: stored[job[-1]]
    return a.compare(heard(folder), [(None, None)] * len(stored), [None] * len(stored), workers=1, say=say)


if __name__ == "__main__":
    replay(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
