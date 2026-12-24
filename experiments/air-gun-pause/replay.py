"""Recomputes the result from the tables in scores/, without any sound: python3 replay.py. A minute.

heard-*.csv.gz  one row for each recording with shots and a whale, one file for each station
deaf.csv.gz     one row for each whale without shots, laid into a recording with shots and no whale

Every score is four numbers: delay score times weight, weight (thousands of intervals), pause score, number of pauses. Empty if there was too little.
"as it was" comes first, then what the reaction would give: `later` 8 ms, `pauses` after one shot in 20. In whales that heard shots each is planted twice.

  python3 replay.py write LINES    makes the tables from the lines of both score steps
"""

import collections
import csv
import gzip
import io
import pathlib
import sys

import air_gun_pause as g

HERE = pathlib.Path(__file__).resolve().parent / "scores"
CASES = ("as it was", "later", "pauses")


def write(rows):
    HERE.mkdir(exist_ok=True)
    files = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: r["job"]):
        name = "deaf" if len(r["weeks"]) == 2 else f"heard-{r['station']}"
        scores = [" | ".join(" ".join(f"{v:.6g}" for v in s) if s else "" for s in k) for k in r["scores"]]
        files[name].append([r["job"].split("/")[-1], r["station"], " ".join(map(str, r["weeks"])), r["leak"], r["loud"], *scores])
    for name, body in files.items():
        with (
            (HERE / f"{name}.csv.gz").open("wb") as raw,
            gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as z,
            io.TextIOWrapper(z, newline="") as f,
        ):
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["file", "station", "weeks", "leak", "loud", *CASES])
            w.writerows(body)


def read():
    out = []
    for f in sorted(HERE.glob("*.csv.gz")):
        with gzip.open(f, "rt", newline="") as t:
            for r in csv.DictReader(t):
                scores = [[[float(v) for v in s.split()] or None for s in r[c].split("|")] for c in CASES]
                out.append(
                    {
                        "file": r["file"],
                        "station": r["station"],
                        "weeks": [int(v) for v in r["weeks"].split()],
                        "leak": float(r["leak"]),
                        "loud": float(r["loud"]),
                        "scores": scores,
                    }
                )
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["write"]:
        write(g.lines(sys.argv[2]))
    g.report(read())
