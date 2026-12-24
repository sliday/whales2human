"""Added after the review of 24 December. python3 -I revision.py TABLE"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as m

tr = m.load(sys.argv[1])
w, s = [t["w"] for t in tr], [t["s"] for t in tr]


def tests(rows):
    n = len(rows)
    a = [[sum(x == i and y == j for x, y in rows) for j in (0, 1)] for i in (0, 1)]
    dev = chi = 0.0
    for i in (0, 1):
        for j in (0, 1):
            e = sum(a[i]) * (a[0][j] + a[1][j]) / n
            chi += (a[i][j] - e) ** 2 / e
            dev += 2 * a[i][j] * math.log(a[i][j] / e)
    return n, chi, dev


print("1. ARE THESE THE TRIALS OF THE COGSCI PAPER? only trials with two presses")
for name, pair, phases, published in (("females, all phases", "CA", "012345678", "396 trials, 13.14"),
                                      ("males, all phases", "DR", "012345678", "-"),
                                      ("males, phases 0 to 5", "DR", "012345", "294 trials, 18.32")):
    rows = [(t["w"], t["s"]) for t in tr if t["pair"] == pair and t["phase"] in phases and t["gap"] is not None]
    print("  %s: %d trials, chi-square %.2f, deviance %.2f | published %s" % ((name,) + tests(rows) + (published,)))

print("\n2. SLOW MOODS MATCHED TO THE LINK OF QUESTION 1 (3.14), 400 sets each; the whistle does nothing")
W, real = m.World(tr), m.q2(tr, w, s)["th"]
print("  memory | strength | Q1 mean | Q2 yes | lead as large as the real one | whole rule yes")
for memory, amp in ((0.95, 2.8), (0.90, 2.15), (0.80, 1.75), (0.50, 1.46)):
    rng = random.Random(1000 + int(memory * 100))
    n = y2 = big = yr = 0
    q1 = 0.0
    for _ in range(400):
        ww, ss, kk = W.mood(amp, memory, rng)
        q, r = m.q1(tr, ww, ss), m.q2(tr, ww, ss)
        if q["th"] is None or r["th"] is None:
            continue
        n += 1
        q1 += q["th"]
        y2 += r["v"] == "yes"
        big += r["th"] >= real
        yr += m.rule(tr, ww, ss, kk)[0] == "yes"
    print("  %.2f | %.2f | %.2f | %.0f%% | %.0f%% | %.0f%%" % (memory, amp, math.exp(q1 / n), 100 * y2 / n, 100 * big / n, 100 * yr / n))
