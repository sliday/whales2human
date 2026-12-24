"""Second calculation, no shared code. Usage: check.py S02.csv S01.csv  (standard library)

Guess the group of a set of calls of one length from calls of all other lengths on other dates.
"""
import csv
import math
import random
import statistics as st
import sys
from collections import defaultdict

random.seed(3)
setups = (("Pacific", "clan_name", "nclicks", "date", "loc"), ("Dominica", "Unit", "nClicks", "Date", None))
for path, (sea, group, count, day, place) in zip(sys.argv[1:3], setups):
    data = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))  # group, date, clicks
    for r in csv.DictReader(open(path, encoding="utf-8-sig", errors="replace", newline="")):
        if sea == "Dominica" and (r["Clan"] != "EC1" or r["Unit"] in ("", "ZZZ") or "NOISE" in r["CodaType"]):
            continue
        n = int(float(r[count]))
        if r[group] in ("", "NA", "#N/A") or len(r[day]) != 10 or not 4 <= n <= 10:
            continue
        g = [float(r[f"ICI{i}"] or 0) for i in range(1, n)]
        if min(g) > 0:
            data[r[group]][(place and r[place] or "") + r[day].replace("-", "/")][n].append((math.log(st.fmean(g)), math.log(g[-1] / st.fmean(g[:-1])), math.log(g[0] / st.fmean(g[1:]))))
    data = {k: v for k, v in data.items() if sum(any(len(c) >= 3 for c in d.values()) for d in v.values()) >= 5}
    groups = sorted(data)
    right = tried = 0
    each = defaultdict(lambda: [0, 0])
    for _ in range(60):
        table = [{}, {}]
        for g in groups:
            days = random.sample(sorted(data[g]), len(data[g]))
            for h in (0, 1):
                for n in range(4, 11):
                    v = [[st.fmean(x) for x in zip(*data[g][d][n])] for d in days[h::2] if len(data[g][d].get(n, ())) >= 3]
                    if v:
                        table[h][g, n] = [st.fmean(x) for x in zip(*v)]
        for t in table:
            for n in range(4, 11):
                have = [g for g in groups if (g, n) in t]
                if len(have) < 3:
                    for g in have:
                        del t[g, n]
                    continue
                m = [st.fmean(t[g, n][k] for g in have) for k in range(3)]
                s = [st.pstdev(t[g, n][k] for g in have) or 1 for k in range(3)]
                for g in have:
                    t[g, n] = [(x - a) / b for x, a, b in zip(t[g, n], m, s)]
        voice = {g: [st.fmean(x) for x in zip(*(t0 for (h, n), t0 in table[0].items() if h == g))] for g in groups if any(h == g for h, _ in table[0])}
        for (g, n), v in table[1].items():
            known = {}
            for h in voice:
                other = [t0 for (q, k), t0 in table[0].items() if q == h and k != n]
                if other:
                    known[h] = [st.fmean(x) for x in zip(*other)]
            if g in known and len(known) >= 3:
                guess = min(known, key=lambda h: math.dist(known[h], v))
                right += guess == g
                tried += 1
                each[g][0] += guess == g
                each[g][1] += 1
    print(f"{sea}: group guessed from other lengths right in {100 * right / tried:.0f}% of tries, chance {100 / len(groups):.0f}% | " + ", ".join(f"{g} {100 * a / b:.0f}%" for g, (a, b) in each.items()))
