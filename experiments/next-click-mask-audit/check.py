"""Independently recount the recovery gates from direction-level scores."""

import bisect
import importlib.util
import math
from pathlib import Path
import sys


def load_scorer():
    path = Path(__file__).with_name("score.py")
    spec = importlib.util.spec_from_file_location("audit_scorer", path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    return scorer


def pooled_scores(pairs, values, keep):
    grouped = {day: [] for day in keep}
    for (listener, _, _), score in zip(pairs, values):
        day = listener[:8]
        if day in grouped and math.isfinite(score):
            grouped[day].append(score)
    if any(not scores for scores in grouped.values()):
        raise ValueError("A date has no finite direction")
    return math.fsum(math.fsum(scores) / len(scores) for scores in grouped.values()) / len(keep)


def main(clicks):
    scorer = load_scorer()
    original, pairs, reference, trials, anchors, removed = scorer.calculate(clicks)
    observed_dates, observed_ranks = scorer.decisions(original, pairs, reference, trials)
    dates = {b[:8] for b, _, _ in pairs}
    order = sorted(dates)
    assert order == observed_dates
    assert (len(pairs), len(dates), reference.shape[1], trials.shape[2]) == (22, 8, 216, 40)
    assert (anchors > 0).all() and (removed >= 0).all()
    groups = [dates] + [dates - {day} for day in order] + [set(original.NEW)]
    outcomes = [[], []]
    for group_index, keep in enumerate(groups):
        baseline = sorted(pooled_scores(pairs, values, keep) for values in reference.T)
        for arm in range(2):
            ranks = []
            for values in trials[arm].T:
                candidate = pooled_scores(pairs, values, keep)
                ranks.append(217 - bisect.bisect_left(baseline, candidate))
            assert ranks == observed_ranks[arm, group_index].tolist(), (arm, keep)
            outcomes[arm].append(ranks)

    full = []
    for arm in outcomes:
        first = [rank <= 2 for rank in arm[0]]
        leave = [ok and all(r <= 10 for r in rows)
                 for ok, rows in zip(first, zip(*arm[1:-1]))]
        last = [ok and rank <= 10 for ok, rank in zip(leave, arm[-1])]
        print("independent gate counts:", sum(first), sum(leave), sum(last))
        full.append(last)
    cells = [sum((a, b) == expected for a, b in zip(*full))
             for expected in ((True, True), (True, False), (False, True), (False, False))]
    print("independent paired counts:", *cells)
    print("OK: two independent pooling and ranking calculations agree on every seed and subgroup.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: check.py DATA/clall.txt")
    main(Path(sys.argv[1]))
