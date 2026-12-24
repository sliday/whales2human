"""Attempts to break the first-season result of season.py. All of this was written after its score.

    python3 season_checks.py tracks.pkl [tracks.pkl ...] [--draws 100] [--table recordings.csv]

1  Is the present of the neighbours worth more than the past of the group? "Pooled" is one course from the older whales AND the present
   neighbours, each whale counted once. If the group simply keeps its course, the neighbours say nothing beyond the pooled course.
2  What would test A give if whales ignored each other? Simulated speeds at the real bearings, times and errors, with one course per
   station-day, or a course that drifts away within hours.
3  Shared course and shared depth by day, site, side and hours apart, and for whales at least 15 degrees apart."""
import argparse
import contextlib
import io

import numpy as np

import season
from depth_checks import DEPTH
from earlier import BEFORE, partial, velocity, widely
from heading import axis, between_files, boot, evidence, line, pair_windows
from season import NEXT, PAST, vertical
from strict import swap, windows


def table(files, speeds=None):
    """day | recording, second | own last, own mean, older course, pooled course, neighbours, next | neighbours' velocity (2), axis (2).
    With speeds, plain slices of them."""
    v = speeds or [f["v"] for f in files]
    known, out = [[evidence(x) for x in w] for w in v], []
    for n, f in enumerate(files):
        old = [e for g, w in zip(files, known) if g["station"] == f["station"] and 0 < f["hour"] - g["hour"] <= BEFORE for e in w]
        count, depth = len(f["v"][0]), DEPTH[f["station"]]
        for k in range(2, count - NEXT + 1, 2):
            a = max(0, k - PAST)
            past = [x[a:k] for x in v[n]] if speeds else [windows(x, depth, count, 60 * k, False)[a:k] for x in f["whales"]]
            seen, before = [evidence(x) for x in past], old + [evidence(x[:a]) for x in v[n]]
            if not any(e[2] >= 2 for e in before):
                continue
            for j, x in enumerate(f["whales"]):
                own = past[j][np.isfinite(past[j][:, 0])]
                now = [e for i, e in enumerate(seen) if f["apart"][i, j]]
                if len(own) < 2 or not any(e[2] >= 2 for e in now):
                    continue
                after = (v[n][j][k:k + NEXT] if speeds else windows(x, depth, count, 60 * k, True))[:, 0]
                if np.isfinite(after).any():
                    q = axis(own[-1, 2])
                    out.append((f["day"], n, 60 * k, own[-1, 0], own[:, 0].mean(), velocity(before) @ q, velocity(before + now) @ q,
                                velocity(now) @ q, np.nanmean(after), *velocity(now), *q))
    z = np.array([r[3:] for r in out], float)
    return np.array([r[0] for r in out]), np.array([r[1:3] for r in out], int), np.clip(z[:, :6], -2.5, 2.5), z[:, 6:]


def scores(z):
    """partial r of the neighbours with the next movement: beyond the pooled course, beyond the older course, beyond own movement"""
    out = []
    for c in ([0, 1, 3], [0, 1, 2], [0, 1]):
        b = np.linalg.qr(z[:, c])[0]
        e, r = (q - b @ (b.T @ q) for q in (z[:, 5], z[:, 4]))
        out.append((e @ r) / np.sqrt((e @ e) * (r @ r)))
    return np.array(out)


def passes(day, where, z, side):
    """Does test A of the plan pass? Interval above 0, and p < 0.05 against neighbours of the same day."""
    x, y, q = z[:, [0, 1, 2]], z[:, 5], z[:, 4]
    a, b = (v - x @ np.linalg.lstsq(x, v, rcond=None)[0] for v in (y, q))
    above = boot(day, a * b, np.full(len(a), a.std() * b.std()), reps=400)[1][0] > 0
    with contextlib.redirect_stdout(io.StringIO()):
        real, null = swap(day, where[:, 0], x, y, q, lambda new: np.clip((side[new, :2] * side[:, 2:]).sum(1), -2.5, 2.5), reps=200)
    return above, (1 + (null >= real).sum()) / (len(null) + 1) < 0.05


def simulate(files, rng, group, hours=None, own=0.3, wander=1.0, memory=1.5):
    """Whales that ignore each other: course of the group + a constant of their own + wandering (memory in minutes) + measurement error.
    Wandering was set so that speeds and the link between a whale's last and next minutes come out as in the 2017-2018 data."""
    course, last, out = {}, {}, [None] * len(files)
    for n in np.argsort([f["hour"] for f in files]):
        f = files[n]
        d = f["day"]
        keep = 0.0 if d not in course else 1.0 if hours is None else np.exp(-(f["hour"] - last[d]) / hours)
        course[d] = keep * course.get(d, np.zeros(2)) + np.sqrt(1 - keep ** 2) * rng.normal(0, group, 2)
        last[d], new = f["hour"], []
        for v in f["v"]:
            v, b, w = v.copy(), np.exp(-1 / memory), rng.normal(0, wander, (len(v), 2))
            for t in range(1, len(v)):
                w[t] = b * w[t - 1] + np.sqrt(1 - b * b) * w[t]
            g = np.isfinite(v[:, 0])
            v[g, 0] = (axis(v[g, 2]) * (course[d] + rng.normal(0, own, 2) + w[g])).sum(1) + rng.normal(0, 1, g.sum()) * v[g, 1]
            new.append(v)
        out[n] = new
    return out


