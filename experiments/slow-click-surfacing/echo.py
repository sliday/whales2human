"""echo.py TABLES CASES.csv OUT.csv: do the slow clicks carry the same echoes as the last hunting clicks before the stop?

One hydrophone hears a click, then its echoes from the surface and the bottom. Their delays depend on where the whale is.
Fetches the sound of each case of score.py whose first slow click came within 90 s of the stop.
"""
import csv
import datetime as dt
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter

sys.path.insert(0, str(Path(__file__).parent))
from detect import LOW, WIDE, FS, db, fetch, peaks
from score import chains, first_run, slow

STEP = 32  # samples: 2 ms
LAG = np.arange(-25, 325) * STEP / FS  # s after the click
USED = (LAG >= 0.03) & (LAG <= 0.6)
TOLERANCE = 0.02  # s


def stack(x, sos, times):
    """Mean level after a click over the background, 0-25 dB, clicks aligned at their peak; slow changes removed."""
    energy, floor, _ = peaks(x, sos, np.inf, 0)
    level = db(energy[::STEP] / floor[::STEP] + 1e-3)
    rows = []
    for t in times:
        j = round(t * FS / STEP)
        j += int(np.argmax(level[j - 5 : j + 6])) - 5
        rows.append(np.clip(level[j - 25 : j + 325], 0, 25))
    m = np.mean(rows, 0)
    return m - median_filter(m, 61)


def echoes(m, most):
    """Delays of the strongest peaks 30-600 ms after the click, at least 6 robust deviations high."""
    limit = max(6 * 1.4826 * np.median(abs(m[USED] - np.median(m[USED]))), 0.5)
    found = [j for j in np.flatnonzero(USED) if m[j] >= limit and m[j] == m[j - 8 : j + 9].max()]
    return [LAG[j] for j in sorted(found, key=lambda j: -m[j])[:most]]


def case(row):
    stop = dt.datetime.strptime(row["stop_utc"], "%Y-%m-%dT%H:%M:%SZ")
    date, second = stop.strftime("%Y%m%d"), stop.hour * 3600 + stop.minute * 60 + stop.second
    if second < 200 or second > 86000:
        return None  # too close to the edge of a day file
    tables = {}
    for k in "wl":
        hours = range((second - 150) // 3600, (second + 400) // 3600 + 1)
        tables[k] = np.concatenate([np.load(f"{sys.argv[1]}/{date}_{h:02d}.{k}.npy") for h in hours])
    p = tables["w"][(tables["w"][:, 0] > second - 150) & (tables["w"][:, 0] < second + 1.01)]
    last = p[max(chains(p), key=lambda c: p[c[-1], 0])]
    t, a = slow(tables["l"])
    found = first_run(t, a, last[-1, 0], second + 301)
    if found is None:  # added after scoring: the first slow click lies between the stop and the end of the chain found here
        found = first_run(t, a, second, second + 301)
    run = t[found]
    begin, end = second - 64, int(run[-1]) + 3
    x = fetch(date, begin, end)
    hunting = stack(x, WIDE, last[last[:, 0] >= second - 60, 0] - begin)
    return date, echoes(hunting, 3), echoes(stack(x, LOW, run - begin), 1)


if __name__ == "__main__":
    rows = [r for r in csv.DictReader(open(sys.argv[2])) if r["decision_s"] and float(r["first_s"]) <= 90]
    with ThreadPoolExecutor(6) as pool:
        found = list(pool.map(case, rows))
    with open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("stop_utc hunting_echoes_s slow_echo_s".split())
        for r, c in zip(rows, found):
            w.writerow([r["stop_utc"]] + (["", ""] if c is None else [" ".join(f"{v:.3f}" for v in e) for e in c[1:]]))
    use = [c for c in found if c and c[1] and c[2]]
    if len({c[0] for c in use}) < 2:  # added after scoring: chance needs a second date
        sys.exit(f"{len(rows)} cases within 90 s, {len(use)} with echoes in both sounds on {len({c[0] for c in use})} date: too few to test")
    match = np.array([[any(abs(h - s[0]) <= TOLERANCE for h in hunt) for _, hunt, _ in use] for _, _, s in use])
    date = np.array([c[0] for c in use])
    days = np.unique(date)
    mean = lambda hit: np.mean([hit[date == d].mean() for d in days])
    own = mean(np.diag(match).astype(float))
    rng, chance = np.random.default_rng(1), []
    for _ in range(20000):  # every date gets the hunting echoes of a random case of another date
        pick = np.array([rng.choice(np.flatnonzero(date == rng.choice(days[days != d]))) for d in days])
        chance.append(mean(match[np.arange(len(use)), pick[np.searchsorted(days, date)]].astype(float)))
    print(f"{len(rows)} cases within 90 s, {len(use)} with echoes in both sounds on {len(days)} dates")
    print(f"same delay within 20 ms: {int(np.diag(match).sum())}/{len(use)}, mean of dates {own:.3f} against {np.mean(chance):.3f} with other dates, p {(1 + sum(np.array(chance) >= own - 1e-9)) / (1 + len(chance)):.5f}")
