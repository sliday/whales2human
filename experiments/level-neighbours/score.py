"""T-2621. Read corrected ADEON CSVs as Git blobs. See plan.md."""
import csv
import hashlib
import subprocess
from datetime import date
from pathlib import Path

import numpy as np

REV = "2ec011d6a8edaaabfddfa76cfdc89824bb96d2ed"
HERE = Path(__file__).resolve().parent
MEASURES = ("station_day", "depth_m", "last_rate", "rate_before", "neighbours_depth_m")


def table(name):
    path = f"experiments/adeon/corrected/{name}.csv"
    raw = subprocess.check_output(["git", "show", REV + ":" + path])
    line = hashlib.sha256(raw).hexdigest() + "  " + name + ".csv"
    if line not in (HERE / "plan.md").read_text(encoding="utf-8").splitlines():
        raise ValueError(f"unexpected input for {name}")
    for r in csv.DictReader(raw.decode("ascii").splitlines()):
        r["recording"] = r["recording"].removesuffix(".flac")
        yield r


def key(r):
    return r["recording"], r["second"], r["whale"]


def match(r):
    return key(r)[:2] + tuple(r[k] for k in MEASURES)


def data():
    ranges = {key(r): r for r in table("strict")}
    echo = {match(r) for r in table("echo-strict")}
    rows = []
    for r in table("vertical-forecasts"):
        q = ranges.pop(key(r))
        assert match(q) == match(r)
        if r["station_day"].startswith("ble") and r["earlier_depth_m"]:
            rows.append(dict(r, near=q["neighbours_range_km"], own=q["range_km"],
                             echo=match(r) in echo))
    assert not ranges and len(rows) == 606
    return rows


def features(rows):
    def col(name):
        return np.array([float(r[name]) for r in rows])

    days = np.array([date.fromisoformat(r["station_day"][3:]).toordinal() for r in rows])
    d, a, old = col("depth_m"), col("neighbours_depth_m"), col("earlier_depth_m")
    last, prev, speed = col("last_rate"), col("rate_before"), col("neighbours_rate")
    own, near = col("own"), col("near")
    level = abs(speed) <= 0.2
    disagree = (a - d) * (old - d) < 0
    step = np.sign(a - d) * 0.10
    x = np.c_[last, prev, last**2, d, d**2, old, own, own**2, col("second")]
    full = np.c_[x, a, speed, level, near, near**2]
    return days, x, full, step, disagree & level, disagree & ~level


def predict(days, x, y):
    out = np.empty(len(y))
    for day in np.unique(days):
        test, train = days == day, abs(days - day) >= 2
        scale = x[train].std(axis=0)
        z = (x - x[train].mean(axis=0)) / np.where(scale == 0, 1, scale)
        u, v = z[train], y[train]
        slope = np.linalg.solve(u.T @ u + 0.05 * len(u) * np.eye(u.shape[1]), u.T @ (v - v.mean()))
        out[test] = v.mean() + z[test] @ slope
    return out


def daily(days, values, mask):
    return {int(d): values[mask & (days == d)].mean(axis=0) for d in np.unique(days[mask])}


def average(days, values, mask):
    return np.mean(list(daily(days, values, mask).values()), axis=0)


def gains(y, f, step):
    return (y - f)**2 - (y - f - step)**2