def split(label, day, num, den):
    line(label, day, num, den)
    u, i = np.unique(day, return_inverse=True)
    weight = np.bincount(i, den)
    order = u[np.argsort(-weight)]
    print(f"    {(np.bincount(i, num) > 0).sum()} of {len(u)} station-days above 0, heaviest {order[0]} {weight.max() / weight.sum():.0%}")
    for m, name in ((day != order[0], "without the heaviest day"), (~np.isin(day, order[:2]), "without the two heaviest")):
        line("  " + name, day[m], num[m], den[m])
    for s in sorted({d[:3] for d in day}):
        m = np.char.startswith(day, s)
        line("  " + s, day[m], num[m], den[m])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    p.add_argument("--draws", type=int, default=100)
    p.add_argument("--table")
    a = p.parse_args()
    files = vertical.load(a.tracks)

    print("1 neighbours' present movement: partial r with the next two minutes")
    day, where, z, _ = table(files)
    partial("beyond the pooled course", day, z[:, [0, 1, 3]], z[:, 5], z[:, 4])
    partial("beyond the older course", day, z[:, [0, 1, 2]], z[:, 5], z[:, 4])
    partial("beyond own movement", day, z[:, [0, 1]], z[:, 5], z[:, 4])
    cday, q = pair_windows(files)
    num, den = q[:, 2] * q[:, 0] * q[:, 1], q[:, 2] * q[:, 0] ** 2
    if a.draws:
        group, rng = np.sqrt(num.sum() / den.sum()), np.random.default_rng(0)
        print(f"2 whales that ignore each other, group speed {group:.2f} m/s per axis, {a.draws} draws: mean (sd) of the same three numbers,"
              " then how often test A meets its first, its second and both conditions")
        for name, hours in (("one course a day", None), ("drifts in 3 h", 3.0), ("drifts in 1 h", 1.0), ("drifts in 20 min", 1 / 3)):
            r, ok = [], []
            for _ in range(a.draws):
                t = table(files, simulate(files, rng, group, hours))
                r.append(scores(t[2]))
                ok.append(passes(*t))
            ok = np.array(ok)
            print(f"  {name:18s}", "  ".join(f"{m:+.3f} ({s:.3f})" for m, s in zip(np.mean(r, 0), np.std(r, 0))),
                  f"  {ok[:, 0].mean():.0%}, {ok[:, 1].mean():.0%}, {ok.all(1).mean():.0%}", flush=True)

    print("3 shared course")
    split("common velocity", cday, num, den)
    for name, m in (("same side", q[:, 0] > 0.5), ("across", abs(q[:, 0]) <= 0.5), ("opposite sides", q[:, 0] < -0.5)):
        line("  product, " + name, cday[m], (q[:, 2] * q[:, 1])[m], q[m, 2])
    bday, b = between_files(files)
    for lo, hi in ((0, 1.5), (1.5, 4), (4, 12), (12, 24), (24, 48)):
        m = (b[:, 0] >= lo) & (b[:, 0] < hi)
        line(f"  {lo}-{hi} h apart", bday[m], b[m, 1], b[m, 2])
    print("  shared depth")
    scale = vertical.standard(files)
    dday, d = vertical.together(files, scale)
    split("depth, same minute", dday, d[:, 0], np.ones(len(d)))
    level = vertical.without_range(files)
    lday, r = vertical.together(level, vertical.standard(level))
    line("  range removed", lday, r[:, 0], np.ones(len(r)))
    bday, b = vertical.apart_in_time(files, scale)
    for lo, hi in ((0, 1), (1, 2), (2, 4), (4, 12)):
        m = (b[:, 0] >= lo) & (b[:, 0] < hi)
        line(f"  {lo}-{hi} h apart", bday[m], b[m, 1], np.ones(m.sum()))
    if a.table:
        count = np.bincount(season.dives(files)[1][:, 0].astype(int), minlength=len(files))
        with open(a.table, "w") as f:
            f.write("recording,station_day,trains,pair_windows,weight,weighted_product,depth_pair_minutes,depth_product_sum,course_forecasts,depth_forecasts\n")
            for n, g in enumerate(files):
                x, y, m = pair_windows([g])[1], vertical.together([g], scale)[1], (where[:, 0] == n).sum()
                if len(x) + len(y) + m + count[n]:
                    f.write(f"{g['name'].split('/')[-1]},{g['day']},{len(g['v'])},{len(x)},{(x[:, 2] * x[:, 0] ** 2).sum():.3f},"
                            f"{(x[:, 2] * x[:, 0] * x[:, 1]).sum():.3f},{len(y)},{y[:, 0].sum():.4f},{m},{count[n]}\n")

    print("  whales at least 15 degrees apart")
    widely(files, 15)
    day, where, z, _ = table(files)
    partial("beyond own movement", day, z[:, [0, 1]], z[:, 5], z[:, 4])
    partial("beyond the pooled course", day, z[:, [0, 1, 3]], z[:, 5], z[:, 4])
    cday, q = pair_windows(files)
    line("common velocity", cday, q[:, 2] * q[:, 0] * q[:, 1], q[:, 2] * q[:, 0] ** 2)
    dday, d = vertical.together(files, scale)
    line("depth, same minute", dday, d[:, 0], np.ones(len(d)))


if __name__ == "__main__":
    main()
