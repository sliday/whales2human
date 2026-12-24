"""Replay the frozen paired-view half-interval check on the pinned S19A CSV."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
import runpy
from statistics import mean, median


# #768 supplies the exact timing matcher and clock rounding.
MATCH = runpy.run_path(Path(__file__).with_name("pulse_portability.py"))
PIN, Row, ticks, linked = (MATCH[name] for name in ("PIN", "Row", "ticks", "linked"))
MS = MATCH["MS"]
KNOWN = "2014-119"
CHANGE = Fraction(1, 5)
HALF = Fraction(44, 100), Fraction(56, 100)
UNITY = Fraction(9, 10), Fraction(11, 10)


def interval(value):
    number = Decimal(value or "0")
    if number.is_finite() and number > 0 and number != 65535:
        return Fraction(number)
    return None


def load(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected the pinned S19A CSV")
    tags, pulses = defaultdict(list), {}
    with path.open(encoding="utf-8", newline="") as file:
        for line, fields in enumerate(csv.DictReader(file), 2):
            tag, count = fields["Tag"], int(fields["nClicks"])
            day = fields["Date"][-4:] + "-" + tag[2:5]
            gaps = tuple(ticks(fields[f"ICI{i}"]) for i in range(1, count)) if 4 <= count <= 41 else ()
            if gaps and min(gaps) <= 0:
                gaps = ()
            tags[tag].append(Row(line, day, tag, ticks(fields["TsTo"]), gaps, fields["REC"], ""))
            pulses[line] = tuple(interval(fields[f"IPI{i}"]) for i in range(1, min(count, 40) + 1))
    return {tag: sorted(rows, key=lambda r: (r.start, r.line)) for tag, rows in tags.items()}, pulses


def transitions(tags, tolerance, reverse=False):
    all_links, stats = [], Counter()
    for a, b in combinations(sorted(tags), 2):
        left, right = tags[a], tags[b]
        if left[0].day != right[0].day:
            continue
        tested = [r._replace(gaps=r.gaps[::-1]) for r in right] if reverse else right
        unique, kept = linked(left, tested, tolerance)
        stats.update(reciprocal=unique, local_clock=len(kept))
        all_links.extend(kept)

    uses = Counter(r.line for link in all_links for r in link)
    by_pair = defaultdict(list)
    for a, b in all_links:
        if uses[a.line] == uses[b.line] == 1:
            by_pair[a.tag, b.tag].append((a, b))
        else:
            stats["multiple_tags"] += 1
    if reverse:
        return [], stats

    positions = {r.line: i for rows in tags.values() for i, r in enumerate(rows)}
    tied = Counter((r.tag, r.start) for rows in tags.values() for r in rows)
    kept = []
    for links in by_pair.values():
        links.sort(key=lambda pair: (pair[0].start, pair[0].line))
        for first, second in pairwise(links):
            both = tuple(zip(first, second))
            if any(positions[y.line] != positions[x.line] + 1 for x, y in both):
                stats["nonadjacent"] += 1
            elif any(tied[r.tag, r.start] != 1 for r in (*first, *second)):
                stats["tied_start"] += 1
            elif any(not x.rec or x.rec != y.rec for x, y in both):
                stats["rec_boundary"] += 1
            elif any(x.marks[-1] >= y.start or y.start - x.start > 15000 * MS for x, y in both):
                stats["gap_or_overlap"] += 1
            elif abs((second[0].start - first[0].start) - (second[1].start - first[1].start)) > 20 * MS:
                stats["clock_gap"] += 1
            else:
                kept.append((first, second))
    return sorted(kept, key=lambda t: (t[0][0].day, t[0][0].tag, t[0][1].tag,
                                       t[0][0].start, t[0][0].line)), stats


def lanes(pair, pulses):
    indexed = list(enumerate(zip(*(pulses[r.line] for r in pair))))
    return tuple([values for i, values in indexed if i % 2 == parity and None not in values]
                 for parity in (0, 1))


def medians(clicks):
    return tuple(map(median, zip(*clicks)))


def changes(codas):
    return tuple(abs(x - y) >= CHANGE for x, y in zip(*map(medians, codas)))


def candidate(odd):
    proposals = []
    for coda, clicks in enumerate(odd):
        a, b = medians(clicks)
        if a == b:
            continue
        low, high = (0, 1) if a < b else (1, 0)
        ratio = median(p[low] / p[high] for p in clicks)
        if HALF[0] <= ratio <= HALF[1]:
            proposals.append((coda, low, high))
    if len(proposals) != 1:
        return None
    coda, low, high = proposals[0]
    ratio = median(p[low] / p[high] for p in odd[1 - coda])
    return proposals[0] if UNITY[0] <= ratio <= UNITY[1] else None


def errors(odd, even, coda, low, high):
    offset = median(p[high] - p[low] for p in odd[coda])
    losses, flags = [], []
    for multiplier, addition in ((1, 0), (2, 0), (1, offset)):
        adjusted = []
        for click in even[coda]:
            values = list(click)
            values[low] = click[low] * multiplier + addition
            adjusted.append(values)
        losses.append(mean(abs(p[high] - p[low]) for p in adjusted))
        codas = list(even)
        codas[coda] = adjusted
        flags.append("".join(str(int(flag)) for flag in changes(codas)))
    return tuple(losses), tuple(flags)


def estimate(values):
    return tuple(map(mean, zip(*values)))


def printed(values):
    return ",".join(f"{float(x):.6f}" for x in values)


def report(data, pulses):
    counts, scores, disjoint, used = defaultdict(Counter), defaultdict(list), defaultdict(list), set()
    for pair in data:
        first = pair[0][0]
        day = first.day
        odd, even = zip(*(lanes(coda, pulses) for coda in pair))
        if min(map(len, (*odd, *even))) < 2:
            counts[day]["ipi_coverage"] += 1
            continue
        flags = changes(odd)
        label = ("stable", "dispute", "both")[sum(flags)]
        counts[day][label] += 1
        option = candidate(odd)
        if option:
            counts[day][label + "_half"] += 1
        lines = tuple(row.line for coda in pair for row in coda)
        if label == "dispute":
            print("dispute", day, *lines, "view", flags.index(True) + 1, "candidate", option)
        if label != "dispute" or option is None or not flags[option[1]]:
            continue
        losses, held_flags = errors(odd, even, *option)
        scores[day].append(losses)
        if not used.intersection(lines):
            disjoint[day].append(losses)
            used.update(lines)
        print("score", day, *lines, printed(losses), ",".join(held_flags))

    for day, counts_for_day in sorted(counts.items()):
        estimates = scores[day]
        print("day", day, dict(sorted(counts_for_day.items())), "scored", len(estimates),
              printed(estimate(estimates)) if estimates else "NA")
    for label, result in (("primary", scores), ("disjoint", disjoint)):
        means = {day: estimate(v) for day, v in sorted(result.items()) if v and day != KNOWN}
        pooled = [losses for day in means for losses in result[day]]
        total = estimate(means.values())
        omissions = {day: estimate(x for key, x in means.items() if key != day) for day in means}
        if len(pooled) < 6 or len(means) < 2:
            verdict = "insufficient"
        elif min(total[0] - total[1], total[2] - total[1]) >= Fraction(1, 100) and all(
            a > b and c > b for a, b, c in omissions.values()
        ):
            verdict = "passes"
        else:
            verdict = "fails"
        print(label, "scored", len(pooled), "dates", len(means), "day MAE", printed(total) or "NA",
              "pooled MAE", printed(estimate(pooled)) or "NA", verdict)
        for day, omitted in omissions.items():
            print("omit", day, printed(omitted) or "NA")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    tags, pulses = load(args.csv)
    for tolerance in (2, 1):
        data, stats = transitions(tags, tolerance)
        print("gap tolerance ms", tolerance, "transitions", len(data), dict(sorted(stats.items())))
        report(data, pulses)
    _, stats = transitions(tags, 2, reverse=True)
    print("reversed gap decoy", dict(sorted(stats.items())))


if __name__ == "__main__":
    main()
