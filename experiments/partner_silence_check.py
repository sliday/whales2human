"""Second count for partner_silence.py, written from the plan with plain loops and no shared code.

  partner_silence_check.py clall.txt
Prints the funnel of exclusions, the primary score, the phase split, the run without the sonar
experiments, an interval over dates and a naive comparison. The last three were added after scoring.
"""
import csv
import itertools
import math
import statistics
import sys
from bisect import bisect_right

from scipy.optimize import minimize
from scipy.stats import t as student

START = {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.7, "sw05_199a": 0, "sw05_199b": 5848,
         "sw05_199c": 13885, "sw14_119a": 0, "sw14_119b": 1870.17, "sw15_061b": 0, "sw15_061c": 3833.84,
         "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84, "sw15_078d": 3053.39, "sw15_090a": 0,
         "sw15_090b": 1449.8, "sw15_091a": 0, "sw15_091b": 2011.47, "sw17_182a": 0, "sw17_182b": 1285.2,
         "sw17_186a": 0, "sw17_186b": 21907, "sw18_140a": 0, "sw18_140b": 2093.46, "sw19_241a": 0,
         "sw19_241b": 4230, "sw19_259a": 0, "sw19_259b": 3804, "sw21_215a": 0, "sw21_215b": 13570.05}
SONAR = "sw17_182", "sw17_186", "sw19_241"

raw = {t: {} for t in START}
with open(sys.argv[1], newline="") as f:
    rows = csv.reader(f, delimiter=" ")
    next(rows)
    for _, s, tag, z in rows:
        if tag in raw:
            raw[tag].setdefault(float(s) + START[tag], abs(float(z)) if z != "NA" else math.nan)
time = {t: sorted(v) for t, v in raw.items()}
trips = {}
for tag, x in time.items():
    trips[tag] = [[x[0], x[0]]]
    for u, v in zip(x, x[1:]):
        if v - u >= 180:
            trips[tag].append([v, v])
        trips[tag][-1][1] = v


def listening(tag, t):
    x = time[tag]
    if not x[0] <= t <= x[-1] - 780:
        return "record"
    last = x[bisect_right(x, t) - 1]
    if t - last > 60:
        return "already quiet"
    n = max(i for i, (s, _) in enumerate(trips[tag]) if s <= last)
    return n, t - trips[tag][n][0], int(trips[tag][n][1] <= t + 600)


def same_run(a, b, lo, hi):
    """Four successive gaps of a, inside (lo, hi], that b repeats within 3 ms and 1.5 s."""
    x, y = time[a], time[b]
    for i in range(max(0, bisect_right(x, lo) - 4), bisect_right(x, hi)):
        if i + 4 >= len(x):
            break
        for j in range(bisect_right(y, x[i] - 1.5), bisect_right(y, x[i] + 1.5)):
            if j + 4 < len(y) and all(abs(x[i+k+1] - x[i+k] - y[j+k+1] + y[j+k]) < .003 for k in range(4)):
                if any(lo < x[i+k] <= hi for k in range(5)):
                    return True
    return False


def motion(tag, t):
    x = time[tag]
    now, then = x[bisect_right(x, t) - 1], x[max(0, bisect_right(x, t - 180) - 1)]
    return raw[tag][now], raw[tag][now] - raw[tag][then]


funnel, found, anytime = {}, [], []
for a, b in itertools.permutations(START, 2):
    if a[:8] != b[:8]:
        continue
    cues = [(e + 180, s) for s, e in trips[a][:-1] if e - s >= 600]
    for t, s in cues:
        r = listening(b, t)
        why = r if isinstance(r, str) else "bout under 2 min" if r[1] < 120 else None
        if not why and same_run(a, b, t - 780, t):
            why = "shared clicks"
        if not why:
            n, age, y = r
            m = []
            for k, (s2, _) in enumerate(trips[b]):
                u = s2 + age
                if k != n and time[a][0] < u < time[a][-1] and not any(u - 600 < c <= u for c, _ in cues):
                    q = listening(b, u)
                    if not isinstance(q, str) and q[0] == k:
                        m.append((u, q[2]))
            why = "under 2 matched" if len(m) < 2 else "scored"
            if why == "scored":
                found.append((a[:8], b, t, age, y, m, trips[b][n][0] - s))
        funnel[why] = funnel.get(why, 0) + 1
    if len(cues):
        t = max(time[a][0], time[b][0])
        while t < min(time[a][-1], time[b][-1]):
            r = listening(b, t)
            if not isinstance(r, str) and r[1] >= 120:
                anytime.append(r[2])
            t += 60


