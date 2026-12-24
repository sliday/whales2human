"""Name the conversations in the four files of the S01 dialogue table that hold several. Plan: plan.md

python3 -I experiments/number-scope/make.py S01_dialogues.csv S19A_retagged.csv OUT.csv [--callers | --elsewhere SEED]
--elsewhere puts as many cuts at other calls of the same files.
--callers, added after the first runs, leaves the names of the recordings alone. Each conversation gets caller numbers
of its own instead, 1000 apart. Number 1 is the wearer of the tag and stays.
"""
import collections
import csv
import hashlib
import pathlib
import random
import sys

SHA = ["1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"]
FILES = ["sw061b002", "sw061b003", "sw061b004", "sw100b003"]


def table(path, digest):
    raw = pathlib.Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest, "unexpected input file"
    return raw.decode("utf8")


text, marks = table(sys.argv[1], SHA[0]), list(csv.DictReader(table(sys.argv[2], SHA[1]).lstrip("\ufeff").splitlines()))
rows = list(csv.reader(text.splitlines()))
head = rows[0]
rec, start, who = head.index("REC"), head.index("TsTo"), head.index("Whale")
bouts = collections.defaultdict(list)
for m in marks:
    bouts[m["Tag"].lower()].append((float(m["TsTo"]), int(float(m["Bout"]))))
lost = 0
for name in FILES:
    mine = sorted((r for r in rows[1:] if r[rec] == name), key=lambda r: float(r[start]))
    talk = []
    for r in mine:
        gap, b = min((abs(t - float(r[start])), b) for t, b in bouts[name[:6]])
        lost += gap > .002
        talk.append(b)
    if "--elsewhere" in sys.argv:
        rng = random.Random(f"{sys.argv[-1]} {name}")
        cuts = sum(a != b for a, b in zip(talk, talk[1:]))
        new = set(rng.sample(range(1, len(mine)), cuts))
        talk = [sum(k <= i for k in new) for i in range(len(mine))]
    first = {}
    for r, b in zip(mine, talk):
        first.setdefault(b, int(float(r[start])))
    for r, b in zip(mine, talk):
        if "--callers" not in sys.argv:
            r[rec] = f"{name}_{first[b]}"
        elif int(float(r[who])) != 1:
            r[who] = str(1000 * sorted(first).index(b) + int(float(r[who])))
    print(name, len(mine), "calls,", len(set(talk)), "conversations")
print("calls without a row in S19A:", lost)
with open(sys.argv[3], "w", encoding="utf8", newline="") as f:
    csv.writer(f, lineterminator="\r\n" if "\r\n" in text else "\n").writerows(rows)
