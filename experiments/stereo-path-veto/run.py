"""Frozen T-914 audit of waveform-linked late arrivals in S07."""
import os

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path
import sys
from wave import open as open_wave

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.signal import butter, sosfiltfilt


FREEZE = 120_000
MARGIN = 3360
SINGLE = Decimal(1) / FREEZE
EXPERIMENTS = Path(__file__).resolve().parents[1]
SYNTHETIC = ("shared", "shifted", "fixed")
EXPECTED = (False, True, False)
SOS = butter(4, [2000, 45000], fs=FREEZE, btype="bandpass", output="sos")


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


previous = load_module("t914_original", EXPERIMENTS / "stereo_caller_label.py")
overlaps = load_module("t83_original", EXPERIMENTS / "waveforms.py")


@dataclass(frozen=True)
class Coda:
    line: int
    rec: str
    whale: int
    stamps: tuple
    complete: bool
    duration: Decimal


@dataclass(frozen=True)
class Crop:
    clip: int
    group: int
    path: Path
    coda: Coda
    marks: tuple
    eligible: tuple


@dataclass(frozen=True)
class Link:
    source: int
    center: int
    polarity: int
    margin: float
    lag: float


@dataclass(frozen=True)
class Verdict:
    qualified: bool
    split: bool
    original_veto: bool
    peak_veto: bool
    separation: float | None
    links: tuple
    folds: tuple

    @property
    def witness(self):
        return self.split and not (self.original_veto or self.peak_veto)


def verify(folder, retag):
    files = {}
    lengths = {}
    for line in (EXPERIMENTS / "stereo-caller-label.sha256").read_text().splitlines():
        digest, rel = line.split()
        filename = Path(rel).name
        path = retag if rel.startswith("S19A/") else folder / filename
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Digest mismatch for {filename}")
        if rel.startswith("S07/"):
            ident = int(path.stem)
            with open_wave(str(path), "rb") as audio:
                if (audio.getsampwidth(), audio.getnchannels(), audio.getframerate()) != (
                    2, 2, FREEZE
                ):
                    raise ValueError(f"Unexpected WAV format for {filename}")
                lengths[ident] = audio.getnframes()
            files[ident] = path
    if sorted(files) != list(range(1204, 1423)):
        raise ValueError("Stereo manifest does not contain the registered inventory")
    return dict(sorted(files.items())), lengths


def read_codas(retag):
    result = {}
    with retag.open(encoding="utf-8-sig", newline="") as source:
        for number, row in enumerate(csv.DictReader(source), 2):
            if row["Tag"] != "sw061b":
                continue
            if number < 220 and row["Date"] != "02-03-2015":
                raise ValueError("Unexpected date in mapped rows")
            start = Decimal(row["TsTo"])
            if not start.is_finite():
                continue
            count = int(row["nClicks"])
            stamps = [start]
            for index in range(1, min(41, count)):
                try:
                    delta = Decimal(row[f"ICI{index}"])
                except InvalidOperation:
                    break
                if not delta.is_finite() or delta <= 0:
                    break
                stamps.append(stamps[-1] + delta)
            result[number] = Coda(number, row["REC"], int(Decimal(row["Whale"])),
                                  tuple(stamps), count == len(stamps),
                                  Decimal(row["Duration"]))
    return result


def crops(folder, retag, counts):
    files, lengths = verify(folder, retag)
    codas = read_codas(retag)
    mapped = [codas[number] for number in range(2, 220)]
    rec_order = {rec: index for index, rec in enumerate(dict.fromkeys(c.rec for c in mapped))}
    mapped.sort(key=lambda c: (rec_order[c.rec], c.whale, c.line))
    rec_stamps = defaultdict(list)
    for coda in codas.values():
        rec_stamps[coda.rec].extend(coda.stamps)
    for stamps in rec_stamps.values():
        stamps.sort()

    # The published overlap routine prints the component ID for every crop.
    from contextlib import redirect_stdout
    from io import StringIO
    output = StringIO()
    with redirect_stdout(output):
        overlaps.overlap(files, details=False, groups_only=True)
    groups = {int(Path(row["filename"]).stem): int(row["component_min_id"])
              for row in csv.DictReader(output.getvalue().splitlines())}

    counts["wav_files"] = len(files)
    counts["components"] = len(set(groups.values()))
    assigned = set()
    for clip, coda in zip((key for key in files if key != 1390), mapped, strict=True):
        counts["mapped"] += 1
        if abs(lengths[clip] - FREEZE * (coda.duration + 1)) > 2:
            counts["duration"] += 1
            continue
        if not coda.complete:
            counts["incomplete"] += 1
            continue
        origin = coda.stamps[0] - Decimal(".5")
        stamps = rec_stamps[coda.rec]
        marks = tuple(round((stamp - origin) * FREEZE) for stamp in coda.stamps)
        isolated = []
        for stamp, mark in zip(coda.stamps, marks):
            if not MARGIN <= mark <= lengths[clip] - MARGIN:
                counts["mark_edge"] += 1
                continue
            radius = Decimal(".028")
            if bisect_right(stamps, stamp + radius) - bisect_left(stamps, stamp - radius) != 1:
                counts["mark_neighbor"] += 1
                continue
            isolated.append(mark)
        if len(isolated) < 4:
            counts["fewer_than_four_isolated"] += 1
            continue
        counts["structural"] += 1
        group = groups[clip]
        if group in assigned:
            counts["other_crop_in_component"] += 1
            continue
        assigned.add(group)
        yield Crop(clip, group, files[clip], coda, marks, tuple(isolated))


