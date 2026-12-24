"""Independent recount from source rows, after gulf_bend.py verifies the file."""
import sys
from collections import Counter
from math import ceil
from statistics import mean

a, b = set(), {}
with open(sys.argv[1], 'rb') as f:
    for line in f:
        if b'sw02_239' in line:
            _, time, tag, depth = line.split()
            if tag.endswith(b'b"'):
                b.setdefault(float(time), float(depth))
            elif depth != b'NA':
                a.add(float(time))

# Integer right edges, open on the left. Later marks cannot enter these counts.
bins = Counter(map(ceil, a))
depths = {}
history = {}
for t in range(840, 2841, 20):
    for k in range(t-10, t+11, 5):
        times = [s for s in b if k-2 <= s <= k]
        if times:
            depths[k] = b[max(times)]
    n = sum(t-10 < s <= t for s in b)
    if n >= 3 and all(k in depths for k in (t-10, t-5, t)):
        history[t] = depths[t], depths[t]-depths[t-10], n

pairs = []
while history:
    t = min(history)
    z, v, n = history.pop(t)
    choices = [(abs(z-x)/75 + abs(v-y)/5 + abs(n-m)/10, u)
               for u, (x, y, m) in history.items()
               if u-t <= 240 and abs(z-x) <= 75 and abs(v-y) <= 5 and abs(n-m) <= 10]
    if choices:
        u = min(choices)[1]
        pairs.append((t, u))
        del history[u]


def counts(t):
    return [sum(bins[j] for j in range(k-4, k+1)) for k in (t-5, t)]


def change(t):
    def curve(k):
        return abs((depths[k+5]-depths[k]) - (depths[k]-depths[k-5]))
    return curve(t+5)-curve(t-5)


results = {}
for d in [136, 18304, *range(25020, 25141)]:
    score = {}
    for t, u in pairs:
        i, j = counts(t+d)
        k, l = counts(u+d)
        if min(i, j, k, l) < 3 or (j > i) == (l > k):
            continue
        try:
            score[t, u] = (1 if j > i else -1)*(change(t)-change(u))
        except KeyError:
            continue
    if len(score) >= 10 and max(u for t, u in score)-min(t for t, u in score) >= 600:
        results[d] = score
        if d in (136, 18304) or abs(d-25080) <= 3:
            print(d, len(score), mean(score.values()), sum(x > 0 for x in score.values()))
    if d in (136, 18304):
        print(counts(840+d), counts(860+d), score[840, 860])
assert results[136].keys() == results[18304].keys()
print(len(pairs), Counter(mean(s.values()) > 0 for d, s in results.items() if d >= 25020))
