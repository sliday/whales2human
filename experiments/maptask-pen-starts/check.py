"""Check eligible rows, predictors and grouped loss with a separate calculation."""

import argparse
from collections import Counter
from decimal import Decimal
from math import log, log1p
from pathlib import Path
from runpy import run_path

# Use the pinned-source parser only for inputs to the independent calculation.
# The scorer's rows and summary are references checked below.
reference = run_path(str(Path(__file__).with_name("score.py")))
np = reference["np"]


def reconstruct(dialogues, shift):
    for dialogue in dialogues:
        speech = (dialogue.giver, dialogue.follower)
        pen = [(start + shift, end + shift, draw) for start, end, draw in dialogue.pen]
        left_edge, right_edge = pen[0][0], pen[-1][1]
        true_starts = [begin for begin, _, draw in pen if draw and begin > left_edge]
        for t in range(20, int(right_edge)):
            if any(s.start > t - 20 or s.end < t for s in speech):
                continue
            if t - 20 < left_edge or t + 1 > right_edge:
                continue
            inactivity = next((t - start for start, end, draw in pen
                               if not draw and start <= t - Decimal("0.5") and t < end), None)
            if inactivity is None:
                continue
            target = int(any(t < onset <= t + 1 for onset in true_starts))
            recent_starts = [log1p(sum(t - width < onset <= t for onset in true_starts))
                             for width in (2, 5, 20)]
            durations = [end - start for start, end, draw in pen
                         if draw and start > left_edge and t - 20 < end <= t]
            drawing_time = [
                sum(max(0, min(end, t) - max(start, t - width)) for start, end, draw in pen if draw)
                for width in (5, 20)
            ]
            speech_columns = []
            for speaker in speech:
                usable_ends = [end for end in speaker.words if t - 20 < end <= t]
                speech_columns.append([
                    log1p(sum(end > t - 2 for end in usable_ends)),
                    log1p(sum(end > t - 5 for end in usable_ends)),
                    log1p(len(usable_ends)),
                    log1p(sum(t - 6 < end <= t - 4 for end in usable_ends)),
                    float((t - max(usable_ends)) / 20) if usable_ends else 1.0,
                ])

            idle = float(min(20, inactivity) / 20)
            giver, follower = speech_columns
            dialogue_age = log1p(t / 60)
            cue = int(any(t - 2 < end <= t for end in speech[0].directions))
            older = int(any(t - 6 < end <= t - 4 for end in speech[0].directions))
            yield dialogue.name, t, target, (
                1.0, idle, *recent_starts,
                float(min(5, durations[-1]) / 5) if durations else 0.0, int(bool(durations)),
                float(drawing_time[0] / 5), float(drawing_time[1] / 20),
                *giver, *follower, dialogue_age, dialogue_age * dialogue_age,
                dialogue.eye, giver[0] * idle, giver[0] * follower[0], cue, older,
            )


def least_squares_logistic(x, y):
    """Fit the penalized logistic model with augmented weighted least squares."""
    n, width = x.shape
    beta = np.zeros(width)
    proportion = y.mean()
    beta[0] = log(proportion / (1 - proportion))
    penalty_rows = np.eye(width)[1:] * (0.001 * n) ** 0.5
    for _ in range(60):
        eta = x @ beta
        prob = 1 / (1 + np.exp(-eta))
        variance = prob * (1 - prob)
        adjustment = (y - prob) / variance
        weight = np.sqrt(variance)
        weighted_design = np.vstack((x * weight[:, None], penalty_rows))
        response = np.concatenate((weight * (eta + adjustment), np.zeros(width - 1)))
        new = np.linalg.lstsq(weighted_design, response, rcond=None)[0]
        if np.max(np.abs(new - beta)) < 1e-11:
            return new
        beta = new
    raise RuntimeError("weighted least-squares check did not converge")


def check_shift(dialogues, shift):
    rebuilt = list(reconstruct(dialogues, shift))
    original = [row for dialogue in dialogues for row in reference["opportunities"](dialogue, shift)]
    if [(r[0], r[1], r[2]) for r in rebuilt] != [(r.name, r.time, r.target) for r in original]:
        raise AssertionError("eligible timestamps or outcomes differ")
    names, _, target, matrix = zip(*rebuilt)
    names = np.asarray(names)
    y = np.asarray(target)
    all_columns = np.asarray(matrix)
    np.testing.assert_allclose(all_columns, reference["matrix"](original), rtol=0, atol=1e-14)
    expected = reference["evaluate"](original)
    checked_prob = np.zeros((len(rebuilt), 3))
    group_scores = {}
    for quad in ("q3", "q4", "q7", "q8"):
        test = np.array([name[:2] == quad for name in names])
        for model_index, columns in enumerate((
            list(range(all_columns.shape[1] - 2)),
            list(range(all_columns.shape[1] - 1)),
            list(range(all_columns.shape[1] - 2)) + [all_columns.shape[1] - 1],
        )):
            x = all_columns[:, columns]
            coefficients = least_squares_logistic(x[~test], y[~test])
            checked_prob[test, model_index] = 1 / (1 + np.exp(-(x[test] @ coefficients)))
        p = checked_prob[test]
        loss = np.where(y[test, None] == 1, -np.log2(p), -np.log2(1 - p))
        group_scores[quad] = np.mean(loss[:, :1] - loss[:, 1:], axis=0)
    np.testing.assert_allclose(checked_prob, reference["sigmoid"](expected[2]), rtol=0, atol=1e-6)
    actual = reference["summary"](original, expected)
    for quad, scores in group_scores.items():
        np.testing.assert_allclose(scores, actual["by_quad"][quad]["gains"], rtol=0, atol=1e-6)
    gain = np.mean(list(group_scores.values()), axis=0)
    np.testing.assert_allclose(gain, actual["equal_quad_gains"], rtol=0, atol=1e-6)

    # Recompute the omit-largest result from the independently fitted probabilities.
    largest = sorted(Counter(names).items(), key=lambda entry: (-entry[1], entry[0]))[0][0]
    loss = np.where(y[:, None] == 1, -np.log2(checked_prob), -np.log2(1 - checked_prob))
    remaining = loss[:, :1] - loss[:, 1:]
    gains = np.mean([
        np.mean(remaining[(names != largest) & np.char.startswith(names, quad)], axis=0)
        for quad in group_scores
    ], axis=0)
    np.testing.assert_allclose(gains, actual["without_largest_gains"], rtol=0, atol=1e-6)
    print(f"{shift:+.2f} s: {len(y)} rows, {y.sum()} starts, recent {gain[0]:+.8f}, older {gain[1]:+.8f} bits")


def main():
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--input", type=Path, required=True)
    dialogues, _, _ = reference["load"](arguments.parse_args().input)
    for shift in map(Decimal, ("0", "-0.10", "0.10")):
        check_shift(dialogues, shift)


if __name__ == "__main__":
    main()
