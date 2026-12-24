"""Runs a program again with six records cut at the moment the tag came off the whale.

Usage: python3 -I experiments/tag-off/replay.py [--uncut] PROGRAM.py ARGUMENTS OF THE PROGRAM

Most tags of S06 recorded on after they had left the whale. Seventeen or more came off below the surface and floated up for up to 45 minutes. The depth looks
like a whale on its way up. Tag records and rows of S19A after these moments (s) are left out.
The program itself is not changed.
"""
import pathlib
import re
import runpy
import sys

import pandas as pd
import scipy.io

OFF = {"106a": 30625, "114b": 23360, "119a": 33440, "061b": 26800, "078a": 35570, "085a": 34230,  # T-298
       "106b": 32120, "119b": 31580, "090b": 32480, "090c": 30140, "091a": 31520, "091b": 29540, "097a": 23060, "100b": 33920, "133a": 22280, "061c": 21860,  # find.py, 100 s before the first still minute
       "114a": 27988, "078c": 36143, "090a": 36851, "100a": 20510, "103a": 22118, "115a": 16776, "115b": 2908, "133b": 16260, "134a": 13194}  # deployments.csv of T-1632, most at the surface
loadmat, read_csv = scipy.io.loadmat, pd.read_csv


def load(path, *a, variable_names=None, **k):
    key = re.search(r"_(\d+[a-z])prh", pathlib.Path(path).name)
    m = loadmat(path, *a, variable_names=None if variable_names is None else [*variable_names, "fs"], **k)
    if key and key[1] in OFF:
        n = int(OFF[key[1]] * float(m["fs"].squeeze()))
        for x, v in m.items():
            if hasattr(v, "shape") and max(v.shape, default=0) > n:
                m[x] = v[:n] if v.shape[0] > n else v[:, :n]
    return m


def table(*a, **k):
    d = read_csv(*a, **k)
    if {"Tag", "TsTo"} <= set(d.columns):
        d = d[~(d.TsTo >= d.Tag.str[2:].map(OFF))].reset_index(drop=True)
    return d


cut = sys.argv[1] != "--uncut"
sys.argv = sys.argv[1 if cut else 2:]
if cut:
    scipy.io.loadmat, pd.read_csv = load, table
sys.path.insert(0, str(pathlib.Path(sys.argv[0]).parent))
runpy.run_path(sys.argv[0], run_name="__main__")
