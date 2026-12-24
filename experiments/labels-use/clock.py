"""Make clock.csv: which whale wore each tag, and the second of each file at which the sun set.

    python3 clock.py S19A_CSV > clock.csv

Wearer and tag-on time are read from S19A (Tag, Name, TagOnTime only). The clock is taken as local time, UTC-4, and as second 0 of the file.
On 19 and 31 March 2015 the written times contradict the calls two tags share by one hour. They are kept here as written; budget.py tries every way to mend them."""
import csv, datetime as dt, math, pathlib, sys

LAT, LON = 15.3, -61.4      # Dominica
SEEN = {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    SEEN[r["Tag"]] = r["Name"], r["TagOnTime"]


def sunset(day):
    """Hours of local time, sun 0.83 deg below the horizon, good to a few minutes."""
    b = 2 * math.pi * (day - 81) / 365
    equation = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
    dec = math.radians(23.45) * math.sin(2 * math.pi * (day + 284) / 365)
    lat = math.radians(LAT)
    h = math.acos((math.sin(math.radians(-.83)) - math.sin(lat) * math.sin(dec)) / math.cos(lat) / math.cos(dec))
    return 12 + math.degrees(h) / 15 - 4 - LON / 15 - equation / 60


print("tag,whale,sunset_s")
bouts = pathlib.Path(__file__).parent / "dives.csv"
for tag in dict.fromkeys(r["tag"] for r in csv.DictReader(open(bouts))):
    name, on = SEEN.get("sw" + tag[5:], ("", ""))
    s = round(sunset(int(tag[5:8])) * 3600 - sum(int(x) * k for x, k in zip(on.split(":"), (3600, 60, 1)))) if on else ""
    print(f"{tag},{name},{s}")