def load_signal(path):
    with open_wave(str(path), "rb") as audio:
        return np.frombuffer(audio.readframes(audio.getnframes()), "<i2").reshape(-1, 2) / 32768


def has_level(raw, filtered, floor, center):
    return (np.max(np.abs(raw[center - 60:center + 61])) < .999
            and np.all(np.max(np.abs(filtered[center - 3:center + 4]), axis=0) > 10 * floor))


def stereo_lag(filtered, center):
    delay, ncc, edge = previous.delay_m1(filtered[center - 60:center + 60])
    return delay if not edge and ncc >= .70 else None


def early(raw, filtered, floor, crop, counts):
    accepted = []
    for mark in crop.eligible:
        offset = int(np.argmax(np.abs(filtered[mark - 240:mark + 241]).sum(axis=1))) - 240
        center = mark + offset
        if not has_level(raw, filtered, floor, center):
            counts["early_clipped_or_weak"] += 1
            continue
        delay = stereo_lag(filtered, center)
        if delay is None:
            counts["early_stereo"] += 1
            continue
        accepted.append((center, mark, delay))
    accepted.sort(key=lambda pair: pair[0])
    if len(accepted) < 4:
        counts["fewer_than_four_early"] += 1
        return None
    if accepted[-1][0] - accepted[0][0] < 48_000:
        counts["early_span"] += 1
        return None
    return accepted


def normalize(cuts):
    centered = cuts - cuts.mean(axis=-1, keepdims=True)
    norms = np.linalg.norm(centered, axis=-1, keepdims=True)
    return np.divide(centered, norms, out=np.zeros_like(centered), where=norms > 0), norms[..., 0] > 0


def matrix(raw, filtered, floor, donor, centers, offsets):
    """One target's scores for every donor and both polarities."""
    centers = centers + offsets
    lo, hi = int(centers.min()), int(centers.max())
    left_block = filtered[lo - 48:hi + 49, 0]
    right_block = filtered[lo - 52:hi + 53, 1]
    left, left_ok = normalize(sliding_window_view(left_block, 97))
    right, right_ok = normalize(sliding_window_view(right_block, 97))
    left_ncc = donor[0] @ left.T
    right_ncc = donor[1] @ right.T
    select = centers - lo
    good = np.ones(len(centers), dtype=bool)
    good &= np.all(sliding_window_view(np.abs(filtered[lo - 3:hi + 4]), 7, axis=0)
                   .max(axis=-1)[select] > 10 * floor, axis=1)
    good &= sliding_window_view(np.abs(raw[lo - 60:hi + 61]), 121, axis=0).max(
        axis=(1, 2))[select] < .999
    arms = []
    for polarity in (1, -1):
        right_signed = np.where(right_ok, polarity * right_ncc, -np.inf)
        right_best = sliding_window_view(right_signed, 9, axis=-1).max(axis=-1)
        comparison = np.minimum(polarity * left_ncc, right_best)[:, select]
        comparison[:, ~(good & left_ok[select])] = -np.inf
        arms.append(comparison)
    return np.asarray(arms)


def trajectory(scores, offsets, ticks, training):
    models = []
    for arm in range(2):
        maxima = []
        for index in training:
            score = scores[index][arm, index]
            winner = int(np.argmax(score))
            if score[winner] >= .65:
                maxima.append((ticks[index], offsets[winner], score[winner]))
        if len(maxima) < 2:
            continue
        x, y, fit_scores = np.asarray(maxima).T
        slope = np.median([(y[b] - y[a]) / (x[b] - x[a])
                           for a, b in combinations(range(len(x)), 2)])
        intercept = np.median(y - slope * x)
        if abs(slope) <= .005 and np.max(np.abs(y - intercept - slope * x)) <= 36:
            models.append((float(np.mean(fit_scores)), arm, slope, intercept))
    return max(models, key=lambda model: (model[0], -model[1]), default=None)


