#!/usr/bin/env python3
"""Frozen scorer for the spectral-reply timing question.

Inputs remain in their source locations. This program prints aggregate results
only and does not write or redistribute either source table.
"""
from __future__ import annotations

import argparse
import csv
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


def number(value: str) -> float:
    return float(value.strip())


def canonical_date(value: str) -> str:
    day, month, year = value.strip().split("-")
    key = month.strip().casefold()
    month_number = MONTHS.get(key)
    if month_number is None:
        month_number = int(month)
    return dt.date(int(year), month_number, int(day)).isoformat()


def finite(value: str) -> float | None:
    try:
        result = number(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def quantile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    low = math.floor(position)
    high = math.ceil(position)
    if low == high:
        return ordered[low]
    weight = position - low
    return ordered[low] * (1.0 - weight) + ordered[high] * weight


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("s19", type=Path)
    parser.add_argument("s58", type=Path)
    args = parser.parse_args()

    input_hashes = {"s19": sha256(args.s19), "s58": sha256(args.s58)}
    expected_hashes = {
        "s19": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "s58": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    }
    if input_hashes != expected_hashes:
        parser.error(f"input SHA-256 mismatch: got {input_hashes}")

    with args.s19.open(encoding="utf-8-sig", newline="") as handle:
        s19 = list(csv.DictReader(handle))
    with args.s58.open(encoding="utf-8-sig", newline="") as handle:
        s58 = list(csv.DictReader(handle))

    labels: dict[str, dict[str, str]] = {}
    for row in s58:
        if row.get("handv") in {"a", "i"} and row.get("focal", "").casefold() == "true":
            labels[row["codanum"].strip()] = row

    other_by_rec: dict[str, list[tuple[float, str, str, int, float]]] = defaultdict(list)
    for row_number, row in enumerate(s19, start=2):
        focal = finite(row.get("Focal", ""))
        whale = finite(row.get("Whale", ""))
        start = finite(row.get("TsTo", ""))
        duration = finite(row.get("Duration", ""))
        if focal == 0.0 and whale is not None and whale > 1 and start is not None and duration is not None:
            other_by_rec[row.get("REC", "")].append(
                (start, canonical_date(row["Date"]), row.get("REC", ""), row_number, start + duration)
            )
    for stream in other_by_rec.values():
        stream.sort()

    eligible: list[dict[str, object]] = []
    join_counts: Counter[str] = Counter()
    for row_number, row in enumerate(s19, start=2):
        focal = finite(row.get("Focal", ""))
        whale = finite(row.get("Whale", ""))
        if focal != 1.0 or whale != 1.0:
            continue
        label_row = labels.get(row.get("codaNUM2018", "").strip())
        if label_row is None:
            continue
        date = canonical_date(row["Date"])
        label = label_row["handv"]
        join_counts[(date, label)] += 1
        duration = finite(row.get("Duration", ""))
        label_duration = finite(label_row.get("Duration", ""))
        if duration is None or label_duration is None or abs(duration - label_duration) > 0.001:
            continue
        start = finite(row.get("TsTo", ""))
        count_value = finite(row.get("nClicks", ""))
        if start is None or count_value is None or not count_value.is_integer():
            continue
        n_clicks = int(count_value)
        if n_clicks < 3:
            continue
        intervals = [finite(row.get(f"ICI{k}", "")) for k in range(1, n_clicks)]
        if any(value is None or value <= 0 for value in intervals):
            continue
        end = start + sum(value for value in intervals if value is not None)
        eligible.append({
            "row": row_number,
            "date": date,
            "label": label,
            "tag": row.get("Tag", ""),
            "rec": row.get("REC", ""),
            "n": n_clicks,
            "type": row.get("guy_coda_type", ""),
            "start": start,
            "end": end,
            "duration_end": start + duration,
        })

    outcome_counts: Counter[tuple[str, str, str]] = Counter()
    for trigger in eligible:
        date = str(trigger["date"])
        label = str(trigger["label"])
        stream = other_by_rec.get(str(trigger["rec"]), [])
        candidates = [
            event for event in stream
            if event[1] == date and event[0] > float(trigger["end"])
            and event[0] - float(trigger["end"]) <= 10.0
        ]
        trigger["overlap"] = any(
            event[1] == date and event[0] < float(trigger["duration_end"])
            and event[4] > float(trigger["start"])
            for event in stream
        )
        if not candidates:
            outcome_counts[(date, label, "unobserved")] += 1
            continue
        if len(candidates) > 1 and candidates[1][0] - candidates[0][0] <= 0.002:
            outcome_counts[(date, label, "ambiguous")] += 1
            continue
        trigger["latency"] = candidates[0][0] - float(trigger["end"])
        trigger["next_event_row"] = candidates[0][3]
        outcome_counts[(date, label, "observed")] += 1

    def match_pairs(inputs: list[dict[str, object]]) -> list[tuple[dict[str, object], dict[str, object]]]:
        strata: dict[tuple[object, ...], dict[str, list[dict[str, object]]]] = defaultdict(
            lambda: {"a": [], "i": []}
        )
        for trigger in inputs:
            if "latency" in trigger:
                key = (trigger["date"], trigger["tag"], trigger["rec"], trigger["n"], trigger["type"])
                strata[key][str(trigger["label"])].append(trigger)
        matched: list[tuple[dict[str, object], dict[str, object]]] = []
        for group in strata.values():
            possible = []
            for after_a in group["a"]:
                for after_i in group["i"]:
                    distance = abs(float(after_a["start"]) - float(after_i["start"]))
                    if distance <= 60.0:
                        possible.append((distance, int(after_a["row"]), int(after_i["row"]), after_a, after_i))
            possible.sort(key=lambda item: item[:3])
            used_a: set[int] = set()
            used_i: set[int] = set()
            for _, a_row, i_row, after_a, after_i in possible:
                if a_row not in used_a and i_row not in used_i:
                    matched.append((after_a, after_i))
                    used_a.add(a_row)
                    used_i.add(i_row)
        return sorted(matched, key=lambda pair: (str(pair[0]["date"]), int(pair[0]["row"]), int(pair[1]["row"])))

    def hash_pairs(matched: list[tuple[dict[str, object], dict[str, object]]]) -> str:
        row_pairs = [[str(a["date"]), int(a["row"]), int(i["row"])] for a, i in matched]
        return hashlib.sha256(
            json.dumps(row_pairs, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        ).hexdigest()

    pairs = match_pairs(eligible)
    kept = [(a, i) for a, i in pairs if not (a["overlap"] or i["overlap"])]
    clean_pairs = match_pairs([trigger for trigger in eligible if not trigger.get("overlap", False)])
    distinct_outcome_pairs = [
        (a, i) for a, i in clean_pairs if a["next_event_row"] != i["next_event_row"]
    ]

    pairs.sort(key=lambda pair: (str(pair[0]["date"]), int(pair[0]["row"]), int(pair[1]["row"])))
    pair_hash = hash_pairs(pairs)

    by_date: dict[str, list[float]] = defaultdict(list)
    for a, i in pairs:
        by_date[str(a["date"])].append(
            math.log10(float(a["latency"]) / float(i["latency"]))
        )
    date_means = {date: sum(values) / len(values) for date, values in sorted(by_date.items())}
    score = sum(date_means.values()) / len(date_means)
    signed = []
    for signs in itertools.product((-1.0, 1.0), repeat=len(date_means)):
        signed.append(sum(sign * value for sign, value in zip(signs, date_means.values())) / len(date_means))
    p_value = sum(abs(value) >= abs(score) - 1e-15 for value in signed) / len(signed)

    date_values = list(date_means.values())
    bootstrap = []
    for sample in itertools.product(date_values, repeat=len(date_values)):
        bootstrap.append(sum(sample) / len(sample))
    ci95 = [quantile(bootstrap, 0.025), quantile(bootstrap, 0.975)]
    ci90 = [quantile(bootstrap, 0.05), quantile(bootstrap, 0.95)]
    lodo = {
        date: sum(value for other, value in date_means.items() if other != date) / (len(date_means) - 1)
        for date in date_means
    }
    direction_dates = sum(value * score > 0 for value in date_means.values())
    assoc_detected = (
        ci95[0] > 0 or ci95[1] < 0
    ) and abs(score) >= math.log10(1.2) and direction_dates >= math.ceil(2 * len(date_means) / 3) and all(
        value == 0 or (value > 0) == (score > 0) for value in lodo.values()
    )
    equivalent = ci90[0] > -math.log10(1.2) and ci90[1] < math.log10(1.2)
    enough = len(pairs) >= 30 and len(date_means) >= 6
    # Post-score caution only: the original plan gave no sign-flip alpha.
    if not enough:
        verdict = "evidence gap"
    elif assoc_detected and p_value < 0.05:
        verdict = "association detected"
    elif equivalent:
        verdict = "20% difference excluded"
    else:
        verdict = "inconclusive"

    eligible_counts = Counter((str(row["date"]), str(row["label"])) for row in eligible)
    pair_tags: dict[str, Counter[str]] = defaultdict(Counter)
    for a, _ in pairs:
        pair_tags[str(a["date"])][str(a["tag"])] += 1
    per_date = {}
    for date, count in date_means.items():
        n_pairs = len(by_date[date])
        per_date[date] = {
            "pairs": n_pairs,
            "mean_log10_ratio": count,
            "a_over_i_ratio": 10 ** count,
            "share_of_pairs": n_pairs / len(pairs),
            "pairs_by_tag": dict(pair_tags[date]),
        }
    by_date_label = {}
    all_dates = sorted({canonical_date(row["Date"]) for row in s19})
    for date in all_dates:
        by_date_label[date] = {}
        for label in ("a", "i"):
            by_date_label[date][label] = {
                "joined_focal_label": join_counts[(date, label)],
                "eligible_after_click_checks": eligible_counts[(date, label)],
                "observed": outcome_counts[(date, label, "observed")],
                "unobserved": outcome_counts[(date, label, "unobserved")],
                "ambiguous": outcome_counts[(date, label, "ambiguous")],
            }

    result = {
        "input_sha256": input_hashes,
        "source_rows": {"s19": len(s19), "s58": len(s58)},
        "normalised_dates": len({canonical_date(row["Date"]) for row in s19}),
        "eligible_labelled_triggers": len(eligible),
        "eligible_by_label": dict(Counter(str(row["label"]) for row in eligible)),
        "eligibility_outcomes_by_date_and_label": by_date_label,
        "outcomes_by_label": {
            label: {
                status: sum(value for (_, current_label, current_status), value in outcome_counts.items()
                            if current_label == label and current_status == status)
                for status in ("observed", "unobserved", "ambiguous")
            }
            for label in ("a", "i")
        },
        "pairs": len(pairs),
        "pair_list_sha256": pair_hash,
        "overlap_and_shared_outcome_audit": {
            "base_pairs_with_at_least_one_overlapping_cue": sum(
                bool(a.get("overlap")) or bool(i.get("overlap")) for a, i in pairs
            ),
            "base_pairs_sharing_the_same_next_event": sum(
                a["next_event_row"] == i["next_event_row"] for a, i in pairs
            ),
            "nonoverlap_pairs_without_rematching": len(kept),
            "nonoverlap_distinct_pairs_without_rematching": sum(
                a["next_event_row"] != i["next_event_row"] for a, i in kept
            ),
            "nonoverlap_pairs_after_rematching": len(clean_pairs),
            "nonoverlap_dates_after_rematching": len({str(a["date"]) for a, _ in clean_pairs}),
            "nonoverlap_pair_counts_by_date": dict(Counter(str(a["date"]) for a, _ in clean_pairs)),
            "nonoverlap_pairs_with_shared_next_event": len(clean_pairs) - len(distinct_outcome_pairs),
            "pairs_after_overlap_and_shared_outcome_exclusions": len(distinct_outcome_pairs),
            "pair_list_sha256_after_overlap_exclusion": hash_pairs(clean_pairs),
            "pair_list_sha256_after_both_exclusions": hash_pairs(distinct_outcome_pairs),
        },
        "dates_scored": len(date_means),
        "score_mean_log10_a_over_i": score,
        "geometric_latency_ratio_a_over_i": 10 ** score,
        "exact_two_sided_sign_flip_p": p_value,
        "date_cluster_bootstrap_method": "exhaustive resampling of date means with replacement; linear quantiles",
        "ci95_log10": ci95,
        "ci90_log10": ci90,
        "date_results": per_date,
        "leave_one_date_out": lodo,
        "negative_date_directions": sum(value < 0 for value in date_values),
        "dates_agreeing_with_estimate": direction_dates,
        "largest_date_pair_share": max(len(values) for values in by_date.values()) / len(pairs),
        "date_level_sample_sd_log10": math.sqrt(
            sum((value - score) ** 2 for value in date_means.values()) / (len(date_means) - 1)
        ),
        "date_level_standard_error_log10": math.sqrt(
            sum((value - score) ** 2 for value in date_means.values()) / (len(date_means) - 1)
        ) / math.sqrt(len(date_means)),
        "rough_80pct_mde_log10_t_approximation": 3.289 * math.sqrt(
            sum((value - score) ** 2 for value in date_means.values()) / (len(date_means) - 1)
        ) / math.sqrt(len(date_means)),
        "rough_80pct_mde_latency_ratio": 10 ** (
            3.289 * math.sqrt(sum((value - score) ** 2 for value in date_means.values()) / (len(date_means) - 1))
            / math.sqrt(len(date_means))
        ),
        "preregistered_ci_effect_direction_leaveout_gates_pass": bool(assoc_detected),
        "preregistered_equivalence_gate_pass": bool(equivalent),
        "verdict": verdict,
        "verdict_note": (
            "Exploratory. The sign-flip alpha of 0.05 is a post-score reporting rule. "
            "The frozen plan named the test without specifying alpha."
        ),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
