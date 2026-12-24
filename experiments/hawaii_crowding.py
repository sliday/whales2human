"""Aggregate-only audit of real vs made Hawaii planted coda recovery."""
import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "hawaii-codas-planted.csv"
PRIMARY_LEVELS = (12, 15, 18, 21)
CROWDS = ("0-2", "6+")
METHODS = ("made", "real")


def read_rows(path=TABLE):
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    required = {"how", "encounter", "directions", "level_db_from", "hidden", "whole", "changed", "other_run"}
    if not rows or not required <= set(rows[0]):
        raise ValueError("missing required columns or rows")
    for row in rows:
        for key in ("hidden", "whole", "changed", "other_run", "level_db_from"):
            row[key] = int(row[key])
        if row["how"] not in METHODS or row["directions"] not in ("0-2", "3-5", "6+"):
            raise ValueError("unexpected method or crowd category")
        if row["hidden"] < 0 or min(row["whole"], row["changed"], row["other_run"]) < 0:
            raise ValueError("negative count")
        if row["whole"] + row["changed"] + row["other_run"] > row["hidden"]:
            raise ValueError("outcomes exceed hidden denominator")
    return rows


def self_test():
    row = {"hidden": 10, "whole": 2, "changed": 3, "other_run": 1}
    assert row["whole"] + row["changed"] + row["other_run"] <= row["hidden"]
    assert row["hidden"] - row["whole"] - row["changed"] - row["other_run"] == 4
    assert (row["whole"] + row["changed"] + row["other_run"]) / row["hidden"] == 0.6
    assert (row["whole"] + row["changed"]) / row["hidden"] == 0.5
    print("self-test passed")


def score():
    rows = read_rows()
    cells = {}
    for row in rows:
        key = (row["encounter"], row["level_db_from"], row["how"], row["directions"])
        if key in cells:
            raise ValueError(f"duplicate aggregate cell: {key}")
        cells[key] = row
    print("outcomes are exclusive categories: whole / changed / other_run / lost")
    print("primary rates: any_run, coda_run, exact_whole; common cells only")
    metrics = {
        "any_run": lambda r: r["whole"] + r["changed"] + r["other_run"],
        "coda_run": lambda r: r["whole"] + r["changed"],
        "whole": lambda r: r["whole"],
    }
    encounters = sorted({r["encounter"] for r in rows})
    for label, levels in (("PRIMARY", PRIMARY_LEVELS), ("SENSITIVITY", (6, 9))):
        print(label)
        result = {metric: [] for metric in metrics}
        for encounter in encounters:
            level_deltas = {metric: [] for metric in metrics}
            eligible = []
            for level in levels:
                keys = [(encounter, level, method, crowd) for method in METHODS for crowd in CROWDS]
                if not all(key in cells and cells[key]["hidden"] > 0 for key in keys):
                    continue
                eligible.append(level)
                def rate(method, crowd, metric):
                    row = cells[(encounter, level, method, crowd)]
                    return metrics[metric](row) / row["hidden"]
                for metric in metrics:
                    delta = (rate("real", "6+", metric) - rate("real", "0-2", metric)) - (rate("made", "6+", metric) - rate("made", "0-2", metric))
                    level_deltas[metric].append(delta)
            print(f"  {encounter}: eligible levels={eligible}")
            if eligible:
                for metric, values in level_deltas.items():
                    result[metric].append(sum(values) / len(values))
                    print(f"    interaction {metric}={result[metric][-1]:+.6f}")
        for metric, values in result.items():
            if len(values) != 5:
                print(f"  {metric}: unresolved, eligible encounters={len(values)}/5")
            else:
                print(f"  {metric}: equal-encounter mean={sum(values) / 5:+.6f}")
    print("cell counts: encounter level how crowd hidden whole changed other_run lost")
    for row in rows:
        if row["level_db_from"] not in PRIMARY_LEVELS:
            continue
        lost = row["hidden"] - row["whole"] - row["changed"] - row["other_run"]
        print(row["encounter"], row["level_db_from"], row["how"], row["directions"], row["hidden"], row["whole"], row["changed"], row["other_run"], lost)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if args.self_test == args.score:
        parser.error("choose exactly one of --self-test or --score")
    self_test() if args.self_test else score()

if __name__ == "__main__":
    main()
