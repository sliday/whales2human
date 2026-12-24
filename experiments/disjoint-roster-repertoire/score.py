"""Replay the T-767 disjoint-roster comparison from the pinned public CSV."""

import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import mean
from typing import NamedTuple


DIGEST = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
UNITS = set("ADFJNRTUV")
LABELS = ("1+1+3", "2+3", "5R1", "5R2", "5R3")
TOKEN = re.compile(r"(?<![0-9])[0-9]{4}(?![0-9])")
BUDGET = 5


class Trial(NamedTuple):
    target: tuple
    same: tuple
    other: tuple
    target_n: int
    same_loss: float
    other_loss: float


def fingerprint(row):
    try:
        gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, 5))
    except InvalidOperation:
        return None
    if all(gap.is_finite() and gap > 0 for gap in gaps):
        return tuple(round(gap * 10_000_000) for gap in gaps)
    return None


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected DominicaCodas.csv digest")
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = [row for row in csv.DictReader(source) if 1 <= int(row["codaNUM2018"]) <= 4930]
    if {int(row["codaNUM2018"]) for row in rows} != set(range(1, 4931)) or len(rows) != 4930:
        raise ValueError("Missing or repeated historical keys")
    fingerprints = [fingerprint(row) if int(row["nClicks"]) == 5 else None for row in rows]
    multiplicity = Counter(mark for mark in fingerprints if mark is not None)
    counts = defaultdict(Counter)
    rosters_five = defaultdict(set)
    rosters_all = defaultdict(set)
    excluded = Counter()
    for row, mark in zip(rows, fingerprints, strict=True):
        unit = row["Unit"]
        if unit not in UNITS or row["Clan"] != "EC1":
            excluded["other-unit-or-clan"] += 1
            continue
        date = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
        cell = unit, date
        code = row["IDN"].strip()
        tokens = set(TOKEN.findall(code)) - {"0000"}
        rosters_all[cell].update(tokens)
        if int(row["nClicks"]) != 5:
            excluded["other-click-count"] += 1
            continue
        rosters_five[cell].update(tokens)
        if mark is None:
            excluded["invalid-gaps"] += 1
        elif multiplicity[mark] != 1:
            excluded["repeated-fingerprint"] += 1
        elif not TOKEN.fullmatch(code) or code == "0000":
            excluded["unknown-or-ambiguous-code"] += 1
        elif (label := row["CodaType"].strip().upper()) not in LABELS:
            excluded["other-rhythm-name"] += 1
        else:
            counts[cell][label] += 1
    return dict(counts), rosters_five, rosters_all, excluded


def brier(target, donor):
    n = donor.total()
    variance_factor = (n - BUDGET) / (BUDGET * (n - 1))
    probabilities = [donor[label] / n for label in LABELS]
    return 1 + sum(
        p**2 + variance_factor * p * (1 - p) - 2 * p * target[label] / target.total()
        for label, p in zip(LABELS, probabilities, strict=True)
    )


def compare(counts, roster, remove_code=None):
    eligible = {
        cell: labels for cell, labels in counts.items()
        if labels.total() >= BUDGET and (remove_code is None or cell not in remove_code)
    }
    trials = []
    excluded = Counter()
    for target in sorted(eligible, key=lambda cell: (cell[1], cell[0])):
        u, day = target
        history = [
            cell for cell in eligible
            if 4 <= (day - cell[1]).days <= 1825 and roster[target].isdisjoint(roster[cell])
        ]
        same_days = sorted((cell for cell in history if cell[0] == u), reverse=True)
        if not same_days:
            excluded["no-disjoint-same-unit-history"] += 1
            continue
        for same in same_days:
            rivals = [
                cell for cell in history if cell[0] != u and abs((same[1] - cell[1]).days) <= 90
            ]
            if not rivals:
                continue
            other = min(rivals, key=lambda x: (
                abs((x[1] - same[1]).days), abs(eligible[x].total() - eligible[same].total()),
                -x[1].toordinal(), x[0],
            ))
            observed = eligible[target]
            trials.append(Trial(target, same, other, observed.total(),
                                brier(observed, eligible[same]), brier(observed, eligible[other])))
            break
        else:
            excluded["no-date-matched-other-unit"] += 1
    excluded["fewer-than-five-scored-marks"] = sum(labels.total() < BUDGET for labels in counts.values())
    excluded["5562-candidate-days-removed"] = sum(
        labels.total() >= BUDGET and remove_code is not None and cell in remove_code
        for cell, labels in counts.items()
    )
    return trials, excluded


