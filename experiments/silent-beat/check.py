"""Second calculation, no shared code. Usage: check.py clall.txt   (NumPy)

Beat from a line through the last seven clicks before the pause. Pauses within a quarter of the beat against the others.
Chance: beats swapped between pauses of one tag that differ by less than a third in length.
"""
import sys
from collections import defaultdict

import numpy as np

rng = np.random.default_rng(12)
times = defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        p = line.split()
        times[p[2]].append(float(p[1]))
line = np.arange(7) - 3.
told, other = [], []
for tag, t in times.items():
    t = np.sort(np.array(t))
    g = np.diff(t)
    if len(g) < 60:
        continue
    for i in np.flatnonzero((g > .5) & (g < 30)):
        if i < 10 or i + 6 > len(g):
            continue
        w = g[i - 8:i]
        beat = (t[i - 7:i] - t[i - 7:i].mean()) @ line / (line @ line)  # the seven clicks before the last one
        if not .2 < beat < 2.5 or np.abs(np.log(w / beat)).max() > .5 or g[i + 1:i + 6].min() < .2 or g[i + 1:i + 6].max() > 2.5:
            continue
        if 3.5 <= g[i] / beat < 10.5:
            (told if g[i - 1] > 1.05 * beat else other).append((tag, g[i], beat))
for word, q in (("after a late click", told), ("no late click", other)):
    who = np.array([a for a, *_ in q])
    long, beat = np.array([a[1] for a in q]), np.array([a[2] for a in q])
    on = lambda b: np.mean(np.abs((long / b + .5) % 1 - .5) < .25)
    null = []
    for _ in range(1000):
        b = beat.copy()
        for k in np.unique(who):
            i = np.flatnonzero(who == k)
            i = i[np.argsort(long[i] * np.exp(rng.normal(0, .15, len(i))))]
            for a in range(0, len(i) - 1, 2):
                b[i[a]], b[i[a + 1]] = beat[i[a + 1]], beat[i[a]]
        r = long / b
        ok = (r > 3) & (r < 11)
        null.append(np.mean(np.abs((r[ok] + .5) % 1 - .5) < .25))
    print(f"{word}: {len(q)} pauses, on the beat {100 * on(beat):.1f}%, beats swapped {100 * np.mean(null):.1f}% (97.5% {100 * np.quantile(null, .975):.1f}), p {(1 + np.sum(np.array(null) >= on(beat))) / 1001:.4f}")
