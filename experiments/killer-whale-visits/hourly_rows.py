"""Take the rows of the five Gulf recorders out of the published hourly table, for review.

    python3 -I hourly_rows.py AllSites_HourlyBinaryData.csv hourly/

Table: Posdaljian and others 2024, https://doi.org/10.5061/dryad.4tmpg4fg2, CC0. Text of time, clicks, 5-minute bins with clicks and
effort is copied unchanged, in the order of the table. CB is cut in two so that no file is over 1 MiB. Join them again with
    python3 -I hourly_rows.py --join hourly/ joined.csv        a table that visits.py score, after.py and check.py can read"""
import csv
import hashlib
import pathlib
import sys

COLUMNS = ["tbin", "Count_Click", "Count_Bin", "Effort_Bin", "Effort_Sec"]
SHA = "25d6772626ae6e3a8283007f25af4a09278c174c78335723b3a59870e8ec2fa9"
if sys.argv[1] == "--join":
    with open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS + ["Site"])
        for p in sorted(pathlib.Path(sys.argv[2]).glob("*.csv")):
            for r in list(csv.reader(open(p)))[1:]:
                w.writerow(r + [p.stem.split("-")[0]])
else:
    assert hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() == SHA
    out = {}
    for r in csv.DictReader(open(sys.argv[1])):
        s = r["Site"]
        if s in ("CB", "KOA", "PT", "QN", "AB"):
            year = int(r["tbin"].split()[0].split("/")[2])
            out.setdefault(s if s != "CB" else "CB-1" if year < 2015 else "CB-2", []).append([r[c] for c in COLUMNS])
    pathlib.Path(sys.argv[2]).mkdir(exist_ok=True)
    for s, rows in sorted(out.items()):
        with open(pathlib.Path(sys.argv[2]) / f"{s}.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(COLUMNS)
            w.writerows(rows)
        print(s, len(rows), "rows,", rows[0][0], "to", rows[-1][0])
