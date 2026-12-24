"""Independently reconstruct and count the GPS witness audit from the two inputs."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
from io import TextIOWrapper
from itertools import combinations, groupby
import json
import math
from pathlib import Path
import random
import zipfile

IDS = {
    "4400837": "2007MX-MK10-00837", "4405841": "2007MX-MK10-05841",
    "4405843": "2007MX-MK10-05843", "4405963": "2007MX-MK10-05963",
}
DAY = 86_400_000
HOUR = 3_600_000
REPORT = ("witnesses", "correct", "reversed A-first", "reversed B-first",
          "GPS ambiguous", "missing", "pressure ambiguous", "movable")


def milliseconds(s):
    d = datetime.fromisoformat(s).replace(tzinfo=timezone.utc)
    whole = d.replace(microsecond=0)
    return int(whole.timestamp()) * 1000 + d.microsecond // 1000


LO = milliseconds("2007-03-27 21:50")
HI = milliseconds("2007-03-30 00:00")


def exact_inputs(folder):
    for name, digest in (
        ("accessory.csv.zip", "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"),
        ("gps.csv", "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"),
    ):
        with (folder / name).open("rb") as stream:
            if hashlib.file_digest(stream, hashlib.sha256).hexdigest() != digest:
                raise ValueError(name)
    depth = defaultdict(list)
    with zipfile.ZipFile(folder / "accessory.csv.zip") as z:
        with z.open("Sperm whales Gulf of California 2007-2008-accessory.csv") as data:
            for row in csv.DictReader(TextIOWrapper(data, encoding="utf-8-sig")):
                tag = row["individual-local-identifier"]
                if row["tag-local-identifier"] != IDS.get(tag):
                    continue
                utc = milliseconds(row["timestamp"])
                if LO <= utc < HI:
                    depth[tag].append((utc, row["bar:barometric-depth"]))
    times = defaultdict(set)
    with (folder / "gps.csv").open(encoding="utf-8-sig", newline="") as src:
        for fix in csv.DictReader(src):
            tag = fix["individual-local-identifier"]
            if (fix["tag-local-identifier"] != IDS.get(tag) or fix["visible"].lower() != "true"
                    or fix["manually-marked-outlier"].lower() == "true"):
                continue
            try:
                finite = all(math.isfinite(float(fix[key])) for key in ("location-long", "location-lat"))
                enough = float(fix["gps:satellite-count"]) >= 5
            except ValueError:
                continue
            utc = milliseconds(fix["timestamp"])
            if finite and enough and LO <= utc < HI:
                times[tag].add(utc)
    return depth, times


def depth_runs(rows, cutoff):
    spans = []
    for utc, values in groupby(sorted(rows), key=lambda x: x[0]):
        values = list(values)
        if len(values) != 1:
            continue
        try:
            d = -float(values[0][1])
        except ValueError:
            continue
        if not math.isfinite(d):
            continue
        wet = d >= cutoff
        if spans and spans[-1][1] == utc and spans[-1][2] == wet:
            spans[-1][1] = utc + 1000
            spans[-1][3] = max(spans[-1][3], d)
        else:
            spans.append([utc, utc + 1000, wet, d])
    for i in range(2, len(spans) - 2):
        a, s, b = spans[i - 1:i + 2]
        if (not s[2] and a[3] >= 200 and b[3] >= 200 and
                spans[i - 2][1] == a[0] and a[1] == s[0] and
                s[1] == b[0] and b[1] == spans[i + 2][0] and
                30_000 <= s[1] - s[0] <= 1_200_000):
            yield tuple(s[:2])


def duration_group(n):
    return sum(n >= edge for edge in (180_000, 360_000, 720_000))


def recount(depth, times, cutoff, seconds):
    m = seconds * 1000
    pauses = {tag: list(depth_runs(depth[tag], cutoff)) for tag in IDS}
    patterns = defaultdict(list)
    data = {}
    for tag, spans in pauses.items():
        for u, v in spans:
            pts = sorted(t - u for t in times[tag] if u <= t < v)
            key = (tag, u // (6 * HOUR), duration_group(v - u))
            patterns[key].append((v - u, pts))
            data[tag, u] = (pts, key)

    results = []
    for a, b in combinations(IDS, 2):
        for u, v in pauses[a]:
            for x, y in pauses[b]:
                if min(v - u, y - x, v - x - m, y - u - m) < 30_000:
                    continue
                pa, k_a = data[a, u]
                pb, k_b = data[b, x]
                distances = [(u, v, x, y, pa, k_a), (x, y, u, v, pb, k_b)]
                heard = True
                chance = 1.0
                movable = True
                for origin, end, other_start, other_end, offsets, stratum in distances:
                    left = max(0, other_start + m - origin)
                    right = min(end - origin, other_end - m - origin)
                    heard = heard and any(left <= dt < right for dt in offsets)
                    sample = [tuple(dt * (end - origin) // n for dt in pts)
                              for n, pts in patterns[stratum]]
                    chance *= sum(any(left <= dt < right for dt in pts) for pts in sample) / len(sample)
                    movable = movable and len(set(sample)) > 1
                depth_lag = x - u
                if abs(depth_lag) <= m + 1000:
                    direction = "pressure ambiguous"
                elif not pa or not pb:
                    direction = "missing"
                else:
                    gps_lag = x + pb[0] - u - pa[0]
                    if abs(gps_lag) <= m:
                        direction = "GPS ambiguous"
                    elif depth_lag * gps_lag > 0:
                        direction = "correct"
                    else:
                        direction = "reversed A-first" if depth_lag > 0 else "reversed B-first"
                block = ((max(u, x) + min(v, y)) // 2) // (6 * HOUR)
                results.append((a, b, u, x, block, int(heard), chance, direction, movable))
    return results


def describe(rows):
    by_block = defaultdict(lambda: defaultdict(list))
    counts = Counter(item[7] for item in rows)
    counts["witnesses"] = sum(item[5] for item in rows)
    counts["movable"] = sum(item[8] for item in rows)
    for a, b, _, _, block, witnessed, expected, _, _ in rows:
        by_block[block][a, b].append((1 - witnessed, witnessed - expected))
    values = []
    for _, dyads in sorted(by_block.items()):
        sums = [tuple(math.fsum(c) / len(g) for c in zip(*g)) for g in dyads.values()]
        values.append(tuple(math.fsum(c) / len(sums) for c in zip(*sums)))
    means = [math.fsum(c) / len(values) for c in zip(*values)]
    intervals = []
    if values:
        size = len(values)
        rng = random.Random(1669)
        samples = [[], []]
        for _ in range(10_000):
            draw = [values[int(rng.random() * size)] for _ in range(size)]
            for j in range(2):
                samples[j].append(math.fsum(p[j] for p in draw) / size)
        for vector in samples:
            vector.sort()
            intervals.append([sum(w * vector[j + i] for i, w in enumerate((1 - f, f)))
                              for j, f in ((249, .975), (9749, .025))])
    return dict(n=len(rows), blocks=len(values), dyads=len({r[:2] for r in rows}),
                counts={key: counts[key] for key in REPORT}, means=means, ci95=intervals)


def compare(own, reported):
    for key in ("n", "blocks", "dyads"):
        assert own[key] == reported[key], key
    for key, count in own["counts"].items():
        assert count == (reported[key] if key in ("witnesses", "movable")
                         else reported["order"].get(key, 0)), key
    assert len(own["means"]) == len(reported["means"])
    for x, y in zip(own["means"], reported["means"]):
        assert abs(x - y) < 1e-12
    for x, y in zip(own["ci95"], reported["ci95"] or []):
        assert all(abs(a - b) < 1e-12 for a, b in zip(x, y))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--against", type=Path, help="optional scorer JSON to compare")
    args = parser.parse_args()
    depths, positions = exact_inputs(args.input_dir)
    reported = json.loads(args.against.read_text(encoding="utf-8")) if args.against else None
    for cutoff, seconds in ((10, 120), (10, 0), (10, 240), (8, 120), (12, 120)):
        cases = recount(depths, positions, cutoff, seconds)
        for key in ("all", "without_flagged"):
            sample = [r for r in cases if key == "all" or r[:2] != ("4405841", "4405963")]
            answer = describe(sample)
            label = f"{cutoff}m {seconds}s"
            if reported:
                compare(answer, reported["analyses"][label][key])
            print(label, key, json.dumps(answer))
