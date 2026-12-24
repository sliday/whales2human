"""Replay the T-1417 synthetic comparison without opening live exposure outcomes."""
import argparse
from dataclasses import dataclass
import math
import os
from pathlib import Path
import runpy

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

PARENT = runpy.run_path(str(Path(__file__).resolve().parents[1] / "continuous_pos_control.py"))
SOURCES = (
    ("S23", "S23/spermwhale_sonar_state_series.csv", "load_s23", 7),
    ("S148M", "S148M/Manuscript_mtab_etab.Rd", "load_s148m_1617", 12),
    ("S160W", "S160W/Supplementary_data.Rdata", "load_s160w", 9),
)
RETENTIONS = (1.0, .85, .75, .70, .55, .40, .25)
REPLICATES = 500
GATES = ("O/E", "sign", "bootstrap", "omit", "log-loss")


@dataclass
class Window:
    tag: str
    buzz: np.ndarray
    features: np.ndarray


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    for name, *_ in SOURCES:
        parser.add_argument(name.lower(), type=Path)
    parser.add_argument("--details", action="store_true")
    return parser.parse_args()


def load_sources(args):
    sources = []
    for name, source_key, loader, _ in SOURCES:
        path = getattr(args, name.lower())
        if PARENT["_sha256"](path) != PARENT["EXPECTED_SHA"][source_key]:
            raise SystemExit(f"Unexpected checksum for {name}")
        sources.append(PARENT[loader](path))
    return sources


def windows(tags):
    for series in sorted(tags, key=lambda item: item.tag):
        rows = series.rows
        start = end = 0
        best_start = best_end = 0
        while end < len(rows):
            if rows[end].label != "baseline":
                end += 1
                continue
            start = end
            end += 1
            while end < len(rows) and rows[end].label == "baseline" and rows[end].t_step_ok:
                end += 1
            if end - start > best_end - best_start:
                best_start, best_end = start, end
        if best_end - best_start < 25:
            continue
        end = min(best_end, best_start + 46)
        yield series.cluster, Window(
            series.tag,
            np.array([row.buzz for row in rows[best_start:end]], dtype=np.int8),
            np.array([PARENT["raw_features"](rows, i) for i in range(best_start + 5, end)]),
        )


def prepare(sources, merged=False):
    result = []
    for index, tags in enumerate(sources):
        if index == 1 and merged:
            tags = [
                PARENT["TagSeries"](
                    tag.dataset, "sw16_134a/b" if tag.tag in ("sw16_134a", "sw16_134b") else tag.cluster,
                    tag.tag, tag.rows,
                )
                for tag in tags
            ]
        groups = {}
        for cluster, window in windows(tags):
            groups.setdefault(cluster, []).append(window)
        features, outcome, _, cluster_ids = PARENT["collect_baseline_arrays"](tags)
        models = {}
        for cluster in sorted(groups):
            train = cluster_ids != cluster
            models[cluster] = PARENT["fit_logistic"](features[train], outcome[train], lam=1.0)
        result.append((groups, models))
    return result


def rng(stream, replicate):
    return np.random.default_rng(np.random.SeedSequence([1417, stream, replicate]))


def panel_draw(data, replicate):
    choose = rng(0, replicate)
    thinning = rng(1, replicate)
    panel = []
    for source, (groups, models) in enumerate(data):
        count = SOURCES[source][3]
        names = sorted(groups)
        for index in sorted(choose.choice(len(names), count, replace=False)):
            cluster = names[index]
            planted_tag_rows = []
            for window in groups[cluster]:
                positive = np.flatnonzero(window.buzz[5:]) + 5
                planted_tag_rows.append((window, positive, thinning.random(positive.size)))
            panel.append((source, cluster, models[cluster], planted_tag_rows))
    return panel


