"""Post hoc EC1/EC2 sensitivity using the pinned T-1762 inputs."""

from collections import Counter, defaultdict
import csv
from datetime import date
import json
from pathlib import Path
import re
import runpy
import sys


CHECK = runpy.run_path(str(Path(__file__).with_name("check.py")))
CLANS = ("EC1", "EC2")
UNRESOLVED = {"", "UNK", "UNKNOWN", "NA"}


def histories(path):
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["nClicks"].strip() != "5":
                continue
            try:
                day_number, month, year = map(int, re.split(r"[-/]", row["Date"]))
                day = date(year, month, day_number)
            except ValueError:
                continue
            if 2005 <= year <= 2016:
                gaps = CHECK["vector"](row, ("ICI1", "ICI2", "ICI3", "ICI4"))
                if gaps:
                    rows.append((day, gaps, CHECK["canonical"](row["Unit"]), row["Clan"].strip()))

    copies = Counter((day, gaps) for day, gaps, _, _ in rows)
    counts = {clan: Counter() for clan in CLANS}
    grouped = {clan: defaultdict(list) for clan in CLANS}
    for day, gaps, unit, clan in rows:
        if clan not in CLANS or copies[day, gaps] != 1:
            continue
        if 5 * min(gaps[:2]) <= 7 * gaps[2]:
            counts[clan]["unflagged"] += 1
            counts[clan]["longest"] += gaps[3] > max(gaps[:3])
        if unit not in UNRESOLVED:
            grouped[clan][unit, day].append(gaps)

    return counts, {
        clan: {key: calls for key, calls in cells.items() if len(calls) >= 5}
        for clan, cells in grouped.items()
    }


def compare(history_path, survey_path):
    raw, historical = histories(history_path)
    modern = CHECK["survey_entries"](survey_path)
    modern_cells = {key: CHECK["proportions"](calls) for key, calls in modern.items()}
    islands = CHECK["fold"](modern_cells, 4)
    fits = {}
    predictions = defaultdict(dict)
    for clan, groups in historical.items():
        cells = {key: CHECK["proportions"](calls) for key, calls in groups.items()}
        other, other_long, flagged, flagged_long = CHECK["fold"](cells, 2)[()]
        unflagged_rate = other_long / (other + other_long)
        flagged_rate = flagged_long / (flagged + flagged_long)
        fits[clan] = {
            "unflagged_before_unit_screen": raw[clan]["unflagged"],
            "unflagged_longest_before_unit_screen": raw[clan]["longest"],
            "fit_calls": sum(map(len, groups.values())),
            "fit_unit_labels": len({unit for unit, _ in groups}),
            "fit_dates": len({day for _, day in groups}),
            "unflagged_rate": float(unflagged_rate),
            "flagged_rate": float(flagged_rate),
        }
        for (site,), (_, unflagged_long, flagged, flagged_long) in islands.items():
            flag_share = flagged + flagged_long
            predictions[site]["observed"] = float(unflagged_long + flagged_long)
            predictions[site][clan] = float((1 - flag_share) * unflagged_rate + flag_share * flagged_rate)
    return {"fits": fits, "islands": predictions}


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: clan_check.py DominicaCodas.csv rsos211737_si_002.xlsx")
    csv_path = CHECK["checked"](sys.argv[1], "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    xlsx_path = CHECK["checked"](sys.argv[2], "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8")
    print(json.dumps(compare(csv_path, xlsx_path), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
