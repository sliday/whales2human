"""Could a tide carry all whales on their common course?

A tide returns to the same current every 12.42 hours, for months. If it carries the whales, whales of different days swim alike when the tide
is at the same phase and opposite ways half a period later. Hunting habits can follow the sun, but not this period.

    python3 tide.py score heading-windows.csv [season-windows.csv]     one season per file, a few minutes
    python3 tide.py careful heading-windows.csv [season-windows.csv]   the limit for M2, with negative values counted as 0. Added after the score
    python3 tide.py lags heading-windows.csv [season-windows.csv]      common course against the hours between two whales
    python3 tide.py same WINDOWS PAIRS                                 shared velocity of whales heard together, this recorder alone. Added after review
    python3 tide.py power WINDOWS                                      plant tides of known strength
    python3 tide.py windows TRACKS.pkl OUT.csv                         a table like heading-windows.csv from the tracks of scan.py

Strength S: shared velocity in m2/s2 per component, the unit of the shared-course page. A current of rms speed U gives U^2 / 2."""
import csv
import datetime as dt
import sys

import numpy as np
from numba import njit

SPREAD = 0.7                                                                   # m/s, individual wandering, as in heading.py
PERIOD = dict(M2=12.4206012, S2=12.0, N2=12.65834751, K1=23.93447213, O1=25.81934)      # hours
FAR = 24.0                                                                     # least hours between two whales in the score
BINS = [(0.3, 1.5), (1.5, 4), (4, 5.2), (5.2, 7.2), (7.2, 11.4), (11.4, 13.4), (13.4, 17.6), (17.6, 19.6), (19.6, 23.5), (23.5, 26), (26, 48)]


def load(path, station="ble"):
    """per recorder: hour, station-day, sideways speed, bearing and weight of every whale, averaged over its windows of 30 s, two at least"""
    found = {}
    for r in csv.DictReader(open(path)):
        if r["station_day"].startswith(station):
            recorder, stamp = r["recording"].split(".")[:2]
            t = dt.datetime.strptime(stamp[:15], "%Y%m%dT%H%M%S") - dt.datetime(2018, 1, 1)
            hour = t.total_seconds() / 3600 + (float(r["window"]) + 0.5) / 120
            found.setdefault(recorder, {}).setdefault((r["recording"], r["whale"]), []).append(
                (hour, float(r["speed"]), float(r["bearing"]), 1 / (float(r["error"]) ** 2 + SPREAD ** 2), r["station_day"]))
    out = {}
    for recorder, whales in found.items():
        rows = []
        for w in whales.values():
            if len(w) >= 2:
                h, v, b, k = np.array([x[:4] for x in w]).T
                rows.append((np.average(h, weights=k), np.average(v, weights=k), np.angle((k * np.exp(1j * b)).sum()), k.sum(), w[0][4]))
        out[recorder] = dict(zip(("hour", "v", "b", "w"), np.array([r[:4] for r in rows]).T), day=np.array([r[4] for r in rows]))
    return out


@njit(cache=True)
def normal_equations(a, b, w, v, cb, sb, cp, sp):
    """least squares of v_a v_b on cos(angle), cos(angle) cos(phase), sin(angle) sin(phase)"""
    A, B, f = np.zeros((3, 3)), np.zeros(3), np.zeros(3)
    for n in range(len(a)):
        i, j = a[n], b[n]
        c, k = cb[i] * cb[j] + sb[i] * sb[j], w[i] * w[j]
        f[0], f[1], f[2] = c, c * (cp[i] * cp[j] + sp[i] * sp[j]), (sb[i] * cb[j] - cb[i] * sb[j]) * (sp[i] * cp[j] - cp[i] * sp[j])
        for p in range(3):
            B[p] += k * f[p] * v[i] * v[j]
            for q in range(3):
                A[p, q] += k * f[p] * f[q]
    return A, B


class Pairs:
    """Whales of one recorder, on different station-days and more than a day apart. Expected product of their sideways speeds:
    cos(angle) (S0 + S cos(phase difference)) + sin(angle) R sin(phase difference). The second part is a current that turns one way round."""

    def __init__(self, x):
        self.x, (self.u, self.i) = x, np.unique(x["day"], return_inverse=True)
        a, b = np.triu_indices(len(x["v"]), 1)
        k = (self.i[a] != self.i[b]) & (abs(x["hour"][a] - x["hour"][b]) > FAR)
        self.a, self.b = a[k], b[k]

    def sums(self, v, hour, period):
        p, b = 2 * np.pi * hour / period, self.x["b"]
        return normal_equations(self.a, self.b, self.x["w"], v, np.cos(b), np.sin(b), np.cos(p), np.sin(p))


