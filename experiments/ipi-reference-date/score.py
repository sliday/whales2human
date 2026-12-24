"""Replay the frozen T02 common-reference-date comparison."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean, median

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = dict(zip(
    "106 114 119 061 078 085 090 091 097 100 103 115 133 134".split(),
    ("2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 "
     "2015-03-26 2015-03-31 2015-04-01 2015-04-07 2015-04-10 "
     "2016-04-12 2016-04-24 2016-05-12 2016-05-13").split(),
))


@dataclass(frozen=True)
class Track:
    tag: str
    day: str
    name: str
    ipi: Decimal


def complete_values(row, fields):
    try:
        values = [Decimal(row[field]) for field in fields]
    except InvalidOperation:
        return []
    return values if all(x.is_finite() and x > 0 for x in values) else []


def tracks(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S19A digest differs from plan")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    ids = Counter(r["codaNUM2018"] for r in rows)
    groups = defaultdict(list)
    counts = Counter()
    for line, row in enumerate(rows, 2):
        if (row["Focal"], row["Whale"]) != ("1.0", "1"):
            continue
        tag = row["Tag"]
        counts["focal"] += 1
        try:
            length = int(row["nClicks"])
        except ValueError:
            length = 0
        gaps = complete_values(row, (f"ICI{i}" for i in range(1, length))) if 3 <= length <= 41 else []
        if not gaps:
            counts["invalid gaps or length"] += 1
            continue
        groups[DATES[tag[2:5]], length].append((line, row, gaps))
    disputed = set()
    for group in groups.values():
        for (i, left, a), (j, right, b) in combinations(group, 2):
            if left["Tag"] != right["Tag"] and all(abs(x-y) <= Decimal(".002") for x, y in zip(a, b)):
                disputed.update((i, j))
    by_tag = defaultdict(list)
    for group in groups.values():
        for line, row, _ in group:
            key, name = row["codaNUM2018"], row["Name"]
            pulses = complete_values(row, ("IPI1", "IPI2", "IPI3"))
            if line in disputed:
                counts["disputed"] += 1
            elif not key or ids[key] != 1:
                counts["invalid ID"] += 1
            elif not name or name == "UNID":
                counts["unnamed"] += 1
            elif not pulses or not all(1 <= x <= 7 for x in pulses):
                counts["invalid IPI"] += 1
            else:
                by_tag[row["Tag"]].append((name, median(pulses)))
                counts["eligible series pre-tag"] += 1
    result = []
    for tag, series in sorted(by_tag.items()):
        names = {name for name, _ in series}
        if len(series) < 5 or len(names) != 1:
            counts["series on rejected tags"] += len(series)
            continue
        result.append(Track(tag, DATES[tag[2:5]], names.pop(), median(ipi for _, ipi in series)))
    print("input", len(rows), "tags/dates", len({r["Tag"] for r in rows}), len(DATES), dict(counts))
    print("retained tracks (tag, name, series):",
          " ".join(f"{t.tag}:{t.name}:{len(by_tag[t.tag])}" for t in result))
    return result


def triples(pool, matched):
    for q in pool:
        for p in pool:
            if p.day == q.day or p.name != q.name:
                continue
            negatives = (n for n in pool if n.day != q.day and n.name != q.name)
            options = [(q, p, n) for n in negatives if not matched or n.day == p.day]
            if options:
                yield q, p, options


def macro(rows):
    by_positive = defaultdict(list)
    for (q, p, _), value in rows:
        by_positive[q, p].append(value)
    by_query = defaultdict(list)
    for (q, _), values in by_positive.items():
        by_query[q].append(mean(values))
    by_name = defaultdict(list)
    for q, values in by_query.items():
        by_name[q.name].append(mean(values))
    return mean(mean(values) for values in by_name.values()) if by_name else None


def distance(a, b):
    return abs(a.ipi - b.ipi)


def ranking(triple):
    q, p, n = triple
    a, b = distance(q, p), distance(q, n)
    return (1 + (a < b) - (a > b)) / 2


def verify(pool, eligible):
    pairs = [(a, b, distance(a, b)) for a, b in combinations(pool, 2) if a.day != b.day]

    @cache
    def cutoff(days, names):
        fit = [(d, a.name == b.name) for a, b, d in pairs
               if {a.day, b.day}.isdisjoint(days) and {a.name, b.name}.isdisjoint(names)]
        positives = sum(y for _, y in fit)
        negatives = len(fit) - positives
        if not positives or not negatives:
            return None
        best, chosen = positives * negatives, Decimal(-1)
        for candidate in sorted({d for d, _ in fit}):
            tp = sum(y and d <= candidate for d, y in fit)
            tn = sum(not y and d > candidate for d, y in fit)
            score = tp * negatives + tn * positives
            if score > best:
                best, chosen = score, candidate
        return chosen

    results = []
    for q, p, n in eligible:
        days = frozenset({q.day, p.day})
        a = cutoff(days, frozenset())
        b = cutoff(days, frozenset({q.name, n.name}))
        if a is None or b is None:
            continue
        yes, no = distance(q, p), distance(q, n)
        results.append(((q, p, n), a, b, (yes <= a, no > a), (yes <= b, no > b)))
    return results


def show(values):
    return " ".join("-" if n is None else f"{n:.6f}" for n in values)


def run(pool, label, detail=False):
    matched_blocks = list(triples(pool, matched=True))
    paired = {(q, p) for q, p, _ in matched_blocks}
    matched = [t for _, _, options in matched_blocks for t in options]
    unmatched = [t for q, p, options in triples(pool, matched=False) if (q, p) in paired for t in options]
    rank = [(t, ranking(t)) for t in matched]
    fitted = verify(pool, matched)
    hit_rates = [macro((row[0], row[i][j]) for row in fitted) for i in (3, 4) for j in (0, 1)]
    date_score = macro((t, sum(date) / 2) for t, _, _, date, _ in fitted)
    name_score = macro((t, sum(name) / 2) for t, _, _, _, name in fitted)
    scores = (macro(rank), macro((t, ranking(t)) for t in unmatched), date_score, name_score)

    def support(sample):
        return (len({q.name for q, _, _ in sample}),
                len({tuple(sorted((q.day, p.day))) for q, p, _ in sample}))

    print(label, len(matched), len(unmatched), len(fitted), support(matched),
          support([row[0] for row in fitted]),
          show(scores))
    if detail:
        print("Matched tags/dates", len({t.tag for x in matched for t in x}),
              len({t.day for x in matched for t in x}),
              "win/tie/loss", dict(sorted(Counter(v for _, v in rank).items())),
              "sensitivity/specificity", show(hit_rates))
        unmatched_losses = [(q.tag, p.tag, n.tag, ranking((q, p, n)))
                            for q, p, n in unmatched if ranking((q, p, n)) < 1]
        print("Unmatched nonwins (query, positive, negative, score)", unmatched_losses)
        fitted_by_triple = {row[0]: row[1:] for row in fitted}
        for t, score in rank:
            q, p, n = t
            print("triple", q.tag, p.tag, n.tag, q.name, n.name, score,
                  "verification", fitted_by_triple.get(t, "no calibration"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    pool = tracks(parser.parse_args().csv)
    print("column order: matched N, unmatched N, paired calibration N, matched support "
          "(names/date-pairs), calibrated support, matched rank, unmatched rank, date-only "
          "balanced accuracy, date-plus-name balanced accuracy")
    run(pool, "all", detail=True)
    run([t for t in pool if t.tag != "sw106a"], "omit sw106a")
    for name in sorted({t.name for t in pool}):
        run([t for t in pool if t.name != name], f"omit {name}")
    for day in sorted(DATES.values()):
        run([t for t in pool if t.day != day], f"omit {day}")


if __name__ == "__main__":
    main()
