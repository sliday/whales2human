"""Usage: python3 -I experiments/hawaii_codas_false_alarms.py [--workbook DetectionData.xlsx]

False alarms of the finder of hawaii-codas.csv, 6 h or more from any sperm whale detection of the same ship.
Prints the numbers of "Far from sperm whales it fails" in hawaii-codas-card.md from committed tables, no audio.
The rows in these tables are not codas: do not add them to hawaii-codas.csv. --workbook also checks the times and
species against NOAA's workbook (S08); it needs openpyxl.
"""

import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hawaii_codas_other_species import SHEETS, SPERM  # noqa: E402
from hawaii_codas_score import GOOD, kappa, read, share  # noqa: E402

PLAN = "48d9187ef8e0edcf69f7d4958d523e05e63013dc76dd042c9696d863bb82c7ca"
RULE, ENDFIRE = "false alarm check: rule", "false alarm check: likely endfire"
FAR = timedelta(hours=6)


def ship(row):
    return row["unit"].split("-u")[1][:4]


def moment(row):
    return datetime.fromisoformat(row["unit"][:10]) + timedelta(seconds=float(row["start"]))


def check_far(rows, sperm):
    """sperm: (ship, start, end). Every row lies 6 h or more from each of them."""
    for r in rows:
        t = moment(r)
        assert not any(s == ship(r) and a - FAR < t < b + FAR for s, a, b in sperm), ("near a sperm whale", r)


def check_workbook(path, minutes, judged):
    import openpyxl

    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    names = {r[0]: str(r[1]).strip() for r in book["Species_Lookup"].iter_rows(values_only=True)}
    found = [
        (s, r[1], r[2], [names[x] for x in r[12:15] if x not in (None, "NA")])
        for s, sheet in SHEETS.items()
        for r in list(book[sheet].iter_rows(values_only=True))[1:]
        if r[1]
    ]
    check_far(minutes + judged, [(s, a, b) for s, a, b, species in found if SPERM in species])
    for r in minutes + [r for r in judged if r["place"]]:
        now = sorted({" + ".join(species) for s, a, b, species in found if s == ship(r) and a <= moment(r) <= b})
        assert " / ".join(now) == r["other_species"], (now, r)
    print("times and species are the workbook's")


def count(minutes, judged):
    total = {k: sum(int(m[k]) for m in minutes) for k in ("rows", "likely", "rule")}
    print(f"{len(minutes)} minutes, {sum(bool(m['other_species']) for m in minutes)} during another species; {total}")
    species, places = Counter(), defaultdict(Counter)
    for m in minutes:
        now = Counter({k: int(n) for k, n in (x.rsplit(": ", 1) for x in m["rule_during"].split("; ") if x)})
        assert sum(now.values()) == int(m["rule"]), m
        species += now
        places[m["place"]] += Counter(minutes=1, rows=int(m["rows"]), likely=int(m["likely"]), rule=int(m["rule"]), other=int(m["rule"]) - now["none"])
    print(f"rows the rule takes: {total['rule']} from {sum(p['rule'] > 0 for p in places.values())} places, {total['rule'] - species['none']} during another species")
    print("  ", ", ".join(f"{s} {n}" for s, n in species.most_common()))
    print("\nplace, from, minutes, rows, likely, rule, of these during another species, judged, both say coda")
    first = {}
    for m in minutes:
        first.setdefault(m["place"], m)
    for p, c in places.items():
        some = [r for r in judged if r["place"] == p and r["group"] == RULE]
        print(f"{p:>3} {ship(first[p])} {moment(first[p]):%Y-%m-%d %H:%M} {c['minutes']:5} {c['rows']:5} {c['likely']:4} {c['rule']:4} {c['other']:4} {len(some):3} {sum(map(both, some)):2}")


def good(row):
    return [row[f"judge_{j}"] in GOOD for j in (1, 2)]


def both(row):
    return all(good(row))


def verdicts(judged, minutes):
    taken = Counter()
    for m in minutes:
        taken[m["place"]] += int(m["rule"])
    drawn = Counter(r["place"] for r in judged if r["group"] == RULE)
    assert max(drawn.values()) <= 10 and all(n <= taken[p] for p, n in drawn.items())
    groups = {g: [r for r in judged if r["group"] == g] for g in (RULE, ENDFIRE, "hidden", "empty")}
    groups["hidden over 12 dB"] = [r for r in groups["hidden"] if float(r["hidden"].split()[-2]) > 12]
    print()
    for name, some in groups.items():
        print(f"{name}: both judges {share(sum(map(both, some)), len(some))}; at least one {sum(any(good(r)) for r in some)}")
    one, two = zip(*map(good, judged))
    print(f"the judges agree, coda or not: {sum(a == b for a, b in zip(one, two))} of {len(judged)}, kappa {kappa(one, two):.2f}")
    for r in groups[RULE]:
        if both(r):
            print("   both say coda:", r["place"], r["unit"], r["start"], r["other_species"], r["sure_1"], r["sure_2"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workbook", type=Path)
    args = ap.parse_args()
    assert hashlib.sha256((HERE / "hawaii-codas-false-alarms-plan.md").read_bytes()).hexdigest() == PLAN, "the plan was changed"
    minutes, judged = read("hawaii-codas-false-alarms-minutes.csv"), read("hawaii-codas-false-alarms-judged.csv")
    detections = read("hawaii-coda-effect-detections.csv")
    check_far(minutes + judged, [(d["cruise"], *(datetime.fromisoformat(d[k]) for k in ("start_utc", "end_utc"))) for d in detections])
    if args.workbook:
        check_workbook(args.workbook, minutes, judged)
    count(minutes, judged)
    verdicts(judged, minutes)


if __name__ == "__main__":
    main()
