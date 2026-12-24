"""Pace of whales heard hours apart at the deep recorders of the Gulf of Mexico. See plan.md.

    python3 pace.py table FOLDER        pickles of scan.py -> trains.csv.gz, every train with 25 clicks or more
    python3 pace.py count               numbers only
    python3 pace.py power               paces drawn anew for these trains
    python3 pace.py development | score | summer
    python3 pace.py score first         as first scored, with the files that later turned out to be repeats"""
import csv
import glob
import gzip
import pickle
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FS = 197368
DEVELOPMENT = ("dep01_s6",)
TEST = tuple(f"{d}_{s}" for d, l in (("dep02", ("s1", "s3", "s6", "s7", "s9_2")), ("dep03", ("s1", "s3", "s6", "s7", "s9")), ("dep04", ("s3", "s6", "s7", "s9"))) for s in l)
SUMMER = "dep01_s1", "dep01_s3", "dep01_s7"
REPEATS = "dep04_s9", "20200402"                          # its files from this day on are recordings of S7 from 2018, see SOURCES.md
NEAR, FAR, LATER = (0.5, 3.1), 0.15, (24.0, 72.0)         # hours apart; ms of difference in spacing; hours apart for the comparison
COLUMNS = "recorder file hour start end clicks pace jitter level meanwhile all_clicks noise spacing peak second".split()


def flat(m):
    """mean autocorrelation of the clicks less its smooth course, in units of its scatter"""
    z = np.convolve(m.astype(float), np.hanning(9) / np.hanning(9).sum(), "same")
    a = int(1.2 * FS / 1e3)
    v = z[a:1760]
    r = v - np.median(np.lib.stride_tricks.sliding_window_view(np.pad(v, 150, "edge"), 301), 1)
    return r / (1.4826 * np.median(abs(r)) + 1e-12), a


def spacing(stack, lo=1.7, hi=8.4):
    """time between the pulses of a click (ms) that both halves of the train show, its height, and the next highest peak"""
    (a, o), (b, _) = flat(stack[0]), flat(stack[1])
    k0 = int(lo * FS / 1e3) - o
    c = np.minimum(a, b)[k0:int(hi * FS / 1e3) - o]
    k = int(np.argmax(c))
    other = c.copy()
    other[max(0, k - 40):k + 41] = 0
    return (k + k0 + o) / FS * 1e3, c[k], other.max()


def table(folder):
    out = []
    for path in sorted(glob.glob(f"{folder}/*/*.pkl")):
        d = Path(path).parent.name
        for q in pickle.load(open(path, "rb")):
            if "error" in q:
                continue
            m = re.search(r"_(\d{8})_(\d{6})Z", q["file"])
            h = (datetime.strptime(m[1] + m[2], "%Y%m%d%H%M%S") - datetime(2018, 1, 1)).total_seconds() / 3600
            for r, s in zip(q["trains"], q["stacks"]):
                if r[2] >= 25:
                    v = spacing(s)
                    out.append([d, m[0][1:], f"{h:.4f}", f"{r[0]:.1f}", f"{r[1]:.1f}", r[2], f"{r[3]:.4f}", f"{r[4]:.4f}", f"{r[5]:.1f}", r[10], q["clicks"], f"{q['noise']:.1f}", f"{v[0]:.3f}", f"{v[1]:.1f}", f"{v[2]:.1f}"])
    with gzip.GzipFile(HERE / "trains.csv.gz", "wb", mtime=0) as z:
        z.write((",".join(COLUMNS) + "\n" + "\n".join(",".join(map(str, r)) for r in out) + "\n").encode())
    print(len(out), "trains")


