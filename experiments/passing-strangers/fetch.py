"""Fetch the positions of the 51 satellite-tagged whales of 2002-2005 from GBIF into a small sorted table.

  python3 -I fetch.py swss.csv [sex.csv]     sex.csv: sex and age class of each whale, for second_review.py
"""
import csv, json, sys, urllib.request

KEY = "f353d213-008e-4ee1-835b-f30c17e261d6"
rows, sex, off = set(), set(), 0
while True:
    url = f"https://api.gbif.org/v1/occurrence/search?datasetKey={KEY}&limit=300&offset={off}"
    page = json.load(urllib.request.urlopen(url, timeout=90))
    for r in page["results"]:
        rows.add((r["organismID"], r["verbatimEventDate"], "%.6f" % r["decimalLatitude"], "%.6f" % r["decimalLongitude"]))
        sex.add((r["organismID"], r.get("sex", ""), r.get("lifeStage", "")))
    off += 300
    if page["endOfRecords"]:
        break
with open(sys.argv[1], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(("whale", "time", "lat", "lon"))
    w.writerows(sorted(rows))
if len(sys.argv) > 2:
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("whale", "sex", "stage"))
        w.writerows(sorted(sex))
print(page["count"], "records,", len(rows), "different positions")
