"""Are the positions on one time base?   python3 -I clock.py DATA MINUTES      MINUTES from depth.py. No angle between whales is computed.

Mexico: Argos positions get their time from the satellite, not from the tag. We move the GPS track of each whale by some minutes and ask at
which shift the Argos positions of classes 2 and 3 lie nearest to it (median distance, GPS gaps of an hour or less).
California: a GPS fix needs the tag at the surface. We move the fixes by whole minutes and ask at which shift the depth record of the same
tag is shallowest most often (greatest depth of the minute below 10 m). This ties fixes and depth of one tag, not two tags."""
import collections
import csv
import datetime as dt
import sys

import numpy as np

import importlib.util
import pathlib
spec = importlib.util.spec_from_file_location("rank", pathlib.Path(__file__).with_name("rank.py"))
rank = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rank)

folder, minutes = sys.argv[1:3]
sea, _ = rank.read(folder)
rows, _, _ = rank.collect(sea)
used = {(r[0], w) for r in rows for w in r[1:3]}
sec = lambda s: dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp()

raw = list(csv.DictReader(open(f"{folder}/irvine-gom-2011-2013/Sperm_whales_Gulf_of_Mexico_2011-2013_-_Argos_data.csv")))
gps = [r for r in csv.DictReader(open(f"{folder}/{rank.FILES['Mexico'][0]}")) if r["visible"] == "true" and r["location-lat"]]
lat0 = np.median([p for p in {(r["individual-local-identifier"], r["timestamp"]): float(r["location-lat"]) for r in gps
                              if r["manually-marked-outlier"] != "true"}.values()])
print("Mexico, median km from Argos positions to the GPS track moved by so many minutes")
shifts = (-60, -30, -20, -10, -5, 0, 5, 10, 20, 30, 60)
print(" " * 24 + "cases " + " ".join(f"{s:+6d}" for s in shifts))
for w in sorted(sea["Mexico"]):
    a = sea["Mexico"][w]
    p = np.array([(sec(r["timestamp"]), float(r["location-long"]) * 111.32 * np.cos(np.radians(lat0)), float(r["location-lat"]) * 111.13)
                  for r in raw if r["individual-local-identifier"] == w and r["argos:lc"] in ("2", "3") and r["location-lat"]])
    if ("Mexico", w) not in used or not len(p):
        continue
    i = np.clip(np.searchsorted(a[:, 0], p[:, 0]), 1, len(a) - 1)
    p = p[(a[i, 0] - a[i - 1, 0] <= 3600) & (p[:, 0] > a[0, 0] + 3600) & (p[:, 0] < a[-1, 0] - 3600)]
    d = [np.nanmedian(np.hypot(*(rank.at(a, p[:, 0] + 60 * s) - p[:, 1:]).T)) if len(p) else np.nan for s in shifts]
    print(f"  {w:22s}{len(p):6d} " + " ".join(f"{x:6.2f}" for x in d))

deep = collections.defaultdict(dict)
for w, m, q in csv.reader(open(minutes)):
    deep[w][int(sec(m) // 60)] = float(q)
print("California, share of fixes in a minute that stayed above 10 m, fixes moved by so many minutes")
shifts = (-10, -5, -3, -2, -1, 0, 1, 2, 3, 5, 10)
print(" " * 24 + "cases " + " ".join(f"{s:+6d}" for s in shifts))
for w in sorted(sea["California"]):
    if w in deep and ("California", w) in used:
        m = (sea["California"][w][:, 0] // 60).astype(int)
        m = m[[all(x + s in deep[w] for s in shifts) for x in m]]
        print(f"  {w:22s}{len(m):6d} " + " ".join(f"{np.mean([deep[w][x + s] < 10 for x in m]) if len(m) else np.nan:6.2f}" for s in shifts))
print("whales in the test without a depth record:", ", ".join(sorted(w for s, w in used if s == "California" and w not in deep)))
