"""Deepest metre of each whale and minute, read out of the zip without unpacking it.   python3 -I depth.py accessory.csv.zip minutes.csv"""
import csv
import io
import sys
import zipfile

z = zipfile.ZipFile(sys.argv[1])
name = [x for x in z.namelist() if x.endswith("accessory.csv") and not x.startswith("__")][0]
deep = {}
with z.open(name) as f:
    r = csv.DictReader(io.TextIOWrapper(f))
    for q in r:
        if q["bar:barometric-depth"]:
            k, v = (q["individual-local-identifier"], q["timestamp"][:16]), -float(q["bar:barometric-depth"])      # the file counts metres below the surface as negative
            deep[k] = max(deep.get(k, -9), v)
with open(sys.argv[2], "w") as out:
    for (w, m), v in sorted(deep.items()):
        out.write(f"{w},{m},{v:.0f}\n")
