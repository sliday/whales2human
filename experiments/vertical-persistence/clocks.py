import sys
from pathlib import Path
from itertools import combinations
import hashlib, numpy as np
from scipy.spatial import cKDTree

root = Path(sys.argv[1]) / "S06"
names = sorted(f.name.split("prh")[0] for f in root.glob("*.mat"))
assert len(names) == 27
tags = {b'"' + s.encode("ascii") + b'"': s for s in names}
clicks = {s: [] for s in names}
f = Path(sys.argv[1]) / "clall.txt"
h = hashlib.sha256()
with f.open("rb") as fd:
    for line in fd:
        h.update(line)
        if b"sw1" not in line:
            continue
        _, s, t, _ = line.split()
        if t in tags:
            clicks[tags[t]].append(float(s))
assert h.hexdigest() == "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def runs(t, stride):
    if len(t) < 6:
        return None, None
    w = np.lib.stride_tricks.sliding_window_view(np.unique(t), 6)[::stride]
    gaps = np.diff(w, axis=1)
    ok = np.all((gaps >= 0.35) & (gaps <= 2), axis=1)
    return w[ok], gaps[ok]


def peak(d, i, j):
    if not len(d):
        return 0, 0
    order = np.argsort(d)
    d, i, j = d[order], i[order], j[order]
    best = (0, 0)
    for u, l in enumerate(np.searchsorted(d, d + 0.50, side="right")):
        if l - u <= best[0]:
            continue
        p = q = -10
        chosen = []
        for k in np.lexsort((j[u:l], i[u:l])) + u:
            if i[k] > p and j[k] >= q + 5:
                p, q = i[k], j[k]
                chosen.append(d[k])
        if len(chosen) > best[0]:
            best = len(chosen), np.median(chosen)
    return best


for a, b in combinations(names, 2):
    if a[:-1] != b[:-1]:
        continue
    print(a, b, end=" ")
    if min(len(clicks[a]), len(clicks[b])) < 6:
        print("missing")
        continue
    for t in (3600, 7200, 10800):
        w, x = runs([z for z in clicks[a] if z < t], 5)
        v, y = runs([z for z in clicks[b] if z < t], 1)
        if x is None or y is None or min(len(x), len(y)) == 0:
            continue
        i, j = (
            np.array(
                [
                    (i, j)
                    for i, c in enumerate(cKDTree(y).query_ball_point(x, r=0.003, p=np.inf))
                    for j in c
                ],
                dtype=int,
            )
            .reshape(-1, 2)
            .T
        )
        d = w[i, 0] - v[j, 0]
        n, s = peak(d, i, j)
        alt = abs(d - s) >= 5
        r, _ = peak(d[alt], i[alt], j[alt])
        print(f"{t}:{n}/{r}", end=" ")
        if n >= 10 and 4 * r <= n:
            late = t + 60 + max(0, s)
            print(
                f"offset={s:.4f} raw_lower_bound_A={late:.2f} raw_lower_bound_B={late - s:.2f}",
                end=" ",
            )
            break
    print()
