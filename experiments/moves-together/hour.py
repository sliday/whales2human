"""Course, depth, vertical speed and click pace with one yardstick. No vote, all recordings had been scored for these questions before.

    python3 hour.py make whales.csv tracks.pkl [...]             one row per whale and recording, from the tracks of ../adeon/scan.py
    python3 hour.py score whales.csv [--other] [--speed 2]       everything below, from that table alone

Each whale of a recording with company gives one value per measure. Its partner is a whale of the same recording, of another recording of the same
site 0.2 to 1.5 hours away, 1.5 to 6 hours away or three days away or more, always 15 degrees apart or more as seen from the recorder.
With --other a partner counts only if it is too far away to be the same whale: further than one could swim at 2 m/s between the two recordings, and
in the same recording at least as far as that for 20 minutes (2.4 km).
What range from the recorder explains at a site (a parabola in its logarithm) is taken out first, for vertical speed also a cubic in depth."""
import argparse
import csv

import numpy as np

from moves import APART, bearing, boot, load

MEASURES = ("course", "depth", "vertical speed", "pace")
TIMES = {"same recording": None, "0.2 to 1.5 hours": (.2, 1.5), "1.5 to 6 hours": (1.5, 6), "three days or more": (72, 1e9)}
LESS = "same recording less 0.2 to 1.5 hours"


def pace(t):
    g = np.diff(np.sort(t))
    s = [b for a, b in zip(g[:-1], g[1:]) if .35 < b < 1.6 and .35 < a < 1.6 and abs(b - a) < .2 * b]
    return np.log(np.median(s)) if len(s) >= 40 else np.nan


def make(files, path):
    out = []
    for f in files:
        for i, x in enumerate(f["whales"]):
            v, m = f["v"][i], np.array(f["minutes"][i])
            seen, up, deep = np.isfinite(v[:, 0]), m[np.isfinite(m[:, 0]), 0], m[np.isfinite(m[:, 1]), 1]
            out.append([f["name"].split("/")[-1], f["station"], f["day"], f["hour"], i, len(f["whales"]), bearing(x), np.median(v[seen, 3]) if seen.any() else x["far"], max(x["far"], 100),
                        v[seen, 0].mean() if seen.sum() >= 2 else np.nan, deep.mean() if len(deep) >= 2 else np.nan, up.mean() if len(up) >= 2 else np.nan, pace(x["t"]),
                        " ".join(str(j) for j in range(len(f["whales"])) if j != i and not f["apart"][i, j])])
    y = np.array([r[9:13] for r in out], float)
    far, site = np.log([r[8] for r in out]), np.array([r[1] for r in out])
    for s in np.unique(site):
        for k in range(1, 4):                                              # depth first: vertical speed needs it free of range
            g = (site == s) & np.isfinite(y[:, k]) & (np.isfinite(y[:, 1]) | (k != 2))
            if g.sum() < 20:
                y[site == s, k] = np.nan
                continue
            x = [far[g] ** p for p in range(3)] + ([y[g, 1] ** p for p in range(1, 4)] if k == 2 else [])
            x = np.array(x).T
            e = y[g, k] - x @ np.linalg.lstsq(x, y[g, k], rcond=None)[0]
            y[(site == s) & ~g, k] = np.nan
            y[g, k] = e / e.std()
        g = site == s                                                      # sideways speed keeps its zero, both directions are alike
        y[g, 0] = y[g, 0] / np.sqrt(np.nanmean(y[g, 0] ** 2)) if np.isfinite(y[g, 0]).sum() >= 20 else np.nan
    with open(path, "w", newline="") as h:
        w = csv.writer(h)
        w.writerow("recording station station_day hour whale whales bearing range course depth vertical_speed pace not_with".split())
        for r, z in zip(out, y):
            w.writerow([*r[:3], f"{r[3]:.4f}", r[4], r[5], f"{r[6]:.2f}", f"{r[7]:.0f}", *("" if np.isnan(q) else f"{q:.4f}" for q in z), r[13]])


def rows(path, other=False, speed=2.0):
    w = [r for r in csv.DictReader(open(path)) if int(r["whales"]) > 1]
    y = np.array([[float(r[k] or "nan") for k in ("course", "depth", "vertical_speed", "pace")] for r in w])
    hour, bear, far = (np.array([float(r[k]) for r in w]) for k in ("hour", "bearing", "range"))
    site, file, whale = np.array([r["station"] for r in w]), np.array([r["recording"] for r in w]), np.array([int(r["whale"]) for r in w])
    a = np.radians(bear)
    at = np.stack([far * np.cos(a), far * np.sin(a)], 1)
    out = []
    for n, x in enumerate(w):
        gap, turn = abs(hour - hour[n]), abs((bear - bear[n] + 180) % 360 - 180)
        ok = (site == site[n]) & (turn >= APART)
        if other:
            ok &= np.hypot(*(at - at[n]).T) >= speed * 3600 * np.maximum(gap, 1 / 3)
        for label, h in TIMES.items():
            k = ok & (file == file[n]) & ~np.isin(whale, [int(q) for q in x["not_with"].split()]) if h is None else ok & (gap >= h[0]) & (gap <= h[1])
            for q, name in enumerate(MEASURES):
                z = y[n, q] * y[k, q]
                c = np.cos(a[k] - a[n]) if q == 0 else np.ones(k.sum())
                g = np.isfinite(z)
                if g.any():                                                # every whale counts once, however many partners it has
                    out.append((x["station_day"], label, name, (z * c)[g].mean(), (c * c)[g].mean(), n))
    return out


def table(R):
    day, label, name, num, den, n = (np.array(x) for x in zip(*R))
    out = []
    for m in MEASURES:
        both = set(day[(name == m) & (label == "same recording")]) & set(day[(name == m) & (label == "0.2 to 1.5 hours")])
        per = {}
        for t in TIMES:
            g = (name == m) & (label == t)
            i = np.unique(day[g], return_inverse=True)[1]
            w = 1 / np.sqrt(np.bincount(i)[i])
            if not g.any():
                continue
            e, lo, hi, days = boot(day[g], w * num[g], w * den[g])
            out.append((m, t, e, lo, hi, int(g.sum()), days))
            if t in ("same recording", "0.2 to 1.5 hours"):
                g &= np.isin(day, list(both))
                i = np.unique(day[g], return_inverse=True)[1]
                per[t] = np.unique(day[g]), np.bincount(i, num[g]) / np.bincount(i, den[g]), np.sqrt(np.bincount(i)), np.bincount(i, den[g]) / np.bincount(i)
        d, p, w, c = per["same recording"]
        q = per["0.2 to 1.5 hours"][1]
        w = w * np.minimum(c, per["0.2 to 1.5 hours"][3])
        e, lo, hi, days = boot(d, w * (p - q), w)
        out.append((m, LESS, e, lo, hi, 0, days))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("do", choices=("make", "score"))
    p.add_argument("table")
    p.add_argument("tracks", nargs="*")
    p.add_argument("--other", action="store_true")
    p.add_argument("--speed", type=float, default=2.0)
    a = p.parse_args()
    if a.do == "make":
        make(load(a.tracks), a.table)
        return
    for m, t, e, lo, hi, n, days in table(rows(a.table, a.other, a.speed)):
        print(f"{m:15s} {t:38s} {e:+.3f} ({lo:+.3f} to {hi:+.3f})  {n or ''} {'whales, ' if n else ''}{days} station-days")


if __name__ == "__main__":
    main()
