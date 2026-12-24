"""Hunting whales in the click tables of scan.py, followed by their angle from minute to minute.

    python3 tracks.py CLICKS SITE OUT [--jobs 4]      CLICKS: folder of scan.py. OUT: folder for whales, minutes and pairs

whales-SITE.csv        one row for each whale: file, first and last moment, middle interval between clicks, sine of the angle
minutes-SITE.csv.gz    for each whale every 30 s the middle interval between its clicks in 60 s, and the sine
pairs-SITE.csv         whales heard at once at two angles, and the share of clicks of one that repeat the other at one lag"""
import argparse
import csv
import glob
import gzip
import itertools
import os
from datetime import datetime, timezone
from multiprocessing import Pool

import numpy as np
from numba import njit

SPREAD = np.array([-25.0, 50.0, 75.0]) / 1500 * 9766     # samples per unit of sine at 175, 250 and 275 m, against 200 m
HALF, WINDOW, STEP = 0.012, 60.0, 30.0                    # half width of a beam in sine, s, s
SHORT, LONG = 0.35, 1.6                                   # s, intervals of a hunting whale
APART, TOGETHER = 0.04, 300.0                             # two whales: middle distance in sine, s heard at once
REPEAT, TWIN = 0.2, 0.25                                  # more of a train than this repeats the other: one whale and its echo


def sine(d):
    """sine of the angle from the three delays. One bad delay in three is found and left out"""
    q = d[:, 1:4] / SPREAD
    w = abs(SPREAD)
    full, middle = (q * w ** 2).sum(1) / (w ** 2).sum(), np.median(q, 1)
    return np.where(abs(full - middle) < 0.03, full, middle)


@njit(cache=True)
def steady(t):
    """number and middle of the intervals of 0.35 to 1.6 s that differ by less than a fifth from the one before"""
    n, k, last, p = len(t), 0, 0.0, t[0]
    s = np.empty(n)
    for i in range(1, n):
        g = t[i] - p
        if g < 0.1:
            continue
        p = t[i]
        if SHORT < g < LONG and last > 0 and abs(g - last) < 0.2 * g:
            s[k] = g
            k += 1
        last = g if SHORT < g < LONG else 0.0
    return k, (np.median(s[:k]) if k else 0.0)


def beams(t, s, seconds):
    """in every minute the angles from which steady clicks come: time, sine, steady intervals, their middle"""
    grid, out = np.arange(-0.7, 0.7, 0.004), []
    for a in np.arange(0, seconds - WINDOW + 1, STEP):
        i, j = np.searchsorted(t, [a, a + WINDOW])
        x, tt = s[i:j], t[i:j]
        if len(x) < 8:
            continue
        o = np.sort(x)
        c = (np.searchsorted(o, grid + HALF) - np.searchsorted(o, grid - HALF)).astype(float)
        while c.max() >= 8:
            g = grid[c.argmax()]
            k = abs(x - g) < HALF
            n, p = steady(tt[k])
            if n >= 5:
                g = g + np.median(x[k] - g)
                n, p = steady(tt[abs(x - g) < HALF])
                out.append((a + WINDOW / 2, g, n, p))
            c[abs(grid - g) < 2 * HALF] = 0
    return out


def link(B, gap=360.0):
    """beams to tracks: the closest open track within 0.014 in sine, up to 0.035 after a pause, at a pace within 35%"""
    T, B, i = [], sorted(B), 0
    while i < len(B):
        j = i
        while j < len(B) and B[j][0] == B[i][0]:
            j += 1
        now, cand = B[i:j], []
        for a, b in enumerate(now):
            for c, w in enumerate(T):
                dt = b[0] - w[-1][0]
                if 0 < dt <= gap:
                    slope = 0.0
                    if len(w) >= 4:
                        q = np.array(w[-6:])
                        slope = np.clip(np.polyfit(q[:, 0] - q[-1, 0], q[:, 1], 1)[0], -0.0002, 0.0002) * (dt < 120)
                    e = abs(b[1] - w[-1][1] - slope * dt)
                    m = np.median([v[3] for v in w[-4:]])
                    if e < min(0.014 + 0.00012 * dt, 0.035) and b[3] > 0 and m > 0 and abs(np.log(b[3] / m)) < 0.35:
                        cand.append((e + dt * 5e-5, a, c))
        ua, uc = set(), set()
        for e, a, c in sorted(cand):
            if a not in ua and c not in uc:
                T[c].append(now[a])
                ua.add(a), uc.add(c)
        T += [[b] for a, b in enumerate(now) if a not in ua]
        i = j
    return [np.array(w) for w in T if w[-1][0] - w[0][0] >= 480 and len(w) >= 8]


