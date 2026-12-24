"""A second count that uses none of the other programs. python3 -I check.py D
T-129 by conversation, the pairs of steps of T-1752 in four readings, and the choices of T-765 (idle time)."""
import csv, pathlib, sys
from collections import Counter, defaultdict

D = pathlib.Path(sys.argv[1])
a = list(csv.DictReader(open(D / "S01/sperm-whale-dialogues.csv", encoding="utf-8-sig")))
b = list(csv.DictReader(open(D / "S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig")))

# conversation of each coda of S01: borders between Bouts lie halfway between two codas of S19A; one Bout per file elsewhere
marks = defaultdict(list)
for r in b:
    marks[r["Tag"]].append((float(r["TsTo"]), int(float(r["Bout"]))))
SEVERAL = {"sw061b002", "sw061b003", "sw061b004", "sw100b003"}


def talk(r):
    if r["REC"] not in SEVERAL:
        return 0
    return min(marks[r["REC"][:6]], key=lambda m: abs(m[0] - float(r["TsTo"])))[1]


rows = []
for i, r in enumerate(a):
    n = int(r["nClicks"])
    g = [float(r[f"ICI{k}"]) for k in range(1, n)]
    rows.append(dict(i=i, rec=r["REC"], t=float(r["TsTo"]), g=g, d=sum(g), who=r["Whale"], talk=talk(r), n=n))

# T-129: the seven tags; expected = length of a coda times the codas of other whales, over the span of the file
tags = {"sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"}
files = defaultdict(list)
for r in rows:
    if r["rec"][:6] in tags:
        files[r["rec"]].append(r)
for name in ("file", "conversation"):
    who = (lambda r: r["who"]) if name == "file" else (lambda r: r["who"] if r["who"] == "1" else (r["talk"], r["who"]))
    seen = expected = 0
    for f in files.values():
        span = max(r["t"] + r["d"] for r in f) - min(r["t"] for r in f)
        if not span:
            continue
        for x in f:
            for y in f:
                if who(x) == who(y):
                    continue
                twin = abs(x["t"] - y["t"]) <= 1 and x["n"] == y["n"] and all(abs(p - q) <= .002 for p, q in zip(x["g"], y["g"]))
                if not twin:
                    expected += x["d"] / span
                    seen += x["t"] < y["t"] < x["t"] + x["d"]
    print(f"T-129 by {name}: {seen} starts, expected {expected:.2f}, ratio {seen / expected:.4f}")

# T-1752: pairs of steps that share more than half of the shorter one
kept, before = [], defaultdict(list)
for r in rows:
    if r["n"] < 3 or min(r["g"]) <= 0:
        continue
    k = r["rec"][:5], r["n"]
    if any(max(abs(p - q) for p, q in zip(r["g"], s["g"])) < .002 and (s["rec"][:6] != r["rec"][:6] or (s["rec"] == r["rec"] and abs(s["t"] - r["t"]) < .5)) for s in before[k]):
        continue
    before[k].append(r)
    kept.append(r)
for name, cut in (("nobody cut", lambda r: 0), ("other whales cut", lambda r: r["talk"] if r["who"] != "1" else 0),
                  ("wearer cut", lambda r: r["talk"] if r["who"] == "1" else 0), ("all cut", lambda r: r["talk"])):
    voice = defaultdict(list)
    for r in kept:
        voice[r["rec"], r["who"], cut(r)].append(r["t"])
    steps = defaultdict(list)
    for (rec, w, k), t in voice.items():
        t.sort()
        if len(t) >= 4:
            steps[rec].append(((w, k), list(zip(t, t[1:]))))
    pairs = 0
    for v in steps.values():
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                if name == "all cut" and v[i][0][1] != v[j][0][1]:
                    continue
                pairs += sum(min(p[1], q[1]) - max(p[0], q[0]) > .5 * min(p[1] - p[0], q[1] - q[0]) for p in v[i][1] for q in v[j][1])
    print(f"T-1752, {name}: {sum(len(v) for v in steps.values())} voices, {pairs} pairs")

# T-765: the busiest tag of each date; at a new start, two whales or more that called in the last 10 s and are silent now
date = defaultdict(Counter)
for r in b:
    date[r["Tag"][:5]][r["Tag"]] += 1
use = {min(c, key=lambda t: (-c[t], t)) for c in date.values()}
for name in ("file", "conversation"):
    groups = defaultdict(list)
    for r in b:
        n = int(r["nClicks"])
        g = [float(r[f"ICI{k}"] or 0) if k <= 40 else 0 for k in range(1, n)]
        if r["Tag"] in use and n >= 3 and min(g) > 0:
            w = r["Whale"] if name == "file" or r["Whale"] == "1" else f'{r["Bout"]}-{r["Whale"]}'
            groups[r["Tag"], r["REC"]].append((round(float(r["TsTo"]), 7), round(float(r["TsTo"]) + sum(g), 7), w))
    score = defaultdict(list)
    for (tag, _), g in groups.items():
        g.sort()
        same = Counter(x[0] for x in g)
        for t, _, w in g:
            if same[t] > 1:
                continue
            past = defaultdict(list)
            for x in g:
                if x[0] < t:
                    past[x[2]].append(x)
            free = {k: v[-1][1] for k, v in past.items() if t - v[-1][0] <= 10 and max(x[1] for x in v) <= t}
            if len(free) >= 2:
                score[tag].append((min(free, key=free.get) == w, max(free, key=free.get) == w))
    m = [sum(sum(x[i] for x in v) / len(v) for v in score.values()) / len(score) for i in (0, 1)]
    print(f"T-765 idle time by {name}: {sum(map(len, score.values()))} choices on {len(score)} dates, idle {m[0]:.4f}, recent {m[1]:.4f}")
