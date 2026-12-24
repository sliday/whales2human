"""Second calculation, no shared code. Usage: check.py LEVELS.csv  (standard library)

Each call in company against the nearest call of the wearer alone, within 60 s: louder or fainter.
Signs only. Neighboring signs of one tag are flipped together in blocks of five.
"""
import csv
import random
import sys
from collections import defaultdict

random.seed(6)
tapes = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], newline="")):
    tapes[r["tag"], r["clip"]].append({k: float(v) if k not in ("tag", "clip") and v else v for k, v in r.items()})
for column in ("tail", "peak"):
    for drop in (False, True):
        signs = defaultdict(list)
        for (tag, _), calls in tapes.items():
            calls.sort(key=lambda c: c["on"])
            others = [c for c in calls if not c["wearer"]]
            own = [c for c in calls if c["wearer"] and c[column] != ""]
            for c in own:
                c["over"] = any(o["on"] < c["off"] and o["off"] > c["on"] for o in others)
                c["after"] = any(0 <= c["on"] - o["off"] < 5 for o in others)
            alone = [c for c in own if not c["over"] and not c["after"]]
            for c in own:
                if (c["over"] and not drop) or (c["after"] and not c["over"]):
                    near = min(alone, key=lambda a: abs(a["on"] - c["on"]), default=None)
                    if near and abs(near["on"] - c["on"]) < 60:
                        signs[tag].append((c[column] > near[column]) - (c[column] < near[column]))
        blocks = [sum(v[i:i + 5]) for v in signs.values() for i in range(0, len(v), 5)]
        total = sum(blocks)
        p = (1 + sum(abs(sum(b * random.choice((1, -1)) for b in blocks)) >= abs(total) for _ in range(10000))) / 10001
        print(f"{column}, {'without overlaps' if drop else 'all company    '}: louder {sum(s > 0 for v in signs.values() for s in v)}, fainter {sum(s < 0 for v in signs.values() for s in v)}, equal {sum(s == 0 for v in signs.values() for s in v)}  p {p:.4f}  " + ", ".join(f"{t} {sum(s > 0 for s in v)}:{sum(s < 0 for s in v)}" for t, v in signs.items()))
