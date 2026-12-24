"""Second count, written apart from calls.py and reply.py: no numpy for the logic,
own matching of the tags, own level measure (loudest 0.25 s, 100 to 1000 Hz).

python3 -I check.py TABLES SMALL
"""
import csv
import math
import sys

import numpy as np          # only to read and filter the sounds

GROUPS = [["mn25_176a", "mn25_176b"], ["mn24_202a", "mn24_202b"], ["mn25_174a", "mn25_174b", "mn25_174c"],
          ["mn23_204b", "mn23_204c"], ["mn23_201a", "mn23_201b", "mn23_201c"]]
tables, small = sys.argv[1:3]


def loud(x):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / 4000)
    X[(f < 100) | (f > 1000)] = 0
    y = np.fft.irfft(X, len(x)) ** 2
    s = np.convolve(y, np.ones(1000) / 1000, "valid") if len(y) > 1000 else y
    q = np.percentile(s, 5)                              # background
    return 10 * math.log10(max(s.max() - q, 1e-15))


tot = {"all, five groups": [0, 0, 0.0], "clear, B and C": [0, 0, 0.0]}
for gi, tags in enumerate(GROUPS):
    rows = {t: [] for t in tags}
    for t in tags:
        with open("%s/%s_focal_classification_final.csv" % (tables, t), encoding="utf-8-sig") as f:
            for r in csv.reader(f):
                if r[0] != "TagID":
                    rows[t].append([float(r[1]), float(r[2]), r[4], r[6]])
    # clocks: the shift that puts most marks of the two tags within 0.25 s, on a 0.1 s grid
    base = sorted(r[0] for r in rows[tags[0]])
    for t in tags[1:]:
        count = {}
        for r in rows[t]:
            for b in base:
                k = round((r[0] - b) * 10)
                count[k] = count.get(k, 0) + 1
        k = max(count, key=lambda k: sum(count.get(k + j, 0) for j in (-2, -1, 0, 1, 2)))
        for r in rows[t]:
            r.append(r[0] - k / 10)
    for r in rows[tags[0]]:
        r.append(r[0])
    for t in tags:
        rows[t] = sorted((r for r in rows[t] if r[3] != "Separate"), key=lambda r: r[4])
    sound = {}
    if gi:
        for t in tags:
            sound[t] = np.load("%s/%s.npz" % (small, t), allow_pickle=False)
    calls = {t: [] for t in tags}
    for t in tags:
        for r in rows[t]:
            if "focal" not in r[2] or r[2] == "nonfocal":
                continue
            other, bad = [], False
            for u in tags:
                if u != t:
                    close = [q for q in rows[u] if abs(q[4] - r[4]) <= .5]
                    low = [q for q in close if q[2] in ("nonfocal", "unknown")]
                    bad |= bool(close) and not low
                    if low:
                        other.append((u, min(low, key=lambda q: abs(q[4] - r[4]))))
            if bad:
                continue
            m = math.inf
            if other and gi in (1, 2):
                me = loud(sound[t]["%.1f_%.1f" % (r[0], r[1])])
                m = me - max(loud(sound[u]["%.1f_%.1f" % (q[0], q[1])]) for u, q in other)
            elif other:
                m = -math.inf
            calls[t].append((r[4], r[4] + r[1], m >= 6))
    for x in tags:
        for y in tags:
            if x == y:
                continue
            lo = max(rows[x][0][4], rows[y][0][4])
            hi = min(rows[x][-1][4], rows[y][-1][4])
            X = [c for c in calls[x] if lo <= c[0] <= hi]
            Y = [c for c in calls[y] if lo <= c[0] <= hi]
            st, end = [], -math.inf
            for c in Y:
                if c[0] - end >= 10 and lo + 60 <= c[0] <= hi - 60:
                    st.append(c)
                end = max(end, c[1])
            for name, only in (("all, five groups", False), ("clear, B and C", True)):
                if only and gi not in (1, 2):
                    continue
                S = [c[0] for c in st if c[2] or not only]
                Z = [c for c in X if c[2] or not only]

                def heard(s):
                    e = [c[1] for c in Z if c[0] < s]
                    return bool(e) and s - max(e) <= 5
                moves = [k / 2 for k in range(16, 33)]
                tot[name][0] += len(S)
                tot[name][1] += sum(map(heard, S))
                tot[name][2] += sum(heard(s + g * k) for s in S for k in moves for g in (1, -1)) / (2 * len(moves))
for k, (n, o, e) in tot.items():
    print("%-18s starts %4d  heard %3d  chance %5.1f  ratio %.2f" % (k, n, o, e, o / e))
