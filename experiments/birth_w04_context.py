"""Exploratory SegmentWhale and Recording controls for birth-encounter W04."""
import argparse
import csv
import hashlib
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path

SHA256 = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"


class Coda:
    def __init__(self, row, source_row):
        self.source_row = source_row
        self.recording = row["Recording"]
        self.whale = row["SegmentWhale"]
        self.number = row["Coda"]
        values = [float(row[f"ICI{i}"]) for i in range(1, 40)]
        positive = [i for i, value in enumerate(values, 1) if value > 0]
        self.clicks = (positive[-1] + 1) if positive else 1
        self.gaps = values[:self.clicks - 1]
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
        raise ValueError("Unexpected birth-annotation checksum")
    codas = []
    counts = Counter()
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for source_row, row in enumerate(csv.DictReader(stream), 2):
            coda = Coda(row, source_row)
            if coda.kind is None:
                continue
            counts[coda.kind] += 1
            codas.append(coda)
    return codas, counts


def select_peers(sharp, mild, mode):
    candidates = []
    for peer in mild:
        if mode == "whale" and peer.whale != sharp.whale:
            continue
        if mode == "recording" and peer.recording != sharp.recording:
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


def assign(codas):
    mild = [c for c in codas if c.kind == "mild"]
    cases = [c for c in codas if c.kind == "sharp"]
    for coda in cases:
        for mode in ("ordinary", "whale", "recording"):
            coda.peers[mode] = select_peers(coda, mild, mode)
    return cases


def summarize(cases, mode):
    matched = [c for c in cases if c.peers[mode][0]]
    observed = sum(c.seven for c in matched)
    expected = sum((c.peers[mode][1] for c in matched), Fraction(0, 1))
    return matched, observed, expected


def write_csv(path, cases):
    fields = ["source_row", "recording", "whale", "coda", "nclicks", "seven"]
    for mode in ("ordinary", "whale", "recording"):
        fields += [mode + "_peers", mode + "_peer_outcomes", mode + "_expected"]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for c in cases:
            row = {"source_row": c.source_row, "recording": c.recording, "whale": c.whale, "coda": c.number,
                   "nclicks": c.clicks, "seven": int(c.seven)}
            for mode in ("ordinary", "whale", "recording"):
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
    codas, counts = load(args.csv_input)
    cases = assign(codas)
    print("Birth openings:", dict(counts))
    for mode in ("ordinary", "whale", "recording"):
        matched, observed, expected = summarize(cases, mode)
        print(f"{mode}: {observed}/{len(matched)} vs {expected} = {float(expected):.4f}; "
              f"O-E={float(Fraction(observed) - expected):+.4f}")
    for whale in sorted({c.whale for c in cases}):
        current = [c for c in cases if c.whale == whale]
        parts = []
        for mode in ("ordinary", "whale", "recording"):
            matched, observed, expected = summarize(current, mode)
            parts.append(f"{mode}={observed}/{len(matched)} vs {float(expected):.4f}")
        print("whale", whale, "; ".join(parts))
    for mode in ("whale", "recording"):
        changed = sum([p.source_row for p in c.peers["ordinary"][0]] != [p.source_row for p in c.peers[mode][0]]
                      for c in cases)
        print(f"Changed ordinary peer list under {mode}: {changed}/{len(cases)}")
    if args.details:
        for c in cases:
            print(c.source_row, c.recording, c.whale, c.number, c.clicks,
                  {mode: ([p.source_row for p in c.peers[mode][0]], str(c.peers[mode][1]))
                   for mode in ("ordinary", "whale", "recording")})
    if args.csv:
        write_csv(args.csv, cases)
    print("EXPLORATORY sensitivity; no new transfer decision")


if __name__ == "__main__":
    main()
