"""Could an ocean current give whales that ignore each other the shared course we measured?

    python3 current.py fetch     read u and v at the recorders from the HYCOM reanalysis into current-snapshots.csv, cm/s (1,607 model files, about 20 minutes)
    python3 current.py replay    score the whales of 2019-2020 as if they were only carried, from the published tables
    python3 current.py season    the same for 2017-2018

The model files are uncompressed netCDF (CDF-2) of 4.8 GB each. We read their header once and then single grid points by byte range."""
import csv
import datetime as dt
import struct
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np


HERE = Path(__file__).parent
TABLE = HERE / "current-snapshots.csv"
BUCKET = "https://hycom-gofs-3pt1-reanalysis.s3.amazonaws.com/"
LEVELS = (0, 50, 100, 150, 200, 250, 300, 350, 400, 500, 600, 700, 800, 900)
SITES = {"ble": (29.25115, -78.3504, 868), "wil": (33.585, -76.4506, 464), "sav": (32.04192, -77.3476, 814), "chb": (32.07015, -78.374, 415)}


def get(url, a, b, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={a}-{b}"}), timeout=60) as f:
                return f.read()
        except Exception:
            if k == tries - 1:
                raise


def header(b):
    """Name -> (dimension names, type, begin), and dimension sizes, of a CDF-2 file."""
    assert b[:4] == b"CDF\x02"
    at = 8
    size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 4, 6: 8}

    def i4():
        nonlocal at
        at += 4
        return struct.unpack(">i", b[at - 4:at])[0]

    def name():
        nonlocal at
        n = i4()
        s = b[at:at + n].decode()
        at += (n + 3) // 4 * 4
        return s

    def attributes():
        nonlocal at
        out = {}
        i4()
        for _ in range(i4()):
            k, t, n = name(), i4(), i4()
            out[k] = np.frombuffer(b, {1: "b", 2: "S1", 3: ">i2", 4: ">i4", 5: ">f4", 6: ">f8"}[t], n, at)
            at += (n * size[t] + 3) // 4 * 4
        return out

    i4()
    dims = [(name(), i4()) for _ in range(i4())]
    attributes()
    i4()
    out = {}
    for _ in range(i4()):
        k = name()
        d = [dims[i4()] for _ in range(i4())]
        a, t, _ = attributes(), i4(), i4()
        at += 8
        out[k] = dict(dims=d, type=t, begin=struct.unpack(">q", b[at - 8:at])[0], attributes=a)
    return out


def names(year):
    out, token = [], ""
    while token is not None:
        q = f"?list-type=2&prefix={year}/&max-keys=1000" + (f"&continuation-token={urllib.parse.quote(token, safe='')}" if token else "")
        s = urllib.request.urlopen(BUCKET + q, timeout=60).read().decode()
        out += [x.split("</Key>")[0] for x in s.split("<Key>")[1:]]
        token = s.split("<NextContinuationToken>")[1].split("<")[0] if "<NextContinuationToken>" in s else None
    return [x for x in out if x.endswith(".nc")]


def valid(name):
    """Start time of a snapshot from its name: runs begin at 12 UTC and hold steps of 3 hours."""
    run, step = name.split("_")[-2:]
    return dt.datetime.strptime(run[:10], "%Y%m%d%H") + dt.timedelta(hours=int(step[1:4]))


