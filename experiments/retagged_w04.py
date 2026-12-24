"""Frozen W04 cross-annotation reproduction on retagged S01 development encounters."""
import argparse
import csv
import hashlib
import importlib.util
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("launch_closing", Path(__file__).with_name("closing.py"))
LAUNCH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LAUNCH)
DATES = LAUNCH.DATES
F04_DATES = {
    "sw091a": "2015-04-01", "sw091b": "2015-04-01",
    "sw097a": "2015-04-07", "sw100a": "2015-04-10", "sw100b": "2015-04-10",
    "sw115b": "2016-04-24", "sw133a": "2016-05-12", "sw133b": "2016-05-12",
    "sw134a": "2016-05-13",
}
LATER_DATES = {"sw103a": "2016-04-12"}
SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Coda:
    row: int
    date: str
    tag: str
    repertoire: str
    decision_tree: str
    unit: str
    nclicks: int
    gaps: tuple[float, ...]
    sharp: bool

    @property
    def reached7(self):
        return self.nclicks >= 7


@dataclass(frozen=True)
class Case:
    sharp: Coda
    peers: tuple[Coda, ...]
    expected: Fraction


def load(path, date_map=DATES):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Retagged CSV differs from the pinned Assayag et al. release")
    counts = Counter()
    groups = defaultdict(list)
    seen = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row_number, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][:6]
            if tag not in date_map or int(row["nClicks"]) < 4:
                continue
            counts["rows_ge4"] += 1
            nclicks = int(row["nClicks"])
            if any(row.get(f"ICI{i}") in (None, "") for i in range(1, nclicks)):
                counts["missing_ici_column"] += 1
                continue
            gaps = [float(row[f"ICI{i}"]) for i in range(1, nclicks)]
            if any(gap <= 0 for gap in gaps):
                counts["nonpositive_internal_gap"] += 1
                continue
            date = date_map[tag]
            previous = seen[date, len(gaps)]
            if any(tag != other and max(abs(a - b) for a, b in zip(gaps, old)) < .002
                   for other, old in previous):
                counts["duplicate_views"] += 1
                continue
            previous.append((tag, gaps))
            if min(gaps[:2]) < .220 or not .015 <= gaps[2] < .160:
                continue
            sharp = 3 * gaps[2] < (gaps[0] + gaps[1]) / 2
            counts["sharp" if sharp else "mild"] += 1
            groups[date].append(Coda(row_number, date, tag, row["guy_coda_type"],
                                     row["decision_tree_coda_type"], row["Unit"],
                                     nclicks, tuple(gaps), sharp))
    return groups, counts


def match(groups):
    cases = []
    mild = []
    for date in sorted(groups):
        for coda in groups[date]:
            if not coda.sharp:
                mild.append(coda)
                continue
            peers = sorted(
                (peer for peer in groups[date] if not peer.sharp and
                 all(coda.gaps[i] / 1.15 <= peer.gaps[i] <= coda.gaps[i] * 1.15 for i in (0, 1))),
                key=lambda peer: (sum(math.log(coda.gaps[i] / peer.gaps[i]) ** 2 for i in (0, 1)), peer.row),
            )[:3]
            expected = Fraction(sum(peer.reached7 for peer in peers), len(peers)) if peers else Fraction(0)
            cases.append(Case(coda, tuple(peers), expected))
    return cases, mild


def opening_coverage(groups):
    counts = Counter()
    for date, codas in sorted(groups.items()):
        for sharp in (coda for coda in codas if coda.sharp):
            for mode in ("ordinary", "guy", "tree"):
                peers = [peer for peer in codas if not peer.sharp and
                         (mode == "ordinary" or
                          (mode == "guy" and peer.repertoire == sharp.repertoire) or
                          (mode == "tree" and peer.decision_tree == sharp.decision_tree)) and
                         all(sharp.gaps[i] / 1.15 <= peer.gaps[i] <= sharp.gaps[i] * 1.15
                             for i in (0, 1))]
                if peers:
                    counts[mode + "_matched"] += 1
                    counts[mode + "_" + date] += 1
    return counts


