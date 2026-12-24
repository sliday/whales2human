#!/usr/bin/env python3
"""Frozen scorer for the same-wearer spectral timing question."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import itertools
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path


MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    "ינואר": 1, "פברואר": 2, "מרץ": 3, "אפריל": 4, "מאי": 5,
    "יוני": 6, "יולי": 7, "אוגוסט": 8, "ספטמבר": 9,
    "אוקטובר": 10, "נובמבר": 11, "דצמבר": 12,
}
PINNED = {
    "s19": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "s58": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
}


def digest_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def finite(raw: str) -> float | None:
    try:
        value = float(raw.strip())
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def day_key(raw: str) -> str:
    day, month, year = raw.strip().split("-")
    month_number = MONTHS.get(month.strip().casefold())
    if month_number is None:
        month_number = int(month)
    return dt.date(int(year), month_number, int(day)).isoformat()


def main() -> None:
    cli = argparse.ArgumentParser()
    cli.add_argument("s19", type=Path)
    cli.add_argument("s58", type=Path)
    args = cli.parse_args()
    hashes = {"s19": digest_file(args.s19), "s58": digest_file(args.s58)}
    if hashes != PINNED:
        cli.error(f"input SHA-256 mismatch: got {hashes}")

    with args.s19.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    with args.s58.open(encoding="utf-8-sig", newline="") as stream:
        labels_raw = list(csv.DictReader(stream))
    manual: dict[str, dict[str, str]] = {}
    for row in labels_raw:
        if row.get("focal", "").casefold() == "true" and row.get("handv") in {"a", "i"}:
            manual[row["codanum"].strip()] = row

    self_events: dict[tuple[str, str, str], list[dict[str, object]]] = defaultdict(list)
    other_events: dict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    for line, row in enumerate(rows, 2):
        start = finite(row.get("TsTo", ""))
        duration = finite(row.get("Duration", ""))
        owner = finite(row.get("Focal", ""))
        role = finite(row.get("Whale", ""))
        if start is None or duration is None:
            continue
        date = day_key(row["Date"])
        rec = row.get("REC", "")
        event = {"line": line, "date": date, "rec": rec, "tag": row.get("Tag", ""),
                 "start": start, "duration": duration, "end": start + duration}
        if owner == 1.0 and role == 1.0:
            self_events[(date, rec, str(row.get("Tag", "")))].append(event)
        elif owner == 0.0 and role is not None and role > 1:
            other_events[(date, rec)].append(event)
    for values in self_events.values():
        values.sort(key=lambda item: (float(item["start"]), int(item["line"])))
    for values in other_events.values():
        values.sort(key=lambda item: (float(item["start"]), int(item["line"])))

    joined: Counter[tuple[str, str]] = Counter()
    valid: list[dict[str, object]] = []
    for line, row in enumerate(rows, 2):
        if finite(row.get("Focal", "")) != 1.0 or finite(row.get("Whale", "")) != 1.0:
            continue
        label_row = manual.get(row.get("codaNUM2018", "").strip())
        if label_row is None:
            continue
        date = day_key(row["Date"])
        vowel = label_row["handv"]
        joined[(date, vowel)] += 1
        start = finite(row.get("TsTo", ""))
        duration = finite(row.get("Duration", ""))
        label_duration = finite(label_row.get("Duration", ""))
        count = finite(row.get("nClicks", ""))
        if start is None or duration is None or duration <= 0 or label_duration is None or label_duration <= 0 or count is None:
            continue
        if abs(duration - label_duration) > 0.001 or count < 3 or count != int(count):
            continue
        n_clicks = int(count)
        intervals = [finite(row.get(f"ICI{k}", "")) for k in range(1, n_clicks)]
        if any(gap is None or gap <= 0 for gap in intervals):
            continue
        end = start + math.fsum(gap for gap in intervals if gap is not None)
        rec = row.get("REC", "")
        tag = row.get("Tag", "")
        prior = [event for event in self_events[(date, rec, tag)]
                 if float(event["start"]) < start and float(event["end"]) <= start
                 and start - float(event["start"]) <= 30.0]
        if not prior:
            continue
        previous_gap = start - float(prior[-1]["start"])
        if previous_gap <= 0:
            continue
        overlaps_other = any(
            float(event["start"]) < start + duration and float(event["end"]) > start
            for event in other_events[(date, rec)]
        )
        if overlaps_other:
            continue
        valid.append({"line": line, "date": date, "vowel": vowel, "tag": tag, "rec": rec,
                      "clicks": n_clicks, "type": row.get("guy_coda_type", ""),
                      "start": start, "duration": duration, "end": end,
                      "previous_gap": previous_gap})

    outcome_counts: Counter[tuple[str, str, str]] = Counter()
    for trigger in valid:
        key = (str(trigger["date"]), str(trigger["rec"]), str(trigger["tag"]))
        targets = [event for event in self_events[key]
                   if float(event["start"]) > float(trigger["end"])
                   and float(event["start"]) - float(trigger["end"]) <= 10.0]
        rival_starts = [event for event in other_events[(str(trigger["date"]), str(trigger["rec"]))]
                        if float(event["start"]) > float(trigger["end"])
                        and float(event["start"]) - float(trigger["end"]) <= 10.0]
        status_key = (str(trigger["date"]), str(trigger["vowel"]))
        if not targets:
            status = "censored" if rival_starts else "unobserved"
            outcome_counts[(*status_key, status)] += 1
            continue
        targets.sort(key=lambda event: (float(event["start"]), int(event["line"])))
        target = targets[0]
        if len(targets) > 1 and float(targets[1]["start"]) - float(target["start"]) <= 0.002:
            outcome_counts[(*status_key, "ambiguous")] += 1
            continue
        ambiguous_role = any(abs(float(event["start"]) - float(target["start"])) <= 0.002 for event in rival_starts)
        if ambiguous_role:
            outcome_counts[(*status_key, "ambiguous")] += 1
            continue
        if any(float(event["start"]) < float(target["start"]) - 0.002 for event in rival_starts):
            outcome_counts[(*status_key, "censored")] += 1
            continue
        trigger["latency"] = float(target["start"]) - float(trigger["end"])
        trigger["target_line"] = int(target["line"])
        outcome_counts[(*status_key, "observed")] += 1

    cells: dict[tuple[object, ...], dict[str, list[dict[str, object]]]] = defaultdict(lambda: {"a": [], "i": []})
    for trigger in valid:
        if "latency" in trigger:
            key = (trigger["date"], trigger["tag"], trigger["rec"], trigger["clicks"], trigger["type"])
            cells[key][str(trigger["vowel"])].append(trigger)
    pairs: list[tuple[dict[str, object], dict[str, object]]] = []
    for group in cells.values():
        edges = []
        for after_a in group["a"]:
            for after_i in group["i"]:
                time_distance = abs(float(after_a["start"]) - float(after_i["start"]))
                duration_ratio = max(float(after_a["duration"]), float(after_i["duration"])) / min(float(after_a["duration"]), float(after_i["duration"]))
                prior_ratio = max(float(after_a["previous_gap"]), float(after_i["previous_gap"])) / min(float(after_a["previous_gap"]), float(after_i["previous_gap"]))
                if time_distance <= 60.0 and duration_ratio <= 1.2 and prior_ratio <= 1.2:
                    edges.append((time_distance, int(after_a["line"]), int(after_i["line"]), after_a, after_i))
        edges.sort(key=lambda item: (item[0], item[1], item[2]))
        used_a: set[int] = set()
        used_i: set[int] = set()
        for _, a_line, i_line, after_a, after_i in edges:
            if a_line not in used_a and i_line not in used_i:
                pairs.append((after_a, after_i))
                used_a.add(a_line)
                used_i.add(i_line)

    pairs.sort(key=lambda pair: (str(pair[0]["date"]), int(pair[0]["line"]), int(pair[1]["line"])))
    shared_pairs = [(a, i) for a, i in pairs if a["target_line"] == i["target_line"]]
    pairs = [(a, i) for a, i in pairs if a["target_line"] != i["target_line"]]
    pair_payload = [[str(a["date"]), int(a["line"]), int(i["line"]), int(a["target_line"]), int(i["target_line"])]
                    for a, i in pairs]
    pair_hash = hashlib.sha256(json.dumps(pair_payload, separators=(",", ":")).encode()).hexdigest()
    pairs_per_day = Counter(str(a["date"]) for a, _ in pairs)
    each_day_ok = bool(pairs_per_day) and min(pairs_per_day.values()) >= 5
    enough = len(pairs) >= 30 and len(pairs_per_day) >= 6 and each_day_ok
    eligible = Counter((str(cue["date"]), str(cue["vowel"])) for cue in valid)
    states = ("observed", "censored", "unobserved", "ambiguous")
    by_day_label = {}
    for day in sorted({day_key(row["Date"]) for row in rows}):
        by_day_label[day] = {}
        for label in ("a", "i"):
            by_day_label[day][label] = {
                "joined": joined[day, label],
                "eligible": eligible[day, label],
                **{kind: outcome_counts[day, label, kind] for kind in states},
            }
    result: dict[str, object] = {
        "input_sha256": hashes,
        "source_rows": {"s19": len(rows), "s58": len(labels_raw)},
        "normalized_dates": len({day_key(row["Date"]) for row in rows}),
        "joined_focal_labelled_triggers": sum(joined.values()),
        "eligible_nonoverlap_triggers": len(valid),
        "eligible_by_label": dict(Counter(str(row["vowel"]) for row in valid)),
        "outcomes_by_label": {label: {kind: sum(n for (_, current, status), n in outcome_counts.items()
                                                  if current == label and status == kind)
                                      for kind in ("observed", "censored", "unobserved", "ambiguous")}
                              for label in ("a", "i")},
        "matched_pairs_before_shared_target_exclusion": len(pairs) + len(shared_pairs),
        "shared_target_pairs_excluded": len(shared_pairs),
        "pairs": len(pairs),
        "pair_list_sha256": pair_hash,
        "date_pair_counts": dict(pairs_per_day),
        "counts_by_date_and_label": by_day_label,
        "minimum_five_per_date_pass": each_day_ok,
        "verdict": "pending computation" if enough else "evidence gap",
    }
    if enough:
        by_date: dict[str, list[float]] = defaultdict(list)
        for a, i in pairs:
            by_date[str(a["date"])].append(math.log10(float(a["latency"]) / float(i["latency"])))
        means = {date: math.fsum(values) / len(values) for date, values in sorted(by_date.items())}
        estimate = math.fsum(means.values()) / len(means)
        flips = [math.fsum(sign * value for sign, value in zip(signs, means.values())) / len(means)
                 for signs in itertools.product((-1.0, 1.0), repeat=len(means))]
        p_value = sum(abs(value) >= abs(estimate) - 1e-15 for value in flips) / len(flips)
        rng = random.Random(20261224)
        values = list(means.values())
        boot = []
        for _ in range(20000):
            sample = [values[rng.randrange(len(values))] for _ in values]
            boot.append(math.fsum(sample) / len(sample))
        boot.sort()
        def percentile(q: float) -> float:
            position = (len(boot) - 1) * q
            low, high = math.floor(position), math.ceil(position)
            return boot[low] if low == high else boot[low] + (position - low) * (boot[high] - boot[low])
        ci95 = [percentile(.025), percentile(.975)]
        ci90 = [percentile(.05), percentile(.95)]
        leaveout = {day: math.fsum(value for other, value in means.items() if other != day) / (len(means)-1)
                    for day in means}
        direction_ok = sum(value * estimate > 0 for value in means.values()) >= math.ceil(2 * len(means) / 3)
        stable = all((value <= 0 if estimate < 0 else value >= 0) for value in leaveout.values())
        detected = ((ci95[0] > 0 or ci95[1] < 0) and p_value < .05 and abs(estimate) >= math.log10(1.2)
                    and direction_ok and stable)
        equivalent = ci90[0] > -math.log10(1.2) and ci90[1] < math.log10(1.2)
        result.update({"date_means_log10_a_over_i": means, "estimate_log10_a_over_i": estimate,
                       "geometric_latency_ratio_a_over_i": 10 ** estimate,
                       "exact_two_sided_sign_flip_p": p_value, "bootstrap95_log10": ci95,
                       "bootstrap90_log10": ci90, "leave_one_date_out": leaveout,
                       "detection_gates_pass": detected, "equivalence_gate_pass": equivalent,
                       "verdict": "difference detected" if detected else ("20% difference excluded" if equivalent else "inconclusive")})
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
