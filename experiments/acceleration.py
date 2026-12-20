"""T-18. Can a fast opening improve a recipient activity forecast?"""

import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, pairwise, product
from math import log
from pathlib import Path

import numpy as np
from scipy.io import loadmat


# One W02 deployment per development date and its suspected release in seconds.
DEPLOYMENTS = {
    "sw106a": ("2014-04-16", 30655), "sw114b": ("2014-04-24", 23390),
    "sw119a": ("2014-04-29", 33470), "sw061b": ("2015-03-02", 26830),
    "sw078a": ("2015-03-19", 35600), "sw085a": ("2015-03-26", 34260),
    "sw090a": ("2015-03-31", None),
}
LOG_INCREASE = log(1.25)
SHIFTS = (0, -5, 5)


def verified(root, relative):
    """Reject different releases before interpreting rows or loading arrays."""
    inventory = Path(__file__).with_name("inputs.sha256").read_text(encoding="utf-8")
    hashes = {path: digest for digest, path in map(str.split, inventory.splitlines())}
    path = root / relative
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[relative]:
            raise ValueError(f"Check source version for {relative}")
    return path


@dataclass(frozen=True)
class Call:
    row: int
    wearer: bool
    clicks: tuple


def read_calls(root):
    calls = defaultdict(list)
    path = verified(root, "S01/sperm-whale-dialogues.csv")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][:6]
            if tag not in DEPLOYMENTS:
                continue
            gaps = [Decimal(row[f"ICI{index}"]) for index in range(1, int(row["nClicks"]))]
            role = int(row["Whale"])
            if role < 1 or any(gap <= 0 for gap in gaps):
                raise ValueError(f"Invalid role or internal interval at row {number}")
            clicks = tuple(accumulate(gaps, initial=Decimal(row["TsTo"])))
            calls[tag].append(Call(number, role == 1, clicks))
    return calls


def possible_copy(first, second):
    if abs(first[0] - second[0]) > 1:
        return False
    return all(abs((right - left) - (later - earlier)) <= Decimal(".002")
               for (left, right), (earlier, later) in zip(pairwise(first), pairwise(second)))


def select(calls, counts):
    """Thin on the fifth-arrival clock before reading any movement."""
    marks = sorted((time, call.row) for call in calls for time in call.clicks)
    starts = [sorted(call.clicks[0] for call in calls if call.wearer == wearer)
              for wearer in (True, False)]
    counts["wearer"] = len(starts[0])
    complete = [call for call in calls if len(call.clicks) >= 5]
    counts["short"] = len(starts[1]) - sum(not call.wearer for call in complete)
    counts["clicks"] = len(marks)
    previous = []
    last = -12
    for call in sorted(complete, key=lambda item: (item.clicks[4], item.row)):
        opening = call.clicks[:5]
        first, fifth = opening[0], opening[4]
        previous.append(opening)
        if call.wearer:
            continue
        # Only marks already available by click five may disqualify a cue.
        left = bisect_left(marks, (first - Decimal(".5"),))
        right = bisect_right(marks, (fifth, float("inf")))
        others = [time for time, row in marks[left:right] if row != call.row]
        if any(abs(time - click) <= Decimal(".005") for time in others for click in opening):
            counts["conflict"] += 1
        elif any(possible_copy(earlier, opening) for earlier in previous[:-1]):
            counts["copy"] += 1
        elif fifth - last < 12:
            counts["thinned"] += 1
        else:
            last = fifth
            history = [bisect_left(times, first - 1) - bisect_left(times, first - 21)
                       for times in starts]
            yield call, not others, history


def measurements(root, tag):
    date, release = DEPLOYMENTS[tag]
    name = f"S06/sw{date[2:4]}_{tag[2:]}prh10.mat"
    data = loadmat(verified(root, name), squeeze_me=True,
                   variable_names=["A", "p", "pitch", "fs"])
    depth = data["p"]
    if (data["fs"] != 10 or depth.ndim != 1 or data["pitch"].shape != depth.shape
            or data["A"].shape != (len(depth), 3)):
        raise ValueError(f"Unexpected tag layout for {tag}")
    stop = (release - 30) * 10 if release is not None else len(depth)
    return np.column_stack((np.linalg.norm(data["A"][:stop], axis=1),
                            depth[:stop], data["pitch"][:stop]))


