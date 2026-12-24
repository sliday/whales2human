"""Exploratory broad-repertoire controls for the PR #28 Caribbean W04 transfer.

Standard-library XLSX reader; no source code or macros are executed.
"""
import argparse
import csv
import hashlib
import math
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

SHA256 = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
SPENT_DAYS = {(2018, 5, 20), (2018, 5, 23)}
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


class Coda:
    def __init__(self, row, key):
        self.key = key
        self.coda = row["coda#"]
        self.rec = row["REC"]
        self.unit = row.get("SGUnit") or row.get("FVUnit") or ""
        self.fvgrp = row.get("FVgrp") or ""
        self.oldgrp = row.get("FVgvOLD") or ""
        self.clicks = int(float(row["NumClicks"]))
        ici = [float(row.get(f"ICI{i}") or 0) for i in range(1, 41)]
        self.gaps = ici[:self.clicks - 1]
        self.kind = opening(self.gaps)
        self.seven = self.clicks >= 7
        self.peers = {}

    def group(self, field):
        return self.fvgrp if field == "fvgrp" else self.oldgrp


def opening(gaps):
    if len(gaps) < 3:
        return None
    g1, g2, g3 = (round(g, 7) for g in gaps[:3])
    if g1 < .220 or g2 < .220 or not (.015 <= g3 < .160):
        return None
    return "sharp" if g3 / ((g1 + g2) / 2) < 1 / 3 else "mild"


