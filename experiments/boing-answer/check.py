"""Second program, standard library only, written apart from boing.py: the planned near and far ratios and the later 10 to 30 s one.

usage: python3 -I check.py BOINGS_CSV
"""
import calendar, csv, math, sys, time
from bisect import bisect_left as bl, bisect_right as br

tracks, last = [], None
for r in csv.DictReader(open(sys.argv[1])):
    s = calendar.timegm(time.strptime(r["time_utc"], "%Y-%m-%dT%H:%M:%S"))
    if last is None or s < last or s - last > 2400:
        tracks.append(([], [], []))
    for q, v in zip(tracks[-1], (s, float(r["lon"]), float(r["lat"]))):
        q.append(v)
    last = s


def place(tr, s):
    t, x, y = tr
    if s <= t[0]:
        return x[0], y[0]
    if s >= t[-1]:
        return x[-1], y[-1]
    k = br(t, s)
    f = (s - t[k - 1]) / (t[k] - t[k - 1])
    return x[k - 1] + f * (x[k] - x[k - 1]), y[k - 1] + f * (y[k] - y[k - 1])


shifts = [s for a in range(60, 301, 5) for s in (a, -a)]
near, far, slow = [0, 0.0], [0, 0.0], [0, 0.0]
order = sorted(range(len(tracks)), key=lambda i: tracks[i][0][0])
starts = [tracks[i][0][0] for i in order]
for A in tracks:
    ta = A[0]
    n = lambda a, b: bl(ta, b) - bl(ta, a)
    for o in order[:bl(starts, ta[-1])]:
        B = tracks[o]
        if B is A or B[0][-1] <= ta[0]:
            continue
        for s, x, y in zip(*B):
            if s < ta[0] - 80 or s > ta[-1]:
                continue
            px, py = place(A, s)
            d = math.hypot((px - x) * 102.75, (py - y) * 110.75)
            a = s + d / 1.5
            if a - 320 < ta[0] or a + 320 > ta[-1]:
                continue
            if 5 <= d < 15 or 45 <= d < 90:
                q = near if d < 15 else far
                q[0] += n(a + 4, a + 19)
                q[1] += sum(n(a + u + 4, a + u + 19) for u in shifts) / 98
            if 10 <= d < 45 and n(a - 320, a + 320) < 8 and bl(B[0], s + 320) - bl(B[0], s - 320) < 9:
                slow[0] += n(a + 10, a + 30)
                slow[1] += (n(a + 120, a + 300) + n(a - 300, a - 120)) * 20 / 360
print("tracks", len(tracks))
for name, q in (("near 5-15 km, 4-19 s", near), ("far 45-90 km, 4-19 s", far), ("slow with slow, 10-45 km, 10-30 s (after the score)", slow)):
    print(f"{name}: observed {q[0]}, due {q[1]:.1f}, ratio {q[0] / q[1]:.3f}")
