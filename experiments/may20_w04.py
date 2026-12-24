"""Exploratory W04 subset reanalysis on the original 2018-05-20 May encounter."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

PARTS = {
    "sw140a": [2, 3, 15, 16],
    "sw140b": [7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38],
}
MODES = ("ordinary", "tag")


@dataclass(frozen=True)
class Coda:
    sheet: str
    row: int
    day: str
    tag: str
    gaps: tuple[float, ...]
    nclicks: int
    sharp: bool

    @property
    def seven(self):
        return int(self.nclicks >= 7)

    @property
    def key(self):
        return f"{self.sheet}:{self.row}"


@dataclass
class Case:
    sharp: Coda
    peers: dict = None
    expected: dict = None

    def assign(self, mode, peers):
        self.peers[mode] = tuple(peers)
        self.expected[mode] = (Fraction(sum(peer.seven for peer in peers), len(peers))
                               if peers else Fraction(0))


def verify_sources(folder):
    selected = {f"{tag}_Coda_{part}.xls" for tag, parts in PARTS.items() for part in parts}
    hashes = {}
    for line in (Path(__file__).with_name("inputs.sha256")).read_text().splitlines():
        checksum, name = line.split(maxsplit=1)
        if name.startswith("S04/") and Path(name).name in selected:
            hashes[Path(name).name] = checksum
    if set(hashes) != selected:
        raise ValueError("May 20 worksheet checksum inventory is incomplete")
    for name, checksum in hashes.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != checksum:
            raise ValueError(f"{name} differs from the pinned May release")


def load(folder):
    import xlrd
    verify_sources(folder)
    seen = defaultdict(list)
    counts = Counter()
    calls = []
    for tag, parts in PARTS.items():
        for part in sorted(parts, key=str):
            name = f"{tag}_Coda_{part}.xls"
            sheet = xlrd.open_workbook(str(folder / name)).sheet_by_index(0)
            for index in range(1, sheet.nrows):
                times = [float(value) for value in sheet.row_values(index)[4:] if value != ""]
                raw = tuple(b - a for a, b in pairwise(times))
                if len(raw) < 3:
                    continue
                previous = seen[len(raw)]
                if any(tag != other and max(abs(a - b) for a, b in zip(raw, old)) < .002
                       for other, old in previous):
                    counts["duplicate_views"] += 1
                    continue
                previous.append((tag, raw))
                gaps = tuple(round(value, 7) for value in raw)
                if any(value <= 0 for value in gaps):
                    counts["nonpositive"] += 1
                    continue
                first, second, third = gaps[:3]
                if first < .220 or second < .220 or not .015 <= third < .160:
                    continue
                sharp = third / ((first + second) / 2) < 1 / 3
                counts["sharp" if sharp else "mild"] += 1
                calls.append(Coda(name, index + 1, "2018-05-20", tag, gaps, len(gaps) + 1, sharp))
    return calls, counts


def select_peers(case, candidates):
    options = []
    for peer in candidates:
        if any(max(a, b) / min(a, b) > 1.15 for a, b in zip(case.gaps[:2], peer.gaps[:2])):
            continue
        distance = sum(math.log(a / b) ** 2 for a, b in zip(case.gaps[:2], peer.gaps[:2]))
        options.append((distance, peer.sheet, peer.row, peer))
    return [item[-1] for item in sorted(options)[:3]]


def score(cases, mode):
    matched = [case for case in cases if case.peers[mode]]
    observed = sum(case.sharp.seven for case in matched)
    expected = sum((case.expected[mode] for case in matched), Fraction(0))
    return len(matched), observed, expected


def write_csv(path, cases):
    fields = ["sheet", "source_row", "tag", "gap1", "gap2", "gap3", "nclicks", "reached7"]
    for mode in MODES:
        fields += [f"{mode}_peers", f"{mode}_outcomes", f"{mode}_expected_numerator",
                   f"{mode}_expected_denominator"]
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fields, lineterminator="\n")
        writer.writeheader()
        for case in cases:
            sharp = case.sharp
            row = {"sheet": sharp.sheet, "source_row": sharp.row, "tag": sharp.tag,
                   "gap1": sharp.gaps[0], "gap2": sharp.gaps[1], "gap3": sharp.gaps[2],
                   "nclicks": sharp.nclicks, "reached7": sharp.seven}
            for mode in MODES:
                row.update({f"{mode}_peers": ";".join(peer.key for peer in case.peers[mode]),
                            f"{mode}_outcomes": ";".join(str(peer.seven) for peer in case.peers[mode]),
                            f"{mode}_expected_numerator": case.expected[mode].numerator,
                            f"{mode}_expected_denominator": case.expected[mode].denominator})
            writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    calls, counts = load(args.folder)
    cases = [Case(sharp, {}, {}) for sharp in calls if sharp.sharp]
    mild = [call for call in calls if not call.sharp]
    for case in cases:
        case.assign("ordinary", select_peers(case.sharp, mild))
        case.assign("tag", select_peers(case.sharp, [peer for peer in mild if peer.tag == case.sharp.tag]))
    print(f"Opening coverage: {dict(counts)}")
    for mode in MODES:
        matched, observed, expected = score(cases, mode)
        print(f"{mode}: {observed}/{matched} vs {expected} = {float(expected):.4f}; "
              f"O-E={float(observed - expected):+.4f}")
        changed = sum(case.peers[mode] != case.peers["ordinary"] for case in cases)
        print(f"  changed peer lists versus ordinary: {changed}/{len(cases)}")
        for tag in sorted({case.sharp.tag for case in cases}):
            subset = [case for case in cases if case.sharp.tag == tag]
            n, obs, exp = score(subset, mode)
            print(f"  {tag}: {obs}/{n} vs {float(exp):.4f}")
    if args.details:
        for case in cases:
            sharp = case.sharp
            print(f"CASE {sharp.key}; tag={sharp.tag}; n={sharp.nclicks}; hit={sharp.seven}; "
                  f"ordinary={[(peer.key, peer.seven) for peer in case.peers['ordinary']]}; "
                  f"tag_peers={[(peer.key, peer.seven) for peer in case.peers['tag']]}")
    if args.csv:
        write_csv(args.csv, cases)


if __name__ == "__main__":
    main()
