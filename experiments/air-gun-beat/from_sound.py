"""From the sound to rows of the two tables, for a sample: python3 from_sound.py. About a minute, 130 MB.

sound.csv names the recordings with their address and SHA-256. The rule by which they were chosen:
heard.csv.gz  row 0, and at each station the two recordings whose names have the smallest SHA-256
deaf.csv.gz   rows 0, 1 and 2, which stand in random order. Each has two recordings: one with the shots, one with the whale
"""

import csv
import hashlib
import itertools
import pathlib
import re
import tempfile
import urllib.request

import numpy as np

import air_gun_beat as a
import replay

HERE = pathlib.Path(__file__).resolve().parent


def fetch(row):
    with urllib.request.urlopen(row["url"], timeout=120) as r:
        data = r.read()
    assert hashlib.sha256(data).hexdigest() == row["sha256"], f"{row['url']} is not the recording we used"
    return data


def steps(times, per_second):
    """As in the tables: whole units, each counted from the one before."""
    whole = [0] + [round(t * per_second) for t in times]
    return " ".join(str(n - m) for m, n in itertools.pairwise(whole))


def same(what, found, table):
    """Largest difference between numbers. The number of numbers must be the same."""
    found, table = (np.array([float(v) for v in str(x).split()]) for x in (found, table))
    if len(found) != len(table):
        return f"{what}: {len(found)} instead of {len(table)}"
    return f"{what} {'as in the table' if np.array_equal(found, table) else f'off by {np.abs(found - table).max():.2g} at most'}"


if __name__ == "__main__":
    rows = list(csv.DictReader((HERE / "sound.csv").open()))
    heard, deaf = replay.table(HERE / "heard.csv.gz"), replay.table(HERE / "deaf.csv.gz")
    with tempfile.TemporaryDirectory() as tmp:
        keep, found = pathlib.Path(tmp), {}
        for row in rows:
            a.fetch = lambda _, row=row: fetch(row)
            file = row["url"].split("/")[-1]
            day = "-".join(re.search(r"\.(\d{4})(\d\d)(\d\d)T", file).groups())
            r = found[row["table"], int(row["row"]), row["gives"]] = a.work((row["station"], day, row["url"], float(row["full_scale_upa"]), False, keep))
            if row["table"] == "heard":
                t = heard[int(row["row"])]
                assert (t["station"], t["day"], t["file"]) == (row["station"], day, file)
                parts = [same("shots (ms)", steps(r["shots"], 1000), t["shots"]), same("clicks (0.1 ms)", steps(r["tc"], 10000), t["clicks"])]
                parts += [
                    same(name, r[key], t[key_])
                    for name, key, key_ in (("interval", "period", "interval"), ("loudness", "loud", "loud_db"), ("check of the click band", "leak", "leak_db"))
                ]
                print(f"heard row {row['row']}, {row['station']} {file}: {len(r['shots'])} shots, {len(r['tc'])} clicks. " + ", ".join(parts), flush=True)
        for i in sorted({int(r["row"]) for r in rows if r["table"] == "deaf"}):
            stage, whale = found["deaf", i, "shots"], found["deaf", i, "whale"]
            assert a.has_shots(stage) and "tc" not in stage and stage["leak"] <= a.LEAK and whale["clear"] < a.NO_SHOTS and a.is_whale(whale)
            days, scores = a.deaf((keep / (stage["file"][:-5] + ".npz"), stage, whale, i))
            assert days == (deaf[i]["shots_from"], deaf[i]["whale_from"])
            parts = [same(k, " ".join(map(repr, map(float, s))) if s else "", deaf[i][k]) for k, s in zip(("plain", "later", "pauses"), scores)]
            print(f"deaf row {i}, shots of {stage['file']}, whale of {whale['file']}: " + ", ".join(parts), flush=True)
