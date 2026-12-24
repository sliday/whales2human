"""Gulf of California. Physical controls for a shared-depth trigger. No acoustic labels."""

import csv
import hashlib
import io
import sys
import zipfile
from array import array
from collections import Counter, defaultdict
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path

import numpy as np

M = ["4405963", "4405841", "4405843", "4400837"]
A = ["4400829", "4405883", "4405910", "4405922"]
IDS = set(M + A)


def check(d, repo):
    for row in (repo / "experiments/far-depth/inputs.sha256").read_text().splitlines():
        digest, name = row.split()
        with (d / Path(name).name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == digest


def instant(t):
    return datetime.fromisoformat(t).replace(tzinfo=UTC).timestamp()


def gps(d, min_sat=5):
    g = defaultdict(list)
    with (d / "gps.csv").open() as f:
        for r in csv.DictReader(f):
            k = r["individual-local-identifier"]
            if (
                k in IDS
                and r["visible"] == "true"
                and r["manually-marked-outlier"] != "true"
                and float(r["gps:satellite-count"]) >= min_sat
            ):
                g[k].append(
                    (
                        instant(r["timestamp"]),
                        float(r["location-lat"]),
                        float(r["location-long"]),
                    )
                )
    return {k: np.array(sorted(v)) for k, v in g.items()}


def pressure(d):
    f = d / "accessory.csv.zip"
    points = gps(d)

    rows = {k: (array("d"), array("f")) for k in IDS}
    with zipfile.ZipFile(f) as z:
        (src,) = [n for n in z.namelist() if "MACOSX" not in n and n.endswith("accessory.csv")]

        with z.open(src) as b:
            reader = csv.reader(io.TextIOWrapper(b))
            hdr = next(reader)
            idx = hdr.index("individual-local-identifier")
            for r in reader:
                k = r[idx]
                if k not in IDS or r[1] != "true":
                    continue
                rows[k][0].append(instant(r[2]))
                rows[k][1].append(-float(r[3]) if r[3] else float("nan"))
    fields = {}
    for k in sorted(rows):
        t, p = map(np.asarray, rows[k])
        order = t.argsort()
        t, p = t[order], p[order]
        print(
            k,
            len(t),
            len(points.get(k, [])),
            t[0],
            t[-1],
            np.unique(t % 1)[:5],
            np.count_nonzero(np.diff(t) != 1),
            np.nanmin(p),
            np.nanmax(p),
        )
        fields[k + "t"] = t
        fields[k + "p"] = p
    return fields


def load(d):
    data = {}
    f = pressure(d)
    for k in sorted(IDS):
        t = f[k + "t"]
        z = f[k + "p"].astype(float)
        assert min(np.diff(t)) >= 1 and np.all(t % 1 == 0)
        a, b = int(t[0]), int(t[-1])
        x = np.full(b - a + 1, np.nan)
        x[t.astype(int) - a] = z
        bad = ~np.isfinite(x)
        step = abs(np.diff(x)) > 5
        c = np.r_[0, np.cumsum(np.where(bad, 0, x))]
        data[k] = (a, b, c, np.r_[0, bad.cumsum()], np.r_[0, step.cumsum()])
    return data


def extract(row, t):
    a, _b, c, bad, step = row
    j = t - a
    # cumulative steps from first sample through penultimate sample index
    ok = (bad[j + 60] == bad[j - 60]) & (step[j + 59] == step[j - 60])

    def avg(end):
        return (c[j + end] - c[j + end - 5]) / 5

    now = avg(0)
    return ok, now, (now - avg(-5)) / 5, avg(-55), avg(60)


def locate(points, t):
    t0 = points[:, 0]
    j = np.searchsorted(t0, t)
    b = np.minimum(j, len(t0) - 1)
    a = np.maximum(j - 1, 0)
    e = np.where(abs(t - t0[a]) <= abs(t - t0[b]), a, b)
    return np.abs(t - t0[e]), np.radians(points[e, 1]), np.radians(points[e, 2])


def geodesic(points, a, b, t, offset):
    da, xa, ya = locate(points[a], t)
    db, xb, yb = locate(points[b], t + offset)
    h = np.sin((xa - xb) / 2) ** 2 + np.cos(xa) * np.cos(xb) * np.sin((ya - yb) / 2) ** 2
    dist = 12742000 * np.arcsin(np.sqrt(h))
    ok = (da <= 14400) & (db <= 14400)
    return ok, [
        np.where(ok, dist - 2 * fix - v * (da + db + 2 * slip), np.nan)
        for fix, v, slip in [(500, 5, 120), (100, 3, 30), (1000, 8, 180)]
    ]


def opportunities(data, points, delay, phase=0):
    for a, b in combinations(sorted(IDS), 2):
        start = max(data[a][0], data[b][0] - delay) + 21600 + 60
        end = min(data[a][1], data[b][1] - delay) - 3600 - 59
        ticks = np.arange((start - phase + 59) // 60 * 60 + phase, end + 1, 60, dtype=np.int64)
        if not len(ticks):
            continue
        l, z, v, p, f = extract(data[a], ticks)
        r, w, u, q, h = extract(data[b], ticks + delay)
        mask = l & r
        take = mask & (z >= 30) & (w >= 30) & (abs(z - w) <= 10)
        opp = (v * u < 0) & (abs(v) >= 0.5) & (abs(u) >= 0.5)
        cross = opp & (abs(p - q) >= 30) & (abs(f - h) >= 30) & ((p - q) * (f - h) < 0)
        current = z - w
        pred = abs(current + 60 * (v - u))
        last = abs(f - h)
        abs1 = abs(abs(current) - last)
        abs2 = abs(pred - last)
        cohort = "march" if a in M and b in M else "april" if a in A and b in A else "mixed"
        valid, lower = geodesic(points, a, b, ticks[take], delay)
        yield {
            "a": a,
            "b": b,
            "cohort": cohort,
            "n": int(mask.sum()),
            "time": ticks[take],
            "age": (ticks[take] - start + 21660) / 3600,
            "gap": abs(current[take]),
            "opp": opp[take],
            "down": v[take] > 0,
            "prior": abs(p[take] - q[take]) >= 30,
            "like": ((v * u > 0) & (abs(v) >= 0.5) & (abs(u) >= 0.5))[take],
            "cross": cross[take],
            "separate": last[take] >= 30,
            "abs1": abs1[take],
            "abs2": abs2[take],
            "valid": valid,
            "bounds": np.array(lower),
        }


def pool(rows):
    def col(name):
        return np.concatenate([r[name] for r in rows])

    n = sum(r["n"] for r in rows)
    opp, cross = col("opp"), col("cross")
    geo = np.hstack([r["bounds"] for r in rows])
    return np.array(
        [
            n,
            len(opp),
            opp.sum(),
            cross.sum(),
            (col("valid") & cross).sum(),
            *((geo > 1000) & cross).sum(1),
        ]
    )


def report(rows):
    print("n valid windows, near, opp, cross, GPS, primary, looser, stronger")

    def cat(key):
        return np.concatenate([r[key] for r in rows])

    for group in ["all", "march", "april", "mixed"]:
        sub = [r for r in rows if group in ("all", r["cohort"])]
        print(group, pool(sub))
    dates = Counter()
    events = 0
    for r in rows:
        hits = r["time"][r["cross"]]
        new = int(len(hits) > 0) + int(sum(np.diff(hits) > 600))
        events += new
        print("pair", r["a"], r["b"], pool([r]), "distinct", new)
        for t in hits:
            dates[datetime.fromtimestamp(int(t), UTC).date().isoformat()] += 1
    print("events", events, "date counts", sorted(dates.items()))
    for k in sorted(IDS):
        print("omit", k, pool([r for r in rows if k not in (r["a"], r["b"])]))
    x, y = cat("abs1"), cat("abs2")
    geo = np.hstack([r["bounds"] for r in rows])
    for key, g in [
        ("all", np.ones(len(x), bool)),
        ("opposing", cat("opp")),
        ("not opposing", ~cat("opp")),
        ("crossing", cat("cross")),
        ("first 24h", cat("age") < 24),
        ("later", cat("age") >= 24),
    ]:
        if not np.any(g):
            continue
        print(
            key,
            "n, GPS, bounds, split, cross, MAEs",
            g.sum(),
            cat("valid")[g].sum(),
            (geo[:, g] > 1000).sum(1),
            cat("separate")[g].sum(),
            cat("cross")[g].sum(),
            round(x[g].mean(), 3),
            round(y[g].mean(), 3),
        )


def bracket(points, t):
    j = np.searchsorted(points[:, 0], t, side="left")
    k = np.searchsorted(points[:, 0], t, side="right")
    valid = (j > 0) & (k < len(points))
    left = points[np.maximum(j - 1, 0)]
    right = points[np.minimum(k, len(points) - 1)]
    x, y = np.radians(left[:, 1:]).T
    u, v = np.radians(right[:, 1:]).T
    h = np.sin((x - u) / 2) ** 2 + np.cos(x) * np.cos(u) * np.sin((y - v) / 2) ** 2
    distance = 12742000 * np.arcsin(np.sqrt(h))
    return (
        valid
        & (t - left[:, 0] <= 14400)
        & (right[:, 0] - t <= 14400)
        & (distance <= 1000 + 5 * (right[:, 0] - left[:, 0]))
    )


def events(rows, far=False):
    return {
        (r["a"], r["b"], int(t), bool(s))
        for r in rows
        for t, s, c, lo in zip(r["time"], r["down"], r["cross"], r["bounds"][0])
        if c and (not far or lo > 1000)
    }


def remains(data, points, a, b, t, down):
    """Which constant clock offsets allow a crossing along the same limbs?"""
    shifts = np.arange(-300, 301)

    def limb(k, sign):
        pivot = t + shifts
        assert pivot[0] >= data[k][0] + 60 and pivot[-1] <= data[k][1] - 59
        ok, z, v, p, f = extract(data[k], pivot)
        ok &= (pivot >= data[k][0] + 21660) & (pivot <= data[k][1] - 3659)
        continuous = ok & (z >= 30) & ((f - p) * sign > 0)
        before = np.logical_and.accumulate(continuous[300::-1])[::-1]
        after = np.logical_and.accumulate(continuous[300:])
        connected = np.r_[before[:-1], after]
        j = np.flatnonzero(connected & (v * sign >= 0.5))
        origin = points[k][:, 0]
        dt = origin[np.argmin(abs(t - origin))] - t
        return shifts[j], z[j], p[j], f[j], abs(dt - shifts[j]), abs(dt)

    i, z, p, f, age1, u = limb(a, 1 if down else -1)
    j, w, q, h, age2, v = limb(b, -1 if down else 1)
    base = geodesic(points, a, b, np.array([t]), 0)[1][0][0]
    lower = base + 5 * (u + v - age1[:, None] - age2)
    left = p[:, None] - q
    right = f[:, None] - h
    passed = (
        (abs(z[:, None] - w) <= 10)
        & (abs(left) >= 30)
        & (abs(right) >= 30)
        & (left * right < 0)
        & (lower > 1000)
        & (age1[:, None] <= 14400)
        & (age2 <= 14400)
    )
    lag = (j - i[:, None])[passed]
    return np.array([np.isin(np.arange(-m, m + 1), lag).all() for m in (0, 10, 60, 120, 240)])


def stress(d, V, points, R):
    far = sorted(events(R, True))
    print(
        "same limbs at all offsets up to 0,10,60,120,240",
        np.sum([remains(V, points, *row) for row in far], axis=0),
    )
    six = gps(d, 6)

    def unchanged(k, t):
        def closest(x):
            return x[np.argmin(abs(x[:, 0] - t))]

        return np.array_equal(closest(points[k]), closest(six[k]))

    print(
        "original nearest points both with six satellites",
        sum(unchanged(a, t) and unchanged(b, t) for a, b, t, _ in far),
    )
    for cut, pts in [(5, points), (6, gps(d, 6))]:
        z = np.zeros(5, int)
        for r in R:
            a, b = r["a"], r["b"]
            t = r["time"][r["cross"]]
            windows = bracket(pts[a], t) & bracket(pts[b], t)
            bound = geodesic(pts, a, b, t, 0)[1][0] > 1000
            old = r["bounds"][0, r["cross"]] > 1000
            z += [
                windows.sum(),
                bound.sum(),
                (windows & bound).sum(),
                (windows & old & bound).sum(),
                (old & bound).sum(),
            ]
        print(
            "satellites",
            cut,
            "brackets, far, both, both also originally far, far also originally far",
            z,
        )
    phases = []
    print(
        "phase / opposing / previously apart / split / strict / >1km under primary assumptions / false alarms / same fast n / split / slow n / split"
    )
    unique = set()
    for phase in range(60):
        rows = list(opportunities(V, points, 0, phase))

        def cat(k, rows=rows):
            return np.concatenate([r[k] for r in rows])

        opp, like, after = cat("opp"), cat("like"), cat("separate")
        slow = ~(opp | like)
        phases.append(
            [
                opp.sum(),
                (opp & cat("prior")).sum(),
                (opp & after).sum(),
                cat("cross").sum(),
                len(events(rows, True)),
                (opp & ~after).sum(),
                like.sum(),
                (like & after).sum(),
                slow.sum(),
                (slow & after).sum(),
            ]
        )
        print("phase", phase, *phases[-1])
        for r in rows:
            for t in r["time"][r["opp"] & ~r["separate"]]:
                unique.add((r["a"], r["b"], int(t)))
    print("limits", np.min(phases, axis=0), np.max(phases, axis=0))
    if unique:
        print("false alarm pairs", sorted(Counter((a, b) for a, b, t in unique).items()))


def main(d, repo):
    check(d, repo)
    V = load(d)
    points = gps(d)
    R = list(opportunities(V, points, 0))
    report(R)
    stress(d, V, points, R)
    for k in [-120, -60, -10, 10, 60, 120]:
        test = list(opportunities(V, points, k))
        print(
            "clock",
            k,
            pool(test),
            "same pair, minute and direction, all and both far",
            len(events(test) & events(R)),
            len(events(test, True) & events(R, True)),
        )
    fractions = defaultdict(list)
    for m in [0] + [m for m in range(-180, 181, 10) if m]:
        rows = list(opportunities(V, points, 60 * m))
        n = pool(rows)
        fractions["all"].append(n[3] / n[1])
        for r in R:
            a, b = r["a"], r["b"]
            z = [v for v in rows if v["a"] == a and v["b"] == b]
            fractions[a + "-" + b].append(
                z[0]["cross"].mean() if z and len(z[0]["time"]) else np.nan
            )
    for k, z in fractions.items():
        v = np.array(z[1:])
        v = v[np.isfinite(v)]
        if len(v) and np.isfinite(z[0]):
            print(
                "shift",
                k,
                round(z[0], 6),
                np.quantile(v, [0.025, 0.5, 0.975]).round(6),
                "<=, >=, N",
                sum(v <= z[0]),
                sum(v >= z[0]),
                len(v),
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(__file__).resolve().parents[2])
