"""After an internal review: independent groups, reach, and time since tagging counted anew. review.py gps.csv"""
import datetime
import sys

import numpy as np

from shared_turn import grid, news, pairs, test
from tracks import load

T = load(sys.argv[1])
P = grid(T)
N, _ = news(P)
D, A, B, g, e, who = pairs(P, N)
rng = np.random.default_rng(11)
k = D < 5


def line(name, m):
    r, p, hi = test(A[m], B[m], g[m], rng)[:3]
    print(f"  {name}: {r:+.2f}, p {p:.4f}, {m.sum()} pair-hours, {len(np.unique(who[m]))} pairs")


root = {}
def find(x):
    while root.setdefault(x, x) != x:
        x = root[x]
    return x


for w in np.unique(who[k]):
    a, b = w.split("-")
    root[find(a)] = find(b)
group = np.array([find(w.split("-")[0]) if w.split("-")[0] in root else "" for w in who])
first = {x: min(T[w][0, 0] for w in root if find(w) == x) for x in {find(w) for w in root}}
unit = 3600 if max(first.values()) > 1e6 else 1
print("sets of whales that share no whale and no near hour with each other")
for x, t in sorted(first.items(), key=lambda q: q[1]):
    day = datetime.datetime.fromtimestamp(t * 3600 / unit, datetime.timezone.utc).date()
    line(f"from {day}, {sum(find(w) == x for w in root)} whales", k & (group == x))
    line("   without it", k & (group != x))
print("5 to 10 km")
f = (D >= 5) & (D < 10)
u, n = np.unique(who[f], return_counts=True)
top = u[n.argmax()]
line(f"{top} alone", f & (who == top))
line("the others", f & (who != top))
import itertools
q = np.array([q for a, b in itertools.combinations(P, 2) for q in N[a] if q in N[b] and q in P[b]])
if len(q) == len(D):
    late = np.array([x != "" and h - first[x] * 1 / unit >= 48 for x, h in zip(group, q)])
    line("48 h after the first fix of its own set", k & late)
else:
    print("rows of another number", len(q), len(D))
