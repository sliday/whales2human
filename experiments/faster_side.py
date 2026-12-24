"""T-2444. Score pinned summary tables, see faster-side-plan.md."""

import csv
import gzip
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import groupby, permutations
from operator import itemgetter
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

SETS = {
    "sides-": {"aeon1": "2022", "aeon2-ecs": "georges2023"},
    "": {"aeon1-nec": "2023"},
    "last-": {"aeon1-nec": "2024"},
    "inner-": {
        "aeon2": "georges2022",
        "aeon2-ecs": "georges2024",
        "aeon4-job": "jordan2023",
        "aeon5-wib": "wilkinson2024",
        "aeon3-geb": "basin2023",
    },
    "again-": {
        "aeon4": "jordan2022",
        "aeon5-wib": "wilkinson2023",
        "aeon3": "basin2021",
    },
}


class Track(NamedTuple):
    file: str
    number: int
    peak: int
    traces: tuple
    start: int
    end: int
    bearing: float
    change: float | None
    path: tuple


def wrap(angle):
    return (angle + 180) % 360 - 180


def clip(x):
    return max(-1, min(1, x))


def pulse(text):
    # Integer microseconds and tenths of a height unit in the published CSV.
    values = [tuple(map(int, v.replace(".", "").split("/"))) for v in text.split()]
    band = [(x, h) for x, h in values if 4300 < x < 9000]
    if band and band[0][1] >= max(120, 2 * band[1][1] if len(band) > 1 else 0):
        return band[0][0], tuple(
            x for x, h in values if h >= 40 and 20 * h >= 3 * band[0][1]
        )
    return None


def read(root, counts):
    for line in Path(__file__).with_name("faster-side.sha256").read_text().splitlines():
        sha, name = line.split()
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != sha:
            raise ValueError("Wrong input: " + name)
    files = defaultdict(lambda: defaultdict(list))
    for prefix, stations in SETS.items():
        peaks, paths = {}, defaultdict(list)
        for name in stations.values():
            with (root / "who" / f"{name}-peaks.csv").open() as src:
                for r in csv.DictReader(src):
                    peaks[name, r["recording"], int(r["whale"])] = pulse(r["peaks"])
        with gzip.open(root / "aeon" / (prefix + "tracks.csv.gz"), "rt") as src:
            for r in csv.DictReader(src):
                if r["tilt"] == "0":
                    paths[r["recording"], int(r["whale"])].append(
                        (int(r["second"]), float(r["bearing"]))
                    )
        with (root / "aeon" / (prefix + "pace.csv")).open() as src:
            for r in csv.DictReader(src):
                name = stations.get(r["station_day"][:-8])
                if not name:
                    counts["outside"] += 1
                    continue
                counts["rows"] += 1
                file, n = r["recording"], int(r["whale"])
                time = datetime.strptime(file.split(".")[1], "%Y%m%dT%H%M%S%z")
                tracks = files[name][time]
                peak = peaks.get((name, file, n))
                if not peak:
                    counts["unclear"] += 1
                    continue
                c = None
                if r["early"] and r["late"]:
                    c = clip(
                        math.log(float(r["early"]) / float(r["late"])) / math.log(1.10)
                    )
                tracks.append(
                    Track(
                        file,
                        n,
                        *peak,
                        int(r["start"]),
                        int(r["end"]),
                        float(r["bearing"]),
                        c,
                        tuple(sorted(paths[file, n])),
                    )
                )
    return files


def drift(track):
    t, y = zip(*track.path)
    mid, mean = fmean(t), fmean(y)
    t = [(x - mid) / 60 for x in t]
    ss = sum(x * x for x in t)
    slope = sum(x * (v - mean) for x, v in zip(t, y)) / ss
    rss = sum((v - mean - slope * x) ** 2 for x, v in zip(t, y))
    return clip(slope / (3 * math.sqrt(2 * max(0.05**2, rss / (len(t) - 2)) / ss)))


def decisions(tracks, counts):
    chosen = {}
    for a, b in permutations(tracks, 2):
        counts["pairs"] += 1
        overlap = min(a.end, b.end) - max(a.start, b.start)
        if (
            abs(a.peak - b.peak) <= 500
            or any(abs(x - b.peak) < 120 for x in a.traces)
            or any(abs(x - a.peak) < 120 for x in b.traces)
        ):
            counts["pulse"] += 1
        elif abs(wrap(a.bearing - b.bearing)) < 15 or overlap < 60:
            counts["company"] += 1
        elif any(q != b and abs(q.peak - b.peak) < 100 for q in tracks):
            counts["ambiguous B"] += 1
        elif a.change is None:
            counts["no halves"] += 1
        elif min(len(a.path), len(b.path)) < 4:
            counts["short"] += 1
        else:
            d = wrap(a.path[-1][1] - b.path[-1][1])
            if not 15 <= abs(d) <= 165:
                counts["side"] += 1
                continue
            key = (-overlap, a.number)
            if b in chosen:
                counts["extra A"] += 1
                if key > chosen[b][0]:
                    continue
            chosen[b] = key, a, d
    for b, (_, a, d) in sorted(chosen.items(), key=lambda row: row[0].number):
        s = 1 if d > 0 else -1
        own = 0.5 + 0.2 * s * drift(b)
        p = own + 0.1 * s * drift(a) * math.cos(math.radians(d))
        yield a, b, s, own, p


