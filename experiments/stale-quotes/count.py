"""Counts of marks.csv, and a check that every row of the four lists has one mark.

python3 -I experiments/stale-quotes/count.py
"""
import collections
import csv
import pathlib

here = pathlib.Path(__file__).parent


def table(name):
    return list(csv.DictReader(open(here / name, encoding="utf8", newline="")))


def key(r):
    return r["id"], r["from"], r["line"], r["to"]                           # an identifier can occur twice


marks = table("marks.csv")
for part, name in zip("1234", ("suspects.csv", "incoming.csv", "beside.csv", "never.csv")):
    rows = [r for r in marks if r["part"] == part]
    assert sorted(map(key, rows)) == sorted(map(key, table(name))), f"part {part} is not complete"
    print("part", part, len(rows), dict(collections.Counter(r["mark"] for r in rows)), "read in part 6:", dict(collections.Counter(r["mark"] for r in rows if r["read"] == "part 6")))
two = [r for r in marks if r["part"] == "2"]
result = [r for r in two if r["mark"] != "no result"]
stale = [r for r in two if r["mark"] == "stale"]
print("sentences:", len(two), "about", len({r["to"] for r in two}), "pages. They state a result:", len(result), "out of date:", len(stale), f"= {100 * len(stale) / len(result):.1f}%")
print("read again in part 6:", sum(r["read"] == "part 6" for r in two), "of them state a result:", sum(r["read"] == "part 6" for r in result))
places = sorted({(r["from"], r["line"], r["to"]) for r in marks if r["mark"] == "stale"})
print("different places out of date in the four parts:", len(places))
for p in places:
    print("  ", *p)
