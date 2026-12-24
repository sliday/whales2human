"""Yearly association of every pair of Dominica units, 2005-2016, from open sighting records.

    python -s -E association.py Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx rsos180914_si_002.xlsx [OUT.csv]
A pair is together on a day if members of both were identified within two hours of each other.
The index is days together divided by the mean number of days on which each unit was seen.
"""
import collections
import csv
import hashlib
import itertools
import sys

import openpyxl

SHA = ("10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
       "705d73a1af8801c5d916b5f822e1d307fc2b8b52cc15e8ba292feaabf9e54103")  # sightings, unit of each whale
# Days with F, days with U, index: Table S4 of the supplement to Konrad et al. 2018
S4 = {2006: (9, 1, 0), 2008: (20, 12, .69), 2009: (7, 3, .60), 2010: (14, 11, .80), 2011: (4, 5, .89),
      2012: (2, 2, 1.00), 2015: (11, 12, .96), 2016: (3, 3, 1.00)}


def rows(path, sha, sheet=0):
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != sha:
        raise SystemExit(f"{path} differs from the version used")
    it = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[sheet].iter_rows(values_only=True)
    head = next(it)
    return [dict(zip(head, r)) for r in it]


def table(sightings, whales):
    """{(unit, unit, year): (days with the first, days with the second, days together)}"""
    unit = {str(r["Individual"]): r["Social Unit"] for r in rows(whales, SHA[1])}
    slots = collections.defaultdict(lambda: collections.defaultdict(list))
    lost = 0
    for r in rows(sightings, SHA[0]):
        u = unit.get(str(r["IDN"]))
        lost += u in (None, "None")
        if u not in (None, "None"):
            slots[u, r["DateTime"].year][r["DateTime"].date()].append(r["DateTime"])
    print(f"identifications without a unit in the list: {lost}")
    out = {}
    for u, v in itertools.combinations(sorted({u for u, _ in slots}), 2):
        for y in sorted({y for _, y in slots}):
            a, b = slots.get((u, y)), slots.get((v, y))
            if a and b:
                both = sum(any(abs((p - q).total_seconds()) <= 7200 for p in a[d] for q in b[d]) for d in set(a) & set(b))
                out[u, v, y] = len(a), len(b), both
    return out


def index(cell):
    return 2 * cell[2] / (cell[0] + cell[1])


def main():
    t = table(*sys.argv[1:3])
    print("F and U, days with F, days with U, index, against Table S4:")
    for y, (f, u, hwi) in S4.items():
        c = t["F", "U", y]
        print(f"  {y}: {c[0]} {c[1]} {index(c):.2f} | {f} {u} {hwi:.2f}")
    pairs = {k[:2] for k in t}
    ever = {k[:2] for k, c in t.items() if c[2]}
    print(f"{len(pairs)} pairs seen in one year or more, {len(ever)} ever together")
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["unit_1", "unit_2", "year", "days_1", "days_2", "days_together", "index"])
            w.writerows([*k, *c, f"{index(c):.2f}"] for k, c in sorted(t.items()))


if __name__ == "__main__":
    main()
