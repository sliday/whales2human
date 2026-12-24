"""The two-minute forecast of heading.py again, with nothing from the future in it.

    python3 strict.py tracks.pkl [tracks.pkl ...] [--table recordings.csv]

heading.py smooths a bearing over 15 clicks and takes the range from 60 s on both sides of a window, so its inputs reach a few seconds
(bearing) and up to a minute (range) past the forecast time. Here bearings are smoothed separately before and after the forecast time and
the range comes from earlier clicks only. The swap gives each recording the neighbours of another recording of the same station-day."""
import argparse

import numpy as np

from earlier import BEFORE, partial, velocity
from heading import FULL, OWN, STEP, axis, evidence, line, pair_windows, read
from heading import forecasts as published
from lander import DEPTH, runmed


def windows(x, depth, count, t0, after):
    """sideways speed, error, bearing and range per window, in the four minutes before t0 or the two minutes after it"""
    t = x["t"]
    side = t >= t0 if after else t < t0
    good, known = side & x["paired"], t < t0 - 4
    v = np.full((count, 4), np.nan)
    if good.sum() < 8:
        return v
    a = np.interp(t, t[good], runmed(np.unwrap(np.radians(x["raw_az"][good])), 15))
    h = np.sqrt(np.maximum(x["r"] ** 2 - (depth - x["dep"]) ** 2, 0))
    now, back, ahead = int(round(t0 / STEP)), round(240 / STEP), round(120 / STEP)
    for k in range(now, min(count, now + ahead)) if after else range(max(0, now - back), now):
        m = side & (t >= k * STEP) & (t < (k + 1) * STEP)
        near = known & (t > t0 - 120) if after else known & (t > k * STEP - 60) & (t < (k + 1) * STEP + 60)
        if m.sum() < 12 or np.ptp(t[m]) <= 0.7 * STEP or near.sum() < 8 or not 250 < np.median(h[near]) < 3500:
            continue
        s, y, g, r = t[m] - t[m].mean(), a[m], np.ones(m.sum(), bool), np.median(h[near])
        for _ in range(3):
            p = np.polyfit(s[g], y[g], 1)
            e = y - np.polyval(p, s)
            sd = 1.48 * np.median(abs(e[g])) + 1e-6
            g = abs(e) < 3 * sd
            if g.sum() < 8:
                break
        if g.sum() >= 8 and abs(p[0] * r) <= 3.5:
            v[k] = p[0] * r, sd / np.sqrt(((s[g] - s[g].mean()) ** 2).sum()) * r, p[1], r
    return v


def forecasts(files):
    """day, recording, neighbours' velocity (2), B's axis (2), own last, own mean, older course, next 2 min"""
    known = [[evidence(v) for v in f["v"]] for f in files]
    out = []
    for n, f in enumerate(files):
        old = [e for g, w in zip(files, known) if g["station"] == f["station"] and 0 < f["hour"] - g["hour"] <= BEFORE for e in w]
        old = velocity(old) if any(e[2] >= 2 for e in old) else np.full(2, np.nan)
        count = len(f["v"][0]) if f["v"] else 0
        for k in range(4, count - 3, 4):
            past = [windows(x, DEPTH[f["station"]], count, k * STEP, False) for x in f["whales"]]
            seen = [evidence(v) for v in past]
            for j, x in enumerate(f["whales"]):
                own = past[j][np.isfinite(past[j][:, 0])]
                near = [seen[i] for i in range(len(seen)) if f["apart"][i, j]]
                if len(own) < 2 or not any(e[2] >= 2 for e in near):
                    continue
                nxt = windows(x, DEPTH[f["station"]], count, k * STEP, True)[:, 0]
                if np.isfinite(nxt).sum() >= 2:
                    q = axis(own[-1, 2])
                    out.append((f["day"], n, *velocity(near), *q, own[-1, 0], own[:, 0].mean(), old @ q, np.nanmean(nxt)))
    return np.array([r[0] for r in out]), np.array([r[1:] for r in out], float).reshape(-1, 9)


