"""A second program for the row "slide": minute lists, one shift for the whole pair, no code shared but the reader. python recount.py clall.txt"""
import random
import statistics as st
import sys
from collections import Counter, defaultdict

random.seed(3)
clicks = defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, t, tag, z = line.split()
        clicks[tag.strip('"')].append((float(t), None if z == "NA" else float(z)))
dates = Counter(k[:8] for k in clicks)
tags = {}
for k, v in clicks.items():
    if dates[k[:8]] > 1 or len(v) <= 100:
        continue
    v.sort(key=lambda c: c[0])
    v = [c for i, c in enumerate(v) if i == 0 or c[0] > v[i - 1][0]]
    t = [c[0] for c in v]
    use = [c for i, c in enumerate(v) if (i == 0 or t[i] - t[i - 1] > .2) and (i == len(v) - 1 or t[i + 1] - t[i] > .2)]
    runs, now = [], [use[0]]
    for a, b in zip(use, use[1:]):
        if b[0] - a[0] >= 480:
            runs.append(now)
            now = []
        now.append(b)
    runs.append(now)
    hunts = []
    for r in runs:
        z = [c[1] for c in r if c[1] is not None]
        if r[-1][0] - r[0][0] >= 600 and z and len(z) == len(r) and st.median(z) >= 200:
            hunts.append((r[0][0] / 60, r[-1][0] / 60))
    if len(hunts) >= 4 and t[-1] / 60 - hunts[0][0] >= 180:
        n = int(t[-1] / 60 - hunts[0][0])
        tags[k] = [any(a - hunts[0][0] <= m + .5 < b - hunts[0][0] for a, b in hunts) for m in range(n)]


def phi(a, b):
    n = len(a)
    p, q, r = sum(a) / n, sum(b) / n, sum(x and y for x, y in zip(a, b)) / n
    d = (p * (1 - p) * q * (1 - q)) ** .5
    return (r - p * q) / d if d else 0


def pair(apart):
    while True:
        a, b = random.sample(sorted(tags), 2)
        A, B, o = tags[a], tags[b], round(random.uniform(-apart, apart))
        end = min(len(A), len(B) + o)
        if end >= 180:
            break
    f = lambda k: phi(A[:end], [0 <= m - o < len(B) and B[(m - o + k) % len(B)] for m in range(end)])
    return f(0), [f(random.randint(20, len(B) - 20)) for _ in range(99)]


print(len(tags), "tags")
for apart in (10, 180):
    made = [pair(apart) for _ in range(700)]
    hit = 0
    for _ in range(2000):
        k = random.sample(made, 14)
        r = sum(x[0] for x in k)
        hit += (1 + sum(sum(x[1][i] for x in k) >= r - 1e-12 for i in range(99))) / 100 <= .05
    print(f"slide, same minutes, first hunts up to {apart} min apart: mean score {st.mean(x[0] for x in made):+.3f}, passes .05 in {hit / 2000:.1%}")