def repertoire_challenge(groups, cases, field="repertoire"):
    matched = []
    for case in cases:
        sharp = case.sharp
        peers = sorted(
            (peer for peer in groups[sharp.date] if not peer.sharp and
             getattr(peer, field) == getattr(sharp, field) and
             all(sharp.gaps[i] / 1.15 <= peer.gaps[i] <= sharp.gaps[i] * 1.15 for i in (0, 1))),
            key=lambda peer: (sum(math.log(sharp.gaps[i] / peer.gaps[i]) ** 2 for i in (0, 1)), peer.row),
        )[:3]
        if peers:
            expected = Fraction(sum(peer.reached7 for peer in peers), len(peers))
            matched.append((sharp, expected))
    observed = sum(sharp.reached7 for sharp, _ in matched)
    expected = sum((reference for _, reference in matched), Fraction(0))
    return matched, observed, expected


def summarize(cases):
    matched = [case for case in cases if case.peers]
    observed = sum(case.sharp.reached7 for case in matched)
    expected = sum((case.expected for case in matched), Fraction(0))
    difference = Fraction(observed) - expected
    dates = defaultdict(lambda: [0, 0, Fraction(0)])
    for case in matched:
        values = dates[case.sharp.date]
        values[0] += 1
        values[1] += case.sharp.reached7
        values[2] += case.expected
    differences = {date: values[1] - values[2] for date, values in dates.items()}
    if len(matched) < 10 or len(dates) < 4:
        verdict = "underpowered"
    elif difference <= 1 or observed <= Fraction(5, 4) * expected:
        verdict = "failed"
    else:
        reproduces = (observed >= 2 * expected and difference >= 3 and
                      sum(value > 0 for value in differences.values()) >
                      sum(value < 0 for value in differences.values()) and
                      all(difference - value > 0 for value in differences.values()))
        verdict = "reproduces" if reproduces else "inconclusive"
    names = sorted(differences)
    values = [differences[name] for name in names]
    tail = sum(sum(sign * value for sign, value in zip(signs, values)) >= difference
               for signs in product((-1, 1), repeat=len(values))) if values else 0
    sign_flip = Fraction(tail, 2 ** len(values)) if values else Fraction(1)
    return matched, observed, expected, difference, dates, differences, verdict, sign_flip


def bootstrap(differences):
    names = sorted(differences)
    if not names:
        return Fraction(0), Fraction(0)
    rng = random.Random(20261220)
    draws = []
    for _ in range(10000):
        sampled = [names[rng.randrange(len(names))] for _ in names]
        draws.append(sum((differences[name] for name in sampled), Fraction(0)))
    draws.sort()
    return draws[249], draws[9749]


