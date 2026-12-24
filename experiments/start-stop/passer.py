"""Could one whale on a straight track make a stop on one side and a start on the other, 20 to 55 s later? Asked by @lwroo in review of #2069.

    python3 passer.py        from hunts.csv

The whale is in the sector of the stop from 45 to 5 s before it and in the sector of the start from 5 to 45 s after it. With a the half angle between
the two bearings and w the half width of a sector, a straight track at constant speed can do that if a + w >= 90 degrees or
tan(a + w) / tan(a - w) >= 1 + 80 / (gap + 10). The condition is theirs, the program ours."""
import numpy as np

from gaps import T, read

X = [(5 * (q - p), abs(T.turn(g - g2)), name) for Q in read().values() for _, name, e in Q for i, k, p, g, h, v in e if k == "stop"
     for j, l, q, g2, h2, v2 in e if l == "start" and i != j and 90 <= abs(T.turn(g - g2)) < 181]
gap, turn, day = np.array([x[0] for x in X]), np.array([x[1] for x in X]), np.array([x[2].split(".")[1][:8] for x in X])
for w in (0, 3, 6, 9, 12):
    a, s = np.radians(turn / 2), np.radians(w)
    one = (a + s >= np.pi / 2 - 1e-9) | (np.tan(a + s) / np.tan(a - s) >= 1 + 80 / (abs(gap) + 10))
    after, before = (gap >= 20) & (gap < 56), (gap <= -20) & (gap > -56)
    print(f"sector +-{w:2d} degrees: {(after & one).sum()} of {after.sum()} pairs fit one whale, {(after & ~one).sum()} are left. "
          f"The other way round {(before & one).sum()} of {before.sum()} fit the same geometry by chance, {(before & ~one).sum()} are left")
