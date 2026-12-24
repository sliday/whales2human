"""Recount S03 using Decimal logarithms and mirrored slot weights."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from statistics import mean
import subprocess
import sys


UNITS = 10**12


def extract(path):
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d":
        raise ValueError("Unexpected S03 release")
    observations = {}
    identities = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        fields = next(reader)
        cols = [fields.index(name) for name in ("date", "codanum", "autovpkcodastr")]
        intervals = [fields.index(f"ICI{k}") for k in range(1, 26)]
        for values in reader:
            day, key, letters = [values[i].strip() for i in cols]
            if date.fromisoformat(day).strftime("%Y%m%d") != day or not key or (day, key) in identities:
                raise ValueError("Invalid or repeated coda key")
            identities.add((day, key))
            n = len(letters)
            if not 4 <= n <= 9 or not all(letter in "ai" for letter in letters):
                continue
            slots = [values[i].strip() for i in intervals]
            if set(slots[n - 1:]) - {"NA", "", "NaN"}:
                continue
            try:
                gaps = tuple(Decimal(k) for k in slots[:n - 1])
            except InvalidOperation:
                continue
            if all(g.is_finite() and g >= Decimal("0.015") for g in gaps):
                observations[reader.line_num] = (day, letters, gaps)
    counts = Counter(observations.values())
    return {line: entry for line, entry in observations.items() if counts[entry] == 1}


def remeasure(rows):
    estimates = defaultdict(list)
    per_line = {}
    with localcontext() as context:
        context.prec = 40
        for line, (day, letters, gaps) in rows.items():
            if letters[0] != letters[-1] or all(letter == letters[0] for letter in letters):
                continue
            donor_dates = defaultdict(list)
            for d, codes, donor in rows.values():
                if d != day and codes == letters[0] * len(letters):
                    donor_dates[d].append(donor)
            if len(donor_dates) < 3 or sum(map(len, donor_dates.values())) < 5:
                continue

            slot_means = []
            for sample in donor_dates.values():
                logged = [[g.ln() for g in donor] for donor in sample]
                day_mean = [mean(column) for column in zip(*logged)]
                level = mean(day_mean)
                slot_means.append([value - level for value in day_mean])
            residual = [g.ln() - mean(reference) for g, reference in zip(gaps, zip(*slot_means))]
            signs = [int(y == "i") - int(x == "i") for x, y in zip(letters, letters[1:])]
            n_crossings = sum(sign > 0 for sign in signs)
            observed = sum(sign * value for sign, value in zip(signs, residual)) / n_crossings
            contrast = sum(sign * (x + y) for sign, x, y in zip(signs, residual, residual[::-1]))
            grid_score = round(contrast * UNITS / (2 * n_crossings))
            estimates[day].append((grid_score, observed, letters != letters[::-1]))
            per_line[line] = grid_score
    return estimates, per_line


def tail_count(weights, observed):
    weights = sorted(map(abs, weights), reverse=True)
    remaining = [sum(weights[i:]) for i in range(len(weights) + 1)]

    def count(index, subtotal):
        if subtotal - remaining[index] >= observed:
            return 1 << (len(weights) - index)
        if subtotal + remaining[index] < observed:
            return 0
        w = weights[index]
        return count(index + 1, subtotal + w) + count(index + 1, subtotal - w)

    return count(0, 0)


def require(condition, label):
    if not condition:
        raise ValueError(f"Independent calculation disagrees on {label}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    by_day, per_line = remeasure(extract(args.csv))
    checker_dir = Path(__file__).resolve().parent
    primary = json.loads(subprocess.check_output(
        [sys.executable, "-I", "-X", "utf8", str(checker_dir / "score.py"), str(args.csv), "--details"],
        text=True, encoding="utf-8",
    ))
    digest = sha256(",".join(map(str, sorted(per_line))).encode("ascii")).hexdigest()
    require(digest == primary["scored_line_sha256"], "scored coda inclusion")
    require(len(by_day) == primary["dates"] and len(per_line) == primary["codas"], "support")
    require({line for line, score in per_line.items() if score <= 0} == set(primary["nonpositive_lines"]),
            "nonpositive row locators")
    require({line for line, score in per_line.items() if score == 0} == set(primary["tie_lines"]), "ties")
    day_means = {}
    for day, scores in by_day.items():
        contrasts, observed, informative = zip(*scores)
        day_mean = Fraction(sum(contrasts), len(scores))
        row = primary["by_date"][day]
        require((len(scores), sum(informative)) == (row["codas"], row["nonpalindromic"]), day)
        require(isclose(float(day_mean / UNITS), row["C"], abs_tol=5.1e-10, rel_tol=0), day)
        require(isclose(float(mean(observed)), row["observed"], abs_tol=5.1e-10, rel_tol=0), day)
        day_means[day] = day_mean
    require(isclose(float(mean(day_means.values()) / UNITS), primary["C"], abs_tol=5.1e-10, rel_tol=0),
            "equal-date contrast")
    weights = [round(value) for value in day_means.values()]
    tail = tail_count(weights, sum(weights))
    require((tail, 2**len(weights)) == (primary["sign_tail"], primary["sign_total"]), "sign reference")
    omissions = [mean(v for d, v in day_means.items() if d != day) / UNITS for day in day_means]
    for value, expected in zip((min(omissions), max(omissions)), primary["omission_range"]):
        require(isclose(float(value), expected, abs_tol=5.1e-10, rel_tol=0), "date-omission extremes")
    print(f"Independent agreement: {len(per_line)} codas on {len(by_day)} dates, "
          f"C = {float(mean(day_means.values()) / UNITS):+.9f}, sign tail {tail}/{2**len(weights)}")


if __name__ == "__main__":
    main()