class Trains:
    def __init__(self, recorders, sized=True):
        R = [r for r in csv.DictReader(gzip.open(HERE / "trains.csv.gz", "rt")) if r["recorder"] in recorders]
        d = {k: np.array([r[k] if k in ("recorder", "file") else float(r[k]) for r in R]) for k in COLUMNS}
        known = {(r["place"], r["day"]) for r in csv.DictReader(open(HERE / "known-days.csv"))}
        again = (d["recorder"] == REPEATS[0]) & (d["file"] >= REPEATS[1]) & ("first" not in sys.argv)
        near = np.array([(r.split("_")[1], str(int(h // 24))) in known for r, h in zip(d["recorder"], d["hour"])], bool)
        ok = (d["jitter"] < 0.045) & (d["pace"] < 1.2) & ~near & ~again
        if sized:
            ok &= (d["peak"] > 5) & (d["peak"] > 1.3 * d["second"]) & (d["spacing"] > 2.2) & (d["spacing"] < 7)
        self.left_out, self.again = int(near.sum()), int(again.sum())
        self.d = {k: v[ok] for k, v in d.items()}
        self.rec = np.unique(self.d["recorder"], return_inverse=True)[1]
        self.h, self.sp, self.y = self.d["hour"], self.d["spacing"], np.log(self.d["pace"])
        self.week = np.unique(self.rec * 1000 + (self.h // 168).astype(int), return_inverse=True)[1]
        self.place = np.array([r.split("_")[1] for r in self.d["recorder"]])

    def usual(self, y, columns=()):
        """less the mean of the recorder, and less what the columns explain within recorders"""
        c = np.bincount(self.rec)
        off = lambda v: v - (np.bincount(self.rec, v) / c)[self.rec]
        y = off(y)
        if len(columns):
            X = np.column_stack([off(np.asarray(v, float)) for v in columns])
            y = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
        return y

    def conditions(self):
        s = np.log(self.sp)
        return [s, s ** 2, np.log(self.d["all_clicks"]), self.d["noise"], self.d["level"], self.d["clicks"] / np.maximum(self.d["meanwhile"], self.d["clicks"])]

    def pairs(self, lags, differ=None, alike=None, elsewhere=False):
        """earlier and later train of one recorder, or of two recorders at different places"""
        I, J = [], []
        o = np.argsort(self.h, kind="stable")
        h = self.h[o]
        for a in range(len(o)):
            i, j = o[a], o[np.searchsorted(h, h[a] + lags[0]):np.searchsorted(h, h[a] + lags[1])]
            j = j[(self.place[j] != self.place[i]) if elsewhere else (self.rec[j] == self.rec[i])]
            if differ is not None:
                j = j[abs(self.sp[j] - self.sp[i]) >= differ]
            if alike is not None:
                j = j[abs(self.sp[j] - self.sp[i]) <= alike]
            I += [i] * len(j)
            J += list(j)
        return np.array(I, int), np.array(J, int)

    def sums(self, z, p, unit):
        i, j = p
        n = len(z)
        w = 1 / np.sqrt(np.bincount(np.r_[i, j], minlength=n)[i] * np.bincount(np.r_[i, j], minlength=n)[j])
        m = unit.max() + 1
        return np.array([np.bincount(unit[i], w * z[i] * z[j], m), np.bincount(unit[i], w * (z[i] ** 2 + z[j] ** 2) / 2, m)])


def draws(m, reps, seed=0):
    r = np.random.default_rng(seed)
    return np.array([np.bincount(r.integers(m, size=m), minlength=m) for _ in range(reps)], float)


def like(T, z, p, q=None, reps=4000, unit=None):
    """likeness of the pairs p, or likeness of p less that of q. Whole weeks of a recorder drawn"""
    unit = T.week if unit is None else unit
    D = draws(unit.max() + 1, reps)
    f = lambda s: (s[0].sum() / s[1].sum(), (D @ s[0]) / (D @ s[1]))
    a, A = f(T.sums(z, p, unit))
    if q is not None:
        b, B = f(T.sums(z, q, unit))
        a, A = a - b, A - B
    return a, *np.nanpercentile(A, [2.5, 97.5]), len(p[0]), len(set(p[0]) | set(p[1])), len(set(unit[p[0]]))


def say(name, r):
    print(f"{name:64s} {r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f}), {r[3]} pairs, {r[4]} trains, {r[5]} weeks", flush=True)
    return r


def score(recorders):
    T = Trains(recorders)
    z, bare = T.usual(T.y), T.usual(T.y, T.conditions())
    near, later = T.pairs(NEAR, FAR), T.pairs(LATER, FAR)
    a = say("A  different whales, 0.5 to 3.1 h apart", like(T, z, near))
    b = say("B  that less different whales 1 to 3 days apart", like(T, z, near, later))
    c = say("C  A with size, crowd, noise, loudness and purity taken out", like(T, bare, near))
    print("A", "HELD" if a[1] > 0 else "NOT CONFIRMED", "| B", "HELD" if b[1] > 0 else "NOT CONFIRMED", "| C", "HELD" if c[1] > 0 else "NOT CONFIRMED")
    U = Trains(recorders, sized=False)
    u = U.usual(U.y)
    if len(set(U.place)) > 1:
        e, f = U.pairs((-0.5, 0.5), elsewhere=True), U.pairs(NEAR)
        i, j = e
        e = (i[i < j], j[i < j])
        d = say("D  places 30 km apart or more in the same hour, any size", like(U, u, e))
        print("D", "HELD" if d[2] < 0.10 else "NOT CONFIRMED")
        say("   for comparison one place, 0.5 to 3.1 h apart, any size", like(U, u, f))
    print("Without a vote")
    say("  whales of like size (0.04 ms), 0.5 to 3.1 h apart", like(T, z, T.pairs(NEAR, alike=0.04)))
    say("  whales that differ by 0.25 ms", like(T, z, T.pairs(NEAR, 0.25)))
    loud = T.d["level"] >= 20
    say("  loud trains only", like(T, z, tuple(x[loud[near[0]] & loud[near[1]]] for x in near)))
    small = (T.sp > 2.6) & (T.sp < 3.6)
    say("  spacing 2.6 to 3.6 ms only", like(T, z, tuple(x[small[near[0]] & small[near[1]]] for x in near)))
    for lo, hi in ((0.5, 1.6), (1.6, 3.1), (3.1, 6.1), (6.1, 12), (12, 24), (24, 72), (72, 240)):
        say(f"  different whales {lo} to {hi} h apart", like(T, z, T.pairs((lo, hi), FAR)))
    for r in np.unique(T.d["recorder"]):
        m = T.d["recorder"][near[0]] == r
        if m.sum() > 20:
            say(f"  {r}", like(T, z, tuple(x[m] for x in near), reps=1000))
    big, few = T.sp >= 4.4, (T.sp > 2.6) & (T.sp < 3.4)
    print(f"  intervals of whales with spacing 4.4 ms or more: {np.exp(np.median(T.y[big])) if big.any() else np.nan:.3f} s ({big.sum()} trains), 2.6 to 3.4 ms: {np.exp(np.median(T.y[few])):.3f} s ({few.sum()})")


def count(recorders):
    T, U = Trains(recorders), Trains(recorders, sized=False)
    n, l = T.pairs(NEAR, FAR), T.pairs(LATER, FAR)
    print(f"{len(U.y)} clean trains, {len(T.y)} with a clear spacing, {T.left_out} left out because the arrays had whales near that day" + (f", {T.again} because their files repeat 2018" if T.again else ""))
    print(f"different whales 0.5 to 3.1 h apart: {len(n[0])} pairs, {len(set(n[0]) | set(n[1]))} trains, {len(set(T.week[n[0]]))} weeks; 1 to 3 days apart: {len(l[0])} pairs")
    w = np.bincount(T.week[n[0]])
    print(f"heaviest week {w.max() / w.sum():.0%} of the pairs; by recorder", {str(r): int((T.d['recorder'][n[0]] == r).sum()) for r in np.unique(T.d["recorder"])})


def power(recorders, reps=200):
    T = Trains(recorders)
    near, later = T.pairs(NEAR, FAR), T.pairs(LATER, FAR)
    rng = np.random.default_rng(3)
    o = np.lexsort((T.h, T.rec))
    dt = np.r_[1e9, np.diff(T.h[o])]
    dt[np.r_[True, np.diff(T.rec[o]) != 0]] = 1e9
    for hour, week in ((0, 0), (0, .05), (.05, 0), (.07, 0), (.10, 0), (.15, 0), (.20, 0), (.20, .05)):
        v = []
        for _ in range(reps):
            x, e, a = np.empty(len(o)), rng.normal(size=len(o)), np.exp(-dt / 4)
            for k in range(len(o)):
                x[o[k]] = e[k] * np.sqrt(1 - a[k] ** 2) + (a[k] * x[o[k - 1]] if k else 0)
            z = T.usual(np.sqrt(hour) * x + np.sqrt(week) * rng.normal(size=T.week.max() + 1)[T.week] + np.sqrt(1 - hour - week) * rng.normal(size=len(o)))
            v.append((like(T, z, near, reps=300)[:3], like(T, z, near, later, reps=300)[:3]))
        v = np.array(v)
        print(f"share of the hours {hour:.2f} (fades in 4 h), of the week {week:.2f}: A {v[:, 0, 0].mean():+.2f}, held in {(v[:, 0, 1] > 0).mean():.0%}; B {v[:, 1, 0].mean():+.2f}, held in {(v[:, 1, 1] > 0).mean():.0%}", flush=True)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "table":
        table(sys.argv[2])
    elif a == "development":
        count(DEVELOPMENT), score(DEVELOPMENT)
    elif a == "summer":
        print("Summer 2018 at S1, S3 and S7. By the plan without a vote: the weeks are those of the development recorder")
        count(SUMMER), score(SUMMER)
    else:
        {"count": count, "power": power, "score": score}[a](TEST)