def window(samples, first, fifth):
    """Return movement predictors and target. All boundaries are half-open."""
    before = samples[first-210:first-10]
    after = samples[fifth+10:fifth+110, 0]
    activity = np.array([before[:100, 0].std(), before[100:, 0].std(), after.std()])
    if not np.isfinite(activity).all() or min(activity) <= 0:
        return None
    posture = before[100:, 1:].reshape(2, 50, 2).mean(axis=1).ravel()
    if not np.isfinite(posture).all():
        return None
    return [*np.log(activity[:2]), *posture], log(activity[2])


@dataclass(frozen=True)
class Event:
    date: str
    row: int
    block: int
    fast: bool
    isolated: bool
    spaced: bool
    features: list
    target: float


def events(root):
    calls = read_calls(root)
    groups = {shift: [] for shift in SHIFTS}
    print("date tag rows clicks wearer short conflict copy thinned coverage kept")
    for tag, (date, _) in DEPLOYMENTS.items():
        counts = Counter()
        selected = list(select(calls[tag], counts))
        samples = measurements(root, tag)
        for call, isolated, history in selected:
            first, fifth = call.clicks[0], call.clicks[4]
            start, end = int(first * 10), int(fifth * 10)
            if start - 215 < 0 or end + 115 > len(samples):
                counts["coverage"] += 1
                continue
            readings = {shift: window(samples, start + shift, end + shift) for shift in SHIFTS}
            if None in readings.values():
                counts["coverage"] += 1
                continue
            counts["kept"] += 1
            spaced = all(right - left >= Decimal(".015")
                         for left, right in pairwise(call.clicks[:5]))
            for shift, (features, target) in readings.items():
                groups[shift].append(Event(date, call.row, int(fifth // 300),
                                           fifth - first < Decimal(".5"), isolated,
                                           spaced, features + history, target))
        print(date, tag, len(calls[tag]), counts["clicks"], counts["wearer"],
              counts["short"], counts["conflict"], counts["copy"], counts["thinned"],
              counts["coverage"], counts["kept"])
    return groups


def predict(sample, learn=False):
    """Standardize in the training fold. Centering leaves the intercept unpenalized."""
    features = np.array([event.features for event in sample])
    if learn:
        features = np.column_stack((features, [event.fast for event in sample]))
    targets = np.array([event.target for event in sample])
    dates = np.array([event.date for event in sample])
    prediction = np.empty_like(targets)
    for date in sorted(set(dates)):
        training = dates != date
        scale = features[training].std(axis=0)
        if min(scale) <= 0:
            raise ValueError(f"Constant predictor holding out {date}")
        standardized = (features - features[training].mean(axis=0)) / scale
        design = standardized[training]
        intercept = targets[training].mean()
        coefficients = np.linalg.solve(design.T @ design + 10 * np.eye(design.shape[1]),
                                       design.T @ (targets[training] - intercept))
        prediction[~training] = intercept + standardized[~training] @ coefficients
    return prediction


def date_means(dates, values, selected):
    return np.array([values[(dates == date) & selected].mean(axis=0)
                     for date in sorted(set(dates[selected]))])


def rotations(sample, residuals, observed):
    """The baseline never uses fast status, so shifts need no refit."""
    blocks = defaultdict(list)
    counts = Counter(event.date for event in sample if event.fast)
    for index, event in enumerate(sample):
        blocks[event.date, event.block].append(index)
    generator = np.random.default_rng(20261220)
    simulations = np.zeros(9999)
    movable = 0
    for (date, _), indices in sorted(blocks.items()):
        labels = np.array([sample[index].fast for index in indices])
        if not labels.any():
            continue
        if not labels.all():
            movable += labels.sum()
        gains = residuals[indices] ** 2 - (residuals[indices] - LOG_INCREASE) ** 2
        alternatives = [np.roll(labels, shift) @ gains for shift in range(len(indices))]
        simulations += generator.choice(alternatives, len(simulations)) / counts[date] / len(counts)
    tail = (1 + np.count_nonzero(simulations >= observed - 1e-12)) / (1 + len(simulations))
    print(f"Rotations: {movable} fast cues movable, mean {simulations.mean():+.6f}, "
          f"SD {simulations.std():.6f}, upper tail {tail:.4f}")


def fixed_gain(sample, eligible):
    dates = np.array([event.date for event in sample])
    fast = np.array([event.fast for event in sample])
    residuals = np.array([event.target for event in sample]) - predict(sample)
    gains = residuals ** 2 - (residuals - LOG_INCREASE) ** 2
    return date_means(dates, gains, fast & eligible).mean()


def challenge(sample, eligible, residuals):
    """Restrict evaluation only. Keep the full training pool on other dates."""
    dates = np.array([event.date for event in sample])
    selected = eligible & [event.fast for event in sample]
    gains = residuals ** 2 - (residuals - LOG_INCREASE) ** 2
    print("date fast gain refit_without_date")
    for date in sorted(set(dates)):
        here = selected & (dates == date)
        remaining = [event for event in sample if event.date != date]
        dropped = fixed_gain(remaining, eligible[dates != date])
        score = f"{gains[here].mean():+.6f}" if here.any() else "-"
        print(date, here.sum(), score, f"{dropped:+.6f}")
    subset = [event for event, keep in zip(sample, eligible) if keep]
    rotations(subset, residuals[eligible], date_means(dates, gains, selected).mean())


def report(groups, show_events):
    sample = groups[0]
    dates = np.array([event.date for event in sample])
    fast = np.array([event.fast for event in sample])
    targets = np.array([event.target for event in sample])
    baseline = predict(sample)
    adjusted = baseline + LOG_INCREASE * fast
    learned = predict(sample, learn=True)
    losses = (targets[:, None] - np.column_stack((baseline, adjusted, learned))) ** 2
    gains = losses[:, 0] - losses[:, 1]
    helped = gains > 0
    print("date fast helped baseline fixed learned gain")
    for date in sorted(set(dates)):
        selected = fast & (dates == date)
        if selected.any():
            scores = " ".join(f"{value:.6f}" for value in losses[selected].mean(axis=0))
            difference = f"{gains[selected].mean():+.6f}"
        else:
            scores, difference = "- - -", "-"
        print(date, selected.sum(), helped[selected].sum(), scores, difference)

    everyone = np.ones(len(sample), dtype=bool)
    isolated = np.array([event.isolated for event in sample])
    stable = np.array([event.features[1] - event.features[0] <= LOG_INCREASE for event in sample])
    masks = {
        "all": everyone,
        "fast": fast,
        "isolated fast": fast & isolated,
        "no prior rise >25% fast": fast & stable,
        "gaps >=15 ms fast": fast & [event.spaced for event in sample],
    }
    for label, selected in masks.items():
        scores = date_means(dates, losses, selected).mean(axis=0)
        print(label, selected.sum(), helped[selected].sum(),
              *(f"{value:.6f}" for value in scores), f"{scores[0] - scores[1]:+.6f}")
    for shift in (-5, 5):
        print(f"Shift {shift:+d} samples: {fixed_gain(groups[shift], everyone):+.6f}")

    effects = date_means(dates, gains, fast)
    flipped = np.array(list(product((-1, 1), repeat=len(effects)))) @ effects / len(effects)
    print(f"Sign flips at least as favorable: {sum(flipped >= effects.mean()-1e-12)}/{len(flipped)}")
    for label, eligible in (("primary", everyone), ("isolated", isolated),
                            ("no prior rise >25%", stable)):
        print(label, "eligible:", eligible.sum())
        challenge(sample, eligible, targets - baseline)

    if show_events:
        print("date row fast isolated spaced prior_ratio observed baseline fixed learned gain")
        for index, event in enumerate(sample):
            ratio = np.exp(event.features[1] - event.features[0])
            print(event.date, event.row, int(event.fast), int(event.isolated), int(event.spaced),
                  *(f"{value:.10f}" for value in (ratio, event.target, baseline[index],
                                                   adjusted[index], learned[index], gains[index])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Parent of the S01 and S06 directories")
    parser.add_argument("--events", action="store_true", help="List every forecast in log units")
    arguments = parser.parse_args()
    report(events(arguments.root), arguments.events)
