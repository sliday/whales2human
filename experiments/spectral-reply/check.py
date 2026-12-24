#!/usr/bin/env python3
"""Independent recount using a small RFC 4180 reader (no csv module)."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import itertools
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


def parse_csv(path: Path) -> list[dict[str, str]]:
    text = path.read_text(encoding="utf-8-sig")
    records: list[list[str]] = []
    record: list[str] = []
    field: list[str] = []
    quoted = False
    index = 0
    while index < len(text):
        char = text[index]
        if quoted:
            if char == '"':
                if index + 1 < len(text) and text[index + 1] == '"':
                    field.append('"')
                    index += 1
                else:
                    quoted = False
            else:
                field.append(char)
        elif char == '"' and not field:
            quoted = True
        elif char == ',':
            record.append("".join(field))
            field = []
        elif char == '\n' or char == '\r':
            record.append("".join(field))
            field = []
            if record != [""]:
                records.append(record)
            record = []
            if char == '\r' and index + 1 < len(text) and text[index + 1] == '\n':
                index += 1
        else:
            field.append(char)
        index += 1
    if field or record:
        record.append("".join(field))
        records.append(record)
    header = records[0]
    return [dict(zip(header, row)) for row in records[1:]]


def as_number(value: str) -> float | None:
    try:
        result = float(value.strip())
    except (TypeError, ValueError):
        return None
    if not math.isfinite(result):
        return None
    return result


def date_key(value: str) -> str:
    day, month, year = value.strip().split("-")
    number = MONTHS.get(month.strip().casefold())
    if number is None:
        number = int(month)
    return dt.date(int(year), number, int(day)).isoformat()


def percentile(sorted_values: list[float], quantile: float) -> float:
    point = quantile * (len(sorted_values) - 1)
    lo = int(point)
    hi = min(lo + 1, len(sorted_values) - 1)
    part = point - lo
    return sorted_values[lo] + part * (sorted_values[hi] - sorted_values[lo])


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    cli = argparse.ArgumentParser()
    cli.add_argument("s19", type=Path)
    cli.add_argument("s58", type=Path)
    args = cli.parse_args()

    source_hashes = {"s19": file_hash(args.s19), "s58": file_hash(args.s58)}
    pinned = {
        "s19": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "s58": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    }
    if source_hashes != pinned:
        cli.error(f"input SHA-256 mismatch: got {source_hashes}")

    source = parse_csv(args.s19)
    annotations = parse_csv(args.s58)
    category_for: dict[str, str] = {}
    duration_for: dict[str, float] = {}
    for annotation in annotations:
        if annotation.get("focal", "").casefold() != "true" or annotation.get("handv") not in ("a", "i"):
            continue
        key = annotation["codanum"].strip()
        category_for[key] = annotation["handv"]
        parsed_duration = as_number(annotation.get("Duration", ""))
        if parsed_duration is not None:
            duration_for[key] = parsed_duration

    other_events: dict[str, list[tuple[float, str, int, float]]] = defaultdict(list)
    for line_number, event in enumerate(source, 2):
        owner = as_number(event.get("Focal", ""))
        role = as_number(event.get("Whale", ""))
        onset = as_number(event.get("TsTo", ""))
        duration = as_number(event.get("Duration", ""))
        if owner == 0 and role is not None and role > 1 and onset is not None and duration is not None:
            other_events[event.get("REC", "")].append((onset, date_key(event["Date"]), line_number, onset + duration))
    for events in other_events.values():
        events.sort()

    scored_inputs: list[dict[str, object]] = []
    for row_index, item in enumerate(source, 2):
        if as_number(item.get("Focal", "")) != 1 or as_number(item.get("Whale", "")) != 1:
            continue
        coda = item.get("codaNUM2018", "").strip()
        if coda not in category_for:
            continue
        this_duration = as_number(item.get("Duration", ""))
        if this_duration is None or coda not in duration_for or abs(this_duration - duration_for[coda]) > 0.001:
            continue
        onset = as_number(item.get("TsTo", ""))
        n_float = as_number(item.get("nClicks", ""))
        if onset is None or n_float is None or n_float != int(n_float) or n_float < 3:
            continue
        n_clicks = int(n_float)
        gaps = []
        for gap_number in range(1, n_clicks):
            gap = as_number(item.get(f"ICI{gap_number}", ""))
            if gap is None or gap <= 0:
                break
            gaps.append(gap)
        if len(gaps) != n_clicks - 1:
            continue
        end_time = onset + math.fsum(gaps)
        scored_inputs.append({
            "line": row_index,
            "day": date_key(item["Date"]),
            "vowel": category_for[coda],
            "tag": item.get("Tag", ""),
            "rec": item.get("REC", ""),
            "clicks": n_clicks,
            "type": item.get("guy_coda_type", ""),
            "onset": onset,
            "end": end_time,
            "duration_end": onset + this_duration,
        })

    status: Counter[tuple[str, str, str]] = Counter()
    for trigger in scored_inputs:
        stream = other_events.get(str(trigger["rec"]), [])
        following = [event for event in stream if event[1] == trigger["day"]
                     and event[0] > float(trigger["end"])
                     and event[0] <= float(trigger["end"]) + 10.0]
        trigger["overlap"] = any(event[1] == trigger["day"]
                                 and event[0] < float(trigger["duration_end"])
                                 and event[3] > float(trigger["onset"])
                                 for event in stream)
        day, vowel = str(trigger["day"]), str(trigger["vowel"])
        if not following:
            status[(day, vowel, "unobserved")] += 1
            continue
        if len(following) > 1 and following[1][0] - following[0][0] <= 0.002:
            status[(day, vowel, "ambiguous")] += 1
            continue
        trigger["latency"] = following[0][0] - float(trigger["end"])
        trigger["event_line"] = following[0][2]
        status[(day, vowel, "observed")] += 1

    def match(items: list[dict[str, object]]) -> list[tuple[dict[str, object], dict[str, object]]]:
        cells: dict[tuple[object, ...], dict[str, list[dict[str, object]]]] = defaultdict(lambda: {"a": [], "i": []})
        for trigger in items:
            if "latency" in trigger:
                cells[(trigger["day"], trigger["tag"], trigger["rec"], trigger["clicks"], trigger["type"])][str(trigger["vowel"])].append(trigger)
        result: list[tuple[dict[str, object], dict[str, object]]] = []
        for cell in cells.values():
            distances = []
            for first in cell["a"]:
                for second in cell["i"]:
                    separation = abs(float(first["onset"]) - float(second["onset"]))
                    if separation <= 60.0:
                        distances.append((separation, int(first["line"]), int(second["line"]), first, second))
            distances.sort(key=lambda x: (x[0], x[1], x[2]))
            seen_a: set[int] = set()
            seen_i: set[int] = set()
            for _, a_line, i_line, first, second in distances:
                if a_line not in seen_a and i_line not in seen_i:
                    result.append((first, second))
                    seen_a.add(a_line)
                    seen_i.add(i_line)
        return sorted(result, key=lambda x: (str(x[0]["day"]), int(x[0]["line"]), int(x[1]["line"])))

    def digest(matched: list[tuple[dict[str, object], dict[str, object]]]) -> str:
        rows = [[x[0]["day"], x[0]["line"], x[1]["line"]] for x in matched]
        return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()

    chosen = match(scored_inputs)
    survivors = [(a, i) for a, i in chosen if not a["overlap"] and not i["overlap"]]
    clear = match([row for row in scored_inputs if not row.get("overlap", False)])
    clear_unique = [(a, i) for a, i in clear if a["event_line"] != i["event_line"]]
    pair_digest = digest(chosen)

    buckets: dict[str, list[float]] = defaultdict(list)
    tag_buckets: dict[str, Counter[str]] = defaultdict(Counter)
    for left, right in chosen:
        buckets[str(left["day"])].append(math.log10(float(left["latency"]) / float(right["latency"])))
        tag_buckets[str(left["day"])][str(left["tag"])] += 1
    means = {day: math.fsum(items) / len(items) for day, items in sorted(buckets.items())}
    estimate = math.fsum(means.values()) / len(means)
    flips = [math.fsum(x * m for x, m in zip(signs, means.values())) / len(means)
             for signs in itertools.product((-1.0, 1.0), repeat=len(means))]
    p_exact = sum(abs(x) >= abs(estimate) - 1e-15 for x in flips) / len(flips)
    boot = sorted(math.fsum(selection) / len(selection)
                  for selection in itertools.product(means.values(), repeat=len(means)))
    interval95 = [percentile(boot, .025), percentile(boot, .975)]
    interval90 = [percentile(boot, .05), percentile(boot, .95)]
    agreeing = sum((v > 0 and estimate > 0) or (v < 0 and estimate < 0) for v in means.values())
    direction_ok = agreeing >= math.ceil(2 * len(means) / 3)
    omissions = [math.fsum(v for other, v in means.items() if other != day) / (len(means) - 1) for day in means]
    stable = all((v <= 0 if estimate < 0 else v >= 0) for v in omissions)
    criteria = (interval95[0] > 0 or interval95[1] < 0) and abs(estimate) >= math.log10(1.2) and direction_ok and stable
    # Check the exploratory reporting rule separately from the four frozen gates.
    verdict = "inconclusive"
    if len(chosen) < 30 or len(means) < 6:
        verdict = "evidence gap"
    elif criteria and p_exact < .05:
        verdict = "association detected"
    elif max(map(abs, interval90)) < math.log10(1.2):
        verdict = "20% difference excluded"
    date_sd = math.sqrt(math.fsum((value - estimate) ** 2 for value in means.values()) / (len(means) - 1))
    date_se = date_sd / math.sqrt(len(means))

    print(json.dumps({
        "input_sha256": source_hashes,
        "eligible_labelled_triggers": len(scored_inputs),
        "outcomes": {vowel: {kind: sum(n for (_, current_vowel, current_kind), n in status.items()
                                         if current_vowel == vowel and current_kind == kind)
                             for kind in ("observed", "unobserved", "ambiguous")}
                      for vowel in ("a", "i")},
        "pairs": len(chosen),
        "pair_list_sha256": pair_digest,
        "overlap_and_shared_outcome_audit": {
            "base_pairs_with_at_least_one_overlapping_cue": sum(bool(a.get("overlap")) or bool(i.get("overlap")) for a, i in chosen),
            "base_pairs_sharing_the_same_next_event": sum(a["event_line"] == i["event_line"] for a, i in chosen),
            "nonoverlap_pairs_without_rematching": len(survivors),
            "nonoverlap_distinct_pairs_without_rematching": sum(
                x["event_line"] != y["event_line"] for x, y in survivors
            ),
            "nonoverlap_pairs_after_rematching": len(clear),
            "nonoverlap_dates_after_rematching": len({str(a["day"]) for a, _ in clear}),
            "nonoverlap_pair_counts_by_date": dict(Counter(str(a["day"]) for a, _ in clear)),
            "nonoverlap_pairs_with_shared_next_event": len(clear) - len(clear_unique),
            "pairs_after_overlap_and_shared_outcome_exclusions": len(clear_unique),
            "pair_list_sha256_after_overlap_exclusion": digest(clear),
            "pair_list_sha256_after_both_exclusions": digest(clear_unique),
        },
        "dates_scored": len(means),
        "date_means_log10_a_over_i": means,
        "pair_counts_by_date_and_tag": {day: dict(counts) for day, counts in sorted(tag_buckets.items())},
        "estimate_log10_a_over_i": estimate,
        "exact_sign_flip_p": p_exact,
        "bootstrap95_log10": interval95,
        "bootstrap90_log10": interval90,
        "dates_agreeing_with_estimate": agreeing,
        "four_frozen_effect_stability_gates_pass": criteria,
        "verdict": verdict,
        "date_level_sample_sd_log10": date_sd,
        "date_level_standard_error_log10": date_se,
        "rough_80pct_mde_log10_t_approximation": 3.289 * date_se,
        "rough_80pct_mde_latency_ratio": 10 ** (3.289 * date_se),
    }, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