def table(rows):
    days = {}
    for r in rows:
        days.setdefault(r[0], []).append(r[4] - statistics.fmean(y for _, y in r[5]))
    return {d: statistics.fmean(v) for d, v in days.items() if len(v) >= 3}


def tail(v):
    v, k = list(v), 0
    for s in itertools.product((1, -1), repeat=len(v)):
        k += math.fsum(p * q for p, q in zip(s, v)) >= math.fsum(v) - 1e-12
    return k / 2 ** len(v)


def show(name, rows):
    d = table(rows)
    r = [x for x in rows if x[0] in days]
    e = math.fsum(statistics.fmean(y for _, y in x[5]) for x in r)
    print(f"{name}: {sum(x[4] for x in r)}/{len(r)} ended vs {e:.2f}, equal dates "
          f"{statistics.fmean(d.values()):+.3f} on {len(d)}, p {tail(d.values()):.4f}")
    return d


print("cues and reasons:", funnel, "total", sum(funnel.values()))
days = table(found)
main = show("all", found)
show("in phase", [r for r in found if r[0] in days and abs(r[6]) < 600])
show("out of phase", [r for r in found if r[0] in days and abs(r[6]) >= 600])
show("without sonar experiments", [r for r in found if r[0] not in SONAR])
v = list(main.values())
half = student.ppf(.975, len(v) - 1) * statistics.stdev(v) / math.sqrt(len(v))
print(f"95% t interval over dates {statistics.fmean(v) - half:+.3f} to {statistics.fmean(v) + half:+.3f}")
n = [r for r in found if r[0] in days]
print(f"naive: ended after a cue {sum(r[4] for r in n) / len(n):.3f}, at any minute of B's bouts "
      f"{statistics.fmean(anytime):.3f}, bouts begun together {statistics.fmean(r[4] for r in n if abs(r[6]) < 600):.3f}, "
      f"apart {statistics.fmean(r[4] for r in n if abs(r[6]) >= 600):.3f}")


# The forecast again, with a general optimiser in place of Newton steps.
P = []
for day, b, t, age, y, m, _ in n:
    w = 1 / (2 * sum(r[0] == day for r in n))
    for u, o, c, q in [(t, y, 1, w)] + [(u, o, 0, w / len(m)) for u, o in m]:
        d, dz = (0 if math.isnan(k) else k for k in motion(b, u))
        P.append((day, o, c, q, [1, age / 1200, (age / 1200) ** 2, d / 500, dz / 200]))
loss = {}
for day in days:
    train, pair = [p for p in P if p[0] != day], []
    mean = statistics.fmean(p[3] for p in train)
    for cue in (False, True):
        def row(p):
            return p[4] + ([p[2]] if cue else [])

        def cost(k):
            s = sum(q * q for q in k[1:]) / 2
            for p in train:
                h = sum(i * j for i, j in zip(k, row(p)))
                s += p[3] / mean * (math.log1p(math.exp(-abs(h))) + max(h, 0) - p[1] * h)
            return s
        k = minimize(cost, [0.] * (6 if cue else 5), method="BFGS", options=dict(gtol=1e-6)).x
        pair.append(statistics.fmean((1 / (1 + math.exp(-sum(i * j for i, j in zip(k, row(p))))) - p[1]) ** 2
                                     for p in P if p[0] == day and p[2]))
    loss[day] = pair
print("forecast Brier {:.5f} own history, {:.5f} with cue, better on {}/{}".format(
    *(statistics.fmean(p[i] for p in loss.values()) for i in (0, 1)),
    sum(p[1] < p[0] for p in loss.values()), len(loss)))
