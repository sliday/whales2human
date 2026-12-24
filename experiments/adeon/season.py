"""First ADEON season, 2017-2018, recorded at 8 kHz. Do neighbours tell more than the course and depth the group already had?

    python3 season.py tracks.pkl [tracks.pkl ...]            score
    python3 season.py tracks.pkl [...] --decoy               the same with neighbours taken from other days

At 8 kHz a bearing is about half as precise again as at 16 kHz, so sideways speeds are fitted over 60 s instead of 30 s.
"Older" is everything heard at the site more than 4 minutes and up to 1.5 hours before the forecast, the whale itself included."""
import argparse

import numpy as np

import heading

heading.STEP = 60.0
import vertical                                                            # noqa: E402
from depth_checks import GAP, move, range_before                           # noqa: E402
from earlier import BEFORE, partial, velocity                              # noqa: E402
from formation import DEPTH, course, pair_minutes, random_courses, score   # noqa: E402
from heading import axis, evidence, line, pair_windows                     # noqa: E402
from strict import swap, windows                                           # noqa: E402

PAST, NEXT = 4, 2                                                          # minutes


def rows(files, decoy=None):
    """day | recording, own last minute, own mean, older course, next two minutes, neighbours' velocity (2), axis of B (2).
    The last four minutes and the next two are smoothed apart, with the range from clicks before the forecast (strict.windows)."""
    known = [[evidence(v) for v in f["v"]] for f in files]
    out = []
    for n, f in enumerate(files):
        old = [e for g, w in zip(files, known) if g["station"] == f["station"] and 0 < f["hour"] - g["hour"] <= BEFORE for e in w]
        other = [g for g in files if g["station"] == f["station"] and abs(g["hour"] - f["hour"]) > 72 and len(g["v"]) > 1]
        near = f if decoy is None else other[decoy.integers(len(other))]
        count, depth = len(f["v"][0]), DEPTH[f["station"]]
        for k in range(2, count - NEXT + 1, 2):
            past = [windows(x, depth, count, 60 * k, False) for x in f["whales"]]
            theirs = past if decoy is None else [v[max(0, k - PAST):k] for v in near["v"]]
            seen = [evidence(v) for v in theirs]
            before = old + [evidence(v[:max(0, k - PAST)]) for v in f["v"]]
            if not any(e[2] >= 2 for e in before):
                continue
            for j, x in enumerate(f["whales"]):
                own = past[j][np.isfinite(past[j][:, 0])]
                now = [e for i, e in enumerate(seen) if decoy is not None or f["apart"][i, j]]
                if len(own) < 2 or not any(e[2] >= 2 for e in now):
                    continue
                after = windows(x, depth, count, 60 * k, True)[:, 0]
                if np.isfinite(after).any():
                    q = axis(own[-1, 2])
                    out.append((f["day"], n, own[-1, 0], own[:, 0].mean(), velocity(before) @ q, np.nanmean(after), *velocity(now), *q))
    return np.array([r[0] for r in out]), np.array([r[1:] for r in out], float).reshape(-1, 9)


def dives(files):
    """day | recording, 1, last rate, rate before, depth (3 terms), older depth, next rate, neighbours' depth.
    Ranges come from clicks before the forecast (depth_checks). Older depth: earlier recordings and this one up to 2 min before."""
    whole = [[np.nanmean(d) for w in f["minutes"] if np.isfinite(d := [m[1] for m in w]).any()] for f in files]
    out = []
    for n, f in enumerate(files):
        old = [d for g, w in zip(files, whole) if g["station"] == f["station"] and 0 < f["hour"] - g["hour"] <= BEFORE for d in w]
        lander = DEPTH[f["station"]]
        for t in np.arange(120, 60 * len(f["v"][0]) - 119, 60):
            far = [range_before(x, t, True) for x in f["whales"]]
            last = [move(x, lander, t - 60 - GAP, t - GAP, r) if r else (np.nan, np.nan) for x, r in zip(f["whales"], far)]
            here = [[move(x, lander, a, a + 60, r)[1] for a in np.arange(0, t - 179, 60)] for x, r in zip(f["whales"], far) if r]
            older = old + [np.nanmean(d) for d in here if np.isfinite(d).any()]
            for b, x in enumerate(f["whales"]):
                near = [last[a][1] for a in range(len(last)) if f["apart"][a, b] and np.isfinite(last[a][0])]
                if not near or not older or not far[b] or not np.isfinite(last[b][0]):
                    continue
                before, after = move(x, lander, t - 120 - GAP, t - 60 - GAP, far[b]), move(x, lander, t + GAP, t + 120, far[b])
                if np.isfinite([before[0], after[0]]).all():
                    d = last[b][1]
                    out.append((f["day"], n, 1, last[b][0], before[0], d / 500, min(d, 300) / 300, (d / 500) ** 2,
                                (np.mean(older) - d) / 500, after[0], np.mean(near) / 500))
    return np.array([r[0] for r in out]), np.array([r[1:] for r in out], float).reshape(-1, 10)


