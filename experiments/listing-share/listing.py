"""How much of what a tag could list does its table list, given the depth of its wearer?

    from listing import share, expected
    share(depth)                      one value per sample
    expected(depth)                   (middle, low, high) for calls spread evenly over the series
    expected(depth, unit="codas")     the same for single codas instead of whole exchanges

depth: metres, any even sampling. Pass only time when the tag was on a whale: a tag on a boat also reads 0 m.
"exchanges": mean share listed per exchange. Its limits come from drawing the encounters again, 95% of draws. There are only one
to four encounters in a band, so take them as a rough range. Use it to ask if a window shows any call.
"codas": pooled share, lowest and highest date with ten codas. Use it for counts of codas.
Rates are in shares.csv, made by measure.py. They are shares of what a second table lists, so more likely too high than too low.
"""
import csv
import hashlib
from pathlib import Path

import numpy as np

with open(Path(__file__).with_name("shares.csv"), newline="") as f:
    TABLE = list(csv.DictReader(f))
EDGES = (2, 200, 400)
COLUMNS = {"exchanges": ("mean_exchange_share", "low", "high"), "codas": ("share", "date_low", "date_high")}


def manifest():
    """(SHA-256, file name) of every input of measure.py and example.py."""
    return [line.split() for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines()]


def verified(folder, table=None):
    """Paths of the pinned depth files, and of the table if given. Stops if one is missing or differs from inputs.sha256."""
    paths = {}
    for digest, name in manifest():
        path = Path(folder) / name if name.endswith(".mat") else table and Path(table)
        if not path:
            continue
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{path} is missing or differs from inputs.sha256")
        paths[name] = path
    return [path for name, path in paths.items() if name.endswith(".mat")]


def worn(p, fs, least=1.0):
    """First and last second of the dives: stretches deeper than 20 m that last `least` seconds or more, so that a sensor fault is no dive.
    p: depth at its full rate fs. A fault lasts a few samples. least=0 takes any sample below 20 m."""
    edge = np.flatnonzero(np.diff(np.r_[False, p > 20, False].astype(int))).reshape(-1, 2)
    edge = edge[edge[:, 1] - edge[:, 0] >= least * fs]
    return edge[0, 0] / fs, (edge[-1, 1] - 1) / fs


def share(depth, unit="exchanges", column=0):
    """Share listed at each depth. column: 0 middle, 1 low, 2 high. Missing depth gives NaN."""
    depth = np.asarray(depth, float)
    rate = np.array([float(r[COLUMNS[unit][column]]) for r in TABLE])
    return np.where(np.isnan(depth), np.nan, rate[np.searchsorted(EDGES, depth, "right")])


def expected(depth, unit="exchanges"):
    """Mean share over the series: middle, low, high. The limits move all bands together."""
    return tuple(float(np.nanmean(share(depth, unit, c))) for c in range(3))
