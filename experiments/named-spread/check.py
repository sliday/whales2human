"""Independent check of the primary comparison on the pinned input."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from math import comb
from pathlib import Path
from statistics import mean

file = Path(sys.argv[1])
if hashlib.sha256(file.read_bytes()).hexdigest() != "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45":
    raise SystemExit("Wrong release")
with file.open(encoding="utf-8-sig", newline="") as stream:
    data = list(csv.DictReader(stream))


def partition(row):
    d, m, y = map(int, row["Date"].replace("/", "-").split("-"))
    day = y, m, d
    n = int(row["nClicks"])
    if 2005 <= y <= 2012 and 4 <= n <= 10:
        values = tuple(Q(row["ICI" + str(k)]) for k in range(1, n))
        if min(values) > 0:
            return day, values


freq = Counter(map(partition, data))
cells = defaultdict(lambda: defaultdict(list))
for row in data:
    key = partition(row)
    if not key or freq[key] != 1:
        continue
    day, gaps = key
    caller, unit, kind = [row[x].strip() for x in ("IDN", "Unit", "CodaType")]
    if len(unit) != 1 or not unit.isascii() or not unit.isalpha() or not kind or "NOISE" in kind.upper():
        continue
    if caller != "0" and not (caller.isdecimal() and len(caller) == 4 and caller[0] != "0"):
        continue
    cells[day, kind, unit, len(gaps)][caller].append(tuple(g/sum(gaps) for g in gaps))


def variation(group):
    # Sum pairwise distances by sorted ranks per coordinate.
    n = len(group)
    total = sum(sum((2*i + 1 - n)*v for i, v in enumerate(sorted(col))) for col in zip(*group))
    return total / 2, comb(n, 2)


for guard in (False, True):
    scores = defaultdict(list)
    names = unknown = pairs = 0
    for (date, _, _, _), members in cells.items():
        anon = members.get("0", [])
        named = [v for code, vs in members.items() if code != "0" for v in vs]
        if min(len(anon), len(named)) < 2:
            continue
        x, nx = variation(anon)
        y, ny = variation(named)
        if guard:
            for key, within in members.items():
                if key != "0":
                    subtotal, n = variation(within)
                    y -= subtotal
                    ny -= n
        if ny:
            scores[date].append(x/nx - y/ny)
            names += ny
            unknown += nx
            pairs += 1
    answer = len(scores), pairs, unknown, names, round(float(mean(map(mean, scores.values()))), 8)
    print("guard", guard, answer)
    expected = (8, 10, 2800, 4505, -0.03320130) if guard else (14, 28, 10561, 9097, 0.00280293)
    assert answer == expected
