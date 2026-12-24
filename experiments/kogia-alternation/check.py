"""Second count for score.py: own reader (sample clock instead of UTC), own tracks and turns, 300 whole shifts.

python3 -I experiments/kogia-alternation/check.py DIR
"""
import csv, math, os, random, sqlite3, sys

root, rng = sys.argv[1], random.Random(99)
rows = [r for r in csv.DictReader(open(f"{root}/results/encounters_social_timing.csv")) if r["time_warning"] == "used_wav_duration"]


def label(c):
    """list of open tracks [last time, last bearing, members]"""
    every = []
    for i, (t, b) in enumerate(c):
        fit = [(min(abs(b - k[1]), 360 - abs(b - k[1])), n) for n, k in enumerate(every) if t - k[0] <= 5]
        fit = [f for f in fit if f[0] <= 30]
        if fit:
            k = every[min(fit)[1]]
            k[0], k[1] = t, b
            k[2].append(i)
        else:
            every.append([t, b, [i]])
    return [[c[i][0] for i in k[2]] for k in every if len(k[2]) >= 5]


def count(tr):
    s = sorted((t, n) for n, x in enumerate(tr) for t in x)
    ent = []                                   # (first, last, track): a track's clicks in a row, split at gaps over 3 s
    for t, n in s:
        if ent and ent[-1][2] == n and t - ent[-1][1] <= 3:
            ent[-1][1] = t
        else:
            ent.append([t, t, n])
    total, i = 0, 0
    while i < len(ent) - 1:
        j = i
        while j + 1 < len(ent) and ent[j + 1][0] - ent[j][1] <= 3 and ent[j + 1][2] != ent[j][2] and (j == i or ent[j + 1][2] == ent[j - 1][2]):
            j += 1
        if j - i >= 2:
            total += j - i + 1
        i = j if j > i and ent[j + 1:j + 2] and ent[j + 1][0] - ent[j][1] <= 3 else j + 1
    return total


n, keep, total = 0, [0, 0], [0, 0]
for r in rows:
    f = f"{root}/data/{r['encounter_id']}.sqlite3"
    if not os.path.exists(f) or not os.path.getsize(f):
        continue
    q = sqlite3.connect(f"file:{f}?mode=ro", uri=True).execute("select startSeconds, bearing0 from Click_Detector_Clicks").fetchall()
    c, L = sorted((a, math.degrees(b)) for a, b in q), float(r["H2_duration_used_s"])
    n += 1
    for k, d in enumerate((c, [x for x in c if 89.99 > abs(x[1])])):
        tr = label(d)
        real = count(tr)
        hi = 0
        for _ in range(300):
            off = [rng.uniform(0, L) for _ in tr]
            hi += count([[(t + o) % L for t in x] for x, o in zip(tr, off)]) >= real
        total[k] += real
        keep[k] += len(tr) > 1 and hi / 300 <= .05
print(f"{n} recordings; all clicks: {total[0]} turns, p <= .05 in {keep[0]}; without bearings of exactly 90 degrees: {total[1]} turns, p <= .05 in {keep[1]}")
