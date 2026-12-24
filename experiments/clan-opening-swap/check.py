"""Check swap bounds with probability products and exhaustive date combinations."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from runpy import run_path


HERE = Path(__file__).resolve().parent


def build(path):
    original = run_path(str(HERE.parent / "clan-openings" / "score.py"))
    independent = run_path(str(HERE.parent / "clan-openings" / "check.py"))
    records, _ = original["load"](path, False)
    survey = defaultdict(lambda: defaultdict(list))
    eligible = defaultdict(dict)
    panels = {}
    for (day, group), rows in sorted(records.items()):
        labels = {(place, clan) for place, clan, _, _ in rows}
        if len(labels) != 1:
            continue
        place, clan = labels.pop()
        if {place, clan} & {"", "NA", "#N/A"}:
            continue
        data = {line: feature for _, _, line, feature in rows if feature is not None}
        if not data:
            continue
        context = place, int(day[:4]), clan
        eligible[context][day, group] = data
        survey[context][day].extend(data.values())
        chosen = sorted(data, key=lambda line: (sha256(str(line).encode()).hexdigest(), line))[:10]
        panels[day, group] = chosen, data
    fitted = independent["fit_all"](survey, sorted(survey), None)
    by_year = defaultdict(list)
    for area, year, clan in survey:
        by_year[area, year].append(clan)
    cases = defaultdict(dict)
    for (area, year), clans in sorted(by_year.items()):
        for pair in combinations(sorted(clans), 2):
            left, right = (eligible[area, year, clan] for clan in pair)
            overlap = {day for day, _ in left} & {day for day, _ in right}
            arms = [[panel for panel, data in ids.items() if len(data) >= 10 and panel[0] not in overlap]
                    for ids in (left, right)]
            if not all(arms):
                continue
            library = independent["pools"](fitted, (area, year), pair)
            if library is None:
                continue
            for arm, groups in enumerate(arms):
                for day, group in groups:
                    cases[day, group][area, year, pair, pair[arm], day, group] = library, arm
    return panels, cases, independent["outputs"]


def case_credits(panel, chosen, data, cases, outputs):
    batch = [data[line] for line in chosen]
    return {key: tuple(Fraction(x) for x in outputs(model, batch, arm))
            for key, (model, arm) in cases[panel].items()}


def mean_tree(values):
    for _ in range(5):
        grouped = defaultdict(list)
        for case, value in values.items():
            grouped[case[:-1]].append(value)
        values = {parent: sum(children) / len(children) for parent, children in grouped.items()}
    return {area: val for (area,), val in values.items()}


def audit(path):
    scorer = run_path(str(HERE / "score.py"))
    expected = scorer["run"](path, True)
    panels, cases, outputs = build(path)
    baseline = {}
    for panel in cases:
        chosen, data = panels[panel]
        baseline.update(case_credits(panel, chosen, data, cases, outputs))
    accuracy = [mean_tree({key: score[i] for key, score in baseline.items()}) for i in (0, 1)]
    assert {a: [accuracy[0][a], accuracy[1][a]] for a in accuracy[0]} == expected["area_accuracy"]
    assert [(k, tuple(2 * x for x in v)) for k, v in sorted(baseline.items())
            if min(v) < 1] == expected["original_misses"]
    assert (len(cases), len(baseline)) == (expected["panels"], expected["cases"])
    coefficients = {}
    for key in baseline:
        unit = {other: Fraction(key == other) for other in baseline}
        coefficients[key] = mean_tree(unit)[key[0]]
    effects = {"same": defaultdict(set), "any": defaultdict(set)}
    legal = set()
    totals = Counter()
    for panel, members in cases.items():
        chosen, data = panels[panel]
        area = next(iter(members))[0]
        for old in chosen:
            for new in data.keys() - set(chosen):
                matched = data[old][0] == data[new][0]
                new_lines = [new if line == old else line for line in chosen]
                switched = case_credits(panel, new_lines, data, cases, outputs)
                change = sum(coefficients[key] * (point[1] - point[0] -
                             (baseline[key][1] - baseline[key][0]))
                             for key, point in switched.items())
                effects["any"][panel[0], area].add(change)
                totals["any"] += 1
                if matched:
                    assert all(point[0] == baseline[key][0] for key, point in switched.items())
                    effects["same"][panel[0], area].add(change)
                    totals["same"] += 1
                    legal.update(key[:2] for key in members)
    assert dict(totals) == expected["swaps"]
    assert sorted(legal) == expected["legal_seasons"]
    gains = {a: accuracy[1][a] - accuracy[0][a] for a in accuracy[0]}
    scopes = {"all": {a: Fraction(1, len(gains)) for a in gains}}
    scopes.update({f"omit {a}": {b: Fraction(1, len(gains) - 1) for b in gains if a != b}
                   for a in gains})
    scores = sorted(gains, key=gains.get, reverse=True)
    ranking = {}
    for high, low in combinations(scores, 2):
        if gains[high] - gains[low] >= Fraction(1, 10):
            ranking[f"{high} > {low}"] = {high: 1, low: -1}
    scopes.update(ranking)

    for mode, effects_by_area in effects.items():
        for objective, weights in scopes.items():
            start = sum(weights[a] * gains[a] for a in weights)
            values = defaultdict(set)
            for (day, area), deltas in effects_by_area.items():
                if area in weights:
                    values[day].update(weights[area] * d for d in deltas)
            lows = [min(deltas) for deltas in values.values()]
            highs = [max(deltas) for deltas in values.values()]
            lower, upper = [start], [start]
            for k in range(1, 4):
                lower.append(min(lower[-1], start + min(map(sum, combinations(lows, k)), default=0)))
                upper.append(max(upper[-1], start + max(map(sum, combinations(highs, k)), default=0)))
            assert [lower, upper] == expected["bounds"][mode][objective], (mode, objective)

    for mode, objective, witness, flips in expected["witnesses"]:
        assert len({point[0] for point in witness}) == len(witness)
        replacements = {}
        for day, group, old, new in witness:
            panel = day, group
            selected, data = panels[panel]
            assert old in selected and new in data and new not in selected
            assert mode != "same" or data[old][0] == data[new][0]
            changed = [new if line == old else line for line in selected]
            replacements.update(case_credits(panel, changed, data, cases, outputs))
        verified = [(case, tuple(2 * x for x in baseline[case]), tuple(2 * x for x in alt))
                    for case, alt in sorted(replacements.items()) if baseline[case] != alt]
        assert verified == flips, (mode, objective, witness)
        all_cases = baseline | replacements
        new_gains = mean_tree({case: b - a for case, (a, b) in all_cases.items()})
        score = sum(weight * new_gains[area] for area, weight in scopes[objective].items())
        assert score in [end[len(witness)] for end in expected["bounds"][mode][objective]]
    print(f"Verified {len(baseline)} decisions, {dict(totals)} swaps, "
          f"{len(scopes)} objectives and {len(expected['witnesses'])} distinct bound witnesses.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    audit(parser.parse_args().csv)
