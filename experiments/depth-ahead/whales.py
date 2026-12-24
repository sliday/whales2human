"""Hunting depth of every whale, and the pairs of one recording. The measure is that of the test at other places (elsewhere.py of claude/depth-elsewhere).

    python3 whales.py OUT.csv NAME=tracks.pkl [...]     tracks of experiments/adeon/scan.py that went through echo_check.py of #2272"""
import csv
import pickle
import re
import sys

import numpy as np

STEP, LEAST, SHALLOW, FAR = 20.0, 3, 150.0, 4000.0      # s, clicks with an echo in each step, m, m
APART, DAYS, NEAR, FEW = 15.0, 3, 700.0, 3              # degrees between two whales, days between strangers, m between places, strangers needed


def hunting(w):
    """middle depth of a whale after its way down, in steps of 20 s. None if it is too short, too shallow or too far"""
    p = w["paired"]
    t, z = w["t"][p], w["dep"][p]
    if len(t) < 15 or np.median(w["r"][p]) >= FAR:
        return None
    b = np.floor(t / STEP)
    u, n = np.unique(b, return_counts=True)
    u = u[n >= LEAST]
    T, Z = np.array([t[b == q].mean() for q in u]), np.array([np.median(z[b == q]) for q in u])
    for e in range(len(T), 3, -1):                      # the way down: a line of 0.6 to 2.2 m/s, 60 s and 60 m or more, from above 650 m
        a, c = np.polyfit(T[:e], Z[:e], 1)
        if 0.6 <= a <= 2.2 and np.median(abs(Z[:e] - a * T[:e] - c)) < 20 and T[e - 1] - T[0] >= 60 and Z[e - 1] - Z[0] >= 60 and Z[0] < 650:
            Z = Z[e:]
            break
    return float(np.median(Z)) if len(Z) >= LEAST and np.median(Z) > SHALLOW else None


class Whales:
    def __init__(self, rows):
        self.dep = np.array([r[0] for r in rows])
        self.station = np.array([r[0][:3] for r in rows])
        self.file = np.array([r[0] + r[1] for r in rows])
        self.day = np.array([r[0] + r[1][:8] for r in rows])
        self.when = np.array([np.datetime64(f"{r[1][:4]}-{r[1][4:6]}-{r[1][6:8]}") for r in rows]).astype(int)
        self.z, self.r, self.a = np.array([r[2:] for r in rows], float).T
        self.x, self.y = self.r * np.cos(np.radians(self.a)), self.r * np.sin(np.radians(self.a))
        self.i, self.j, self.w = self.pairs()

    def pairs(self):
        """two whales of one recording, 15 degrees apart or more. Every whale weighs one"""
        I, J, W = [], [], []
        for f in dict.fromkeys(self.file):
            k = np.flatnonzero(self.file == f)
            i, j = np.triu_indices(len(k), 1)
            i, j = k[i], k[j]
            ok = abs((self.a[i] - self.a[j] + 180) % 360 - 180) >= APART
            if ok.any():
                i, j = i[ok], j[ok]
                n = len(np.unique(np.r_[i, j]))
                I.append(i), J.append(j), W.append(np.full(len(i), n / len(i)))
        return np.concatenate(I), np.concatenate(J), np.concatenate(W)

    def plain(self):
        """depth less what is usual for the recorder, the distance and the bearing, in its own spread"""
        d = np.zeros(len(self.z))
        for s in dict.fromkeys(self.station):
            m = self.station == s
            a = np.radians(self.a[m])
            A = np.column_stack([*[(self.dep[m] == q) * 1.0 for q in dict.fromkeys(self.dep[m])], self.r[m] / 1e3, (self.r[m] / 1e3) ** 2, np.cos(a), np.sin(a)])
            v = self.z[m] - A @ np.linalg.lstsq(A, self.z[m], rcond=None)[0]
            d[m] = v / v.std()
        return d

    def strangers(self, d):
        """the same less the mean of whales of the same recorder site that hunted within 700 m of the place three days or more before or after"""
        out = np.full(len(d), np.nan)
        for q in range(len(d)):
            m = (self.station == self.station[q]) & (abs(self.when - self.when[q]) >= DAYS) & (np.hypot(self.x - self.x[q], self.y - self.y[q]) < NEAR)
            if m.sum() >= FEW:
                out[q] = d[q] - d[m].mean()
        return out


def table(out, sources):
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow(["deployment", "file", "depth", "range", "bearing", "first", "last"])
        for s in sources:
            name, path = s.split("=")
            files = pickle.load(open(path, "rb"))["files"]
            for k in sorted(files):
                for w in files[k][0]:
                    z = hunting(w)
                    if z is not None:
                        p, a = w["paired"], np.radians(w["az"])
                        o.writerow([name, re.search(r"\d{8}T\d{6}", k).group(), f"{z:.0f}", f"{np.median(w['r'][p]):.0f}",
                                    f"{np.degrees(np.arctan2(np.sin(a[p]).mean(), np.cos(a[p]).mean())):.1f}", f"{w['t'].min():.0f}", f"{w['t'].max():.0f}"])


if __name__ == "__main__":
    table(sys.argv[1], sys.argv[2:])
