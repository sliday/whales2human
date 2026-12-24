"""Usage: python3 -I experiments/hawaii_codas_other_species.py [--workbook DetectionData.xlsx]

Which rows of hawaii-codas.csv start while NOAA had marked another species, and are those rows real codas less often?
Development encounters only. Prints the numbers of "Where the table may be used" in hawaii-codas-card.md from committed
tables, no audio. --workbook first compares hawaii-codas-noaa-times.csv with NOAA's workbook (S08); it needs openpyxl.
"""

import argparse
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hawaii_codas_quality import DEVELOPMENT  # noqa: E402
from hawaii_codas_score import GOOD, kappa, one_second_off, read, share  # noqa: E402
from hawaii_codas_second import wilson  # noqa: E402

TIMES, SPERM = "hawaii-codas-noaa-times.csv", "Sperm whale"
SHEETS = {"1705": "1705_OdontoceteDetections", "1706": "1706_OdontocetesDetections"}


def from_workbook(path):
    """NOAA's detections that overlap a listed minute of a development encounter, as rows of TIMES."""
    import openpyxl

    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    names = {r[0]: str(r[1]).strip() for r in book["Species_Lookup"].iter_rows(values_only=True)}
    ships = {r["encounter"]: r["cruise"] for r in read("hawaii-codas-encounters.csv")}
    minutes = {n: [moment(r) for r in read("hawaii-codas-minutes.csv") if r["encounter"] == n] for n in DEVELOPMENT}
    out = []
    for ship, sheet in SHEETS.items():
        for r in list(book[sheet].iter_rows(values_only=True))[1:]:
            for n in DEVELOPMENT:
                if r[1] and ships[n] == ship and any(r[1] < t + timedelta(minutes=1) and t <= r[2] for t in minutes[n]):
                    species = " + ".join(names[x] for x in r[12:15] if x not in (None, "NA"))
                    out.append({"encounter": n, "detection": str(r[3]), "species": species, "start_utc": str(r[1]), "end_utc": str(r[2])})
    return sorted(out, key=lambda r: r["start_utc"])


def moment(row):
    return datetime.fromisoformat(row["encounter"]) + timedelta(seconds=float(row["start"]))


def marked(row, times):
    """The species that NOAA had marked, on the same ship, when this row or minute starts."""
    t = moment(row)
    return [r["species"] for r in times if r["encounter"] == row["encounter"] and datetime.fromisoformat(r["start_utc"]) <= t <= datetime.fromisoformat(r["end_utc"])]


def group(row, times):
    """during: a sperm whale and another species. others: a sperm whale only. outside: no sperm whale detection then."""
    now = marked(row, times)
    return "outside" if SPERM not in now else "during" if len(set(now)) > 1 else "others"


def count(times):
    rows = [r for r in read("hawaii-codas.csv") if r["encounter"] in DEVELOPMENT]
    likely = [r for r in rows if float(r["likely"]) >= 0.5]
    clean = [r for r in likely if "endfire" not in r["flags"].split()]
    minutes = [r for r in read("hawaii-codas-minutes.csv") if r["encounter"] in DEVELOPMENT]
    for name, some in (("rows", rows), ("likely rows", likely), ("likely rows without endfire", clean), ("minutes", minutes)):
        species = Counter(s for r in some for s in set(marked(r, times)) - {SPERM})
        other = sum(bool(set(marked(r, times)) - {SPERM}) for r in some)
        print(f"\n== {name}: {len(some)}; during another species {other} ({other / len(some):.0%}); {dict(Counter(group(r, times) for r in some))}")
        print("  ", ", ".join(f"{s} {n}" for s, n in species.most_common()))
    print("\nlikely rows without endfire, by encounter:", dict(sorted(Counter((r["encounter"], group(r, times)) for r in clean).items())))


def fisher(a, m, b, n):
    from scipy.stats import fisher_exact

    return fisher_exact([[a, m - a], [b, n - b]]).pvalue


def difference(a, m, b, n):
    """b of n minus a of m, with Newcombe's 95% interval."""
    (p, q), ((l1, u1), (l2, u2)) = (a / m, b / n), (wilson(a, m), wilson(b, n))
    return f"{q - p:+.2f} ({q - p - ((q - l2) ** 2 + (u1 - p) ** 2) ** 0.5:+.2f} to {q - p + ((u2 - q) ** 2 + (p - l1) ** 2) ** 0.5:+.2f})"


def compare(title, rows):
    """rows: (group, real)"""
    got = {g: (sum(real for h, real in rows if h == g), sum(h == g for h, _ in rows)) for g in ("during", "others")}
    print(f"\n== {title}\n  during another species: {share(*got['during'])}\n  sperm whale only:       {share(*got['others'])}")
    print(f"  difference {difference(*got['during'], *got['others'])}, Fisher's exact p {fisher(*got['during'], *got['others']):.2f}")


def judged(times):
    rows = read("hawaii-codas-other-species-judged.csv")
    good = lambda r, j: r[f"judge_{j}"] in GOOD  # noqa: E731
    for r in rows:
        assert r["class"] != "coda" or r["group"] == group(r, times), r
    for what in ("hidden", "empty"):
        some = [r for r in rows if r["class"] == what]
        print(f"\n{what}: both judges {share(sum(good(r, 1) and good(r, 2) for r in some), len(some))}, either {sum(good(r, 1) or good(r, 2) for r in some)}")
    print(f"the judges agree, coda or not: {sum(good(r, 1) == good(r, 2) for r in rows)} of {len(rows)}, kappa {kappa([good(r, 1) for r in rows], [good(r, 2) for r in rows]):.2f}")
    new = [(r, good(r, 1) and good(r, 2)) for r in rows if r["class"] == "coda"]
    compare("New blind sample, same number per encounter in both groups", [(r["group"], real) for r, real in new])
    for r, real in new:
        if not real:
            print("   not real:", r["group"], *marked(r, times), r["encounter"], r["start"], r["judge_1"], r["judge_2"])


def judged_before(times):
    """The development rows judged for #1539 that the rule keeps, split the same way. Pictures that showed the wrong second are left out."""
    table = {(r["encounter"], r["start"]): r for r in read("hawaii-codas.csv")}
    out = {}
    for tail in ("", "-second", "-third"):
        one, two = ({int(r["number"]): r["verdict"] in GOOD for r in read(f"hawaii-codas-judge{tail}-{j}.csv") if r["number"].isdigit()} for j in "12")
        for k in read(f"hawaii-codas-key{tail}.csv"):
            row = table.get((k["encounter"], k["start"]))
            shown = tail == "-third" or not one_second_off(k)
            if k["class"] == "coda" and k["encounter"] in DEVELOPMENT and shown and row and float(row["likely"]) >= 0.5 and "endfire" not in row["flags"].split():
                out.setdefault((k["encounter"], k["start"]), (row, one[int(k["number"])] and two[int(k["number"])]))
    rows = [(group(r, times), real, r["encounter"]) for r, real in out.values()]
    compare("Rows judged for #1539, all five encounters", [r[:2] for r in rows])
    compare("Rows judged for #1539, 19 July only", [r[:2] for r in rows if r[2] == "2017-07-19"])
    gaps = [r[1] for r in rows if r[0] == "outside"]
    print(f"  between the sperm whale detections of these encounters: {share(sum(gaps), len(gaps))}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workbook", type=Path)
    args = ap.parse_args()
    times = read(TIMES)
    if args.workbook:
        assert from_workbook(args.workbook) == times, "the committed times differ from the workbook"
        print("the committed times are the workbook's")
    count(times)
    judged(times)
    judged_before(times)


if __name__ == "__main__":
    main()
