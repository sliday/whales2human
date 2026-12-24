"""Recount each date from rank histograms, then compare with pair enumeration."""
from bisect import bisect_left, bisect_right, insort
import csv
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from math import comb, isclose
from pathlib import Path
from random import Random
from subprocess import check_output
import sys

DIGESTS = (
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
)


def histograms(path, mediterranean):
    if sha256(path.read_bytes()).hexdigest() != DIGESTS[mediterranean]:
        raise ValueError("wrong input release or argument order")
    seen = defaultdict(list)
    shapes = defaultdict(Counter)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            counts["rows"] += 1
            n = int(row["nclicks"])
            if n not in (6, 7, 8, 9):
                counts["other_count"] += 1
                continue
            try:
                if mediterranean:
                    day = datetime(*(int(row[field]) for field in ("year", "month", "day")))
                else:
                    s = row["date"].strip()
                    day = datetime.strptime(s, "%Y-%m-%d")
                    if day.date().isoformat() != s or day.year != int(row["year"]):
                        raise ValueError
            except ValueError:
                counts["invalid_date"] += 1
                continue
            names = ("grpvar", "file", "codatype") if mediterranean else ("grpvar", "clan_name", "coda_type")
            labels = (row["loc"].strip(), *(row[field].strip() for field in names))
            if any(label.casefold() in {"", "null", "none", "#n/a", "nan", "na"} for label in labels):
                counts["missing_labels"] += 1
                continue
            try:
                durations = tuple(F(row[f"ICI{i}"]) * 1000 for i in range(1, n))
            except (ValueError, ZeroDivisionError):
                counts["invalid_gaps"] += 1
                continue
            if min(durations) < 15:
                counts["invalid_gaps"] += 1
                continue
            date_key = day.date().isoformat()
            candidates = seen[date_key, n, labels[0]]
            low = bisect_left(candidates, (durations[0] - 2,))
            high = bisect_right(candidates, (durations[0] + 2, float("inf")))
            if any(max(map(lambda pair: abs(pair[0] - pair[1]), zip(item, durations))) <= 2
                   for item in candidates[low:high]):
                counts["near_copies"] += 1
                continue
            insort(candidates, durations)
            middle = durations[1:-1]
            top = max(middle)
            if middle.count(top) != 1:
                counts["rank_ties"] += 1
                continue
            second = max(value for value in middle if value < top)
            if middle.count(second) != 1:
                counts["rank_ties"] += 1
                continue
            shapes[date_key, n, labels][middle.index(top) + 2, middle.index(second) + 2] += 1
            counts["ranked_rows"] += 1
    return shapes, counts


def squared_counts(n, a, b):
    cuts = sorted((0, a, b, n))
    return sum((cuts[j + 1] - cuts[j]) ** 2 for j in range(3))


def panels(shapes):
    exclusions = Counter()
    data = [defaultdict(list), defaultdict(list)]
    for (day, n, _), counts in shapes.items():
        sums = [Counter(), Counter()]
        used = [set(), set()]
        exclusions["fixed_position"] += sum(comb(k, 2) for k in counts.values())
        for x, y in combinations(counts, 2):
            a, b = x
            c, d = y
            weight = counts[x] * counts[y]
            if min(abs(a - d), abs(c - b)) == 0:
                exclusions["collision"] += weight
                continue
            if a == c or b == d:
                exclusions["fixed_position"] += weight
                continue
            real = squared_counts(n, a, b) + squared_counts(n, c, d)
            swap = squared_counts(n, a, d) + squared_counts(n, c, b)
            eligible = min(abs(a - b), abs(c - d), abs(a - d), abs(c - b)) > 1
            exclusions["shared_click"] += 0 if eligible else weight
            for i in range(2 if eligible else 1):
                sums[i]["pairs"] += weight
                sums[i]["observed"] += weight * (F(real, 2) - F(n * n, 3))
                sums[i]["crossed"] += weight * (F(swap, 2) - F(n * n, 3))
                key = ("ties", "wins", "losses")[(swap > real) - (swap < real)]
                sums[i][key] += weight
                used[i].update((x, y))
        for i, result in enumerate(sums):
            if result["pairs"]:
                result["codas"] = sum(counts[shape] for shape in used[i])
                data[i][day].append(result)
    return data, exclusions


def verify_panel(data, reference):
    keys = ("pairs", "codas", "wins", "losses", "ties")
    assert sorted(data) == [row["date"] for row in reference["by_date"]]
    totals = Counter()
    contrasts = []
    basin_observed = []
    basin_crossed = []
    for target in reference["by_date"]:
        cells = data[target["date"]]
        observed = sum(cell["observed"] / cell["pairs"] for cell in cells) / len(cells)
        crossed = sum(cell["crossed"] / cell["pairs"] for cell in cells) / len(cells)
        assert target["cells"] == len(cells)
        totals["cells"] += len(cells)
        for key in keys:
            count = sum(cell[key] for cell in cells)
            assert count == target[key], (target["date"], key, count, target[key])
            totals[key] += count
        for key, value in (("observed", observed), ("crossed", crossed), ("delta", crossed - observed)):
            assert isclose(value, target[key], abs_tol=1e-12)
        contrasts.append(float(crossed - observed))
        basin_observed.append(observed)
        basin_crossed.append(crossed)
    assert len(contrasts) == reference["dates"]
    assert all(totals[key] == reference[key] for key in (*keys, "cells"))
    if not contrasts:
        assert not any(key in reference for key in ("observed", "crossed", "delta", "interval"))
        return totals
    for key, values in (("observed", basin_observed), ("crossed", basin_crossed), ("delta", contrasts)):
        assert isclose(sum(values) / len(values), reference[key], abs_tol=1e-12)
    draw = Random(754)
    samples = []
    for _ in range(10000):
        samples.append(sum(contrasts[draw.randrange(len(contrasts))] for _ in contrasts) / len(contrasts))
    samples.sort()
    actual = [samples[index] for index in (249, 9749)]
    assert all(isclose(x, y, abs_tol=1e-12) for x, y in zip(actual, reference["interval"]))
    return totals


def main(paths):
    if len(paths) != 2:
        raise SystemExit("usage: check.py PACIFIC MEDITERRANEAN")
    reference = json.loads(check_output(
        [sys.executable, "-I", "-X", "utf8", str(Path(__file__).with_name("run.py")), *paths, "--dates"],
        text=True, encoding="utf-8",
    ))
    for i, archive in enumerate(("S02", "S782M")):
        hist, counts = histograms(Path(paths[i]), bool(i))
        assert counts == Counter(reference[archive]["row_counts"])
        data, exclusions = panels(hist)
        assert exclusions == Counter(reference[archive]["pair_exclusions"])
        for name, daily in zip(("primary", "nonadjacent"), data):
            totals = verify_panel(daily, reference[archive][name])
            if daily:
                delta = reference[archive][name]["delta"]
                print(f"{archive} {name}: {totals['pairs']} pairs, {len(daily)} dates, delta {delta:+.8f}")
            else:
                print(f"{archive} {name}: 0 pairs, 0 dates, no score")
    print("Independent histogram verification passed")


if __name__ == "__main__":
    main(sys.argv[1:])
