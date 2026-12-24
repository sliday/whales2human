"""Second program for plan.md, standard library only, shares no code with score.py.
Pairs are compared inside boxes of one date, one type and one class of silence.
    python3 -I experiments/same-call-again/check.py TABLE
"""
import csv
import random
import sys
from collections import defaultdict

MONTH = {"מרץ": "03", "מאי": "05"}
rows = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    gaps = [float(r[f"ICI{k}"] or 0) for k in range(1, 41)]
    d, m, y = r["Date"].split("-")
    t = float(r["TsTo"])
    rows[r["Tag"]].append(dict(t=t, e=t + max(sum(gaps), float(r["Duration"])), me=r["Focal"][:1] == "1",
                               kind=r["guy_coda_type"], gaps=gaps, day=y + MONTH.get(m, m) + d, tag=r["Tag"]))
rows = {k: sorted(v, key=lambda c: c["t"]) for k, v in rows.items() if any(c["me"] for c in v)}
mine = [c for v in rows.values() for c in v if c["me"]]
for c in mine:
    c["two"] = any(o["tag"] != c["tag"] and o["day"] == c["day"]
                   and all((x > 0) == (z > 0) and abs(x - z) <= .002 for x, z in zip(c["gaps"], o["gaps"]))
                   for o in mine)
pairs = []
for v in rows.values():
    own = [i for i, c in enumerate(v) if c["me"]]
    for i, j in zip(own, own[1:]):
        a, b = v[i], v[j]
        reach, broken = a["e"], False
        for c in v[i + 1:j + 1]:
            broken |= c["t"] - reach > 60
            reach = max(reach, c["e"])
        silence = b["t"] - a["e"]
        if broken or not 0 < silence <= 30 or a["two"] or b["two"]:
            continue
        others = [c for c in v if not c["me"]]
        heard = any(a["t"] + .15 < c["t"] < b["t"] - .15 for c in others)
        pairs.append((a["day"], a["kind"], sum(silence > x for x in (1.5, 2.5, 3.5, 5, 8, 14)),
                      heard, a["kind"] == b["kind"]))
print(len(pairs), "pairs,", sum(not p[3] for p in pairs), "unanswered")


def compare(pairs):
    box = defaultdict(lambda: ([], []))
    for *key, heard, same in pairs:
        box[tuple(key)][heard].append(same)
    box = [b for b in box.values() if b[0] and b[1]]
    def effect(bs):
        up = down = 0
        for q, h in bs:
            w = len(q) * len(h) / (len(q) + len(h))
            up += w * (sum(q) / len(q) - sum(h) / len(h))
            down += w
        return up / down
    real, rnd, far = effect(box), random.Random(1), 0
    for _ in range(4000):
        fake = []
        for q, h in box:
            z = q + h
            rnd.shuffle(z)
            fake.append((z[:len(q)], z[len(q):]))
        far += abs(effect(fake)) >= abs(real) - 1e-12
    return f"{100 * real:+.1f} points, p {far / 4000:.2f}, {sum(len(q) + len(h) for q, h in box)} pairs in {len(box)} boxes"


print("all dates           ", compare(pairs))
print("without 2 March 2015", compare([p for p in pairs if p[0] != "20150302"]))
print("only type 1+1+3     ", compare([p for p in pairs if p[1] == "1+1+3"]))
print("other types         ", compare([p for p in pairs if p[1] != "1+1+3"]))