def score(rows):
    days, x, full, step, main, moving = features(rows)
    y = np.array([float(r["next_rate"]) for r in rows])
    f0, f1 = predict(days, x, y), predict(days, full, y)
    delta = gains(y, f1, step)
    primary = daily(days, delta, main)
    control = daily(days, delta, moving)
    assert (main.sum(), moving.sum(), len(primary), len(control)) == (65, 88, 11, 11)

    # Held and adjacent outcomes cannot change a held prediction.
    d = min(primary)
    altered = y + 1.0 * (abs(days - d) <= 1)
    np.testing.assert_array_equal(f1[days == d], predict(days, full, altered)[days == d])
    by_day = np.array(list(primary.values()))
    draws = np.random.default_rng(64).choice(by_day, (20000, len(primary))).mean(axis=1)
    interval = np.quantile(draws, [0.025, 0.975])
    print("Date      level n   gain   moving n   gain    level gain without date (refit)")
    omitted = []
    for day in np.unique(days):
        keep = days != day
        fit = predict(days[keep], full[keep], y[keep])
        omitted.append(average(days[keep], gains(y[keep], fit, step[keep]), main[keep]))
        print(date.fromordinal(int(day)), f"{sum(main & ~keep):5} {primary.get(day, np.nan):+.6f}",
              f"{sum(moving & ~keep):6} {control.get(day, np.nan):+.6f} {omitted[-1]:+.6f}")
    levels = np.array([(y - f)**2 for f in (f0, f1, f1 + step, f1 - step)]).T
    err = average(days, levels, main)
    print("Level MSE F0 F1 step opposite", *(f"{q:.7f}" for q in err))
    print(f"Gain {by_day.mean():+.7f} 95% [{interval[0]:+.7f}, {interval[1]:+.7f}]")
    common = sorted(primary.keys() & control.keys())
    paired = np.mean([primary[d] - control[d] for d in common])
    print(f"Moving gain {np.mean(list(control.values())):+.7f}, level minus moving on {len(common)} dates {paired:+.7f}")
    last, prev = x[:, 0], x[:, 1]
    lead = np.c_[last - prev, y - last] * np.sign(step[:, None])
    print("Mean change toward A before / after", *(f"{q:+.7f}" for q in average(days, lead, main)))
    # A summary might average several tracks. Check for a matching different row.
    seen = {(key(r)[:2], r["depth_m"], r["last_rate"]) for r in rows}
    peer = [(key(r)[:2], r["neighbours_depth_m"], r["neighbours_rate"]) in seen for r in rows]
    checks = []
    for label, mask in (("Not underway", step * last <= 0),
                        ("Echo match", [r["echo"] for r in rows]), ("Peer match", peer)):
        use = main & mask
        checks.append(average(days, delta, use))
        print(f"{label}: {use.sum()} rows, {len(set(days[use]))} dates, gain {checks[-1]:+.7f}")
    plant = average(days, gains(y + step, f1, step), main)
    assert np.isclose(plant, by_day.mean() + 0.02)
    print(f"Planted gain {plant:+.7f}")
    print("file second B depth A old last prev next F0 F1 adjusted gain echo peer")
    for i in np.flatnonzero(main):
        r = rows[i]
        print(*key(r), r["depth_m"], r["neighbours_depth_m"], r["earlier_depth_m"],
              last[i], prev[i], y[i], *(f"{q:.7f}" for q in (f0[i], f1[i], f1[i]+step[i], delta[i])),
              int(r["echo"]), int(peer[i]))
    keep = interval[0] > 0 and err[2] < err[0] and min(omitted + checks) > 0 and paired > 0
    print("Keep as exploratory lead" if keep else "Retire this step")

    # Post-score challenges. Keep original predictions and eligibility fixed.
    for label, use in (("Level", main), ("Moving", moving)):
        print(f"{label} row weighting {delta[use].mean():+.7f}, improved {(delta[use] > 0).sum()}/{use.sum()}")
    late = moving & (days != min(control))
    print(f"Moving without March 17, fixed fits {average(days, delta, late):+.7f}")
    older = {key(r): full[i, 9] for i, r in enumerate(rows)}
    lag = np.array([older.get((f, str(int(t)-60), b), np.nan) for f, t, b in map(key, rows)])
    stale = np.sign(lag - x[:, 3]) * 0.1
    for label, mask in (("Level", main), ("Moving", moving)):
        use = mask & np.isfinite(lag)
        old = gains(y, f1, stale)
        print(f"{label}, prior minute available {use.sum()} rows, {len(set(days[use]))} dates, "
              f"step differs {(stale[use] != step[use]).sum()}, "
              f"current {average(days, delta, use):+.7f}, stale {average(days, old, use):+.7f}")


if __name__ == "__main__":
    score(data())
