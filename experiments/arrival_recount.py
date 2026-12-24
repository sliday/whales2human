"""T02 #608. Rebuild histories by a spatial index, sharing only input and detector."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrival_rebound import FILES, load


def recount(root, day):
    pos, (ref, c, d, witness) = load(root, day)
    c, d, w = map(np.array, (c, d, witness))

    def bound(i, j):
        span = np.sqrt(np.sum((pos[i]-pos[j])**2, axis=0)).max()
        return int(np.ceil((span+25)/1.4))*100

    bc, bd, cd, ba = [bound(i, j) for i, j in [(0, 1), (0, 2), (1, 2), (0, 3)]]
    pulses = [(t, u-t, v-t) for t in ref
              for u, v in product(c[abs(c-t) <= bc], d[abs(d-t) <= bd]) if abs(v-u) <= cd]
    if not pulses:
        print(day, "no triples")
        return
    tree = cKDTree([(x, y) for t, x, y in pulses])

    def neighbor(p, direction):
        t, x, y = p
        choices = defaultdict(list)
        for i in tree.query_ball_point((x, y), 400, p=np.inf):
            r, u, v = pulses[i]
            if direction < 0 and max(u, v) > 28000:
                continue
            gap = direction*(r-t)
            if 0 < gap <= (140000 if direction < 0 else 180000):
                choices[gap].append(pulses[i])
        return choices[min(choices)] if choices else []

    paths = {3: defaultdict(list), 4: defaultdict(list)}
    for p in pulses:
        if max(p[1:]) > 28000:
            continue
        seq = [p]
        for size in (2, 3, 4):
            prior = neighbor(seq[-1], -1)
            if len(prior) != 1:
                break
            seq.extend(prior)
            g = [a[0]-b[0] for a, b in zip(seq, seq[1:])]
            mid = median(g)
            if size > 2 and min(g) >= 40000 and max(g) <= 130000 and all(
                    20*abs(v-mid) <= 3*mid for v in g):
                paths[size][p[0]].append(seq.copy())

    def different(a, b):
        gaps = []
        for (t, x, y), (r, u, v) in product(a, b):
            if t == r or t+x == r+u or t+y == r+v or (abs(x-u) < 1200 and abs(y-v) < 1200):
                return False
            gaps.append(t-r)
        return all(sum(s <= g <= s+800 for g in gaps) < 3 for s in gaps)

    n = Counter()
    for t, group in paths[4].items():
        if len(group) != 1 or t > 11750000:
            continue
        b = group[0]
        n["regular"] += 1
        a = next((paths[3][s][0] for s in sorted(paths[3], reverse=True)
                  if 1000 <= t-s <= 50000 and len(paths[3][s]) == 1
                  and different(paths[3][s][0], b)), None)
        following = neighbor(b[0], 1)
        valid = len(following) == 1 and following[0][0]-t > 30000
        if a:
            n["issued"] += 1
            old = b[1][0]-a[1][0]
            cue = 1000 <= old <= 50000 and old-(t-a[0][0]) >= 2000
            n["changed"] += int(cue and valid)
            n["scored"] += int(valid)
        offsets = [k-t for k in w if abs(k-t) <= ba and
                   all(np.count_nonzero(abs(w-k+t-r) <= 400) == 1 for r, _, _ in b)]
        if len(offsets) == 1:
            n["fourth"] += 1
            if valid:
                center = following[0][0]+offsets[0]
                n["tested"] += 1
                n["hit"] += int(np.count_nonzero(abs(w-center) <= 400) == 1)
                n["decoy"] += int(np.count_nonzero(abs(w-center+5000) <= 400) == 1)
    print(day, dict(n))


if __name__ == "__main__":
    for filename in FILES:
        recount(Path(sys.argv[1]), filename[:10])
