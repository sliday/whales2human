"""Independent template, trajectory, stereo-lag and veto replay for the T-914 audit."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

spec = spec_from_file_location("path_veto_inputs", Path(__file__).with_name("run.py"))
shared = module_from_spec(spec)
sys.modules[spec.name] = shared
spec.loader.exec_module(shared)

from collections import defaultdict
from itertools import combinations
from statistics import mean, median
import numpy as np
from scipy.ndimage import maximum_filter1d


TICKS = np.arange(-153, 154)
HANN = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(120) / 119)
ANGULAR = 2j * np.pi * np.outer(TICKS, np.arange(1, 121)) / 7680
KERNEL = np.exp(ANGULAR)


def direct_stereo(waves, address):
    left, right = (waves[address - 60:address + 60].T * HANN)
    spectrum = np.fft.rfft(left, 240).conj() * np.fft.rfft(right, 240)
    corr = (spectrum[0].real + 2 * (KERNEL @ spectrum[1:]).real) / 240
    best = int(corr.argmax())
    norm = np.linalg.norm(left) * np.linalg.norm(right)
    if best in (0, 306) or not norm or corr[best] < .70 * norm:
        return None
    return TICKS[best] / 32 / 120_000 * 1e6


def recount_early(raw, audio, floor, crop, counts):
    result = []
    for mark in crop.eligible:
        possible = audio[mark - 240:mark + 241]
        lag_center = mark - 240 + np.argmax(abs(possible[:, 0]) + abs(possible[:, 1]))
        if not shared.has_level(raw, audio, floor, lag_center):
            counts["early_clipped_or_weak"] += 1
        else:
            lag = direct_stereo(audio, lag_center)
            if lag is None:
                counts["early_stereo"] += 1
            else:
                result.append((lag_center, mark, lag))
    result.sort(key=lambda candidate: candidate[0])
    if len(result) < 4:
        counts["fewer_than_four_early"] += 1
    elif result[-1][0] - result[0][0] < 48_000:
        counts["early_span"] += 1
    else:
        return result
    return None


def correlations(waves, templates):
    summed = np.convolve(waves, np.ones(97), mode="valid")
    energy = np.convolve(waves ** 2, np.ones(97), mode="valid") - summed ** 2 / 97
    variance = np.maximum(0, energy)
    result = []
    for template in templates:
        template = template - template.mean()
        numerator = np.correlate(waves, template, mode="valid")
        denominator = np.linalg.norm(template) * np.sqrt(variance)
        result.append(np.divide(numerator, denominator,
                                out=np.full(len(variance), np.nan), where=denominator > 0))
    return np.array(result)


def profiles(raw, filtered, floor, peaks, offsets):
    left = [filtered[p - 48:p + 49, 0] for p in peaks]
    right = [filtered[p - 48:p + 49, 1] for p in peaks]
    count = len(peaks)
    signed = np.full((count, 2, count, len(offsets)), -np.inf)
    unclipped = maximum_filter1d(np.max(np.abs(raw), axis=1), 121) < .999
    strong = (maximum_filter1d(np.abs(filtered), 7, axis=0) > 10 * floor).all(axis=1)
    usable_centers = unclipped & strong
    for target, center in enumerate(peaks):
        start, stop = center + min(offsets), center + max(offsets)
        left_corr = correlations(filtered[start - 48:stop + 49, 0], left)
        right_corr = correlations(filtered[start - 52:stop + 53, 1], right)
        positions = center + offsets
        usable = np.flatnonzero(usable_centers[positions])
        for arm, sign in enumerate((1, -1)):
            right_signed = np.where(np.isnan(right_corr), -np.inf, sign * right_corr)
            right_best = maximum_filter1d(right_signed, 9, axis=1)[:, 4:-4]
            mono = np.minimum(left_corr * sign, right_best)
            mono = np.where(np.isnan(mono), -np.inf, mono)
            signed[target, arm][:, usable] = mono[:, positions[usable] - start]
    return signed


def recount_links(raw, filtered, floor, accepted, direction, counts):
    peaks = np.array([x[0] for x in accepted])
    origins = peaks - peaks[0]
    offsets = direction * np.arange(240, 3001)
    scores = profiles(raw, filtered, floor, peaks, offsets)
    folds, signs, links = [], [], []
    for parity in (0, 1):
        forecasts = []
        for arm in (0, 1):
            exemplars = []
            for i in range(parity, len(accepted), 2):
                trials = scores[i, arm, i]
                best = int(trials.argmax())
                if trials[best] >= .65:
                    exemplars.append((origins[i], offsets[best], trials[best]))
            if len(exemplars) < 2:
                continue
            slope = median((q[1] - p[1]) / (q[0] - p[0]) for p, q in combinations(exemplars, 2))
            intercept = median(y - slope * x for x, y, _ in exemplars)
            if abs(slope) <= .005 and all(abs(y - intercept - slope * x) <= 36
                                          for x, y, _ in exemplars):
                forecasts.append((mean(row[2] for row in exemplars), arm, slope, intercept))
        if not forecasts:
            counts["fold_no_trajectory"] += 1
            folds.append(0)
            signs.append(None)
            continue
        _, arm, slope, intercept = sorted(forecasts, key=lambda f: (-f[0], f[1]))[0]
        polarity = 1 - 2 * arm
        signs.append(polarity)
        n = 0
        for i in range(1 - parity, len(accepted), 2):
            candidates = np.flatnonzero(abs(offsets - (slope * origins[i] + intercept)) <= 36)
            if not len(candidates):
                counts["outside_trajectory"] += 1
                continue
            with_donor = scores[i, arm, i]
            best = candidates[with_donor[candidates].argmax()]
            match = with_donor[best]
            if match < .70:
                counts["held_shape"] += 1
                continue
            alt = candidates[np.abs(offsets[candidates] - offsets[best]) >= 24]
            if len(alt) and match - with_donor[alt].max() <= .03:
                counts["competing_center"] += 1
                continue
            competitor = max(scores[i, arm, j, candidates].max()
                             for j in range(len(peaks)) if j != i)
            if match - competitor < .04:
                counts["wrong_donor"] += 1
                continue
            center = peaks[i] + offsets[best]
            lag = direct_stereo(filtered, center)
            if lag is None:
                counts["late_stereo"] += 1
            else:
                n += 1
                links.append(shared.Link(i, int(center), polarity, float(match - competitor), lag))
        folds.append(n)
    return tuple(folds), tuple(signs), tuple(links)


def recount_verdict(folds, signs, links, marks, accepted):
    if min(folds) < 2 or len(set(signs)) > 1:
        return shared.Verdict(False, False, False, False, None, links, folds)
    adjustment = {m: c for c, m, _ in accepted}
    offsets = []
    for references in (marks, tuple(adjustment.get(m, m) for m in marks)):
        distances = []
        for event in links:
            candidates = sorted((abs(event.center - mark), mark) for mark in references)
            distances.append(event.center - candidates[0][1])
        offsets.append(max(distances) - min(distances) <= 180 and abs(median(distances)) < 6000)
    lag_difference = abs(median(event.lag for event in links)
                         - median(accepted[event.source][2] for event in links))
    return shared.Verdict(True, bool(lag_difference > 4), *map(bool, offsets),
                          float(lag_difference), links, folds)


def check_aggregation(rows):
    tally = defaultdict(lambda: [0, 0, 0])
    for crop, arms, _ in rows:
        row = tally[crop.coda.rec]
        row[0] += 1
        row[1] += arms["late"].witness
        row[2] += arms["pre"].witness
    assert {name: tuple(row) for name, row in tally.items()} == shared.rec_rates(rows)
    for i, arm in enumerate(("late", "pre"), 1):
        weighted = mean(row[i] / row[0] for row in tally.values()) if tally else 0.
        total = sum(row[i] for row in tally.values())
        print("independent tally", arm, total, "of", len(rows), f"REC mean={weighted:.9f}")


if __name__ == "__main__":
    args = shared.command_line()
    result = shared.evaluate(args.s07, args.s19a, recount_links, recount_verdict, recount_early)
    shared.summarize(*result, cases=args.cases)
    check_aggregation(result[0])
