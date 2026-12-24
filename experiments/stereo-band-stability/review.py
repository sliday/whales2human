"""Recheck band shifts on matched click residuals and list prior-selection disagreements."""

import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from statistics import median

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt
from scipy.stats import wilcoxon


ROOT = Path(__file__).resolve().parent
FROZEN = run_path(str(ROOT / "run.py"))
FS = FROZEN["FS"]
STEP_US = 1e6 / (FS * 32)
S19A_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def filters():
    bands = ((2_000, 45_000), *FROZEN["BANDS"])
    return [butter(4, band, fs=FS, btype="bandpass", output="sos") for band in bands]


def windows(coda, path, broad, low, high):
    x, fs = sf.read(path, always_2d=True)
    if fs != FS or x.shape[1] != 2 or abs(len(x) - FS * (1 + coda["duration"])) > 2.5:
        raise ValueError(f"Unexpected WAV dimensions for {path.name}")
    result = []
    for t in coda["t"][[0, 1, -2, -1]]:
        k = int(round((t - coda["start"] + .5) * FS))
        cut = x[k - 720:k + 1440]
        if len(cut) != 2160:
            raise ValueError(f"Unexpected click crop for {path.name}")
        z = sosfiltfilt(broad, cut, axis=0)
        center = 480 + int(np.argmax(np.abs(z[480:961]).sum(axis=1)))
        result.append([sosfiltfilt(sos, cut, axis=0)[center - 60:center + 60] for sos in (low, high)])
    return np.asarray(result)


def click_band_difference(samples):
    estimates = [FROZEN["lag_m1"](band) for band in samples]
    if any(estimate is None or estimate[1] < .70 or estimate[2] for estimate in estimates):
        raise ValueError("Rebuilt click is ineligible for a band lag")
    lower, upper = (round(lag / STEP_US) for lag, _, _ in estimates)
    return lower - upper


def gaps(samples):
    c1, c2, c3, c4 = map(click_band_difference, samples)
    # The contrasts divide by two. Integer half-grid units preserve exact ties.
    observed = abs(c3 + c4 - c1 - c2)
    control_a = abs(c1 - c2 + c3 - c4)
    control_b = abs(c1 - c2 - c3 + c4)
    return observed, control_a, control_b


def report_controls(rows):
    by_cluster = defaultdict(list)
    for cluster, observed, control_a, control_b in rows:
        by_cluster[cluster].append((observed, control_a, control_b))
    print("cluster_noise_medians_us cluster n observed control_a control_b")
    group_medians = []
    for cluster, values in sorted(by_cluster.items()):
        medians = tuple(median(column) * STEP_US / 2 for column in zip(*values))
        group_medians.append(medians)
        print(cluster, len(values), *(f"{value:.6f}" for value in medians))
    print("equal_cluster_medians_us", *(f"{median(values):.6f}" for values in zip(*group_medians)))
    for index, control in enumerate(("control_a", "control_b"), start=2):
        differences = [row[1] - row[index] for row in rows]
        statistic = wilcoxon(differences, method="approx")
        print(control, "observed_gt_tie_lt", sum(d > 0 for d in differences), differences.count(0),
              sum(d < 0 for d in differences), "paired_median_difference_us",
              f"{median(differences) * STEP_US / 2:.6f}", "W", f"{statistic.statistic:.1f}",
              "exploratory_p", f"{statistic.pvalue:.6f}")


def report_choices(rows, include_cases):
    if include_cases:
        print("case_fields band target_line cluster delay_prior_line level_prior_line delay_loss single_loss level_loss")
    for band in ("low", "high"):
        disagreements = [r for r in rows if r[f"{band}_prior_line"] != r["level_prior_line"]]
        key = f"{band}_loss"
        beats_single = sum(float(r[key]) < float(r["single"]) for r in disagreements)
        beats_level = sum(float(r[key]) < float(r["level_loss"]) for r in disagreements)
        print("different_priors", band, "cases", len(disagreements), "delay_beats_single", beats_single,
              "delay_beats_level", beats_level)
        if include_cases:
            for row in disagreements:
                print("case", band, *(row[field] for field in (
                    "line", "cluster", f"{band}_prior_line", "level_prior_line", key, "single", "level_loss"
                )))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s07", type=Path, required=True)
    parser.add_argument("--s19a", type=Path, required=True)
    parser.add_argument("--cases", action="store_true", help="Print local source locators and losses for disagreements")
    args = parser.parse_args()
    FROZEN["verify_inputs"](args.s07, ROOT.parent / "stereo-caller-label.sha256")
    if hashlib.sha256(args.s19a.read_bytes()).hexdigest() != S19A_HASH:
        raise ValueError("S19A input hash mismatch")
    mapping = {coda["line"]: (clip, coda) for clip, coda in FROZEN["join"](FROZEN["rows_from_csv"](args.s19a))}
    with (args.s07.parent / "stereo-band-details.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 60 or len({row["line"] for row in rows}) != 60:
        raise ValueError("Expected the frozen 60-target ledger from run.py")
    sos = filters()
    measurements = []
    for row in rows:
        clip, coda = mapping[int(row["line"])]
        cluster = int(row["cluster"])
        if coda["cluster"] != cluster or int(row["n_prior"]) < 2 or coda["rec"] != row["rec"]:
            raise ValueError("Target metadata differ from the frozen ledger")
        observed, control_a, control_b = gaps(windows(coda, args.s07 / f"{clip}.wav", *sos))
        if abs(observed * STEP_US / 2 - float(row["shift_gap_us"])) > 1e-9:
            raise ValueError("Rebuilt endpoint gap differs from the frozen ledger")
        measurements.append((cluster, observed, control_a, control_b))
    report_controls(measurements)
    report_choices(rows, args.cases)


if __name__ == "__main__":
    main()
