"""Exploratory exact-coda-type and clan controls for the published Pacific W04 result."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


class Coda:
    def __init__(self, row, source_row):
        self.source_row = source_row
        self.date = row["date"]
        self.loc = row["loc"]
        self.number = row["coda_number"]
        self.coda_type = row["coda_type"]
        self.clan = row["clan_name"]
        self.clicks = int(row["nclicks"])
        self.gaps = [float(row[f"ICI{i}"]) for i in range(1, self.clicks)]
        self.kind = opening(self.gaps)
        self.seven = self.clicks >= 7
        self.peers = {}


def opening(gaps):
    if len(gaps) < 3:
        return None
    g1, g2, g3 = (round(g, 7) for g in gaps[:3])
    if g1 < .220 or g2 < .220 or not (.015 <= g3 < .160):
        return None
    return "sharp" if g3 / ((g1 + g2) / 2) < 1 / 3 else "mild"


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unexpected Pacific source checksum")
    groups = defaultdict(list)
    counts = Counter()
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for source_row, row in enumerate(csv.DictReader(stream), 2):
            coda = Coda(row, source_row)
            if coda.kind is None:
                continue
            counts[coda.kind] += 1
            groups[coda.date].append(coda)
    return groups, counts


def select_peers(sharp, mild, mode):
    candidates = []
    for peer in mild:
        if mode == "type" and peer.coda_type != sharp.coda_type:
            continue
        if mode == "clan" and (sharp.clan in ("", "#N/A") or peer.clan != sharp.clan):
            continue
        if all(max(a, b) / min(a, b) <= 1.15 for a, b in zip(sharp.gaps[:2], peer.gaps[:2])):
            distance = sum((math.log(a) - math.log(b)) ** 2 for a, b in zip(sharp.gaps[:2], peer.gaps[:2]))
            candidates.append((distance, peer))
    candidates.sort(key=lambda item: item[0])
    peers = [peer for _, peer in candidates[:3]]
    expected = sum((Fraction(int(peer.seven)) for peer in peers), Fraction(0, 1))
    if peers:
        expected /= len(peers)
    return peers, expected


def assign(groups):
    cases = []
    for date in sorted(groups):
        mild = [c for c in groups[date] if c.kind == "mild"]
        for coda in groups[date]:
            if coda.kind != "sharp":
                continue
            for mode in ("ordinary", "type", "clan"):
                coda.peers[mode] = select_peers(coda, mild, mode)
            cases.append(coda)
    return cases


def summarize(cases, mode):
    matched = [c for c in cases if c.peers[mode][0]]
    observed = sum(c.seven for c in matched)
    expected = sum((c.peers[mode][1] for c in matched), Fraction(0, 1))
    return matched, observed, expected


def write_csv(path, cases):
    fields = ["source_row", "date", "loc", "coda_number", "coda_type", "clan", "nclicks", "seven",
              "gap1", "gap2", "gap3"]
    for mode in ("ordinary", "type", "clan"):
        fields += [mode + "_peers", mode + "_peer_outcomes", mode + "_expected"]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for c in cases:
            row = {"source_row": c.source_row, "date": c.date, "loc": c.loc, "coda_number": c.number,
                   "coda_type": c.coda_type, "clan": c.clan, "nclicks": c.clicks, "seven": int(c.seven),
                   "gap1": c.gaps[0], "gap2": c.gaps[1], "gap3": c.gaps[2]}
            for mode in ("ordinary", "type", "clan"):
                peers, expected = c.peers[mode]
                row[mode + "_peers"] = ";".join(str(p.source_row) for p in peers)
                row[mode + "_peer_outcomes"] = ";".join(str(int(p.seven)) for p in peers)
                row[mode + "_expected"] = str(expected) if peers else ""
            writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_input", type=Path)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    groups, counts = load(args.csv_input)
    cases = assign(groups)
    print("Pacific openings:", dict(counts))
    for mode in ("ordinary", "type", "clan"):
        matched, observed, expected = summarize(cases, mode)
        print(f"{mode}: {observed}/{len(matched)} vs {expected} = {float(expected):.4f}; "
              f"O-E={float(Fraction(observed) - expected):+.4f}")
    for date in sorted(groups):
        current = [c for c in cases if c.date == date]
        if not current:
            continue
        parts = []
        for mode in ("ordinary", "type", "clan"):
            matched, observed, expected = summarize(current, mode)
            parts.append(f"{mode}={observed}/{len(matched)} vs {float(expected):.4f}")
        print(date, "; ".join(parts))
    for mode in ("type", "clan"):
        changed = sum([p.source_row for p in c.peers["ordinary"][0]] != [p.source_row for p in c.peers[mode][0]]
                      for c in cases)
        print(f"Changed ordinary peer list under {mode}: {changed}/{len(cases)}")
    type_matched = [c for c in cases if c.peers["type"][0]]
    ordinary_expected = sum((c.peers["ordinary"][1] for c in type_matched), Fraction(0, 1))
    changed_matched = sum([p.source_row for p in c.peers["ordinary"][0]] !=
                          [p.source_row for p in c.peers["type"][0]] for c in type_matched)
    print(f"Same 14 cases, ordinary reference: {sum(c.seven for c in type_matched)}/{len(type_matched)} "
          f"vs {ordinary_expected} = {float(ordinary_expected):.4f}; "
          f"changed peers={changed_matched}")
    type_lengths = defaultdict(set)
    for codas in groups.values():
        for coda in codas:
            type_lengths[coda.coda_type].add(coda.clicks)
    print("Answer-conditioned coda_type click counts:",
          {name: sorted(lengths) for name, lengths in sorted(type_lengths.items())})
    if args.details:
        for c in cases:
            print(c.source_row, c.date, c.loc, c.number, c.clicks, c.coda_type, c.clan,
                  {mode: ([p.source_row for p in c.peers[mode][0]], str(c.peers[mode][1]))
                   for mode in ("ordinary", "type", "clan")})
    if args.csv:
        write_csv(args.csv, cases)
    print("EXPLORATORY sensitivity; no new transfer decision")


if __name__ == "__main__":
    main()