def fetch():
    rng = np.random.default_rng(1)
    with ThreadPoolExecutor(12) as pool:
        listed = sorted(x for year in pool.map(names, range(1994, 2016)) for x in year)
    by_day = {}
    for x in listed:
        by_day.setdefault(valid(x).date(), []).append(x)
    chosen = [by_day[d][rng.integers(len(by_day[d]))] for d in sorted(by_day)[::5]]
    print(len(listed), "files,", len(chosen), "chosen", flush=True)
    first = BUCKET + chosen[0]
    h = header(get(first, 0, 80000))
    grid = {k: np.frombuffer(get(first, h[k]["begin"], h[k]["begin"] + 8 * h[k]["dims"][0][1] - 1), ">f8") for k in ("depth", "lat", "lon")}
    grid["lon"] = (grid["lon"] + 180) % 360 - 180
    nz, ny, nx = (len(grid[k]) for k in ("depth", "lat", "lon"))
    level = [int(np.flatnonzero(grid["depth"] == z)[0]) for z in LEVELS]

    def box(name, var, k, iy, ix):
        """Three by three cells around (iy, ix), m/s, nan on land."""
        at = h[var]["begin"] + 2 * ((k * ny + iy - 1) * nx + ix - 1)
        b = get(BUCKET + name, at, at + 2 * (2 * nx + 3) - 1)
        x = np.array([np.frombuffer(b, ">i2", 3, 2 * nx * r) for r in range(3)], float)
        return np.where(x == -30000, np.nan, x * 0.001)

    place = {}
    for site, (lat, lon, floor) in SITES.items():
        iy, ix = abs(grid["lat"] - lat).argmin(), abs(grid["lon"] - lon).argmin()
        deepest = max(i for i, z in enumerate(LEVELS) if z <= floor)
        x = box(chosen[0], "water_u", level[deepest], iy, ix)
        far = np.hypot((grid["lat"][iy - 1:iy + 2, None] - lat), (grid["lon"][None, ix - 1:ix + 2] - lon) * np.cos(np.radians(lat)))
        r, c = np.unravel_index(np.where(np.isfinite(x), far, np.inf).argmin(), far.shape)
        place[site] = (iy, ix, r, c, deepest + 1)
        print(site, f"cell {grid['lat'][iy + r - 1]:.2f} N {grid['lon'][ix + c - 1]:.2f}, {far[r, c] * 111:.1f} km away, levels to {LEVELS[deepest]} m, "
              f"{np.isfinite(x).sum()} of 9 cells deep enough", flush=True)

    def snapshot(name):
        rows = []
        for site, (iy, ix, r, c, n) in place.items():
            f = np.array([[box(name, v, level[k], iy, ix) for k in range(n)] for v in ("water_u", "water_v")])       # (2, level, 3, 3)
            speed = np.nanmean(np.where(np.array(LEVELS[:n])[:, None, None] >= 300, np.hypot(*f), np.nan), 0)
            speed = np.where(np.isfinite(f[0, -1]), speed, -1)
            r2, c2 = np.unravel_index(speed.argmax(), (3, 3))
            for kind, a, b in (("nearest", r, c), ("strongest", r2, c2)):
                rows.append([valid(name).strftime("%Y-%m-%dT%H"), site, kind] + ["" if np.isnan(x) else str(int(np.rint(100 * x))) for x in f[:, :, a, b].T.ravel()])
        return rows

    with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 48) as pool, open(TABLE, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["time", "site", "cell"] + [f"{v}{z}" for z in LEVELS for v in "uv"])
        for i, rows in enumerate(pool.map(snapshot, chosen)):
            w.writerows(rows)
            if i % 100 == 0:
                print(i, flush=True)
                f.flush()


def snapshots(kind):
    """site -> dates (n,), currents (n, level, 2). Levels below the sea floor repeat the deepest one."""
    out = {}
    for r in csv.DictReader(open(TABLE)):
        if r["cell"] == kind:
            c = np.array([[float(r[f"{v}{z}"] or "nan") / 100 for v in "uv"] for z in LEVELS])
            for k in range(1, len(c)):
                c[k] = np.where(np.isfinite(c[k]), c[k], c[k - 1])
            out.setdefault(r["site"], []).append((dt.date.fromisoformat(r["time"][:10]), c))
    return {k: (np.array([m for m, _ in v]), np.array([c for _, c in v])) for k, v in out.items()}


def pair_rows(files):
    """Station-day index, weight, and of both whales of the pair the bearing, depth and sideways speed."""
    import heading
    STEP, weight = heading.STEP, heading.weight
    days, rows = sorted({f["day"] for f in files}), []
    for f in files:
        for i, j in np.argwhere(np.triu(f["apart"])):
            a, b = f["v"][i], f["v"][j]
            for k in np.flatnonzero(np.isfinite(a[:, 0]) & np.isfinite(b[:, 0])):
                z = [np.interp((k + 0.5) * STEP, f["whales"][w]["t"], f["whales"][w]["dep"]) for w in (i, j)]
                rows.append((days.index(f["day"]), weight(a[k]) * weight(b[k]), a[k, 2], b[k, 2], *z, a[k, 0], b[k, 0]))
    return days, np.array(rows)