def xlsx_rows(path, sheet):
    with zipfile.ZipFile(path) as z:
        strings = ["".join(t.text or "" for t in si.iter(NS + "t"))
                   for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si")]
        targets = {r.get("Id"): r.get("Target")
                   for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        name = next(targets[s.get(REL)] for s in ET.fromstring(z.read("xl/workbook.xml")).iter(NS + "sheet")
                    if s.get("name") == sheet)
        header = None
        with z.open("xl/" + name.lstrip("/").removeprefix("xl/")) as stream:
            for _, el in ET.iterparse(stream):
                if el.tag != NS + "row":
                    continue
                row = {}
                for c in el.iter(NS + "c"):
                    v = c.find(NS + "v")
                    if v is None:
                        continue
                    col = 0
                    for ch in re.match(r"[A-Z]+", c.get("r")).group(0):
                        col = col * 26 + ord(ch) - 64
                    row[col - 1] = strings[int(v.text)] if c.get("t") == "s" else v.text
                el.clear()
                if header is None:
                    header = [row.get(i) for i in range(max(row) + 1)]
                    continue
                yield {h: row.get(i) for i, h in enumerate(header)}


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unexpected S14 workbook checksum")
    counts = Counter()
    kept = defaultdict(list)
    groups = defaultdict(list)
    for row in xlsx_rows(path, "FULL"):
        counts["rows"] += 1
        y, m, d = int(row["Year"]), int(row["Month"]), int(row["Day"])
        if 2005 <= y <= 2016:
            counts["drop_2005_2016"] += 1
            continue
        if (y, m, d) in SPENT_DAYS or y == 2023:
            counts["drop_spent_days"] += 1
            continue
        counts["untouched_rows"] += 1
        clicks = int(float(row["NumClicks"]))
        ici = [float(row.get(f"ICI{i}") or 0) for i in range(1, 41)]
        gaps = ici[:clicks - 1] if clicks >= 1 else []
        if sum(v != 0 for v in ici) != clicks - 1 or any(v <= 0 for v in gaps):
            counts["bad_interval_count"] += 1
            continue
        key = (f"{y:04d}-{m:02d}-{d:02d}", (row.get("LocName") or "").strip() or "(blank)")
        previous = kept[key, clicks]
        if clicks >= 2 and any(rec != row["REC"] and max(abs(a - b) for a, b in zip(gaps, old)) < .002
                               for rec, old in previous):
            counts["duplicate_view"] += 1
            continue
        previous.append((row["REC"], gaps))
        counts["after_checks"] += 1
        coda = Coda(row, key)
        if coda.kind is None:
            counts["abstain"] += 1
            continue
        counts[coda.kind] += 1
        groups[key].append(coda)
    return groups, counts


def select_peers(sharp, mild, field=None):
    candidates = []
    for peer in mild:
        if field is not None and peer.group(field) != sharp.group(field):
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
    for key in sorted(groups):
        mild = [c for c in groups[key] if c.kind == "mild"]
        for coda in groups[key]:
            if coda.kind != "sharp":
                continue
            for label, field in (("ordinary", None), ("fvgrp", "fvgrp"), ("oldgrp", "oldgrp")):
                coda.peers[label] = select_peers(coda, mild, field)
            cases.append(coda)
    return cases


def summarize(cases, label):
    matched = [c for c in cases if c.peers[label][0]]
    observed = sum(c.seven for c in matched)
    expected = sum((c.peers[label][1] for c in matched), Fraction(0, 1))
    return matched, observed, expected


def write_csv(path, cases):
    fields = ["date", "location", "coda", "rec", "unit", "fvgrp", "oldgrp", "nclicks", "seven",
              "gap1", "gap2", "gap3"]
    for label in ("ordinary", "fvgrp", "oldgrp"):
        fields += [label + "_peers", label + "_peer_outcomes", label + "_expected"]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for c in cases:
            row = {"date": c.key[0], "location": c.key[1], "coda": c.coda, "rec": c.rec,
                   "unit": c.unit, "fvgrp": c.fvgrp, "oldgrp": c.oldgrp, "nclicks": c.clicks,
                   "seven": int(c.seven), "gap1": c.gaps[0], "gap2": c.gaps[1], "gap3": c.gaps[2]}
            for label in ("ordinary", "fvgrp", "oldgrp"):
                peers, expected = c.peers[label]
                row[label + "_peers"] = ";".join(p.coda for p in peers)
                row[label + "_peer_outcomes"] = ";".join(str(int(p.seven)) for p in peers)
                row[label + "_expected"] = str(expected) if peers else ""
            writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xlsx", type=Path)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    groups, counts = load(args.xlsx)
    cases = assign(groups)
    print("S14 counts:", dict(counts))
    blank_sharp = sum(c.key[1] == "(blank)" for c in cases)
    blank_mild = sum(c.key[1] == "(blank)" for codas in groups.values() for c in codas if c.kind == "mild")
    print(f"Blank location keys: {blank_sharp}/{len(cases)} sharp; {blank_mild} mild")
    for label in ("ordinary", "fvgrp", "oldgrp"):
        matched, observed, expected = summarize(cases, label)
        print(f"{label}: {observed}/{len(matched)} vs {expected} = {float(expected):.4f}; "
              f"O-E={float(Fraction(observed) - expected):+.4f}")
    for key in sorted(groups):
        current = [c for c in cases if c.key == key]
        if not current:
            continue
        parts = []
        for label in ("ordinary", "fvgrp", "oldgrp"):
            matched, observed, expected = summarize(current, label)
            parts.append(f"{label}={observed}/{len(matched)} vs {float(expected):.4f}")
        print(key[0], key[1], "; ".join(parts))
    for label in ("fvgrp", "oldgrp"):
        changed = sum([p.coda for p in c.peers["ordinary"][0]] != [p.coda for p in c.peers[label][0]]
                      for c in cases)
        print(f"Changed ordinary peer list under {label}: {changed}/{len(cases)}")
    if args.details:
        for c in cases:
            print(c.key, c.coda, c.rec, c.clicks, c.fvgrp, c.oldgrp,
                  {label: ([p.coda for p in c.peers[label][0]], str(c.peers[label][1]))
                   for label in ("ordinary", "fvgrp", "oldgrp")})
    if args.csv:
        write_csv(args.csv, cases)
    print("EXPLORATORY sensitivity; no new transfer decision")


if __name__ == "__main__":
    main()
