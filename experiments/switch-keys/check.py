"""Independent check of the primary comparison on the pinned input."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
from statistics import mean

file = Path(sys.argv[1])
if hashlib.sha256(file.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
    raise SystemExit("Wrong release")
with file.open(encoding="utf-8-sig", newline="") as stream:
    data = list(csv.DictReader(stream))


selected = "106a 114b 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a".split()
gains = []
total = Counter()
for short in selected:
    entries = sorted((Q(r["TsTo"]), int(r["codaNUM2018"]), r["Focal"]) for r in data
                     if r["Tag"] == "sw" + short and r["Focal"] and int(r["codaNUM2018"]) > 0)
    cuts = [0] + [j for j in range(1, len(entries)) if entries[j][0]-entries[j-1][0] > 10]
    cuts.append(len(entries))
    changes = key_changes = trials = 0
    for a, b in pairwise(cuts):
        part = entries[a:b]
        if len(part) < 3 or len({item[2] for item in part}) != 2:
            continue
        clock = {t: label for t, k, label in part}
        codes = {k: label for t, k, label in part}
        if len(part) != len(clock) or len(part) != len(codes):
            continue
        changes += sum(clock[u] != clock[v] for u, v in pairwise(sorted(clock)))
        key_changes += sum(codes[u] != codes[v] for u, v in pairwise(sorted(codes)))
        trials += len(part) - 1
        total["blocks"] += 1
    if trials:
        gains.append(Q(changes-key_changes, trials))
    total.update(time=changes, key=key_changes, trials=trials)
print(total, len(gains), float(mean(gains)))
assert total == dict(blocks=104, time=1215, key=104, trials=1965)
assert len(gains) == 14 and round(float(mean(gains)), 8) == 0.56222783
