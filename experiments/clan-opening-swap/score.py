"""Exact bounds for substitutions shared across Pacific catalogue predictions."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import prod
from pathlib import Path
from runpy import run_path


PARENT = Path(__file__).resolve().parent.parent / "clan-openings"


def read_study(path):
    original = run_path(str(PARENT / "score.py"))
    groups, counts = original["load"](path, False)
    donors, targets = original["prepare"](groups, counts)
    libraries = defaultdict(dict)
    for (area, year, clan), by_day in donors.items():
        libraries[area, year][clan] = by_day
    panels = {}
    models = {}
    cases = defaultdict(list)
    rejects = Counter()
    for (area, year), clans in sorted(libraries.items()):
        for pair in combinations(sorted(clans), 2):
            arms = [targets[area, year, clan] for clan in pair]
            shared = {row[0] for row in arms[0]} & {row[0] for row in arms[1]}
            model = original["model"](libraries, area, year, pair, -1)
            if model is None:
                rejects["donor support"] += 1
                continue
            eligible = [[(day, group, rows) for day, group, rows in arm
                         if day not in shared and len(rows) >= 10] for arm in arms]
            if not all(eligible):
                rejects["target support"] += 1
                continue
            models[area, year, pair] = model
            for clan, arm in zip(pair, eligible):
                for day, group, rows in arm:
                    features = dict(rows)
                    selected = sorted(features,
                                      key=lambda line: (sha256(str(line).encode()).digest(), line))[:10]
                    panels[day, group] = selected, features
                    cases[day, group].append((area, year, pair, clan, day, group))
    return original["decision"], panels, models, cases, dict(counts | rejects)


def equal_weights(keys):
    children = defaultdict(set)
    for key in keys:
        for size in range(1, len(key)):
            children[key[:size]].add(key[size])
    return {key: Fraction(1, prod(len(children[key[:size]]) for size in range(1, len(key))))
            for key in keys}


def predictions(rows, panel_cases, models, vote):
    return {case: tuple(1 + (1 if case[3] == case[2][0] else -1) * value
                        for value in vote(models[case[:3]], rows))
            for case in panel_cases}


def candidate_deltas(panels, models, cases, vote, weights, original):
    options = {"same": {}, "any": {}}
    legal_groups = set()
    swaps = Counter()
    for panel, (selected, features) in sorted(panels.items()):
        area = cases[panel][0][0]
        outside = sorted(features.keys() - set(selected))
        for index, removed in enumerate(selected):
            for added in outside:
                same = features[removed][0] == features[added][0]
                sample = [features[line] for line in selected]
                sample[index] = features[added]
                swapped = predictions(sample, cases[panel], models, vote)
                delta = sum(weights[key] * (new[1] - new[0] - old[1] + old[0]) / 2
                            for key, new in swapped.items() for old in (original[key],))
                witness = (*panel, removed, added)
                if same:
                    legal_groups.add(panel)
                    if any(new[0] != original[key][0] for key, new in swapped.items()):
                        raise ValueError("same-length swap changed count credit")
                for kind in ("same", "any") if same else ("any",):
                    swaps[kind] += 1
                    key = witness[0], area, delta
                    if key not in options[kind] or witness < options[kind][key]:
                        options[kind][key] = witness
    return options, legal_groups, dict(swaps)


def bounds(gains, coefficients, options):
    base = sum(coefficients[area] * gains[area] for area in coefficients)
    result = []
    for direction in (-1, 1):
        per_day = {}
        for (day, area, delta), witness in options.items():
            if area not in coefficients:
                continue
            rank = (-direction * coefficients[area] * delta, witness)
            if rank[0] < 0 and (day not in per_day or rank < per_day[day]):
                per_day[day] = rank
        ranked = sorted(per_day.values())[:3]
        result.append([(base - direction * sum(cost for cost, _ in ranked[:budget]),
                        tuple(sorted(w for _, w in ranked[:budget])))
                       for budget in range(4)])
    return result


def objectives(gains):
    areas = sorted(gains)
    contrasts = {}
    for a, b in combinations(areas, 2):
        if abs(gains[a] - gains[b]) >= Fraction(1, 10):
            high, low = (a, b) if gains[a] > gains[b] else (b, a)
            contrasts[f"{high} > {low}"] = {high: 1, low: -1}
    pooled = {"all": {a: Fraction(1, len(areas)) for a in areas}} if areas else {}
    if len(areas) > 1:
        pooled.update({f"omit {a}": {b: Fraction(1, len(areas) - 1) for b in areas if b != a}
                       for a in areas})
    return contrasts, pooled


def run(path, details=False):
    vote, panels, models, cases, counts = read_study(path)
    original = {}
    for panel, (selected, features) in panels.items():
        original.update(predictions([features[line] for line in selected], cases[panel], models, vote))
    weights = equal_weights(original)
    area_accuracy = defaultdict(lambda: [Fraction(0), Fraction(0)])
    for key, values in original.items():
        for model, value in enumerate(values):
            area_accuracy[key[0]][model] += weights[key] * value / 2
    gains = {area: scores[1] - scores[0] for area, scores in sorted(area_accuracy.items())}
    options, legal, swaps = candidate_deltas(panels, models, cases, vote, weights, original)
    legal_seasons = {case[:2] for panel in legal for case in cases[panel]}
    support = len({area for area, _ in legal_seasons}) >= 4 and len(legal_seasons) >= 6
    contrasts, pooled = objectives(gains)
    raw = {mode: {key: bounds(gains, coeff, changes)
                  for key, coeff in (contrasts | pooled).items()}
           for mode, changes in options.items()}
    witness_checks = {}
    for mode, results in raw.items():
        for key, endpoints in results.items():
            coeff = (contrasts | pooled)[key]
            for value, event in endpoints[0] + endpoints[1]:
                changed = {}
                for day, group, removed, added in event:
                    panel = day, group
                    selected, features = panels[panel]
                    sample = [features[added if line == removed else line] for line in selected]
                    changed.update(predictions(sample, cases[panel], models, vote))
                actual = sum(weights[k] * coeff[k[0]] * (b - a) / 2
                             for k, (a, b) in (original | changed).items() if k[0] in coeff)
                if actual != value:
                    raise ValueError("end point fails full-table replay")
                if details:
                    changed_cases = [(case, original[case], alt)
                                     for case, alt in sorted(changed.items()) if original[case] != alt]
                    witness_checks[mode, key, event] = changed_cases

    first = {key: next((k for k, (value, _) in enumerate(raw["same"][key][0]) if value <= 0), None)
             for key in contrasts}
    result = {
        "audit": counts, "cases": len(original), "panels": len(panels),
        "dates": len({day for day, _ in panels}), "pairs": len(models), "swaps": swaps,
        "legal_panels": len(legal), "legal_seasons": sorted(legal_seasons),
        "area_accuracy": dict(area_accuracy),
        "bounds": {mode: {key: [[value for value, _ in end] for end in endpoints]
                         for key, endpoints in results.items()} for mode, results in raw.items()},
        "minimum_edits": first,
        "verdict": ("inconclusive" if not support or not contrasts else
                    "fragile" if any(k is not None for k in first.values()) else "robust"),
    }
    if details:
        result["original_misses"] = [(case, value) for case, value in sorted(original.items())
                                     if min(value) < 2]
        result["witnesses"] = [(mode, key, event, changes)
                               for (mode, key, event), changes in witness_checks.items()]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true", help="include source locators for local use")
    args = parser.parse_args()
    print(json.dumps(run(args.csv, args.details), indent=2, default=str))
