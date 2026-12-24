"""Do the open killer whale tables hold anything from before a family's first photograph at the fishing lines?

    python3 -I killer_whales.py nbda.csv global.csv

Counts only, made on 24 December 2026 after the score of T-2624, with no plan. No learning is tested and nothing of the published
result is recomputed. Tables: Auguin and others 2025, https://doi.org/10.6084/m9.figshare.28595852, version 1, no licence stated, so
they are not in this repository. Rules: a family is a value of the column Unit; its first photograph at the lines is the earliest
row with the platform "fishing_vessel"; every other platform counts as away from the lines. nbda.csv is the table made for the
study's learning test. global.csv is the larger one, read in the same way for the same families. Standard library only."""
import collections
import csv
import hashlib
import sys

SHA = ("0f9698ce491030d792504aa466d5b696cdecf87dfc37c90c3e9ddefeb8be175d",
       "74203a10124837ff6d5444d030f569a228d4a3a1409b08d13213f0ebfa916545")
NAMES = ("nbda.csv", "Unit", "Date", "Platform"), ("global.csv", "Unit", "date", "platform")
families = None
for path, sha, (name, unit, date, platform) in zip(sys.argv[1:3], SHA, NAMES):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == sha, name
    first = collections.defaultdict(lambda: {"lines": "9999", "away": "9999"})
    rows = 0
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:     # a few names are in another encoding
        for r in csv.DictReader(f):
            if families is not None and r[unit] not in families:
                continue
            rows += 1
            k = "lines" if r[platform] == "fishing_vessel" else "away"
            first[r[unit]][k] = min(first[r[unit]][k], r[date])
    families = families or set(first)
    years = collections.Counter(v["lines"][:4] for v in first.values())
    before = sorted(u for u, v in first.items() if v["away"][:10] < v["lines"][:10])
    print(f"{name}: {rows} rows, {len(first)} families")
    print("  first photograph at the lines, families by year: " + ", ".join(f"{y} {n}" for y, n in sorted(years.items())))
    print(f"  families photographed away from the lines on an earlier day: {len(before)} of {len(first)} ({', '.join(before)})")
