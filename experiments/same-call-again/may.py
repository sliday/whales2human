"""Chosen after the score: the tags of May 2018 (S04). No type there, so the number of clicks.
    python3 -I experiments/same-call-again/may.py FOLDER_WITH_XLS     # needs xlrd
"""
import random
import sys
from collections import defaultdict
from pathlib import Path

import xlrd

clips = {}
for f in sorted(Path(sys.argv[1]).glob("sw14*_Coda_*.xls")):
    s, v = xlrd.open_workbook(str(f)).sheet_by_index(0), []
    for i in range(1, s.nrows):
        r = s.row_values(i)
        t = [x for x in r[4:] if isinstance(x, float) and x > 0]
        if len(t) > 1 and r[1] in (0.0, 1.0):
            v.append(dict(t=t[0], e=t[-1], n=len(t), me=r[1] == 1, gaps=[b - a for a, b in zip(t, t[1:])]))
    clips[f.stem] = sorted(v, key=lambda c: c["t"])
mine = [(k[:6], c) for k, v in clips.items() for c in v if c["me"]]
for t, c in mine:
    c["two"] = any(t != u and t[:5] == u[:5] and c["n"] == o["n"]
                   and all(abs(x - z) <= .002 for x, z in zip(c["gaps"], o["gaps"])) for u, o in mine)
box = defaultdict(lambda: ([], []))   # one tag, one number of clicks, one class of silence
count = defaultdict(lambda: [0, 0, 0, 0])
for k, v in clips.items():
    own = [c for c in v if c["me"]]
    for a, b in zip(own, own[1:]):
        if not 0 < b["t"] - a["e"] <= 30 or a["two"] or b["two"]:
            continue
        heard = any(not c["me"] and a["t"] + .15 < c["t"] < b["t"] - .15 for c in v)
        g = b["t"] - a["e"]
        box[k[:6], a["n"], (g > 2.5) + (g > 5)][heard].append(a["n"] == b["n"])
        for key in (k[:6], "all"):
            count[key][2 * heard] += a["n"] == b["n"]
            count[key][2 * heard + 1] += 1
for k, (a, b, c, d) in sorted(count.items()):
    print(k, f"unanswered {a}/{b}, answered {c}/{d}")


def effect(bs):
    up = down = 0
    for q, h in bs:
        w = len(q) * len(h) / (len(q) + len(h))
        up, down = up + w * (sum(q) / len(q) - sum(h) / len(h)), down + w
    return up / down


box = [b for b in box.values() if b[0] and b[1]]
real, rnd, far = effect(box), random.Random(1), 0
for _ in range(4000):
    fake = []
    for q, h in box:
        z = q + h
        rnd.shuffle(z)
        fake.append((z[:len(q)], z[len(q):]))
    far += abs(effect(fake)) >= abs(real) - 1e-12
print(f"like with like: {100 * real:+.1f} points, p {far / 4000:.3f}, "
      f"{sum(len(q) + len(h) for q, h in box)} pairs in {len(box)} boxes")
