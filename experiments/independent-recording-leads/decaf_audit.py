#!/usr/bin/env python3
"""T-1575 DECAF (S1575D): descriptive GBIF projection audit, not an outcome test."""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, time
from pathlib import Path

EXPECTED = "a8ab6dc750250f63f71e0a0c337c34cf6d69a374a028a389065751292385ffda"
KEY = "366075de-36c8-4ae9-b483-deb6cab266e3"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("json_response", type=Path)
    p.add_argument("--allow-new-response", action="store_true",
                   help="exploratory replay after an API revision; do not call it the pinned input")
    args = p.parse_args()
    raw = args.json_response.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    print("SHA-256:", sha)
    if sha != EXPECTED and not args.allow_new_response:
        raise SystemExit("Different bytes; inspect the revision before using --allow-new-response.")
    if sha != EXPECTED:
        print("UNPINNED RESPONSE")
    obj = json.loads(raw)
    rows = obj["results"]
    if not obj["endOfRecords"] or len(rows) != obj["count"] or obj["offset"] != 0:
        raise SystemExit("Incomplete occurrence projection")
    if any(r["datasetKey"] != KEY or r["speciesKey"] != 8123917 for r in rows):
        raise SystemExit("Unexpected dataset or species")
    by_id, by_time, by_station = defaultdict(list), defaultdict(list), defaultdict(list)
    dates, clock = Counter(), Counter()
    for r in rows:
        identifier = r["organismID"]
        stamp = r["eventDate"]
        coords = (r["decimalLatitude"], r["decimalLongitude"])
        by_id[identifier].append((stamp, coords))
        by_time[stamp].append(identifier)
        by_station[coords].append(identifier)
        dates[stamp[:10]] += 1
        local, tagged = datetime.fromisoformat(stamp).time(), time.fromisoformat(r["eventTime"].removesuffix("Z"))
        if not r["eventTime"].endswith("Z"):
            raise SystemExit("Unexpected eventTime convention")
        secs = lambda t: 3600*t.hour + 60*t.minute + t.second
        clock[(secs(local)-secs(tagged)) % 86400] += 1
    print("rows, distinct dates, timestamps:", len(rows), len(dates), len(by_time))
    print("per-date row counts:", sorted(dates.values()))
    print("organismID values, unique coordinate pairs:", len(by_id), len(by_station))
    print("IDs assigned exactly one coordinate pair:", sum(len({c for _,c in r})==1 for r in by_id.values()))
    print("coordinate pairs with exactly one ID:", sum(len(set(r))==1 for r in by_station.values()))
    print("IDs occurring at multiple timestamps:", sum(len({t for t,_ in r})>1 for r in by_id.values()))
    print("timestamp groups by distinct ID count:", sorted(Counter(len(set(r)) for r in by_time.values()).items()))
    print("repeated ID within timestamp groups:", sum(len(r)!=len(set(r)) for r in by_time.values()))
    print("eventDate clock minus eventTime (seconds modulo 86400):", sorted(clock.items()))
    fields = ("eventID", "individualCount", "behavior", "media", "samplingProtocol", "organismRemarks", "associatedMedia")
    print("populated candidate fields:", [(f, sum(bool(r.get(f)) for r in rows)) for f in fields])
    print("No independent animal movement established; no behavior score.")

if __name__ == "__main__":
    main()
