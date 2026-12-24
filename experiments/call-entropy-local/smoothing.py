"""Post-score smoothing and training-predecessor permutation diagnostics for #2315."""

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import random
import runpy
from statistics import mean, median


HERE = Path(__file__).resolve().parent
WEIGHTS = (5, 20, 50, 100)
SEEDS = range(5)
OTHER = "\0OTHER"


def training_pairs(events):
    predecessors = [e["previous"] for e in events]
    targets = [e["target"] for e in events]
    original = Counter(zip(predecessors, targets))
    permuted = []
    for seed in SEEDS:
        shuffled = predecessors.copy()
        rng = random.Random(seed)
        order = list(range(len(targets)))
        for _ in range(10):
            rng.shuffle(order)
            for i, j in zip(order[::2], order[1::2]):
                if shuffled[i] != targets[j] and shuffled[j] != targets[i]:
                    shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
        pairs = Counter(zip(shuffled, targets))
        assert all(a != b for a, b in pairs)
        permuted.append(pairs)
    return Counter(targets), original, permuted


def log_probability(local, prior, actual):
    terms = [math.sqrt(a * b) for a, b in zip(local, prior)]
    return math.log2(terms[actual] / math.fsum(terms))


def gains(example, labels, marginal, original, permuted):
    previous = example["previous"]
    prefix = example["prefix"]
    vocab = labels | set(prefix)
    names = sorted(vocab - {previous}) + [OTHER]
    target = example["target"] if example["target"] in vocab else OTHER
    actual = names.index(target)
    local_counts = Counter(prefix)
    local = [local_counts[label] + 1 for label in names]
    clan_mass = [marginal[label] + 1 for label in names]
    clan_total = sum(clan_mass)
    clan = [mass / clan_total for mass in clan_mass]
    baseline = log_probability(local, clan_mass, actual)
    observed = [original[previous, label] for label in names]
    uniform = log_probability(local, [count + 1 for count in observed], actual) - baseline
    alternatives = [log_probability(local, [count + weight * prior
                                             for count, prior in zip(observed, clan)], actual) - baseline
                    for weight in WEIGHTS]
    null_uniform, null_clan = [], []
    for pairs in permuted:
        counts = [pairs[previous, label] for label in names]
        null_uniform.append(log_probability(local, [count + 1 for count in counts], actual) - baseline)
        shrinkage = [count + 20 * prior for count, prior in zip(counts, clan)]
        null_clan.append(log_probability(local, shrinkage, actual) - baseline)
    rows_on_support = sum(marginal[label] for label in names)
    return (uniform, *alternatives, *null_uniform, *null_clan), (len(names), sum(observed), rows_on_support)


def combine(by_stream):
    stream_means = [tuple(map(mean, zip(*rows))) for rows in by_stream.values()]
    return tuple(map(mean, zip(*stream_means)))


def calculate(source):
    # Use frozen ingestion, vocabulary inputs, target formation and bootstrap.
    frozen = runpy.run_path(str(HERE / "run.py"))
    _, sequences, all_labels, _, _ = frozen["load"](source)
    folds = frozen["examples"](sequences)
    daily, supports = [], []
    for held, test in sorted(folds.items()):
        clans = sorted({e["clan"] for e in test})
        models = {}
        for clan in clans:
            train = [e for day, examples in sorted(folds.items()) if day != held
                     for e in examples if e["clan"] == clan]
            vocab = set().union(*(labels for (day, c), labels in all_labels.items()
                                  if day != held and c == clan))
            models[clan] = (vocab, *training_pairs(train))
        streams = defaultdict(list)
        for example in test:
            scores, support = gains(example, *models[example["clan"]])
            streams[example["key"]].append(scores)
            supports.append(support)
        daily.append(combine(streams))
    columns = list(zip(*daily))
    averages = list(map(mean, columns))
    saved = json.loads((HERE / "results" / "summary.json").read_text(encoding="utf-8"))
    assert len(supports) == saved["scoreable_transitions"] and len(daily) == saved["scoreable_dates"]
    assert math.isclose(averages[0], saved["fair_gain_bits"], abs_tol=1e-12)
    for day, daily_scores in zip(saved["date_scores"], daily):
        assert math.isclose(day["fair_bits"], daily_scores[0], abs_tol=1e-12), day["date"]
    width = len(WEIGHTS)
    n = len(SEEDS)
    interval = frozen["interval"]
    medians = dict(zip(("uniform_pseudocounts", "predecessor_training_count", "clan_training_count"),
                       map(median, zip(*supports))))
    return {
        "transitions": len(supports), "dates": len(daily), "target_weighted_medians": medians,
        "frozen_gain": averages[0],
        "clan_prior_gains": dict(zip(WEIGHTS, averages[1:1 + width])),
        "clan_prior_20_ci95": interval(columns[1 + WEIGHTS.index(20)]),
        "permutation_seeds": list(SEEDS),
        "permuted_frozen_gains": averages[1 + width:1 + width + n],
        "permuted_clan_prior_20_gains": averages[1 + width + n:],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="path to hash-checked S02 v2 CSV")
    args = parser.parse_args()
    print(json.dumps(calculate(args.source), indent=2))


if __name__ == "__main__":
    main()
