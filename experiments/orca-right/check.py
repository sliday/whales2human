"""Second program, no shared code: each dive has one voice, names by blocks of dive numbers. Usage: check.py case_study_2_data.csv"""
import math
import random
import sys

random.seed(4)
BLOCKS = [("A100", 24, 61), ("A113", 373, 1085), ("D21", 1233, 3020), ("D26", 3059, 3267), ("I107", 3618, 4965), ("I129", 4994, 5473), ("I145", 5489, 5940), ("L87", 5962, 6844), ("L88", 7275, 7479), ("R48", 7715, 7929), ("R58", 8085, 8094)]
dives = {}
with open(sys.argv[1]) as f:
    head = [h.strip('"') for h in f.readline().rstrip("\n").split(",")]
    i, r, a = head.index("ID"), head.index("rajp"), head.index("ad")
    for line in f:
        v = line.rstrip("\n").split(",")
        if float(v[a]) > 30 and math.sin(float(v[r])) ** 2 > .5:  # 45 to 135 degrees either way
            dives.setdefault(int(v[i].strip('"')), []).append(math.sin(float(v[r])))
whales = {}
for d, s in dives.items():
    if len(s) >= 3:
        name = [n for n, lo, hi in BLOCKS if lo <= d <= hi][0]
        whales.setdefault(name, []).append(sum(x > 0 for x in s) / len(s))
print("share of dives mostly on the right side (dives with 3 windows or more on a side):")
for n, v in whales.items():
    print(f"   {n}: {sum(x > .5 for x in v)} of {len(v)}, mean share {100 * sum(v) / len(v):.0f}%")
m = [sum(v) / len(v) - .5 for v in whales.values()]
hit = sum(sum(x * random.choice((-1, 1)) for x in m) >= sum(m) - 1e-12 for _ in range(100000))
print(f"{len(m)} whales, mean {100 * (sum(m) / len(m) + .5):.0f}%, one-sided p {hit / 100000:.4f}")