def link_train(raw, filtered, floor, accepted, direction, counts):
    centers = np.array([entry[0] for entry in accepted])
    ticks = centers - centers[0]
    offsets = direction * np.arange(240, 3001)
    donor, _ = normalize(np.asarray([filtered[c - 48:c + 49].T for c in centers])
                         .transpose(1, 0, 2))
    scores = [matrix(raw, filtered, floor, donor, center, offsets) for center in centers]
    folds = []
    polarities = []
    links = []
    for parity in (0, 1):
        training = range(parity, len(centers), 2)
        model = trajectory(scores, offsets, ticks, training)
        retained = []
        polarity = None
        if model is None:
            counts["fold_no_trajectory"] += 1
        else:
            _, arm, slope, intercept = model
            polarity = 1 if arm == 0 else -1
            for index in range(1 - parity, len(centers), 2):
                window = np.flatnonzero(np.abs(offsets - (intercept + slope * ticks[index])) <= 36)
                if not len(window):
                    counts["outside_trajectory"] += 1
                    continue
                score = scores[index][arm, index]
                winner = window[np.argmax(score[window])]
                if score[winner] < .70:
                    counts["held_shape"] += 1
                    continue
                distant = window[np.abs(offsets[window] - offsets[winner]) >= 24]
                if len(distant) and score[winner] - np.max(score[distant]) <= .03:
                    counts["competing_center"] += 1
                    continue
                others = np.arange(len(centers)) != index
                wrong = scores[index][arm][others][:, window].max()
                margin = score[winner] - wrong
                if margin < .04:
                    counts["wrong_donor"] += 1
                    continue
                center = centers[index] + offsets[winner]
                delay = stereo_lag(filtered, center)
                if delay is None:
                    counts["late_stereo"] += 1
                    continue
                retained.append(Link(index, int(center), polarity, float(margin), delay))
        folds.append(len(retained))
        polarities.append(polarity)
        links.extend(retained)
    return tuple(folds), tuple(polarities), tuple(links)


def echo_veto(centers, references):
    offsets = [c - min(references, key=lambda p: (abs(c - p), p)) for c in centers]
    return max(offsets) - min(offsets) <= 180 and abs(np.median(offsets)) < 6000


def classify(folds, polarities, links, marks, accepted):
    if min(folds) < 2 or polarities[0] != polarities[1]:
        return Verdict(False, False, False, False, None, links, folds)
    centers = [link.center for link in links]
    replaced = {mark: center for center, mark, _ in accepted}
    delay = abs(np.median([link.lag for link in links])
                - np.median([accepted[link.source][2] for link in links]))
    return Verdict(True, bool(delay > 4), bool(echo_veto(centers, marks)),
                   bool(echo_veto(centers, [replaced.get(mark, mark) for mark in marks])),
                   float(delay), links, folds)


def plant(raw, accepted, mode):
    centers = [entry[0] for entry in accepted]
    first = centers[0]
    span = centers[-1] - first
    planted = raw.copy()
    positions = []
    for center in centers:
        offset = -960 if mode == "fixed" else round(-960 - Fraction(240 * (center - first), span))
        left = center + offset
        right = left + (mode != "shared")
        planted[left - 80:left + 81, 0] += .4 * raw[center - 80:center + 81, 0]
        planted[right - 80:right + 81, 1] += .4 * raw[center - 80:center + 81, 1]
        positions.append(left)
    return planted, positions


def rec_rates(rows):
    recs = defaultdict(list)
    for crop, arms, _ in rows:
        recs[crop.coda.rec].append((arms["late"].witness, arms["pre"].witness))
    return {rec: (len(cases), sum(a for a, _ in cases), sum(b for _, b in cases))
            for rec, cases in recs.items()}


def difference(by_rec):
    return sum((late - pre) / n for n, late, pre in by_rec.values()) / len(by_rec) if by_rec else 0.


