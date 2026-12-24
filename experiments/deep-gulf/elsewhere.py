"""python3 elsewhere.py     summer 2018 against D: is it the hour that distant places share, or the weeks? Asked after the numbers of the summer were seen"""
import numpy as np

from pace import DEVELOPMENT, SUMMER, TEST, Trains, like, say

for name, recorders in (("Summer 2018, S1, S3 and S7", SUMMER), ("Summer 2018 with the development recorder S6", SUMMER + DEVELOPMENT), ("Test recorders", TEST)):
    U = Trains(recorders, sized=False)
    u = U.usual(U.y)
    print(name)
    def pairs(lo, hi):
        i, j = U.pairs((lo, hi), elsewhere=True)
        return i, j
    i, j = pairs(-0.5, 0.5)
    same = i[i < j], j[i < j]
    say("  other place, same hour", like(U, u, same))
    for lo, hi in ((3.1, 12), (12, 24), (24, 72), (72, 240)):
        say(f"  other place, {lo} to {hi} h apart", like(U, u, pairs(lo, hi)))
    say("  other place, same hour less 1 to 3 days apart", like(U, u, same, pairs(24, 72)))
    for a, b in sorted({tuple(sorted(x)) for x in zip(U.place[same[0]], U.place[same[1]])}):
        m = ((U.place[same[0]] == a) & (U.place[same[1]] == b)) | ((U.place[same[0]] == b) & (U.place[same[1]] == a))
        if m.sum() > 100:
            say(f"  same hour, {a.upper()} and {b.upper()}", like(U, u, tuple(x[m] for x in same), reps=1000))