def swap(day, rec, x, y, q, take, reps=2000, seed=0):
    """Partial correlation of q with y given x, and its values when each recording gets the neighbours of another recording of its
    station-day. take(new) turns the rows whose neighbours are borrowed into the new q."""
    rng = np.random.default_rng(seed)
    ok = np.array([len(set(rec[day == d])) > 1 for d in day])
    rows = {r: np.flatnonzero(ok & (rec == r)) for r in set(rec[ok])}
    days = [sorted(set(rec[ok & (day == d)])) for d in sorted(set(day[ok]))]
    base = np.linalg.qr(x[ok])[0]
    e = y[ok] - base @ (base.T @ y[ok])

    def r(q):
        q = q[ok] - base @ (base.T @ q[ok])
        return (e * q).sum() / np.sqrt((e ** 2).sum() * (q ** 2).sum())
    real, null = r(q), []
    for _ in range(reps):
        new = np.arange(len(day))
        for recs in days:
            order, step = rng.permutation(recs), rng.integers(1, len(recs))
            for a, b in zip(order, np.roll(order, step)):
                new[rows[a]] = rows[b][(np.arange(len(rows[a])) + rng.integers(len(rows[b]))) % len(rows[b])]
        null.append(r(take(new)))
    null = np.array(null)
    print(f"  {'other recordings, same day':26s} {real:+.4f} real, {null.mean():+.4f} swapped, sd {null.std():.4f}, "
          f"one-sided p {(1 + (null >= real).sum()) / (reps + 1):.4f}, {ok.sum()} rows, {len(days)} station-days")
    return real, null


def table(files, rec, e0, e1, out):
    """One row per recording with the sums behind the shared velocity and both versions of the forecast."""
    with open(out, "w") as f:
        f.write("recording,station_day,whales,pair_windows,weight,weighted_product,forecasts,error_own,error_neighbours,"
                "strict_forecasts,strict_error_own,strict_error_neighbours\n")
        for n, g in enumerate(files):
            z, x, m = pair_windows([g])[1], published([g])[1], rec == n
            if not len(z) + len(x) + m.sum():
                continue
            a, b = ((x[:, 3] - v) ** 2 for v in (x[:, 1:3] @ np.array(OWN), x[:, :3] @ np.array(FULL)))
            f.write(f"{g['name'].split('/')[-1]},{g['day']},{len(g['v'])},{len(z)},{(z[:, 2] * z[:, 0] ** 2).sum():.3f},"
                    f"{(z[:, 2] * z[:, 0] * z[:, 1]).sum():.3f},{len(x)},{a.sum():.4f},{b.sum():.4f},"
                    f"{m.sum()},{e0[m].sum():.4f},{e1[m].sum():.4f}\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    p.add_argument("--table")
    a = p.parse_args()
    files = [f for path in a.tracks for f in read(path)]
    day, z = forecasts(files)
    clip = lambda v: np.clip(v, -2.5, 2.5)
    q, own, old, y = clip((z[:, 1:3] * z[:, 3:5]).sum(1)), clip(z[:, 5:7]), clip(z[:, 7]), clip(z[:, 8])
    e0, e1 = (y - own @ np.array(OWN)) ** 2, (y - np.c_[q, own] @ np.array(FULL)) ** 2
    if a.table:
        table(files, z[:, 0], e0, e1, a.table)
    print("nothing from the future: frozen coefficients, then partial correlations")
    line("neighbours, gain", day, e0 - e1, e0)
    partial("neighbours", day, own, y, q)
    m = np.isfinite(old)
    partial("neighbours, given earlier", day[m], np.c_[own, old][m], y[m], q[m])
    swap(day, z[:, 0].astype(int), own, y, q, lambda new: clip((z[new, 1:3] * z[:, 3:5]).sum(1)))


if __name__ == "__main__":
    main()
