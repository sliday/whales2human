"""List the 14 T-1045 case files, or check their raw replays against all four tables."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from missed_inputs import DEV, OLD, manifest, report
from missed_tables import tables

KINDS = ("files", "trials", "controls", "witnesses")


def reference():
    hashes = {name: digest for digest, name in
              (line.split() for line in (HERE/"missed-results.sha256").read_text().splitlines())}
    data = {}
    for kind in KINDS:
        path = HERE/f"missed-{kind}.csv"
        if sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != hashes[path.name]:
            raise ValueError(f"Unexpected table bytes in {path.name}")
        with path.open(newline="") as f:
            data[kind] = list(csv.DictReader(f))
    return data


def select(trials, hashes):
    # Outcome-selected replays only. Never estimate the rate from these files.
    cases = {r["file"]+".flac" for r in trials if r["sample"] == "new" and
             r["repair"] == "restored" and (r["a"] or int(r["confirm"]))}
    names = cases.union(DEV, OLD)
    if len(names) != 14 or not names <= hashes.keys():
        raise ValueError("Check the set of corroborated and paired restorations")
    return sorted(names)


def compare(root, data, hashes, names):
    rows = {k: [] for k in KINDS}
    for name in names:
        sample = "dev" if name in DEV else "old" if name in OLD else "new"
        for side in "AB":
            result = report(root, name, hashes[name], side)
            tables(result, sample, **rows)
    for kind in KINDS:
        expected = [r for r in data[kind] if r["file"]+".flac" in names]
        # The CSV writer leaves an empty field for None (e.g. no feasible clock shift).
        actual = [{k: "" if v is None else str(v) for k, v in r.items()} for r in rows[kind]]
        if actual != expected:
            raise ValueError(f"Replayed {kind} differ from the committed rows")
        print(kind, len(actual), "matched")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable all checks")
    parser = argparse.ArgumentParser(description=__doc__)
    option = parser.add_mutually_exclusive_group(required=True)
    option.add_argument("--list", action="store_true", help="print FLAC names")
    option.add_argument("--check", type=Path, help="folder containing the checks directory")
    args = parser.parse_args()
    hashes = manifest()
    data = reference()
    names = select(data["trials"], hashes)
    if args.list:
        print(*names, sep="\n")
    else:
        compare(args.check, data, hashes, names)
