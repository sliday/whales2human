"""From the sound to rows of the tables in scores/, for a sample: python3 from_sound.py. A few minutes, 130 MB.

sound.csv names 14 recordings with their address and SHA-256. The rule was fixed in the plan before the test:
heard-*.csv.gz  at each station the two recordings whose names have the smallest SHA-256
deaf.csv.gz     the three rows whose names have the smallest SHA-256. Each has two recordings: one with the shots, one with the whale
"""

import csv
import hashlib
import pathlib
import re
import urllib.request

import numpy as np

import air_gun_pause as g
import replay

HERE = pathlib.Path(__file__).resolve().parent


def fetch(row):
    with urllib.request.urlopen(row["url"], timeout=120) as r:
        data = r.read()
    assert hashlib.sha256(data).hexdigest() == row["sha256"], f"{row['url']} is not the recording we used"
    return data


def compare(name, made, kept):
    """Every score of the row against the table, which keeps six digits."""
    made, kept = ([s for k in x["scores"] for s in k or [None]] for x in (made, kept))  # nothing is planted in a whale without a score
    if [bool(s) for s in made] != [bool(s) for s in kept]:
        return print(f"{name}: NOT the same scores are empty")
    a, b = (np.array([v for s in x if s for v in s]) for x in (made, kept))
    off = np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-3)) if len(a) else 0.0
    print(f"{name}: {len(a)} numbers, {'as in the table' if off < 1e-4 else f'NOT the same, up to {off:.1%} off'}", flush=True)


if __name__ == "__main__":
    rows = list(csv.DictReader((HERE / "sound.csv").open()))
    sound = {r["url"]: fetch(r) for r in rows}
    g.a.fetch = lambda name: next(v for k, v in sound.items() if k.endswith(name))
    table = {(len(r["weeks"]), r["file"]): r for r in replay.read()}
    found = {}
    for r in rows:
        name = r["url"].split("noaa-passive-bioacoustic/")[1]
        day = "-".join(re.search(r"\.(\d{4})(\d\d)(\d\d)T", name).groups())
        found[r["row"], r["gives"]] = s = g.work((r["station"], day, name))
        file = name.split("/")[-1]
        if r["gives"] == "both":
            clicks = sum(len(tc) for tc in g.trains(s))
            compare(f"{r['station']} {file}, {len(s['shots'])} shots, {clicks} clicks", g.heard(s), table[1, file])
    for row in dict.fromkeys(r["row"] for r in rows if r["gives"] == "shots"):
        stage, whale = found[row, "shots"], found[row, "whale"]
        assert g.is_stage(stage) and g.is_donor(whale)
        file, other = (x["file"].split("/")[-1] for x in (stage, whale))
        compare(f"shots of {file}, whale of {other}", g.deaf((stage, whale)), table[2, file])
