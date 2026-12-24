"""The input table of boing.py from one public file, instead of 23 calls to the OBIS interface.

Added after the score, on 24 December 2026, for @DenisSergeevitch's recount. Python 3.11+, pyarrow.

  curl -o minke.parquet https://obis-open-data.s3.amazonaws.com/occurrence/a980a1b5-c77e-43ee-8548-f9a5eb506e2a.parquet
  python3 -I from_bucket.py minke.parquet BOINGS_CSV

The file is 60,937,061 bytes, dated 9 October 2025. The program says whether the result is the pinned table."""
import csv
import hashlib
import sys

import pyarrow.parquet as pq

FILE = "17212e001024bb6849d6d15115df2e8ebf481866b88f50c80a6d3bbb182eb3d4"
TABLE = "4e6d2568f28cdaa7708cff6d7f1b6209ede6aa2671ae12adbecbc0d1a1bab9f9"


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


source, target = sys.argv[1:3]
print("file:", "the one we read" if digest(source) == FILE else "another version than ours")
t = pq.ParquetFile(source).read(columns=["source.catalogNumber", "source.eventDate", "source.decimalLatitude", "source.decimalLongitude"])
rows = {}
for r in t.column("source").to_pylist():
    place = [f"{float(r[k]):.6f}".rstrip("0").rstrip(".") for k in ("decimalLatitude", "decimalLongitude")]
    rows[int(r["catalogNumber"].split("_")[1])] = (r["eventDate"], *place)
with open(target, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["oid", "time_utc", "lat", "lon"])
    w.writerows([k, *rows[k]] for k in sorted(rows))
print(len(rows), "rows,", "the pinned table" if digest(target) == TABLE else "NOT the pinned table")