def fit(parts, period, data=None):
    """S, from all recorders of a season together"""
    data = data or [(q.x["v"], q.x["hour"]) for q in parts]
    A, B = map(sum, zip(*(q.sums(v, h, period) for q, (v, h) in zip(parts, data))))
    return np.linalg.solve(A, B)[1]


def planted(q, period, strength, rng):
    """Every station-day gets a random shift in time, which breaks a true phase. Then a tide of this strength is added, from circular to straight."""
    hour = q.x["hour"] + rng.uniform(0, 4 * period, len(q.u))[q.i]
    e, turn = rng.uniform(-1, 1), rng.uniform(0, 2 * np.pi)
    p = 2 * np.pi * hour / period + rng.uniform(0, 2 * np.pi)
    size = np.sqrt(4 * strength / (1 + e * e))
    x, y = size * np.cos(p), size * e * np.sin(p)
    x, y = x * np.cos(turn) - y * np.sin(turn), x * np.sin(turn) + y * np.cos(turn)
    return q.x["v"] - np.sin(q.x["b"]) * x + np.cos(q.x["b"]) * y, hour


def limit(parts, name, reps=400, seed=1, least=-1.0):
    """observed S, its spread without a tide, and the weakest tide that gives a value as low as the observed one in fewer than 5% of draws.
    With least=0 a value below 0 counts as 0. Chance can push it below, and a limit should not gain from that."""
    period, rng = PERIOD[name], np.random.default_rng(seed)
    draw = lambda s, n=reps: np.array([fit(parts, period, [planted(q, period, s, rng) for q in parts]) for _ in range(n)])
    s, null, lo, hi = fit(parts, period), draw(0), 0, 60
    while hi - lo > 1:
        m = (lo + hi) // 2
        lo, hi = (lo, m) if (draw(m / 100) <= max(s, least)).mean() < 0.05 else (m, hi)
    return s, null, hi / 100


def near(parts, first=0):
    """any two whales within one run of days in a row, of one recording or of two: hours apart, run, and the two sums of the shared velocity"""
    rows = []
    for n, q in enumerate(parts):
        x = q.x
        a, b = np.triu_indices(len(x["v"]), 1)
        hours, c, w = abs(x["hour"][a] - x["hour"][b]), np.cos(x["b"][a] - x["b"][b]), x["w"][a] * x["w"][b]
        date = np.array([int(np.datetime64(f"{d[3:7]}-{d[7:9]}-{d[9:]}").astype(int)) for d in q.u])
        run = np.cumsum(np.r_[0, np.diff(date) > 1])[q.i]
        k = (run[a] == run[b]) & (hours < 48)
        rows.append(np.stack([hours, run[a] + 1000 * n + first, w * c * x["v"][a] * x["v"][b], w * c * c])[:, k])
    return np.concatenate(rows, 1)


def lags(rows, reps=4000):
    """Shared velocity against the hours between two whales. Intervals resample the runs of days."""
    hours, run, num, den = rows
    for lo, hi in BINS:
        k = (hours >= lo) & (hours < hi)
        if k.any():
            u, i = np.unique(run[k], return_inverse=True)
            N, M = np.bincount(i, num[k]), np.bincount(i, den[k])
            z = np.random.default_rng(0).integers(len(u), size=(reps, len(u)))
            r = np.percentile(N[z].sum(1) / M[z].sum(1), [2.5, 97.5])
            print(f"  {lo:4.1f} to {hi:4.1f} h  {N.sum() / M.sum():+.3f} ({r[0]:+.3f} to {r[1]:+.3f})  {k.sum()} pairs, {len(u)} runs of days")