def write_csv(path, cases):
    fields = ["source_row", "date", "tag", "repertoire", "decision_tree_coda_type", "unit", "nclicks", "reached7",
              "gap1", "gap2", "gap3", "peer_rows", "peer_outcomes",
              "expected_numerator", "expected_denominator"]
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for case in cases:
            writer.writerow({
                "source_row": case.sharp.row,
                "date": case.sharp.date,
                "tag": case.sharp.tag,
                "repertoire": case.sharp.repertoire,
                "decision_tree_coda_type": case.sharp.decision_tree,
                "unit": case.sharp.unit,
                "nclicks": case.sharp.nclicks,
                "reached7": int(case.sharp.reached7),
                "gap1": case.sharp.gaps[0],
                "gap2": case.sharp.gaps[1],
                "gap3": case.sharp.gaps[2],
                "peer_rows": ";".join(str(peer.row) for peer in case.peers),
                "peer_outcomes": ";".join(str(int(peer.reached7)) for peer in case.peers),
                "expected_numerator": case.expected.numerator,
                "expected_denominator": case.expected.denominator,
            })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_input", type=Path)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--coverage", action="store_true", help="Opening-only coverage on the six F04-spent dates")
    parser.add_argument("--later-coverage", action="store_true", help="Opening-only coverage on additional sw103a")
    args = parser.parse_args()
    if args.coverage or args.later_coverage:
        date_map = LATER_DATES if args.later_coverage else F04_DATES
        label = "Later-date" if args.later_coverage else "F04-date"
        groups, counts = load(args.csv_input, date_map)
        sharp_by_date = {date: sum(coda.sharp for coda in codas) for date, codas in sorted(groups.items())}
        print(f"{label} opening-only coverage: {dict(counts)}; matches={dict(opening_coverage(groups))}; "
              f"sharp_by_date={sharp_by_date}")
        return
    groups, counts = load(args.csv_input)
    cases, mild = match(groups)
    matched, observed, expected, difference, dates, differences, verdict, sign_flip = summarize(cases)
    low, high = bootstrap(differences)
    print(f"Dominica openings: {dict(counts)}")
    print(f"Matched sharp: {observed}/{len(matched)} vs {float(expected):.4f} expected; "
          f"O-E={float(difference):+.4f}; sign-flip p={float(sign_flip):.6f}; verdict={verdict}")
    print(f"Raw seven-click: sharp={sum(case.sharp.reached7 for case in cases)}/{len(cases)}; "
          f"mild={sum(coda.reached7 for coda in mild)}/{len(mild)}")
    print(f"Whole-date bootstrap 95% descriptive interval: [{float(low):+.4f}, {float(high):+.4f}]")
    equal_observed = []
    equal_expected = []
    for date in sorted(dates):
        n, hits, reference = dates[date]
        equal_observed.append(Fraction(hits, n))
        equal_expected.append(reference / n)
        print(f"  {date}: {hits}/{n} vs {float(reference):.4f}; "
              f"difference={float(differences[date]):+.4f}; "
              f"leave-out={float(difference-differences[date]):+.4f}")
    print(f"Equal-date fractions: observed={float(sum(equal_observed)/len(dates)):.4f}; "
          f"expected={float(sum(equal_expected)/len(dates)):.4f}")
    repertoire = defaultdict(lambda: [0, 0, Fraction(0)])
    units = defaultdict(lambda: [0, 0])
    for case in cases:
        rep = repertoire[case.sharp.repertoire or "(blank)"]
        rep[0] += 1
        rep[1] += case.sharp.reached7
        rep[2] += case.expected
        unit = units[case.sharp.unit or "(blank)"]
        unit[0] += 1
        unit[1] += case.sharp.reached7
    print("Sharp repertoire counts [n,hits,expectation]:")
    for name, values in sorted(repertoire.items()):
        print(f"  {name}: [{values[0]},{values[1]},{float(values[2]):.4f}]")
    print("Sharp unit counts [n,hits]:")
    for name, values in sorted(units.items()):
        print(f"  {name}: {values}")
    secondary, secondary_observed, secondary_expected = repertoire_challenge(groups, cases)
    print(f"Exploratory same-repertoire matches: {len(secondary)}/{len(cases)}; "
          f"observed={secondary_observed}; expected={float(secondary_expected):.4f}")
    tree_secondary, tree_observed, tree_expected = repertoire_challenge(groups, cases, "decision_tree")
    print(f"Exploratory same-decision-tree-type matches: {len(tree_secondary)}/{len(cases)}; "
          f"observed={tree_observed}; expected={float(tree_expected):.4f}")
    if args.details:
        for case in cases:
            print(f"CASE {case.sharp.row}; {case.sharp.date}; {case.sharp.tag}; "
                  f"rep={case.sharp.repertoire}; n={case.sharp.nclicks}; hit={int(case.sharp.reached7)}; "
                  f"expected={case.expected}; peers={[(peer.row, int(peer.reached7)) for peer in case.peers]}")
    if args.csv:
        write_csv(args.csv, cases)


if __name__ == "__main__":
    main()
