"""Replay the S243C alternation-phase comparison."""
import argparse
import csv
import hashlib
import io
import os
from collections import defaultdict
from pathlib import Path
import re
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np
from scipy.io import loadmat

DIGESTS = (
    "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
)
FIELDS = ("sfromtot", "ppeak", "sel90", "clipped")
SEED = 20261224
DESIGN = np.column_stack((np.ones(16), np.arange(16)))
PARITY = np.tile([1, -1], 8)
CONTRAST = np.array([1, -4, 6, -4, 1]) / 16


def read_tags(paths):
    for path, expected in zip(paths, DIGESTS, strict=True):
        with open(path, "rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != expected:
                raise ValueError(f"Wrong release: {path.name}")
        with ZipFile(path) as source:
            for name in sorted(source.namelist()):
                tag = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
                mat = loadmat(io.BytesIO(source.read(name)), squeeze_me=True, variable_names=FIELDS)
                times, peak, energy, clipped = (mat[field] for field in FIELDS)
                if times.ndim != 1 or any(mat[field].shape != times.shape for field in FIELDS):
                    raise ValueError(f"Malformed arrays: {tag}")
                if not np.isfinite(times).all() or not np.isin(clipped, [0, 1]).all():
                    raise ValueError(f"Malformed clock or clipping flags: {tag}")
                yield tag, times, peak, energy, clipped


def fast(gaps):
    return np.all((gaps >= 0.012) & (gaps <= 0.100))


def estimate(gaps):
    logs = np.log(gaps)
    halves = np.stack((logs[:16], logs[17:]), axis=1)
    residual = halves - DESIGN @ np.linalg.lstsq(DESIGN, halves, rcond=None)[0]
    differences = (PARITY @ residual) / 8 * [1, -1]
    signs = np.where(np.abs(differences) <= 0.005, 0, np.sign(differences)).astype(int)
    variance = (residual ** 2).mean(axis=0)
    products = np.array([(residual[:-lag] * residual[lag:]).mean(axis=0) for lag in range(2, 7)])
    normalized = np.divide(products, variance, out=np.zeros_like(products), where=variance > 1e-20)
    return signs, (CONTRAST @ normalized).mean()


def calibrate():
    rng = np.random.default_rng(SEED)
    x = np.linspace(-1, 1, 40)
    trend = .040 * np.exp(.30 * x + .15 * x ** 2)
    for case in ("unchanged", "delete", "add", "alternating"):
        scores = []
        for _ in range(2_000):
            gaps = trend
            if case == "alternating":
                gaps = trend * np.exp(.12 * (-1) ** (np.arange(40) + rng.integers(2)))
            times = np.r_[0., np.cumsum(gaps)] + rng.uniform(-.001, .001, 41)
            index = rng.integers(7, 26)
            if case == "delete":
                times = np.delete(times, index)
            elif case == "add":
                times = np.insert(times, index + 1, times[index] + .4 * (times[index+1] - times[index]))
            observed = np.diff(times[:34])
            if fast(observed):
                scores.append(np.prod(estimate(observed)[0]))
        mean = np.mean(scores)
        print(f"plant {case:11} n={len(scores)} score={mean:+.6f}")
        if len(scores) < 1_000 or (mean < .85 if case == "alternating" else abs(mean) > .10):
            raise ValueError(f"Calibration failed: {case}")


def omission(gaps):
    for i in range(2, len(gaps)-2):
        neighbors = np.r_[gaps[i-2:i], gaps[i+1:i+3]]
        if neighbors.max() / neighbors.min() <= 1.20 and 1.85 <= gaps[i] / np.median(neighbors) <= 2.15:
            return True
    return False


def echo_errors(gaps, signs):
    if signs[0] * signs[1] != 1:
        return None
    first, second = gaps[:16], gaps[17:]
    short_parity = int(signs[0] > 0)
    d1 = np.median(first[short_parity::2])
    d2 = np.median(second[1-short_parity::2])
    p1, p2 = (np.median(block.reshape(-1, 2).sum(axis=1)) for block in (first, second))
    if max(p1, p2) / min(p1, p2) < 1.15:
        return None
    log_delay_ratio = np.log(d2 / d1)
    return abs(log_delay_ratio), abs(log_delay_ratio - np.log(p2 / p1))


def parity_level(level):
    return abs(level[::2].mean() - level[1::2].mean())


def collect(paths, writer=None):
    cohorts = {name: defaultdict(list) for name in ("primary", "omit", "level", "echo")}
    excluded = defaultdict(int)
    for tag, times, peak, energy, clipped in read_tags(paths):
        gaps = np.diff(times)
        cuts = np.r_[0, np.flatnonzero((gaps <= 0) | (gaps > .200)) + 1, len(times)]
        good = (clipped == 0) & np.isfinite(peak) & np.isfinite(energy)
        tag_level = np.median(peak[(clipped == 0) & np.isfinite(peak)])
        excluded["marks"] += len(times)
        excluded["run_cuts"] += len(cuts)-2
        for start, stop in zip(cuts[:-1], cuts[1:]):
            if stop-start < 73 or times[stop-1]-times[start] < 3:
                excluded["short_runs"] += 1
                continue
            first, end = np.searchsorted(times[start:stop], [times[start]+.500, times[stop-1]-.500]) + start
            excluded["edge_marks"] += (first-start) + (stop-end)
            excluded["tail_marks"] += (end-first) % 34
            for idx in range(first, end-33, 34):
                window = slice(idx, idx+34)
                local_gaps = gaps[idx:idx+33]
                if not good[window].all():
                    excluded["level_or_clipping"] += 1
                    continue
                if not fast(local_gaps):
                    excluded["gap_gate"] += 1
                    continue
                signs, lag = estimate(local_gaps)
                product = signs[0]*signs[1]
                values = (product, lag)
                key = tag, int(start)
                cohorts["primary"][key].append(values)
                omit = not omission(local_gaps)
                if omit:
                    cohorts["omit"][key].append(values)
                level = (np.median(peak[window]) >= tag_level and parity_level(peak[window]) <= 1.5
                         and parity_level(energy[window]) <= 1.5)
                if level:
                    cohorts["level"][key].append(values)
                errors = echo_errors(local_gaps, signs)
                if errors is not None:
                    cohorts["echo"][key].append(errors)
                if writer:
                    writer.writerow((tag, start, idx, *signs, lag, int(omit), int(level), *(errors or (None, None))))
    return cohorts, excluded


def summarize(name, runs):
    by_day = defaultdict(list)
    for key in sorted(runs):
        by_day[key[0][:8]].append(key)
    days = [d for d, keys in sorted(by_day.items())
            if len(keys) >= 10 and sum(len(runs[key]) for key in keys) >= 20]
    years = sorted({d[:4] for d in days})
    n = sum(len(runs[key]) for d in days for key in by_day[d])
    print(f"{name} total={sum(map(len, runs.values()))} all_runs={len(runs)} "
          f"retained={n} days={len(days)} years={len(years)}")
    if len(days) < 8 or len(years) < 4:
        print(f"{name} verdict=INSUFFICIENT")
        return
    daily, weighted_runs = [], []
    for d in days:
        keys = by_day[d]
        tags = {tag for tag, start in keys}
        per_tag = {tag: sum(key[0] == tag for key in keys) for tag in tags}
        aggregate = np.zeros(2)
        signs = [0, 0, 0]
        for key in keys:
            data = np.array(runs[key])
            weight = 1 / (len(tags)*per_tag[key[0]])
            weighted = data.mean(axis=0) * weight
            weighted_runs.append(weighted[0] / len(days))
            aggregate += weighted
            if name != "echo":
                for i, sign in enumerate((-1,0,1)):
                    signs[i] += int(np.count_nonzero(data[:,0] == sign))
        daily.append(aggregate)
        print(f"  {d} n={sum(len(runs[key]) for key in keys)} runs={len(keys)} "
              f"first={aggregate[0]:+.8f} second={aggregate[1]:+.8f} signs={signs if name != 'echo' else '-'}")
    daily = np.array(daily)
    buckets = [daily[[day.startswith(year) for day in days]] for year in years]
    main, secondary = daily.mean(axis=0)
    variable = 0 if name != "echo" else 1
    choices = np.random.default_rng(SEED).integers(len(years), size=(10_000, len(years)))
    values = [bucket[:,0] if not variable else bucket[:,1]-bucket[:,0] for bucket in buckets]
    size = np.array([len(value) for value in values])
    totals = np.array([value.sum() for value in values])
    lower, upper = np.percentile(totals[choices].sum(axis=1) / size[choices].sum(axis=1), [2.5, 97.5])
    loo = (totals.sum()-totals) / (size.sum()-size)
    print(f"{name} first={main:+.8f} second={secondary:+.8f} "
          f"ci=[{lower:+.8f},{upper:+.8f}] loo=[{loo.min():+.8f},{loo.max():+.8f}]")
    if name == "echo":
        return
    rng = np.random.default_rng(SEED)
    flips = np.array([np.dot(rng.choice([-1,1],len(weighted_runs)),weighted_runs) for _ in range(999)])
    p = (1 + np.count_nonzero(flips >= main - 1e-12)) / 1000
    verdict = "UNRESOLVED"
    if main >= .05 and lower > 0 and p <= .05 and secondary > 0 and min(loo) > 0:
        verdict = "SUPPORTED"
    elif upper < .05:
        verdict = "BELOW REGISTERED EFFECT"
    print(f"{name} flip_mean={flips.mean():+.8f} p={p:.3f} verdict={verdict}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheets", nargs="*", type=Path)
    parser.add_argument("--calibration-only", action="store_true")
    parser.add_argument("--details", type=Path, help="private source locators")
    args = parser.parse_args()
    if (args.calibration_only and args.sheets) or (not args.calibration_only and len(args.sheets) != 2):
        parser.error("use --calibration-only or supply sheets 2 and 3")
    calibrate()
    if args.calibration_only:
        return
    if args.details:
        with args.details.open("w", encoding="utf-8", newline="") as details:
            writer = csv.writer(details)
            writer.writerow(("tag", "run", "window", "sign_a", "sign_b", "lag", "omit_pass", "level_pass",
                             "fixed_delay_error", "proportional_error"))
            cohorts, excluded = collect(args.sheets, writer)
    else:
        cohorts, excluded = collect(args.sheets)
    print("coverage", dict(excluded))
    for name, runs in cohorts.items():
        summarize(name, runs)


if __name__ == "__main__":
    main()