def plant_and_predict(panel, retention):
    clusters = []
    for source, cluster, model, tag_rows in panel:
        outcomes = []
        logits = []
        for window, positive, uniform in tag_rows:
            planted = window.buzz.copy()
            planted[positive[uniform >= retention]] = 0
            history = np.lib.stride_tricks.sliding_window_view(planted[:-1], 5)
            features = window.features.copy()
            features[:, 0] = history[:, 4]
            features[:, 1] = history[:, 3]
            features[:, 2] = np.mean(history[:, :3], axis=1)
            logits.append(model.predict_logit(features))
            outcomes.append(planted[5:])
        clusters.append((source, cluster, np.concatenate(outcomes), np.concatenate(logits)))
    return clusters


def samples(replicate, size):
    signs = (rng(2, replicate).integers(0, 2, (4096, size)) * 2 - 1).astype(float)
    bootstrap = rng(3, replicate).integers(0, size, (1000, size))
    return signs, bootstrap


def count_gates(outcome, expected, variance, resamples):
    signs, bootstrap = resamples
    total_observed, total_expected = outcome.sum(), expected.sum()
    ratio = total_expected > 0 and total_observed < total_expected
    valid_variance = np.all(variance > 0)
    p = 1.0
    if valid_variance:
        residual = (outcome - expected) / np.sqrt(variance)
        p = (1 + np.count_nonzero(signs @ residual <= residual.sum() + 1e-12)) / (len(signs) + 1)
    boot_expected = expected[bootstrap].sum(axis=1)
    upper = float("inf")
    if np.all(boot_expected > 0):
        upper = np.quantile(outcome[bootstrap].sum(axis=1) / boot_expected, .975)
    omit_expected = total_expected - expected
    omissions = np.all((omit_expected > 0) & (total_observed - outcome < omit_expected))
    return (bool(ratio), p < .05, upper < 1., bool(omissions)), p, float(upper)


def offsets(logits, outcomes):
    """Solve the parent ridge score equation over all folds of one archive together."""
    labels = np.repeat(np.arange(len(logits)), [len(values) for values in logits])
    z = np.concatenate(logits)
    y = np.concatenate(outcomes)
    allowed = np.arange(len(logits))[:, None] != labels
    beta = np.zeros(len(logits))
    sigmoid = PARENT["sigmoid"]
    for _ in range(60):
        probs = sigmoid(z + beta[:, None])
        gradient = np.sum((probs - y) * allowed, axis=1) + beta
        if np.max(np.abs(gradient)) < 1e-10:
            return beta
        curvature = np.sum(np.maximum(probs * (1.0 - probs), 1e-12) * allowed, axis=1) + 1
        beta -= np.clip(gradient / curvature, -2., 2.)
    raise ArithmeticError("Unconverged exposure offset")


def assess(clusters, resamples):
    observed, expected, variance = [], [], []
    sigmoid = PARENT["sigmoid"]
    logloss = PARENT["bernoulli_nll"]
    for _, _, y, logits in clusters:
        p0 = sigmoid(logits)
        observed.append(y.sum())
        expected.append(p0.sum())
        variance.append(np.sum(p0 * (1 - p0)))
    stats = tuple(np.asarray(values, dtype=float) for values in (observed, expected, variance))
    checks, p, upper = count_gates(*stats, resamples)
    differences = []
    for index in range(len(SOURCES)):
        scope = [(y, logits) for source, _, y, logits in clusters if source == index]
        slopes = offsets([logits for _, logits in scope], [y for y, _ in scope])
        differences.extend(
            logloss(sigmoid(logits), y) - logloss(sigmoid(logits + slope), y)
            for (y, logits), slope in zip(scope, slopes)
        )
    size = sum(len(y) for _, _, y, _ in clusters)
    gain = math.fsum(differences) / size
    return checks + (gain > 0,), p, upper, gain, observed, expected, variance


def wilson(count, size):
    z = 1.959963984540054
    rate = count / size
    scale = 1 + z**2 / size
    center = (rate + z**2 / (2 * size)) / scale
    half = z * math.sqrt(rate * (1 - rate) / size + z**2 / (4 * size**2)) / scale
    return max(0., center - half), min(1., center + half)


