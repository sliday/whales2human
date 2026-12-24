"""Score A only after the four-channel reference tables reproduce exactly."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from array_paths import HERE, PIECE, RATE, RADIUS, STAGES, pieces, score, snippet
from pair import read_csv


def stages(row):
    yield "all"
    if row["stage"] in ("path", "reflection"):
        yield "direction"
        if row["stage"] == "path":
            yield "path"
        if row["nominal"] == "1":
            yield "nominal"


def locked(target, previous):
    prefix = "previous-" if previous else ""
    for line in (HERE / (prefix + "array-lock.sha256")).read_text().splitlines():
        expected, filename = line.split()
        if hashlib.sha256((target / filename).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Reproduce locked {filename} before scoring")
    if (target / "array-screens.csv").read_bytes() != (HERE / (prefix + "array-screens.csv")).read_bytes():
        raise ValueError("Screen counts differ")
    decisions = read_csv(target / "arrivals.csv")
    if previous:
        old = read_csv(HERE / "references.csv")
        for row, original in zip(decisions, old, strict=True):
            if (any(row[k] != original[k] for k in ("date", "sample", "top", "side"))
                    or row["a"] != original["delay"]):
                raise ValueError("Earlier Top/A reference changed")
    return decisions, read_csv(target / "array-screens.csv")


def summarize(target, screens, totals):
    fields = ("n", "hit11", "hit7", "both", "missing11", "missing7")
    with (target / "array-results.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("stage", "date", *fields, "shifted"))
        for stage in STAGES:
            gains = {}
            veto, successes = False, 0
            for row in screens:
                date = row["date"]
                c = totals[stage, date]
                shifted = int(row["shift_" + stage])
                if c["n"] != int(row[stage]):
                    raise ValueError(f"Count mismatch for {stage} on {date}")
                writer.writerow((stage, date, *(c[f] for f in fields), shifted))
                if c["n"] >= 10:
                    gains[date] = (c["hit11"] - c["hit7"]) / c["n"]
                    successes += int(c["hit11"] * 10 >= c["n"] * 9)
                    veto |= 10 * shifted >= c["n"]
            if len(gains) < 3:
                print(stage, "inconclusive coverage,", len(gains), "eligible dates")
                continue
            gain = mean(gains.values())
            verdict = "held" if successes >= 3 and gain >= .10 else "failed"
            print(stage, "inconclusive pairing" if veto else verdict,
                  f"{gain*100:+.4f} pp, {successes}/{len(gains)} at 90%")
            for date, delta in gains.items():
                leave = mean(v for k, v in gains.items() if k != date)
                print(date, f"{delta*100:+.4f} pp, omitting {leave*100:+.4f} pp")


def audit(target):
    """Join the two separately screened samples after scoring, for inspection only."""
    scores = {(r["date"], r["sample"]): r for r in read_csv(target / "array-bands.csv")}
    with (target / "array-audit.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        fields = ("date", "sample", "a", "b", "c", "echo", "score", "common")
        estimates = ("stage", "top", "lag11", "lag7")
        writer.writerow((*fields, *estimates, "within10"))
        for row in read_csv(target / "singles.csv"):
            result = scores.get((row["date"], row["sample"]), {})
            near = int(abs(int(result["top"]) - int(row["echo"])) <= 10) if result else ""
            writer.writerow([*(row[k] for k in fields), *(result.get(k, "") for k in estimates), near])


def evaluate(directory, target, direct, previous):
    decisions, screens = locked(target, previous)
    totals = defaultdict(Counter)
    with (target / "array-bands.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("date", "sample", "stage", "top", "lag11", "lag7", "hit11", "hit7"))
        for date, base, raw in pieces(directory, previous):
            views = [score.band(raw[1], RATE, high) for high in (11_000, 7_000)]
            for row in decisions:
                sample = int(row["sample"])
                if row["date"] != date or not base <= sample < base + PIECE:
                    continue
                center = sample - base + int(row["a"])
                ref = int(row["top"])
                if row["stage"] == "path":
                    # Post hoc ambiguity check. The Top reference and eligibility stay fixed.
                    offsets = (0, int(row["a"]), int(row["b"]), int(row["c"]))
                    refs = [score.lag(snippet(score.band(y, RATE, 15_000), sample - base + dt, RADIUS),
                                      RATE, reference=True, direct=direct)
                            for y, dt in zip(raw, offsets)]
                    print(date, sample, "full-band lags in Top/A/B/C order", refs)
                lags = [score.lag(snippet(y, center, RADIUS), RATE, direct=direct) for y in views]
                wide, narrow = [int(score.hit(ref, lag, RATE)) for lag in lags]
                writer.writerow((date, sample, row["stage"], ref, *lags, wide, narrow))
                for stage in stages(row):
                    totals[stage, date].update(n=1, hit11=wide, hit7=narrow, both=wide * narrow,
                                               missing11=int(lags[0] is None), missing7=int(lags[1] is None))
    summarize(target, screens, totals)
    audit(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--direct", action="store_true")
    parser.add_argument("--previous", action="store_true")
    args = parser.parse_args()
    evaluate(args.directory, args.target, args.direct, args.previous)