def rhythm(rows, reps=4000):
    """Shared velocity one tidal period apart minus half a period apart. Positive if the common course swings with a period near 12.4 h."""
    hours, run, num, den = rows
    u, i = np.unique(run, return_inverse=True)
    N, M = (np.stack([np.bincount(i, x * ((hours >= lo) & (hours < hi)), len(u)) for lo, hi in (BINS[5], BINS[3])]) for x in (num, den))
    use = M.sum(0) > 0
    N, M = N[:, use], M[:, use]
    z = np.random.default_rng(0).integers(use.sum(), size=(reps, use.sum()))
    with np.errstate(invalid="ignore"):
        r = N[:, z].sum(2) / M[:, z].sum(2)
    full = N.sum(1) / M.sum(1)
    lo, hi = np.nanpercentile(r[0] - r[1], [2.5, 97.5])
    print(f"  12.4 h minus 6.2 h  {full[0] - full[1]:+.3f} ({lo:+.3f} to {hi:+.3f}), {use.sum()} runs of days")


def same(path, pairs, station="ble"):
    """whales of one recording, window by window, as in heading.py"""
    whales, day, sums = {}, {}, {}
    for r in csv.DictReader(open(path)):
        if r["station_day"].startswith(station):
            whales.setdefault((r["recording"], r["whale"]), {})[r["window"]] = float(r["speed"]), 1 / (float(r["error"]) ** 2 + SPREAD ** 2), float(r["bearing"])
            day[r["recording"]] = r["station_day"]
    for r in csv.DictReader(open(pairs)):
        a, b = (whales.get((r["recording"], r[k]), {}) for k in ("whale_a", "whale_b"))
        for k in a.keys() & b.keys():
            c, w, s = np.cos(a[k][2] - b[k][2]), a[k][1] * b[k][1], sums.setdefault(day[r["recording"]], [0, 0])
            s[0] += w * c * a[k][0] * b[k][0]
            s[1] += w * c * c
    N, M = np.array(list(sums.values())).T
    z = np.random.default_rng(0).integers(len(N), size=(4000, len(N)))
    lo, hi = np.percentile(N[z].sum(1) / M[z].sum(1), [2.5, 97.5])
    print(f"{path}: whales of one recording at {station.upper()} {N.sum() / M.sum():+.3f} ({lo:+.3f} to {hi:+.3f}), {len(N)} station-days")


def windows(tracks, out):
    import heading
    with open(out, "w") as f:
        f.write("recording,station_day,whale,window,speed,error,bearing\n")
        for x in heading.read(tracks):
            for j, v in enumerate(x["v"]):
                for k in np.flatnonzero(np.isfinite(v[:, 0])):
                    f.write(f"{x['name'].split('/')[-1]},{x['day']},{j},{k},{v[k, 0]:.3f},{v[k, 1]:.3f},{v[k, 2]:.4f}\n")


def main():
    what, *paths = sys.argv[1:]
    if what == "windows":
        return windows(*paths)
    if what == "same":
        return same(*paths)
    everything = []
    for path in paths:
        parts = [Pairs(x) for x in load(path).values()]
        print(f"{path}: {sum(len(q.x['v']) for q in parts)} whales, {sum(len(q.u) for q in parts)} station-days, {sum(len(q.a) for q in parts)} pairs more than a day apart")
        if what == "lags":
            rows = near(parts, 10000 * len(everything))
            lags(rows)
            rhythm(rows)
            everything.append(rows)
        elif what == "careful":
            s, _, top = limit(parts, "M2", 1000, 2, 0.0)
            print(f"  M2 {s:+.4f}. Counted as {max(s, 0):.4f}, it excludes a tide from {top:.2f} up")
        elif what == "power":
            rng = np.random.default_rng(0)
            for s in (0, 0.03, 0.06, 0.09, 0.12, 0.17, 0.25):
                z = np.array([fit(parts, PERIOD["M2"], [planted(q, PERIOD["M2"], s, rng) for q in parts]) for _ in range(200)])
                print(f"  M2 planted {s:.2f}: mean {z.mean():+.3f}, 90% of draws {np.percentile(z, 5):+.3f} to {np.percentile(z, 95):+.3f}")
        else:
            for name in PERIOD:
                s, null, top = limit(parts, name)
                print(f"  {name} {PERIOD[name]:5.2f} h  {s:+.4f}, without a tide 0 with sd {null.std():.4f}, p {(null >= s).mean():.3f}. Excluded from {top:.2f} up")
    if len(everything) > 1:
        print("all files together")
        rhythm(np.concatenate(everything, 1))


if __name__ == "__main__":
    main()
