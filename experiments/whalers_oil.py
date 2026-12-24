"""Did the voyages without a recorded strike bring oil home? Added after the score. python experiments/whalers_oil.py INPUTS"""
import collections
import csv
import re
import statistics
import sys

import whalers as W

root = sys.argv[1]
days, _, meets, hits = W.load(root)
maury = {r["VIDYearSSeq"].split(":")[0] for r in W.rows(root) if r["Source"] == "Maury"}
with open(W.checked(root, "W21/voyages_20260619.txt"), encoding="utf-8-sig", newline="") as f:
    landed = {r["voyageID"].strip().removeprefix("AV").lstrip("0"): r for r in csv.DictReader(f, delimiter="\t")}


def amount(text):
    digits = re.sub(r"[^\d.]", "", text or "")
    return float(digits) if digits else 0.0


ports = {}
for name, group in (("no strike recorded", [v for v in maury if meets[v] >= 10 and hits[v] == 0]), ("other Maury voyages", [v for v in maury if meets[v] < 10 or hits[v] > 0])):
    found = [landed[v.lstrip("0")] for v in group if v.lstrip("0") in landed]
    sperm = [amount(r["sperm"]) for r in found]
    cargo = [any(amount(r[c]) > 0 for c in ("sperm", "oil", "bone")) for r in found]
    print(f"{name}: {len(group)} voyages, {len(found)} in the voyage list, landed oil or bone {sum(cargo)}, landed sperm oil {sum(s > 0 for s in sperm)}, median {statistics.median(sperm):.0f} barrels of sperm oil")
    ports[name] = collections.Counter(" ".join(r["port"].split()) for r in found)
met = sorted({d["v"] for d in days if d["only"]})
sperm = [amount(landed[v.lstrip("0")]["sperm"]) for v in met if v.lstrip("0") in landed]
print(f"no strike recorded and sperm whales met in the area studied: {len(met)} voyages, {len(sperm)} in the list, landed sperm oil {sum(s > 0 for s in sperm)}, median {statistics.median(sperm):.0f} barrels")
print("home port of Maury voyages: no strike recorded, all Maury voyages")
both = ports["no strike recorded"] + ports["other Maury voyages"]
for port, n in both.most_common():
    if n > 3:
        print(f"   {port}: {ports['no strike recorded'][port]} of {n}")
