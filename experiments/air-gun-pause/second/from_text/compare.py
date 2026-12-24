"""Compares what from_text.py found with ours: python3 compare.py [FILE], first.json.gz if none is named.

from_text.py   finds shots and clicks from the text of the plan alone. Its author had not seen our program
first.json.gz  its first output, saved before it was compared
ours.json.gz   the same 14 recordings as our scan kept them, chosen by the rule in the plan

After the first comparison one line of from_text.py was changed: it takes the mean of a recording in 64 bits. With that every number is the same.
To see it (130 MB): python3 compare.py fetch, then python3 from_text.py new.json, then python3 compare.py new.json.
"""

import csv
import gzip
import hashlib
import json
import pathlib
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent


def load(name):
    with (gzip.open if name.endswith(".gz") else open)(HERE / name, "rt") as f:
        return json.load(f)


if sys.argv[1:] == ["fetch"]:
    (HERE / "sound").mkdir(exist_ok=True)
    for r in csv.DictReader((HERE.parents[1] / "sound.csv").open()):
        data = urllib.request.urlopen(r["url"], timeout=120).read()
        assert hashlib.sha256(data).hexdigest() == r["sha256"], r["url"]
        (HERE / "sound" / r["url"].split("/")[-1]).write_bytes(data)
    sys.exit()

ours, theirs = load("ours.json.gz"), load(sys.argv[1] if len(sys.argv) > 1 else "first.json.gz")
assert sorted(ours) == sorted(theirs)
all_, same = dict.fromkeys(("shots", "clicks", "heights"), 0), dict.fromkeys(("shots", "clicks", "heights"), 0)
for name, a in ours.items():
    b = theirs[name]
    assert a["numbers"] == b["numbers"] and all(abs(a[k] - b[k]) < 1e-9 for k in ("like", "rise", "loud", "leak")), name
    pairs = [("shots", a["shots"], b["shots"])]
    for p, q in zip(a["pieces"], b["pieces"], strict=True):
        assert bool(p) == bool(q), f"{name}: a whale in one and not in the other"
        if p:
            pairs += [("clicks", p["tc"], q["tc"]), ("heights", p["q"], q["q"])]
    for what, x, y in pairs:
        all_[what] += len(x)
        same[what] += sum(u == v for u, v in zip(x, y)) if len(x) == len(y) else 0
print(
    f"{len(ours)} recordings, the same:",
    ", ".join(f"{same[k]} of {all_[k]} {k}" for k in all_),
    "and every number, likeness, rise, loudness and leak of the shots",
)
