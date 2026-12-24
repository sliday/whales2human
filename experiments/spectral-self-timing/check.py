#!/usr/bin/env python3
"""Independent recount with a separate RFC 4180 CSV reader."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path


MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    "ינואר": 1, "פברואר": 2, "מרץ": 3, "אפריל": 4, "מאי": 5,
    "יוני": 6, "יולי": 7, "אוגוסט": 8, "ספטמבר": 9,
    "אוקטובר": 10, "נובמבר": 11, "דצמבר": 12,
}
EXPECTED = {
    "s19": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "s58": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
}


def read_table(file: Path) -> list[dict[str, str]]:
    raw = file.read_text(encoding="utf-8-sig")
    records: list[list[str]] = []
    current: list[str] = []
    cell: list[str] = []
    quoted = False
    pos = 0
    while pos < len(raw):
        ch = raw[pos]
        if quoted:
            if ch == '"':
                if pos + 1 < len(raw) and raw[pos + 1] == '"':
                    cell.append('"')
                    pos += 1
                else:
                    quoted = False
            else:
                cell.append(ch)
        elif ch == '"' and not cell:
            quoted = True
        elif ch == ',':
            current.append("".join(cell)); cell = []
        elif ch in "\r\n":
            current.append("".join(cell)); cell = []
            if current != [""]:
                records.append(current)
            current = []
            if ch == "\r" and pos + 1 < len(raw) and raw[pos + 1] == "\n":
                pos += 1
        else:
            cell.append(ch)
        pos += 1
    if cell or current:
        current.append("".join(cell))
        records.append(current)
    header = records[0]
    return [dict(zip(header, record)) for record in records[1:]]


def file_hash(file: Path) -> str:
    return hashlib.sha256(file.read_bytes()).hexdigest()


def n(raw: str) -> float | None:
    try:
        value = float(raw.strip())
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def normalized(raw: str) -> str:
    day, month, year = raw.strip().split("-")
    m = MONTHS.get(month.strip().casefold(), int(month) if month.isdigit() else None)
    return dt.date(int(year), int(m), int(day)).isoformat()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("s19", type=Path)
    ap.add_argument("s58", type=Path)
    args = ap.parse_args()
    actual = {"s19": file_hash(args.s19), "s58": file_hash(args.s58)}
    if actual != EXPECTED:
        ap.error(f"input SHA-256 mismatch: got {actual}")
    table = read_table(args.s19)
    vowel_rows = read_table(args.s58)
    by_coda = {}
    for r in vowel_rows:
        if r.get("focal", "").lower() == "true" and r.get("handv") in {"a", "i"}:
            by_coda[r["codanum"].strip()] = r

    wearers: dict[tuple[str, str, str], list[dict[str, object]]] = defaultdict(list)
    companions: dict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    for line, r in enumerate(table, start=2):
        start, dur = n(r.get("TsTo", "")), n(r.get("Duration", ""))
        if start is None or dur is None:
            continue
        date, rec, tag = normalized(r["Date"]), r.get("REC", ""), r.get("Tag", "")
        owner, role = n(r.get("Focal", "")), n(r.get("Whale", ""))
        event = {"line": line, "start": start, "end": start + dur, "date": date, "rec": rec, "tag": tag}
        if owner == 1 and role == 1:
            wearers[(date, rec, tag)].append(event)
        elif owner == 0 and role is not None and role > 1:
            companions[(date, rec)].append(event)

    labelled, eligible = Counter(), []
    for line, r in enumerate(table, start=2):
        if n(r.get("Focal", "")) != 1 or n(r.get("Whale", "")) != 1:
            continue
        source_label = by_coda.get(r.get("codaNUM2018", "").strip())
        if source_label is None:
            continue
        day, vowel = normalized(r["Date"]), source_label["handv"]
        labelled[(day, vowel)] += 1
        onset, duration = n(r.get("TsTo", "")), n(r.get("Duration", ""))
        label_duration, number = n(source_label.get("Duration", "")), n(r.get("nClicks", ""))
        if onset is None or duration is None or duration <= 0 or label_duration is None or label_duration <= 0:
            continue
        if abs(duration - label_duration) > .001 or number is None or number < 3 or int(number) != number:
            continue
        count = int(number)
        gap_list = []
        for index in range(1, count):
            gap = n(r.get(f"ICI{index}", ""))
            if gap is None or gap <= 0:
                break
            gap_list.append(gap)
        if len(gap_list) != count - 1:
            continue
        last_click = onset + sum(gap_list)
        rec, tag = r.get("REC", ""), r.get("Tag", "")
        earlier = [e for e in wearers[(day, rec, tag)]
                   if float(e["start"]) < onset and float(e["end"]) <= onset
                   and onset - float(e["start"]) <= 30]
        if not earlier:
            continue
        previous = max(earlier, key=lambda e: (float(e["start"]), int(e["line"])))
        prior_gap = onset - float(previous["start"])
        if prior_gap <= 0:
            continue
        overlapped = False
        for e in companions[(day, rec)]:
            if float(e["start"]) < onset + duration and float(e["end"]) > onset:
                overlapped = True
                break
        if overlapped:
            continue
        eligible.append({"line": line, "day": day, "vowel": source_label["handv"], "tag": tag, "rec": rec,
                         "count": count, "kind": r.get("guy_coda_type", ""), "onset": onset,
                         "duration": duration, "end": last_click, "prior_gap": prior_gap})

    outcomes = Counter()
    for cue in eligible:
        key = (str(cue["day"]), str(cue["rec"]), str(cue["tag"]))
        all_own = [e for e in wearers[key] if float(e["start"]) > float(cue["end"])
                   and float(e["start"]) <= float(cue["end"]) + 10]
        all_other = [e for e in companions[(str(cue["day"]), str(cue["rec"]))]
                     if float(e["start"]) > float(cue["end"])
                     and float(e["start"]) <= float(cue["end"]) + 10]
        category = (str(cue["day"]), str(cue["vowel"]))
        if not all_own:
            outcomes[(*category, "censored" if all_other else "unobserved")] += 1
            continue
        all_own.sort(key=lambda e: (float(e["start"]), int(e["line"])))
        target = all_own[0]
        if len(all_own) > 1 and float(all_own[1]["start"]) - float(target["start"]) <= .002:
            outcomes[(*category, "ambiguous")] += 1
            continue
        gap_to_target = float(target["start"])
        if any(abs(float(e["start"]) - gap_to_target) <= .002 for e in all_other):
            outcomes[(*category, "ambiguous")] += 1
            continue
        if any(float(e["start"]) < gap_to_target - .002 for e in all_other):
            outcomes[(*category, "censored")] += 1
            continue
        cue["latency"] = gap_to_target - float(cue["end"])
        cue["target"] = int(target["line"])
        outcomes[(*category, "observed")] += 1

    strata: dict[tuple[object, ...], dict[str, list[dict[str, object]]]] = defaultdict(lambda: {"a": [], "i": []})
    for cue in eligible:
        if "latency" in cue:
            strata[(cue["day"], cue["tag"], cue["rec"], cue["count"], cue["kind"])][str(cue["vowel"])].append(cue)
    paired = []
    for group in strata.values():
        candidates = []
        for a in group["a"]:
            for i in group["i"]:
                distance = abs(float(a["onset"]) - float(i["onset"]))
                shorter_dur = min(float(a["duration"]), float(i["duration"]))
                shorter_prior = min(float(a["prior_gap"]), float(i["prior_gap"]))
                if (distance <= 60 and max(float(a["duration"]), float(i["duration"])) <= 1.2 * shorter_dur
                        and max(float(a["prior_gap"]), float(i["prior_gap"])) <= 1.2 * shorter_prior):
                    candidates.append((distance, int(a["line"]), int(i["line"]), a, i))
        candidates.sort(key=lambda q: (q[0], q[1], q[2]))
        locked_a, locked_i = set(), set()
        for _, row_a, row_i, a, i in candidates:
            if row_a in locked_a or row_i in locked_i:
                continue
            paired.append((a, i))
            locked_a.add(row_a); locked_i.add(row_i)

    paired.sort(key=lambda q: (str(q[0]["day"]), int(q[0]["line"]), int(q[1]["line"])))
    total_pairs = len(paired)
    unique = [(a, i) for a, i in paired if a["target"] != i["target"]]
    excluded_shared = total_pairs - len(unique)
    payload = [[a["day"], a["line"], i["line"], a["target"], i["target"]] for a, i in unique]
    pair_hash = hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()
    by_day = Counter(str(a["day"]) for a, _ in unique)
    enough = (len(unique) >= 30 and len(by_day) >= 6 and all(value >= 5 for value in by_day.values()))
    breakdown = {}
    for date in sorted({normalized(row["Date"]) for row in table}):
        breakdown[date] = {}
        for vowel in ("a", "i"):
            counts = {state: outcomes[date, vowel, state]
                      for state in ("observed", "censored", "unobserved", "ambiguous")}
            breakdown[date][vowel] = dict(counts, eligible=sum(counts.values()), joined=labelled[date, vowel])
    result = {
        "input_sha256": actual,
        "source_rows": {"s19": len(table), "s58": len(vowel_rows)},
        "normalized_dates": len({normalized(r["Date"]) for r in table}),
        "joined_focal_labelled_triggers": sum(labelled.values()),
        "eligible_nonoverlap_triggers": len(eligible),
        "eligible_by_label": dict(Counter(str(x["vowel"]) for x in eligible)),
        "outcomes_by_label": {label: {state: sum(count for (_, v, s), count in outcomes.items() if v == label and s == state)
                                     for state in ("observed", "censored", "unobserved", "ambiguous")}
                              for label in ("a", "i")},
        "matched_pairs_before_shared_target_exclusion": total_pairs,
        "shared_target_pairs_excluded": excluded_shared,
        "pairs": len(unique),
        "pair_list_sha256": pair_hash,
        "date_pair_counts": dict(sorted(by_day.items())),
        "counts_by_date_and_label": breakdown,
        "minimum_five_per_date_pass": bool(by_day) and all(value >= 5 for value in by_day.values()),
        "verdict": "needs scored model" if enough else "evidence gap",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