def match(files, time, b):
    for lag in sorted(t for t in files if 720 < (t - time).total_seconds() < 5400):
        found = [x for x in files[lag] if abs(x.peak - b.peak) < 100]
        if found:
            return found[0] if len(found) == 1 else "multiple"
    return "missing"


def score(files, counts):
    earlier = []
    for time, tracks in sorted(files.items()):
        donor = next((c for t, c in earlier if time - t >= timedelta(days=1)), None)
        for a, b, s, own, p in decisions(tracks, counts):
            if not earlier or earlier[0][0] != time:
                earlier.insert(0, (time, a.change))
            kind = "faster" if a.change > 0 else "slower" if a.change < 0 else "tie"
            pred = {
                "own": own,
                "base": p,
                "cue": p + 0.1 * a.change,
                "local": p + 0.1 * (b.change or 0),
                "coin": 0.5,
            }
            if donor is not None:
                pred["donor"] = p + 0.1 * donor
            later = match(files, time, b)
            shifted = match(files, time + timedelta(days=1), b)
            counts["day+" + ("one" if isinstance(shifted, Track) else shifted)] += 1
            print(
                b.file,
                a.number,
                b.number,
                kind,
                round(a.change, 5),
                s,
                {k: round(v, 6) for k, v in pred.items()},
                end=" ",
            )
            if isinstance(later, Track):
                print(later.file, later.number, end=" ")
                if not later.path:
                    later = "no bearing"
                else:
                    move = wrap(later.path[0][1] - b.path[-1][1])
                    if move in (0, -180):
                        later = "tie bearing"
            if isinstance(later, str):
                counts[kind + " " + later] += 1
                print(later)
                continue
            y = int(s * move > 0)
            counts[kind + " measured"] += 1
            counts[kind + " to side"] += y
            err = {k: (v - y) ** 2 for k, v in pred.items()}
            print(y, round(move, 3), {k: round(v, 6) for k, v in err.items()})
            yield dict(
                day=time.date(),
                kind=kind,
                strict=abs(later.peak - b.peak) < 50 and abs(move) < 90,
                prior=a.change != 0 and (own - 0.5) * a.change <= 0,
                halves=b.change is not None,
                **err,
            )


def groups(rows, key):
    for k, group in groupby(sorted(rows, key=key), key):
        yield k, list(group)


def weeks(rows, key):
    dates = [
        (d, fmean(x[key] for x in group))
        for d, group in groups(rows, itemgetter("day"))
    ]
    return [
        fmean(x[1] for x in group)
        for _, group in groups(dates, lambda x: x[0] - timedelta(days=x[0].weekday()))
    ]


def gains(rows):
    return [a - b for a, b in zip(weeks(rows, "base"), weeks(rows, "cue"))]


def report(name, rows):
    if rows:
        keys = ["base", "cue", "own", "coin", "local"] + (
            ["donor"] if name == "donor" else []
        )
        print(
            name,
            len(rows),
            len({r["day"] for r in rows}),
            len(gains(rows)),
            *(f"{k}={fmean(weeks(rows, k)):.7f}" for k in keys),
            f"gain={fmean(gains(rows)):.7f}",
        )


def main(root):
    counts, rows = Counter(), []
    for name, files in read(root, counts).items():
        print(name, len(files), "files")
        rows.extend(dict(site=name, **r) for r in score(files, counts))
    print(dict(counts))
    for key in ["day", "site", "kind"]:
        for value, sub in groups(rows, itemgetter(key)):
            report(value, sub)
    for k in ["donor", "prior", "strict", "halves"]:
        report(k, [r for r in rows if r.get(k)])
    report("all", rows)
    g = gains(rows)
    if len(g) > 1:
        rng = random.Random(35)
        z = sorted(fmean(rng.choices(g, k=len(g))) for _ in range(9999))
        print("interval", z[249], z[9749])
        w = [fmean(g[:i] + g[i + 1 :]) for i in range(len(g))]
        print("omit week", min(w), max(w))
    for site in sorted({r["site"] for r in rows}):
        report("omit " + site, [r for r in rows if r["site"] != site])


if __name__ == "__main__":
    assert pulse("5.100/12.0 5.800/6.0") == (5100, (5100, 5800))
    assert pulse("5.100/12.0 5.800/6.1") is None and wrap(179 - (-179)) == -2
    main(Path(sys.argv[1]))
