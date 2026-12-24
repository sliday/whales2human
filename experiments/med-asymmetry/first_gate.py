"""Entry gate of plan.md section 6."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first_lib import *
d, h = load(); reps, e, w, strings, C = structure(d)
k = {}
for r in reps:
    ct = d.codatype[d.grpvar == r["g"]]
    k[r["g"]] = int(ct.isin(WEST_ID if r["loc"] == "HEL" else EAST_ID).sum())
pos = {L: sum(k[r["g"]] > 0 for r in reps if r["loc"] == L) for L in ("HEL", "BAL")}
print("GATE", pos, "published HEL 15 of 42, BAL 2 of 26")
save("first-gate.json", pos)
if abs(pos["HEL"] - 15) > 2 or abs(pos["BAL"] - 2) > 2:
    raise Stop("STOP: gate differs by more than 2")
print("GATE PASSED", "exactly" if pos == {"HEL": 15, "BAL": 2} else "WITH A DIFFERENCE")
