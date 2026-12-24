"""Post hoc ceiling for the frozen history rule, without scoring movement."""
from collections import Counter
import runpy
import sys
from pathlib import Path

api = runpy.run_path(str(Path(__file__).with_name("gulf_layer.py")))
streams = api["read"](sys.argv[1])


def histories(rows):
    # Enumerate every whole-second placement of the 30 s grid.
    phases = []
    for phase in range(30):
        bins = api["bins"](rows, phase, float("inf"), False)
        deep = {t for t, values in bins.items() if values[3]}
        phases.append([t-phase for t in deep if t-30 in deep and t-60 in deep])
    return phases


a, b = map(histories, streams)
# A fixed clock and grid imply one difference and one residue class.
ceiling = 0
for left in a:
    for right in b:
        hits = Counter(x-y for x in left for y in right)
        ceiling = max(ceiling, max(hits.values(), default=0))
print("eligible endpoints across phases", sum(map(len, a)), sum(map(len, b)))
print("max joint histories", ceiling, "match ceiling", 2*(ceiling//2))