def chains(trials):
    index = {}
    anchor = prior = None
    for day in sorted({trial.target[1] for trial in trials}):
        if prior is None or (day - prior).days > 3:
            anchor = day
        index[day] = anchor
        prior = day
    return index


def average(trials, index, metric):
    if not trials:
        return None
    grouped = defaultdict(lambda: defaultdict(list))
    for trial in trials:
        unit, day = trial.target
        grouped[unit][index[day]].append(metric(trial))
    return mean(mean(mean(values) for values in blocks.values()) for blocks in grouped.values())


def gain(trial):
    return trial.other_loss - trial.same_loss


def summarize(trials, roster):
    index = chains(trials)
    units = sorted({trial.target[0] for trial in trials})
    donor_days = Counter(cell[1] for trial in trials for cell in (trial.same, trial.other))
    source_days = sorted(index.keys() | donor_days.keys())
    drop_unit = {u: average([t for t in trials if t.target[0] != u], index, gain) for u in units}
    drop_day = {
        day: average([t for t in trials if all(day != cell[1] for cell in t[:3])], index, gain)
        for day in source_days
    }
    return {
        "target_days": len(index), "chains": len(set(index.values())), "units": len(units),
        "target_codas": sum(t.target_n for t in trials),
        "target_codes": len(set().union(*(roster[t.target] for t in trials))),
        "donor_codes": len(set().union(*(roster[cell] for t in trials for cell in (t.same, t.other)))),
        "donor_days": len(donor_days), "max_donor_uses": max(donor_days.values(), default=0),
        "targets_also_donors": len(index.keys() & donor_days.keys()),
        "same": average(trials, index, lambda t: t.same_loss),
        "other": average(trials, index, lambda t: t.other_loss),
        "gain": average(trials, index, gain),
        "drop_unit": drop_unit, "drop_day": drop_day,
    }


def show(name, trials, exclusions, summary):
    print(f"\n{name}")
    print("day exclusions", dict(exclusions))
    for key, value in summary.items():
        if not isinstance(value, dict):
            print(f"{key}={value:.9f}" if isinstance(value, float) else f"{key}={value}")
    print("target same-donor other-donor target-codas paired-gain")
    for trial in trials:
        target, same, other = (f"{u}/{day}" for u, day in trial[:3])
        print(f"{target} {same} {other} {trial.target_n} {gain(trial):+.9f}")
    for key in ("drop_unit", "drop_day"):
        print(key, " ".join(f"{x}={v:+.9f}" if v is not None else f"{x}=NA"
                            for x, v in summary[key].items()))
    if summary["chains"] < 6 or summary["units"] < 3:
        verdict = "inconclusive coverage"
    elif summary["gain"] < 0.02 or any(
        x is None or x <= 0 for key in ("drop_unit", "drop_day") for x in summary[key].values()
    ):
        verdict = "failed rule"
    else:
        verdict = "passed rule on reused dates"
    print("decision", verdict)


def main(path):
    counts, five, all_lengths, excluded = read(path)
    print("historical=4930 retained=", sum(labels.total() for labels in counts.values()), sep="")
    print("row exclusions", dict(excluded))
    omitted = {cell for cell, ids in all_lengths.items() if "5562" in ids}
    for name, roster, veto in (("five-click roster", five, None),
                               ("all-length roster", all_lengths, None),
                               ("without 5562 unit-days", five, omitted)):
        trials, exclusions = compare(counts, roster, veto)
        show(name, trials, exclusions, summarize(trials, roster))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
