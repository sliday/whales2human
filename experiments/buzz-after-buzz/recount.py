"""Second count, written from plan.md in plain loops. It shares no code with a1.py or more_dates.py.

python -I recount.py D      D holds clall.txt and Supplementary_data.Rdata
"""
import sys
import warnings
from bisect import bisect_left, bisect_right
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

warnings.filterwarnings("ignore")
LINKS = [("sw03_253a", "sw03_253b", 582.55), ("sw03_253a", "sw03_253c", 2363.91), ("sw03_253b", "sw03_253c", 1781.36),
         ("sw19_255b", "sw19_255c", 3092.0), ("sw19_259a", "sw19_259b", 3804.0)]
UTC = {"sw19_255b": 1568272302.4, "sw19_255c": 1568275394.4, "sw19_259a": 1568625922.4, "sw19_259b": 1568629726.4}


def count(a, low, high):
    """How many of a in [low, high)."""
    return bisect_left(a, high) - bisect_left(a, low)


class Tag:
    def __init__(self, t):
        self.t, gap = t, [b - a for a, b in zip(t, t[1:])]
        self.usual = [x for i, x in enumerate(t) if (i == 0 or gap[i - 1] > .2) and (i == len(gap) or gap[i] > .2)]
        runs, i = [], 0
        while i < len(gap):
            j = i
            while j < len(gap) and gap[j] < .2:
                j += 1
            if j - i >= 3:
                if runs and t[i] - t[runs[-1][1]] < .5:
                    runs[-1] = [runs[-1][0], j, runs[-1][2] + j - i]
                else:
                    runs.append([i, j, j - i])
            i = max(j, i + 1)
        runs = [r for r in runs if sum(g < .2 for g in gap[r[0]:r[1]]) >= 10]
        self.first, self.last = [t[r[0]] for r in runs], [t[r[1]] for r in runs]
        self.calls = [a for k, a in enumerate(self.first) if k == 0 or a - self.last[k - 1] > 10]
        self.bouts = [t[0]] + [b for a, b in zip(t, t[1:]) if b - a >= 300]
        hours = sum(b - a for a, b in zip(t, t[1:]) if b - a < 300) / 3600
        self.often = len(runs) / hours >= 10
        self.bad = []

    def ready(self, t):
        k = bisect_right(self.first, t) - 1
        if k >= 0 and self.last[k] >= t - 10:
            return None
        if count(self.usual, t - 10, t) < 5 or not count(self.t, t - 2, t):
            return None
        if bisect_right(self.bad, t + 120) != bisect_left(self.bad, t - 40):
            return None
        bout = self.bouts[bisect_right(self.bouts, self.t[max(bisect_left(self.t, t) - 1, 0)]) - 1]
        wait = t - self.last[k] if k >= 0 and self.last[k] >= bout else 1e9
        return 0 if wait < 30 else 1 if wait < 90 else 2 if wait < 300 else 3

    def buzz(self, low, high):
        return bisect_right(self.first, high) > bisect_right(self.first, low)

    def habit(self):
        near, far = [[] for _ in range(4)], [[] for _ in range(4)]
        for t in range(int(np.ceil(self.t[0])) + 10, int(self.t[-1]) - 89):
            g = self.ready(t)
            if g is not None and t - 10 >= self.t[0]:
                near[g].append(self.buzz(t + 3, t + 30))
                far[g].append(self.buzz(t + 63, t + 90))
        self.e = [[np.mean(x if len(x) >= 20 else sum(w, [])) for x in w] for w in (near, far)]


def both(x, y, shift):
    """Usual clicks of x in five whose four gaps y repeats to 2 ms, less than 2.5 s away."""
    y, hit = np.array(y) + shift, set()
    x = np.array(x)
    gx, gy = np.diff(x), np.diff(y)
    for i in range(len(x) - 4):
        for j in range(max(bisect_left(y, x[i] - 2.5), 0), min(bisect_right(y, x[i] + 2.5), len(y) - 4)):
            if abs(gx[i] - gy[j]) < .002 and (abs(gx[i:i + 4] - gy[j:j + 4]) < .002).all():
                hit.update(x[i:i + 5])
    return sorted(hit)


def main():
    folder = Path(sys.argv[1])
    d = pd.read_csv(folder / "clall.txt", sep=" ", skiprows=1, names=["n", "s", "tag", "z"]).dropna()
    tags = {k: Tag(sorted(set(d.s[d.tag == k]))) for k in sorted({k for link in LINKS for k in link[:2]})}
    new = rdata.read_rda(folder / "Supplementary_data.Rdata")
    good, new = np.asarray(new["fitBool_baseline"], bool), new["mtab"]
    for k, zero in UTC.items():
        i = (new["ind"].astype(str) == k).to_numpy()
        m, ok = (new["datetime"].to_numpy(float)[i] - zero).tolist(), good[i]
        when = tags[k].t[0]
        while when < tags[k].t[-1]:
            j = bisect_right(m, when) - 1
            if j < 0 or not ok[j] or when - m[j] >= 60:
                tags[k].bad.append(when)
            when += 10
    for a, b, s in LINKS:
        x, y = both(tags[a].usual, tags[b].usual, s), both(tags[b].usual, tags[a].usual, -s)
        tags[a].bad += x + [v + s for v in y]
        tags[b].bad += y + [v - s for v in x]
    for v in tags.values():
        v.bad.sort()
        v.habit()
    ways = [(a, b, s) for a, b, s in LINKS] + [(b, a, -s) for a, b, s in LINKS]          # listener, caller, seconds
    clocks = [0] + [s * k for k in range(120, 1201, int(sys.argv[2]) if len(sys.argv) > 2 else 5) for s in (1, -1)]
    dates = sorted({a[:8] for a, _, _ in LINKS})
    table = []
    for w in clocks:
        got = {k: [] for k in dates}
        for ear, voice, s in ways:
            L, P = tags[ear], tags[voice]
            low, high = max(L.t[0], P.t[0] + s + w), min(L.t[-1], P.t[-1] + s + w)
            if not L.often or count(P.first, L.t[0] - s, L.t[-1] - s) < 20:
                continue
            for call in P.calls:
                t = call + s + w
                if t - 10 < low or t + 90 > high or bisect_right(P.bad, call + 120) != bisect_left(P.bad, call - 40):
                    continue
                g = L.ready(t)
                if g is not None:
                    got[ear[:8]].append((L.buzz(t + 3, t + 30) - L.e[0][g], L.buzz(t + 63, t + 90) - L.e[1][g]))
        table.append([np.mean(got[k], 0) for k in dates])
        if w == 0:
            print("events", {k: len(v) for k, v in got.items()}, "by date", {k: round(float(np.mean(v, 0)[0]), 4) for k, v in got.items()})
    T = np.mean(table, 1)
    C = T[:, 0] - T[:, 1]
    n = len(clocks)
    print(f"score {T[0, 0]:+.4f}, p {(1 + (T[1:, 0] >= T[0, 0]).sum()) / n:.4f}, less the later window {C[0]:+.4f}, p {(1 + (C[1:] >= C[0]).sum()) / n:.4f}, {n - 1} wrong clocks")


main()
