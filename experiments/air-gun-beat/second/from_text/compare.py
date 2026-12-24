"""Compares rows that from_text.py made with ours: python3 compare.py [FILE], kept.csv if none is named.

To make them again (75 MB): python3 compare.py fetch, then python3 from_text.py, which writes first.csv, then python3 compare.py first.csv.
"""

import csv
import gzip
import hashlib
import pathlib
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent

if sys.argv[1:] == ["fetch"]:
    (HERE / "sound").mkdir(exist_ok=True)
    for r in csv.DictReader((HERE.parents[1] / "sound.csv").open()):
        if r["gives"] == "both":
            data = urllib.request.urlopen(r["url"], timeout=120).read()
            assert hashlib.sha256(data).hexdigest() == r["sha256"], r["url"]
            (HERE / "sound" / r["url"].split("/")[-1]).write_bytes(data)
    sys.exit()

with gzip.open(HERE.parents[1] / "heard.csv.gz", "rt", newline="") as f:
    ours = {r["file"]: r for r in csv.DictReader(f)}
rows = list(csv.DictReader((HERE / (sys.argv[1] if len(sys.argv) > 1 else "kept.csv")).open()))
same = {"shots": 0, "clicks": 0}
for r in rows:
    t = ours[r["file"]]
    for what in same:
        a, b = r[what].split(), t[what].split()
        same[what] += sum(x == y for x, y in zip(a, b)) if len(a) == len(b) else 0
    assert abs(float(r["interval"]) - float(t["interval"])) < 1e-4 and abs(float(r["leak_db"]) - float(t["leak_db"])) < 1e-3
    assert all(abs(float(r[k]) - float(t[k + "_db"])) < 0.06 for k in ("loud", "quiet"))
print(
    f"{len(rows)} rows: {same['shots']} of {sum(len(ours[r['file']]['shots'].split()) for r in rows)} shots and {same['clicks']} of {sum(len(ours[r['file']]['clicks'].split()) for r in rows)} clicks the same, and every interval, level and check of the click band"
)
