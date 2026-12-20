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


def evaluate(groups, split="date", details=None):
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
                        print("decision", details, unit, day, correct, rival, row, credit)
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
        scores, covered = evaluate(groups, split, name if details and feature == "raw" else None)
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


def tag_records(root, earlier, details):
    present, starts, targets, counts = defaultdict(set), defaultdict(list), [], Counter()
    by_day = defaultdict(list)
    rows = load(root, "S22/dswp-2014-2016-retagged-maor-2025.csv")
    for i, row in enumerate(rows, 2):
        tag, start = row["REC"][:6], float(row["TsTo"])
        starts[tag].append((i, start))
        if row["Focal"] != "1.0" or int(row["nClicks"]) != 5:
            counts["role or length"] += 1
            continue
        day = datetime.strptime(row["Date"][-4:] + tag[2:5], "%Y%j").date().isoformat()
        gaps = tuple(float(row[f"ICI{k}"] or 0) for k in range(1, 5))
        by_day[day].append((tag, gaps))
        label, unit = row["IDN"], row["Unit"]
        if len(label) != 4 or not label.isdigit() or label in ("0000", "9999") or unit == "ZZZ":
            counts["unknown ID"] += 1
        elif min(gaps) <= 0:
            counts["invalid"] += 1
        else:
            targets.append((unit, day, label, tag, i, start, gaps))
            if (unit, label) in earlier:
                present[day, unit].add(label)
    print("S22 recurring labels on five-click calls", len(set().union(*present.values())))
    print("S22 candidate pairs", [(key, a, b) for key, ids in sorted(present.items())
                                  for a, b in combinations(sorted(ids), 2)])
    all_marks, selected, separated = [], [], []
    for unit, day, label, tag, i, start, gaps in targets:
        item = (unit, day, label, "", i, gaps)
        all_marks.append(item)
        others = [t for j, t in starts[tag] if j != i]
        if any(start <= t <= start + sum(gaps) for t in others):
            counts["competing"] += 1
        elif any(peer != tag and max(abs(a-b) for a, b in zip(gaps, other)) < .002
                 for peer, other in by_day[day]):
            counts["double"] += 1
        else:
            selected.append(item)
            if start >= 60 and not any(start-60 <= t < start for t in others):
                separated.append(item)
            if details:
                print("selected", day, unit, label, i, tag, start)
    print("Selection", len(rows), dict(counts), "survived", len(selected))
    return {"all": all_marks, "filtered": selected, "separated": separated}


def profiles(records, feature):
    history = defaultdict(lambda: defaultdict(list))
    for (unit, _), bundle in group(records, feature).items():
        for label, (center, _) in bundle.items():
            history[unit][label].append(center)
    return {unit: {label: tuple(map(fmean, zip(*days))) for label, days in labels.items()
                   if len(days) >= 2} for unit, labels in history.items()}


def transfer(centers, sets, feature, details):
    for name, calls in sets.items():
        labels = group(calls, feature).get(("J", "2015-04-10"), {})
        rate = {}
        for who, rival in (("5979", "5981"), ("5981", "5979")):
            if who in labels:
                hits = []
                for i, x in labels[who][1]:
                    hit = credit_for(x, centers[who], centers[rival])
                    hits.append(hit)
                    if details and name == "filtered":
                        print("transfer decision", feature, who, i, hit)
                rate[who] = sum(hits), len(hits)
        score = fmean(n/d for n, d in rate.values()) if len(rate) == 2 else None
        print("Transfer", name, feature, rate, score)


def roster(centers, selected, feature, frequencies, details):
    days, april = defaultdict(Counter), defaultdict(list)
    skipped = Counter()
    for (unit, day), bundle in group(selected, feature).items():
        choices = centers.get(unit, {})
        if len(choices) < 2:
            skipped[unit] += sum(len(rows) for _, rows in bundle.values())
            continue
        popular = max(frequencies[unit, k] for k in choices)
        leaders = [k for k in choices if frequencies[unit, k] == popular]
        for label, (_, rows) in bundle.items():
            known = label in choices
            category = "known" if known else "unseen"
            counts = days[category, day]
            for i, x in rows:
                distances = sorted((sum(abs(a-b) for a, b in zip(x, c)), k)
                                   for k, c in choices.items())
                best = distances[0][0]
                winners = [k for d, k in distances if d-best <= TOL]
                hit = int(label in winners)/len(winners)
                if day == "2015-04-10" and unit == "J":
                    april[label].append(hit)
                answer = len(winners) == 1 and 2*best <= distances[1][0] + TOL
                counts.update(n=1, correct=hit, uniform=int(known)/len(choices),
                              frequent=int(label in leaders)/len(leaders))
                if feature == "raw" and answer:
                    counts.update(answered=1, right=hit)
                if details:
                    print("roster", feature, day, unit, label, i, category,
                          ",".join(winners), hit, answer if feature == "raw" else "-")
    print("Roster", feature, "unsupported", dict(skipped))
    print("  April pair with full roster", {k: (sum(v), len(v)) for k, v in april.items()},
          "balanced", fmean(map(fmean, april.values())))
    for category in ("known", "unseen"):
        total = Counter()
        accuracy, uniform = [], []
        for (status, day), counts in sorted(days.items()):
            if status == category:
                total.update(counts)
                accuracy.append(counts["correct"]/counts["n"])
                uniform.append(counts["uniform"]/counts["n"])
                print("  ", day, dict(counts))
        print("  total", category, dict(total))
        if len(accuracy) > 1:
            gains = [a-b for a, b in zip(accuracy, uniform)]
            omit = [(sum(gains)-x)/(len(gains)-1) for x in gains]
            print("  equal dates", fmean(accuracy), "vs", fmean(uniform),
                  "gain after omissions", min(omit), max(omit))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--drop-disputed", action="store_true",
                        help="Remove both labels for the duplicate in S01 rows 3382 and 3387.")
    args = parser.parse_args()
    records = catalogue(load(args.root, "S01/DominicaCodas.csv"))
    if args.drop_disputed:
        records = [r for r in records if r[4] not in (3382, 3387)]
        print("After excluding disputed labels", len(records))
    report("without-disputed" if args.drop_disputed else "primary", records, details=args.details)
    for split in ("year", "two", "earlier"):
        report(split, records, split=split, details=args.details)
    for form in ("5R1", "1+1+3"):
        report(form, records, kind=form, details=args.details)
    frequencies = Counter((u, who) for u, _, who, _, _, _ in records)
    sets = tag_records(args.root, frequencies, args.details)
    for feature in ("raw", "duration", "shape"):
        centers = profiles(records, feature)
        transfer(centers["J"], sets, feature, args.details)
        roster(centers, sets["filtered"], feature, frequencies, args.details)
    primary_checks(group(records))