def print_failures(label, outcomes):
    for retention, rows in outcomes.items():
        for replicate, result in enumerate(rows):
            failed = [gate for gate, passed in zip(GATES, result[0]) if not passed]
            if failed:
                print(f"{label} replicate={replicate} retention={retention} "
                      f"failed={','.join(failed)} gain={result[3]:.9f}")


def summarize(outcomes):
    summary = {}
    for r, rows in outcomes.items():
        four = sum(all(result[0][:4]) for result in rows)
        five = sum(all(result[0]) for result in rows)
        o = math.fsum(sum(result[4]) for result in rows)
        e = math.fsum(sum(result[5]) for result in rows)
        failure = [sum(not result[0][i] for result in rows) for i in range(len(GATES))]
        summary[r] = (four, five, o / e, failure)
        print(f"r={r:.2f} four={four} five={five} discordant={four-five} "
              f"CI={wilson(four-five, len(rows))} O/E={o/e:.6f} failed={failure}")
    return summary


def mde(summary, rule):
    previous = None
    for r, result in summary.items():
        rate = result[rule] / REPLICATES
        if rate >= .8:
            if previous is None:
                return None
            prev_r, prev_rate, prev_oe = previous
            fraction = (.8 - prev_rate) / (rate - prev_rate)
            return 1 - (prev_r + fraction * (r - prev_r)), prev_oe + fraction * (result[2] - prev_oe)
        previous = (r, rate, result[2])
    return None


def main():
    args = arguments()
    sources = load_sources(args)
    data = prepare(sources)
    merged_data = prepare(sources, merged=True)
    totals = []
    for (name, *_), (groups, _), tags in zip(SOURCES, data, sources):
        n = sum(len(tags) for tags in groups.values())
        minutes = sum(len(window.buzz) - 5 for tags in groups.values() for window in tags)
        totals.append((len(groups), n, minutes))
        print(f"{name}: retained {len(groups)} clusters, {n}/{len(tags)} tags, {minutes} minutes")
    if tuple(map(sum, zip(*totals))) != (32, 40, 1640):
        raise SystemExit("Parent window counts do not match")

    standard = {r: [] for r in RETENTIONS}
    merged = {.75: []}
    omit_largest = {.75: []}
    for replicate in range(REPLICATES):
        panel = panel_draw(data, replicate)
        resamples = samples(replicate, len(panel))
        for r in RETENTIONS:
            planted = plant_and_predict(panel, r)
            result = assess(planted, resamples)
            standard[r].append(result)
            if r == .75:
                largest = min(range(len(planted)), key=lambda i: (
                    -len(planted[i][2]), SOURCES[planted[i][0]][0], planted[i][1],
                ))
                reduced = planted[:largest] + planted[largest + 1:]
                omit_largest[r].append(assess(reduced, samples(replicate, len(reduced))))
        merged_panel = panel_draw(merged_data, replicate)
        merged[.75].append(assess(plant_and_predict(merged_panel, .75), resamples))
    if args.details:
        print_failures("original", standard)
        print_failures("merged", merged)
        print_failures("omit-largest", omit_largest)
    print("Original groups")
    summary = summarize(standard)
    print(f"MDE80 (deletion, O/E): four={mde(summary, 0)} five={mde(summary, 1)}")
    print("With sw16_134a/b grouped")
    merged_summary = summarize(merged)
    print("Without largest cluster in each draw")
    omit_summary = summarize(omit_largest)

    four, five, *_ = summary[.75]
    low, high = wilson(four - five, REPLICATES)
    calibrated = all(wilson(summary[1.][i], REPLICATES)[1] <= .08 for i in (0, 1))
    robust = all(s[.75][0] > s[.75][1] for s in (merged_summary, omit_summary))
    verdict = "inconclusive"
    if calibrated and (four - five) / REPLICATES >= .10 and low > 0 and robust:
        verdict = "material gap"
    elif calibrated and high < .10:
        verdict = "small gap"
    print(f"Verdict: {verdict}")


if __name__ == "__main__":
    main()
