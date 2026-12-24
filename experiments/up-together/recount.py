"""The planned number again, from the text of plan.md alone, plain loops, no numpy and nothing shared with up_together.py. The same agent wrote both.
python3 -I recount.py"""
import csv
import random
from datetime import datetime
from pathlib import Path


def minute(s):
    return (datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ") - datetime(2007, 3, 27)).total_seconds() / 60


NAMES = "4400837 4405841 4405843 4405963".split()
FROM, TO, START, STOP = (minute(f"2007-03-{x}:00Z") for x in ("27T18:50", "30T03:00", "27T21:50", "30T00:00"))
dives = {n: [] for n in NAMES}
with open(Path(__file__).with_name("dives.csv")) as f:
    for r in csv.DictReader(f):
        if r["whale"] in dives and FROM <= minute(r["leaves"]) < TO:
            dives[r["whale"]].append([minute(r["leaves"]), minute(r["back"]) - minute(r["leaves"])])


def count(lengths):
    near = far = 0
    for x in range(4):
        for y in range(x + 1, 4):
            for (s, _), n in zip(dives[NAMES[x]], lengths[x]):
                if START <= s + n < STOP:
                    gap, start = min((abs(t + m - s - n), t) for (t, _), m in zip(dives[NAMES[y]], lengths[y]))
                    if gap <= 2:
                        if abs(start - s) <= 5:
                            near += 1
                        else:
                            far += 1
    return near, far


real = count([[n for _, n in dives[k]] for k in NAMES])
random.seed(11)
chance = []
for _ in range(999):
    dealt = []
    for k in NAMES:
        n = [x for _, x in dives[k]]
        cut = random.randrange(6)
        parts = [n[:cut]] + [n[i:i + 6] for i in range(cut, len(n), 6)]
        for p in parts:
            random.shuffle(p)
        dealt.append([x for p in parts for x in p])
    chance.append(count(dealt))
for k, name in enumerate(("begun together", "begun apart")):
    c = [x[k] for x in chance]
    print(f"{name}: {real[k]}, by chance {sum(c) / len(c):.1f}, p {(1 + sum(x >= real[k] for x in c)) / (1 + len(c)):.3f}")
