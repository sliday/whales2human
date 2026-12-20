"""Choose between two labelled members of one social unit on another date."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import fmean

HERE = Path(__file__).resolve().parent
TOL = 1e-10


def load(root, name):
    manifest = (HERE / "inputs.sha256").read_text().splitlines()
    expected = {path: h for h, path in map(str.split, manifest)}
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected[name]:
        raise ValueError(f"Check file version: {name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def catalogue(rows):
    counts, records = Counter(), []
    for i, r in enumerate(rows, 2):
        label = r["IDN"]
        if int(r["Date"][-4:]) > 2012:
            counts["later"] += 1
        elif len(label) != 4 or not label.isdigit() or label in ("0000", "9999"):
            counts["no single label"] += 1
        elif int(r["nClicks"]) != 5:
            counts["different length"] += 1
        else:
            gaps = tuple(float(r[f"ICI{k}"]) for k in range(1, 5))
            if min(gaps) <= 0:
                counts["invalid"] += 1
                continue
            date = datetime.strptime(r["Date"], "%d/%m/%Y").date().isoformat()
            records.append((r["Unit"], date, label, r["CodaType"], i, gaps))
    print("S01", len(rows), dict(counts), "eligible", len(records))
    return records


def group(records, feature="raw", kind=None):
    calls = defaultdict(lambda: defaultdict(list))
    forms = sorted({r[3] for r in records}) if feature == "type" else []
    for unit, day, label, form, row, gaps in records:
        if kind is not None and form != kind:
            continue
        if feature == "duration":
            gaps = (sum(gaps),)
        elif feature == "shape":
            duration = sum(gaps)
            gaps = tuple(x/duration for x in gaps)
        elif feature == "type":
            # L1 to a mean one-hot vector is twice one minus the frequency.
            gaps = tuple(int(form == f) for f in forms)
        calls[unit, day][label].append((row, gaps))
    result = {}
    for key, labels in sorted(calls.items()):
        result[key] = {}
        for label, rows in sorted(labels.items()):
            center = tuple(map(fmean, zip(*(g for _, g in rows))))
            result[key][label] = (center, rows)
    return result


def shuffle(groups, rng):
    # Reassign all calls from a given label on a date together, never individual calls.
    result = {}
    for key, labels in groups.items():
        donors = list(labels.values())
        rng.shuffle(donors)
        result[key] = dict(zip(labels, donors))
    return result


def credit_for(x, correct, rival):
    own = sum(abs(v-w) for v, w in zip(x, correct))
    other = sum(abs(v-w) for v, w in zip(x, rival))
    return .5 if abs(own-other) <= TOL else int(own < other)


def evaluate(groups, split="date", details=False):
    history = defaultdict(dict)
    for (unit, date), labels in groups.items():
        for label, (center, _) in labels.items():
            history[unit, label][date] = center
    scores, covered = {}, set()
    for (unit, day), labels in groups.items():
        centers = {}
        for label in labels:
            training = [c for d, c in history[unit, label].items() if d != day
                        and (split != "year" or d[:4] != day[:4])
                        and (split != "earlier" or d < day)]
            if len(training) >= (2 if split == "two" else 1):
                centers[label] = tuple(map(fmean, zip(*training)))
        for a, b in combinations(centers, 2):
            both = []
            for correct, rival in ((a, b), (b, a)):
                hits = []
                for row, x in labels[correct][1]:
                    credit = credit_for(x, centers[correct], centers[rival])
                    hits.append(credit)
                    covered.add(row)
                    if details:
                        print("decision", unit, day, correct, rival, row, credit)
                both.append(fmean(hits))
            scores[unit, day, a, b] = fmean(both)
    return scores, covered


def by_date(scores):
    by_day = defaultdict(list)
    for (_, day, _, _), score in scores.items():
        by_day[day].append(score)
    return {day: fmean(v) for day, v in sorted(by_day.items())}


def report(name, records, split="date", kind=None, details=False):
    tables = []
    for feature in ("raw", "duration", "shape"):
        groups = group(records, feature, kind)
        scores, covered = evaluate(groups, split, details and feature == "raw")
        tables.append(scores)
    results = list(map(by_date, tables))
    eligible = sum(len(bundle[1]) for labels in groups.values() for bundle in labels.values())
    print(name, "eligible", eligible, "covered", len(covered), "pairs", len(scores),
          "dates", len(results[0]), "units", sorted({key[0] for key in scores}))
    if not scores:
        return
    if name == "primary":
        types = evaluate(group(records, "type"))[0]
        print(f"  repertoire={fmean(by_date(types).values()):.8f}")
        with (HERE / "identity-pairs.csv").open(newline="") as stream:
            expected = {}
            for r in csv.DictReader(stream):
                key = r["unit"], r["date"], r["id1"], r["id2"]
                expected[key] = r
        if scores.keys() != expected.keys():
            raise ValueError("Check the set of caller pairs")
        for key, r in expected.items():
            sizes = [len(groups[key[:2]][label][1]) for label in key[2:]]
            if sizes != [int(r["n1"]), int(r["n2"])] or any(
                abs(t[key] - float(r[col])) > TOL
                for t, col in zip(tables, ("raw", "duration", "shape"))
            ):
                raise ValueError(f"Check pair {key}")
    print("  raw duration shape", *(f"{fmean(t.values()):.8f}" for t in results))
    for day in results[0]:
        print(" ", day, *(f"{t[day]:.8f}" for t in results))
    if details:
        for key in scores:
            u, d, a, b = key
            print("pair", name, *key, *(len(groups[u, d][label][1]) for label in (a, b)),
                  *(f"{t[key]:.10f}" for t in tables))


def primary_checks(groups):
    scores, _ = evaluate(groups)
    observed = fmean(by_date(scores).values())
    for axis, title in enumerate(("unit", "date")):
        results = {}
        for value in sorted({k[axis] for k in groups}):
            reduced = {k: v for k, v in groups.items() if k[axis] != value}
            remaining = by_date(evaluate(reduced)[0])
            if remaining:
                results[value] = fmean(remaining.values())
        if results:
            print("Omit", title, min(results.values()), max(results.values()))
            if axis == 0:
                print(results)
    rng = Random(1701)
    null = [fmean(by_date(evaluate(shuffle(groups, rng))[0]).values()) for _ in range(1999)]
    count = 1 + sum(score >= observed - TOL for score in null)
    print(f"Refitted permutations mean={fmean(null):.8f} tail={count}/2000")


def later(root, records):
    earlier = {(u, who) for u, _, who, _, _, _ in records}
    present, starts, targets = defaultdict(set), defaultdict(list), []
    rows = load(root, "S22/dswp-2014-2016-retagged-maor-2025.csv")
    for i, row in enumerate(rows, 2):
        key = row["Unit"], row["IDN"]
        tag, start = row["REC"][:6], float(row["TsTo"])
        starts[tag].append((i, start))
        if (key in earlier and row["Focal"] == "1.0" and int(row["nClicks"]) == 5
                and all(float(row[f"ICI{k}"] or 0) > 0 for k in range(1, 5))):
            # Both tag suffixes on a day share the year and day-of-year code.
            present[row["Date"][-4:], row["REC"][:5], row["Unit"]].add(row["IDN"])
            if tag in ("sw100a", "sw100b"):
                gaps = tuple(float(row[f"ICI{k}"]) for k in range(1, 5))
                targets.append((i, tag, start, key[1], gaps))
    print("S22 recurring labels on five-click calls", len(set().union(*present.values())))
    print("S22 candidate pairs", [(key, a, b) for key, ids in sorted(present.items())
                                  for a, b in combinations(sorted(ids), 2)])
    selected, separated = [], []
    for i, tag, start, label, gaps in targets:
        others = [t for j, t in starts[tag] if j != i]
        if any(start <= t <= start + sum(gaps) for t in others):
            continue
        if any(peer != tag and max(abs(a-b) for a, b in zip(gaps, other)) < .002
               for _, peer, _, _, other in targets):
            continue
        selected.append((i, tag, start, label, gaps))
        if start >= 60 and not any(start-60 <= t < start for t in others):
            separated.append(selected[-1])
    for feature in ("raw", "duration", "shape"):
        training = group(records, feature)
        centers = {who: tuple(map(fmean, zip(*(labels[who][0]
                   for (unit, _), labels in training.items() if unit == "J" and who in labels))))
                   for who in ("5979", "5981")}
        for name, calls in (("all", targets), ("filtered", selected), ("separated", separated)):
            test = group([("J", "2015-04-10", who, "", i, x) for i, _, _, who, x in calls], feature)
            labels = test.get(("J", "2015-04-10"), {})
            rate = {}
            for who, rival in (("5979", "5981"), ("5981", "5979")):
                if who in labels:
                    hits = [credit_for(x, centers[who], centers[rival]) for _, x in labels[who][1]]
                    rate[who] = sum(hits), len(hits)
            score = fmean(n/d for n, d in rate.values()) if len(rate) == 2 else None
            print("Transfer", name, feature, rate, score)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    records = catalogue(load(args.root, "S01/DominicaCodas.csv"))
    report("primary", records, details=args.details)
    for split in ("year", "two", "earlier"):
        report(split, records, split=split, details=args.details)
    for form in ("5R1", "1+1+3"):
        report(form, records, kind=form, details=args.details)
    later(args.root, records)
    primary_checks(group(records))