def summarize(rows, counts, exclusions, cases=False):
    by_rec = rec_rates(rows)
    late_rate = sum(late / n for n, late, _ in by_rec.values()) / len(by_rec) if by_rec else 0.
    pre_rate = sum(pre / n for n, _, pre in by_rec.values()) / len(by_rec) if by_rec else 0.
    print("coverage", dict(sorted(counts.items())))
    for name in ("late", "pre", *SYNTHETIC):
        summary = Counter()
        for _, arms, recovery in rows:
            case = arms[name]
            summary["qualified"] += case.qualified
            summary["lag_split"] += case.split
            summary["vetoed_split"] += case.split and not case.witness
            summary["joint"] += case.witness
            if name in recovery:
                summary["recovered"] += recovery[name]
                summary["expected"] += recovery[name] and case.witness == EXPECTED[SYNTHETIC.index(name)]
        print(name, dict(summary), "exclusions", dict(sorted(exclusions[name].items())))

    rec_omissions = [(rec, difference({key: value for key, value in by_rec.items() if key != rec}))
                     for rec in by_rec]
    component_omissions = [difference(rec_rates(rows[:i] + rows[i + 1:]))
                           for i in range(len(rows))]
    max_rec = max(by_rec, key=lambda rec: by_rec[rec][0], default=None)
    rec_values = [value for _, value in rec_omissions]
    print("rec_rates (n, late, pre)", by_rec)
    print("rates", f"{late_rate:.9f}", f"{pre_rate:.9f}", f"excess={difference(by_rec):.9f}")
    print("delete_rec", (min(rec_values), max(rec_values)) if rec_values else None)
    print("delete_component", (min(component_omissions), max(component_omissions))
          if component_omissions else None)
    print("largest_rec_omitted", max_rec, dict(rec_omissions).get(max_rec))

    calibration = len(rows) >= 20
    for name, expected in zip(SYNTHETIC, EXPECTED):
        recovered = [arms[name] for _, arms, recovery in rows if recovery[name]]
        calibration &= (len(recovered) >= .60 * len(rows) and bool(recovered)
                        and sum(case.witness == expected for case in recovered) >= .80 * len(recovered))
    late_cases = [crop for crop, arms, _ in rows if arms["late"].qualified]
    late_witnesses = sum(late for _, late, _ in by_rec.values())
    support = len(late_cases) >= 20 and len({crop.coda.rec for crop in late_cases}) >= 3
    recurrence = late_witnesses >= 2 and bool(rec_values) and min(rec_values) > 0
    if calibration and recurrence:
        verdict = "recurring counterexample"
    elif calibration and support and not late_witnesses:
        verdict = "no counterexample under the registered rule"
    else:
        verdict = "inconclusive"
    print("verdict", verdict,
          f"(calibration={calibration}, late_support={len(late_cases)}/"
          f"{len({crop.coda.rec for crop in late_cases})} RECs, witnesses={late_witnesses})")

    if cases:
        print("clip,line,component,rec,arm,qualified,split,original_veto,peak_veto,"
              "witness,delay_difference_us,folds,retained_links")
        for crop, arms, _ in rows:
            for name, case in arms.items():
                links = "|".join(f"{link.source}/{link.center}/{link.margin:.6f}" for link in case.links)
                print(f"{crop.clip},{crop.coda.line},{crop.group},{crop.coda.rec},{name},"
                      f"{case.qualified},{case.split},{case.original_veto},{case.peak_veto},"
                      f"{case.witness},{case.separation},{case.folds[0]}/{case.folds[1]},{links}")


def evaluate(folder, retag, linker=link_train, classifier=classify, early_picker=early):
    counts = Counter()
    exclusions = defaultdict(Counter)
    rows = []
    for crop in crops(folder, retag, counts):
        raw = load_signal(crop.path)
        filtered = sosfiltfilt(SOS, raw, axis=0)
        floor = np.median(np.abs(filtered), axis=0)
        accepted = early_picker(raw, filtered, floor, crop, counts)
        if accepted is None:
            continue
        counts["early_qualified"] += 1
        arms, recovered = {}, {}
        for name in ("late", "pre", *SYNTHETIC):
            arm_raw = raw
            arm_signal = filtered
            if name in SYNTHETIC:
                arm_raw, positions = plant(raw, accepted, name)
                arm_signal = sosfiltfilt(SOS, arm_raw, axis=0)
            linked = linker(arm_raw, arm_signal, floor, accepted, 1 if name == "late" else -1,
                            exclusions[name])
            case = classifier(*linked, crop.marks, accepted)
            arms[name] = case
            if name in SYNTHETIC:
                recovered[name] = case.qualified and all(
                    abs(link.center - positions[link.source]) <= 12 for link in case.links
                )
        rows.append((crop, arms, recovered))
    return rows, counts, exclusions


def command_line():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s07", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--cases", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    args = command_line()
    summarize(*evaluate(args.s07, args.s19a), cases=args.cases)
