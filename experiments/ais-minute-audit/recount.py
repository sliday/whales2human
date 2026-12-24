"""Reconcile the derived tables of #1848 without reading raw tracks or audio."""
import csv
import hashlib
import statistics
import sys
from pathlib import Path

DAILY = "dc7f4c015225f300e6261addcc532a6e1ce6dfea3d62b4b002eb48ec81dc5f85"
MINUTES = "e7bad9fcd4ab7bed7fdac1bea1d488a5e69ae785897a14af9b3dba0fcda0b677"
DAYS = ("20171118", "20210607")
FIELDS = ("quiet_or_low_min", "mod_min", "noisy_min")


def table(root, name, digest):
    data = (root / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"{name}: check release and line endings")
    return list(csv.DictReader(data.decode().splitlines()))


def ranks(values):
    order = sorted(values)
    rank = {}
    for i, x in enumerate(order):
        if x not in rank:
            rank[x] = [i, i]
        rank[x][1] = i
    return [sum(rank[x]) / 2 for x in values]


def report(day, summary, rows):
    rows.sort(key=lambda r: int(r["minute"]))
    if [int(r["minute"]) for r in rows] != list(range(1440)):
        raise ValueError(f"{day}: missing or repeated minute")
    ais = [float(r["ais_db"]) for r in rows]
    low = {i for i, x in enumerate(ais) if x <= -18}
    high = sum(x > -12 for x in ais)
    counts = (len(low), len(rows) - len(low) - high, high)
    print(day, "minutes", counts, "daily", tuple(int(summary[f]) for f in FIELDS))
    print("median", round(statistics.median(ais), 5), "daily", summary["median_noise_db"])
    for cut in (-18, -12):
        dist = min(abs(x - cut) for x in ais)
        print("cut", cut, "nearest distance", round(dist, 4), "ties", ais.count(cut),
              "within half unit", sum(abs(x - cut) <= 0.0005000001 for x in ais))
    quiet = [i for i, r in enumerate(rows) if r["tier"] == "quiet"]
    print("tier quiet, of these above -18", len(quiet), len(set(quiet) - low))
    x = ranks(ais)
    band = [float(r["b_40_100_db"]) for r in rows]
    y = ranks(band)
    rho = statistics.correlation(x, y)
    shifts = [statistics.correlation(x[s:] + x[:s], y) for s in range(60, 1381, 20)]
    k = sum(r >= rho for r in shifts)
    other = statistics.correlation(x, ranks([float(r["b_100_500_db"]) for r in rows]))
    print(f"rho 40-100 {rho:.6f}, shifts {k}/{len(shifts)}, reference {(k+1)/(len(shifts)+1):.5f}, rho 100-500 {other:.6f}")
    order = sorted(range(len(rows)), key=lambda i: (-band[i], i))
    for n in (72, 144, 288):
        shared = low.intersection(order[:n])
        print(f"loud and low {len(shared)}/{n} loud, {len(shared)}/{len(low)} low")
        if n == 144 and shared:
            count, start = max((len(shared.intersection(range(t, t+17))), -t)
                               for t in range(len(rows)-16))
            print("largest 17-minute cluster", count, "minutes", -start, 16-start)


def main(root):
    days = table(root, "daily_431d_summary.csv", DAILY)
    minutes = table(root, "minute_validation_2d.csv", MINUTES)
    index = {r["day"]: r for r in days}
    if len(days) != len(index) or set(r["day"] for r in minutes) != set(DAYS):
        raise ValueError("unexpected dates")
    if any(int(r["n_min"]) != 1440 or sum(int(r[f]) for f in FIELDS) != 1440 for r in days):
        raise ValueError("invalid daily bins")
    for omit in (set(), {"20170910", "20220829"}):
        keep = [r for r in days if r["day"] not in omit]
        print(len(keep), "days", tuple(sum(int(r[f]) for r in keep) for f in FIELDS))
    for day in DAYS:
        report(day, index[day], [r for r in minutes if r["day"] == day])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
