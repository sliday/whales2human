#!/usr/bin/env python3
"""Crosswalk sharp IDcall cases to S28V by complete interval vectors."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path
import sys

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from idcall_w04 import load

TOLERANCE = Decimal("0.0001")
IDCALL_HASH = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
S28V_HASH = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"


def load_s28v(path):
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = workbook["FULL"]
    rows = sheet.iter_rows(values_only=True)
    headers = [str(value).strip() for value in next(rows)]
    records = []
    for index, values in enumerate(rows, 2):
        row = dict(zip(headers, values))
        nclicks = int(row["NumClicks"])
        if nclicks < 4:
            continue
        gaps = tuple(Decimal(str(row[f"ICI{i}"])) for i in range(1, nclicks))
        if any(gap <= 0 for gap in gaps):
            continue
        records.append({"source_row": index, "recording": str(row["REC"]),
                        "coda": str(row["coda#"]), "nclicks": nclicks, "gaps": gaps,
                        "date": f"{int(row['Year']):04d}-{int(row['Month']):02d}-{int(row['Day']):02d}"})
    workbook.close()
    return records


def is_sharp(gaps):
    first, second, third = gaps[:3]
    return (first >= Decimal("0.220") and second >= Decimal("0.220")
            and Decimal("0.015") <= third < Decimal("0.160")
            and 3 * third < (first + second) / 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("idcall", type=Path)
    parser.add_argument("s28v", type=Path)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--reverse-csv", type=Path, required=True)
    args = parser.parse_args()
    import hashlib
    for path, expected, label in ((args.idcall, IDCALL_HASH, "IDcall"), (args.s28v, S28V_HASH, "S28V")):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != expected:
            raise SystemExit(f"{label} hash mismatch: {digest}")
    codas, _ = load(args.idcall)
    idcall = [row for row in codas if row.sharp]
    s28v = load_s28v(args.s28v)
    results = []
    for row in idcall:
        candidates = []
        for other in s28v:
            if other["nclicks"] != row.nclicks:
                continue
            differences = [abs(a - b) for a, b in zip(row.gaps, other["gaps"])]
            if differences and max(differences) <= TOLERANCE:
                candidates.append({**other, "max_difference_ms": max(differences) * 1000})
        status = "unique" if len(candidates) == 1 else "ambiguous" if candidates else "unmatched"
        results.append({"idcall_row": row.row, "idcall_date": row.date, "idcall_coda": row.codanum,
                        "nclicks": row.nclicks, "hit": int(row.nclicks >= 7),
                        "status": status, "candidate_count": len(candidates), "candidates": candidates})
    fields = ["idcall_row", "idcall_date", "idcall_coda", "nclicks", "hit",
              "status", "candidate_count", "s28v_source_rows", "s28v_recording_coda", "max_difference_ms"]
    with args.csv.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for result in results:
            candidates = result["candidates"]
            writer.writerow({key: result[key] for key in fields if key in result} | {
                "s28v_source_rows": ";".join(str(c["source_row"]) for c in candidates),
                "s28v_recording_coda": ";".join(f"{c['recording']}:{c['coda']}" for c in candidates),
                "max_difference_ms": ";".join(f"{c['max_difference_ms']:.6f}" for c in candidates)})
    for result in results:
        candidate_text = ",".join(str(c["source_row"]) for c in result["candidates"]) or "-"
        print(f"IDcall row {result['idcall_row']} coda {result['idcall_coda']} hit={result['hit']}: "
              f"{result['status']} S28V rows={candidate_text}")
    print(f"Sharp crosswalk: {len(results)} IDcall rows; "
          f"unique={sum(r['status']=='unique' for r in results)}, "
          f"ambiguous={sum(r['status']=='ambiguous' for r in results)}, "
          f"unmatched={sum(r['status']=='unmatched' for r in results)}; tolerance=0.1 ms on every ICI")
    print(f"Matched seven-click IDcall rows: {[r['idcall_row'] for r in results if r['hit'] and r['candidates']]}")
    represented = {c["coda"] for result in results for c in result["candidates"]}
    historical_sharp = [row for row in s28v if int(row["date"][:4]) <= 1995 and is_sharp(row["gaps"])]
    missing = []
    for other in historical_sharp:
        if other["coda"] in represented:
            continue
        candidates = []
        for row in codas:
            if row.nclicks != other["nclicks"]:
                continue
            differences = [abs(a - b) for a, b in zip(row.gaps, other["gaps"])]
            if differences and max(differences) <= TOLERANCE:
                candidates.append((row, max(differences) * 1000))
        missing.append((other, candidates))
    with args.reverse_csv.open("w", newline="") as stream:
        fields = ["s28v_source_row", "s28v_coda", "s28v_date", "nclicks", "hit",
                  "idcall_matches", "idcall_openings", "max_difference_ms"]
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for other, candidates in missing:
            writer.writerow({"s28v_source_row": other["source_row"], "s28v_coda": other["coda"],
                             "s28v_date": other["date"], "nclicks": other["nclicks"],
                             "hit": int(other["nclicks"] >= 7),
                             "idcall_matches": ";".join(row.codanum for row, _ in candidates),
                             "idcall_openings": ";".join("sharp" if row.sharp else "mild" for row, _ in candidates),
                             "max_difference_ms": ";".join(f"{difference:.6f}" for _, difference in candidates)})
    for other, candidates in missing:
        print(f"S28V sharp {other['coda']} absent from IDcall sharp set; "
              f"IDcall matches={[(row.codanum, 'sharp' if row.sharp else 'mild') for row, _ in candidates]}")
    print(f"Reverse crosswalk: {len(historical_sharp)} historical S28V sharp rows; "
          f"missing_from_IDcall_sharp={len(missing)}")


if __name__ == "__main__":
    main()
