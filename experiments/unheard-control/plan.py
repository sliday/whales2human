"""What could the test see? Made-up depths on the real timetable of the four March whales. No real depth of one whale is compared with another's.

    python3 plan.py hunts.csv [worlds]"""
import sys

import numpy as np

import model as m

g = m.G["march"] = m.gulf(sys.argv[1], m.MARCH)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 100
SD = 165  # typical spread of one whale's own depths, m


def split(shared, hours):
    return np.log([max(SD * shared ** .5, .5), hours, SD * (.5 * (1 - shared)) ** .5, 6, SD * (.5 * (1 - shared)) ** .5])


if __name__ == "__main__":
    print(f"{len(g.y)} hunts, {g.cases} with a companion's hunt to hear")
    print("shared part, its hours | pull | mean estimate | its sd | root above 1.645 | upper 95% bound below 0.2")
    worlds = [(s, h, b) for s, h in ((0, 6), (.3, 1.5), (.3, 12), (.6, 6)) for b in (0, .2, .4)]
    jobs = [("march", tuple(split(s, h)), b, (1, i, k)) for i, (s, h, b) in enumerate(worlds) for k in range(N)]
    r = m.run(jobs).reshape(len(worlds), N, 2)
    for (s, h, b), x in zip(worlds, r):
        se = x[:, 0].std()
        print(f"{s:13.0%}, {h:4.1f} h | {b:4.1f} | {x[:, 0].mean():+13.2f} | {se:6.2f} | {(x[:, 1] > 1.645).mean():16.0%} | {(x[:, 0] + 1.645 * se < .2).mean():.0%}")