def without_top(day, x, y, q):
    top = max(sorted(set(day)), key=lambda d: (day == d).sum())
    m = day != top
    partial(f"  without {top}", day[m], x[m], y[m], q[m])
    for s in sorted({d[:3] for d in day}):
        m = np.char.startswith(day, s)
        if m.sum() > 20:
            partial(f"  {s}", day[m], x[m], y[m], q[m])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    p.add_argument("--decoy", action="store_true")
    a = p.parse_args()
    files = vertical.load(a.tracks)
    v = np.concatenate([x for f in files for x in f["v"]])
    print(f"{len(files)} recordings, {sum(len(f['v']) for f in files)} trains, {np.isfinite(v[:, 0]).sum()} minutes with a speed, "
          f"{sum(np.triu(f['apart']).sum() for f in files)} pairs")

    print("A neighbours' course in the last 4 min against the next 2 min, given own movement and the older course: partial r")
    day, z = rows(files, np.random.default_rng(1) if a.decoy else None)
    clip = lambda v: np.clip(v, -2.5, 2.5)
    x, y, q = clip(z[:, 1:4]), clip(z[:, 4]), clip((z[:, 5:7] * z[:, 7:9]).sum(1))
    partial("neighbours, given older", day, x, y, q)
    if a.decoy:
        return
    swap(day, z[:, 0].astype(int), x, y, q, lambda new: clip((z[new, 5:7] * z[:, 7:9]).sum(1)))
    without_top(day, x, y, q)
    partial("neighbours, own only", day, x[:, :2], y, q)
    partial("older, given neighbours", day, np.c_[x[:, :2], q], y, x[:, 2])
    e = [(y - v @ np.linalg.lstsq(v, y, rcond=None)[0]) ** 2 for v in (x[:, :2], x, np.c_[x, q])]
    print(f"  share of variance left: own {e[0].sum() / (y ** 2).sum():.3f}, and older {e[1].sum() / (y ** 2).sum():.3f}, "
          f"and neighbours {e[2].sum() / (y ** 2).sum():.3f}")

    print("B neighbours' relative depth in the last minute against the next 2 min of vertical movement, given own dive and older depth")
    day, z = dives(files)
    x, y, deep = z[:, 1:8], z[:, 8], z[:, 9] - z[:, 4]
    partial("neighbours, given older", day, x, y, deep)
    swap(day, z[:, 0].astype(int), x, y, deep, lambda new: z[new, 9] - z[:, 4])
    without_top(day, x, y, deep)
    partial("neighbours, own only", day, x[:, :6], y, deep)
    partial("older, given neighbours", day, np.c_[x[:, :6], deep], y, x[:, 6])

    print("C earlier findings again")
    day, q = pair_windows(files)
    line("common velocity", day, q[:, 2] * q[:, 0] * q[:, 1], q[:, 2] * q[:, 0] ** 2)
    m = q[:, 0] < -0.5
    line("  opposite sides, product", day[m], (q[:, 2] * q[:, 1])[m], q[m, 2])
    scale = vertical.standard(files)
    day, q = vertical.together(files, scale)
    line("depth, same minute", day, q[:, 0], np.ones(len(q)))
    more = [f for f in files if len(f["v"]) > 1]
    r = pair_minutes(more)
    day, u = np.array([more[int(i)]["day"] for i in r[:, 0]]), np.array([course(f["v"]) for f in more])
    n, w = score(r, u)
    line("side by side", day, n, w)
    rng = np.random.default_rng(0)
    null = [(lambda s: s[0].sum() / s[1].sum())(score(r, random_courses(more, rng))) for _ in range(500)]
    print(f"  random courses {np.mean(null):+.3f} sd {np.std(null):.3f}, one-sided p {(1 + (np.array(null) <= n.sum() / w.sum()).sum()) / 501:.4f}")


if __name__ == "__main__":
    main()