def repeats(a, b, lo, hi):
    """share of 60 s windows in which the clicks of b repeat those of a at one fixed lag of less than 2.5 s"""
    h = n = 0
    for x in np.arange(lo, hi - 60, 60):
        p, q = a[(a >= x) & (a < x + 60)], b[(b >= x - 3) & (b < x + 63)]
        if len(p) < 12 or len(q) < 12:
            continue
        n += 1
        L = (q[:, None] - p[None]).ravel()
        L = np.sort(L[abs(L) < 2.5])
        if len(L) >= 8:
            k = np.searchsorted(L, L + 0.006) - np.arange(len(L))
            h += k.max() >= max(8, 0.4 * min(len(p), len(q)))
    return h / n if n else 0.0


@njit(cache=True)
def most(p, q, lim=4.0, tol=0.006, top=3e-3, ds=1.5e-4):
    """largest number of clicks of q that follow p at one lag that may drift by up to 3 ms/s, as the echo of a moving whale does"""
    n, c, best = 0, p.mean(), 0
    L, X = np.empty(len(p) * len(q)), np.empty(len(p) * len(q))
    for i in range(len(p)):
        for j in range(len(q)):
            d = q[j] - p[i]
            if abs(d) < lim:
                L[n], X[n] = d, p[i] - c
                n += 1
    if n < 4:
        return 0
    s = -top
    while s <= top + 1e-9:
        v = np.sort(L[:n] - s * X[:n])
        i = 0
        for j in range(n):
            while v[j] - v[i] > 2 * tol:
                i += 1
            best = max(best, j - i + 1)
        s += ds
    return best


def twin(a, b, lo, hi):
    """middle share of the clicks of the train with fewer clicks that repeat the other at one drifting lag, minute by minute"""
    o = []
    for x in np.arange(lo, hi - 59, 60):
        p, q = a[(a >= x) & (a < x + 60)], b[(b >= x - 4) & (b < x + 64)]
        if len(p) > len(q):
            p, q = b[(b >= x) & (b < x + 60)], a[(a >= x - 4) & (a < x + 64)]
        if len(p) >= 15 and len(q) >= 15:
            o.append(most(p, q) / len(p))
    return np.median(o) if len(o) >= 3 else np.nan


def one(path):
    z = np.load(path)
    d, t, seconds = z["d"], z["t"], int(z["seconds"])
    name = os.path.basename(path)[5:-4]
    begin = datetime.strptime(name, "%Y_%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp()
    if len(d) >= 100:
        m = d[:, 11] > d[:, 13]                          # 2 to 3 kHz above 4 to 4.7 kHz: sperm whales, not dolphins
        t, d = t[m], d[m]
    if len(d) < 100:
        return name, begin, seconds, [], []
    s = sine(d)
    T = link(beams(t, s, seconds))
    C = [t[(abs(s - np.interp(t, w[:, 0], w[:, 1])) < HALF) & (t >= w[0, 0] - 30) & (t <= w[-1, 0] + 30)] for w in T]
    P = []
    for i, j in itertools.combinations(range(len(T)), 2):
        a, b = T[i], T[j]
        lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
        if hi - lo < TOGETHER:
            continue
        g = np.arange(lo, hi + 1, 30)
        apart = np.median(abs(np.interp(g, a[:, 0], a[:, 1]) - np.interp(g, b[:, 0], b[:, 1])))
        P.append((i, j, hi - lo, apart, repeats(C[i], C[j], lo, hi), twin(C[i], C[j], lo, hi)))
    return name, begin, seconds, T, P


def main():
    p = argparse.ArgumentParser()
    p.add_argument("clicks"), p.add_argument("site"), p.add_argument("out"), p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args()
    F = sorted(q for q in glob.glob(a.clicks + "/SHRU*.npz") if not q.endswith(".tmp.npz"))
    os.makedirs(a.out, exist_ok=True)
    with Pool(a.jobs) as pool:
        R = pool.map(one, F, chunksize=4)
    hours = sum(r[2] for r in R) / 3600
    with open(f"{a.out}/whales-{a.site}.csv", "w", newline="") as f, gzip.open(f"{a.out}/minutes-{a.site}.csv.gz", "wt", newline="") as g, open(f"{a.out}/pairs-{a.site}.csv", "w", newline="") as h:
        f, g, h = csv.writer(f), csv.writer(g), csv.writer(h)
        f.writerow(["whale", "file", "first", "last", "interval", "sine"])
        g.writerow(["whale", "time", "interval", "sine"])
        h.writerow(["whale", "other", "seconds", "apart", "repeats", "twin"])
        n = 0
        for name, begin, _, T, P in R:
            for k, w in enumerate(T):
                f.writerow([n + k, name, f"{begin + w[0, 0]:.0f}", f"{begin + w[-1, 0]:.0f}", f"{np.median(w[:, 3]):.4f}", f"{np.median(w[:, 1]):.3f}"])
                g.writerows([n + k, f"{begin + q[0]:.0f}", f"{q[3]:.4f}", f"{q[1]:.3f}"] for q in w)
            h.writerows([n + i, n + j, f"{s:.0f}", f"{d:.3f}", f"{r:.2f}", f"{e:.3f}"] for i, j, s, d, r, e in P)
            n += len(T)
    print(f"{a.site}: {len(R)} files, {hours:.0f} hours, {n} whales")


if __name__ == "__main__":
    main()