def carried(days, rows, sea, draws, rng, m=None, whole_year=False):
    """The shared-velocity score of whales that only drift. One random snapshot per station-day, one random angle per site.
    With whole_year a site takes all its days from one random year, so that days close together share their current as in the sea."""
    r = rows if m is None else rows[m]
    d, w, ba, bb = r[:, 0].astype(int), r[:, 1], r[:, 2], r[:, 3]
    apart = np.cos(ba - bb)
    down = [np.clip(np.interp(z, LEVELS, range(len(LEVELS))), 0, len(LEVELS) - 1) for z in (r[:, 4], r[:, 5])]
    pools = []
    for day in days:
        month = np.array([x.month for x in sea[day[:3]][0]])
        pools.append(np.flatnonzero((month - int(day[7:9]) + 1) % 12 <= 2))
    start = min(int(day[3:7]) for day in days)
    ordinal = {site: np.array([x.toordinal() for x in sea[site][0]]) for site in {day[:3] for day in days}}

    def same_season(day, year):
        """The snapshot nearest to this calendar day, in a year counted from the first year of the deployment."""
        at = dt.date(year + int(day[3:7]) - start, int(day[7:9]), min(int(day[9:11]), 28)).toordinal()
        return abs(ordinal[day[:3]] - at).argmin()

    sites, out = sorted({x[:3] for x in days}), np.zeros(draws)
    for n in range(draws):
        turn = dict(zip(sites, rng.uniform(0, 2 * np.pi, len(sites))))
        year = dict(zip(sites, rng.integers(1994, 2015, len(sites))))
        c = np.empty((len(days), len(LEVELS), 2))
        for k, day in enumerate(days):
            x, (cos, sin) = sea[day[:3]][1][same_season(day, year[day[:3]]) if whole_year else rng.choice(pools[k])], (np.cos(turn[day[:3]]), np.sin(turn[day[:3]]))
            c[k] = np.c_[cos * x[:, 0] - sin * x[:, 1], sin * x[:, 0] + cos * x[:, 1]]
        side = []
        for z, b in zip(down, (ba, bb)):
            lo = np.minimum(z.astype(int), len(LEVELS) - 2)
            v = c[d, lo] + (z - lo)[:, None] * (c[d, lo + 1] - c[d, lo])
            side.append(-np.sin(b) * v[:, 0] + np.cos(b) * v[:, 1])
        out[n] = (w * apart * side[0] * side[1]).sum() / (w * apart ** 2).sum()
    return out


def replay(draws=2000):
    if sys.argv[1] == "season":
        import season_tables                                               # windows of 60 s and the tables of 2017-2018
        name, files = "2017-2018", season_tables.course.load()
    else:
        import heading_tables
        name, files = "2019-2020", heading_tables.load()
    sea = snapshots("nearest")
    print("speed of the current in the model, m/s: median, 95%, 99%, largest")
    for site in SITES:
        v = np.hypot(sea[site][1][..., 0], sea[site][1][..., 1])
        print(f"  {site}, {len(v)} snapshots  " + "  ".join(f"{z} m: " + " ".join(f"{x:.2f}" for x in (*np.percentile(v[:, k], (50, 95, 99)), v[:, k].max()))
                                                             for k, z in enumerate(LEVELS) if z in (0, 100, 300, 500, 800) and z <= SITES[site][2]))
    days, rows = pair_rows(files)
    w, apart = rows[:, 1], np.cos(rows[:, 2] - rows[:, 3])
    real = lambda m: (w * apart * rows[:, 6] * rows[:, 7])[m].sum() / (w * apart ** 2)[m].sum()
    everything = np.ones(len(rows), bool)
    deep, high = (rows[:, 4:6] > 300).all(1), (rows[:, 4:6] < 300).all(1)
    print(f"{name}: {len(rows)} pair-windows on {len(days)} station-days. Shared velocity, m2/s2 per component")
    for label, m, table, scale in (("nearest cell", everything, sea, 1), ("days of one year", everything, sea, 1), ("currents doubled", everything, sea, 4), ("strongest of nine cells", everything, snapshots("strongest"), 1),
                                   ("both below 300 m", deep, sea, 1), ("both above 300 m", high, sea, 1)):
        x = scale * carried(days, rows, table, draws, np.random.default_rng(1), m, label == "days of one year")
        print(f"  {label:24s} whales {real(m):+.3f}   currents alone: median {np.median(x):+.3f}, 95% {np.percentile(x, 95):+.3f}, 99% {np.percentile(x, 99):+.3f}, "
              f"reach the whales in {np.mean(x >= real(m)):.1%} of draws   99% is {np.percentile(x, 99) / real(m):.0%} of the whales'")


if __name__ == "__main__":
    {"fetch": fetch, "replay": replay, "season": replay}[sys.argv[1]]()
