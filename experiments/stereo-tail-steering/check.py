"""Independently recount the nominal tail contrast using direct complex sums."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from itertools import combinations, groupby
import json
from pathlib import Path
import runpy
from statistics import mean, median

import numpy as np


F = np.linspace(20000, 45000, 51)
D = np.linspace(-40, 40, 321)
DELAY_PHASE = 2 * np.pi * D[:, None] * F * 1e-6
TIME_PHASE = 2 * np.pi * F[:, None] * (np.arange(240) / 120000)
DFT = (np.cos(TIME_PHASE) - 1j * np.sin(TIME_PHASE)) * np.sin(np.pi * np.arange(240) / 239) ** 2


def overlap_check(crops):
    # Search by equal packed stereo frames first, then check the full overlap using arrays.
    groups = {c.clip: {c.clip: 0} for c in crops}
    conflicts = set()
    n_matches = 0
    unknown = defaultdict(list)
    for a, b in combinations(crops, 2):
        x = np.frombuffer(a.raw, dtype="<u4")
        y = np.frombuffer(b.raw, dtype="<u4")
        nominal = round(120000 * (b.origin - a.origin))
        lower = max(nominal - 600, 1200 - len(y))
        upper = min(nominal + 600, len(x) - 1200)
        if lower > upper:
            continue
        start, stop = max(lower, 0), upper + 1
        positive = np.flatnonzero(x[start:stop] == y[0]) + start if stop > start else []
        start, stop = max(-upper, 1), -lower + 1
        negative = -(np.flatnonzero(y[start:stop] == x[0]) + start) if stop > start else []
        fits = []
        for shift in (*positive, *negative):
            tx, ty = max(int(shift), 0), max(-int(shift), 0)
            common = min(len(x) - tx, len(y) - ty)
            if np.array_equal(x[tx:tx + common], y[ty:ty + common]):
                fits.append(int(shift))
        if len(fits) != 1:
            unknown[a.clip].append((nominal - 600, nominal + len(y) + 600))
            unknown[b.clip].append((-nominal - 600, -nominal + len(x) + 600))
            continue
        n_matches += 1
        ga, gb = groups[a.clip], groups[b.clip]
        step = ga[a.clip] + fits[0] - gb[b.clip]
        if ga is gb:
            if step:
                conflicts.update(ga)
            continue
        ga.update({clip: coordinate + step for clip, coordinate in gb.items()})
        if conflicts.intersection(ga):
            conflicts.update(ga)
        for clip in gb:
            groups[clip] = ga
    canonical = {clip: (min(group), group[clip] - group[min(group)]) for clip, group in groups.items()}
    return canonical, conflicts, unknown, n_matches


def exact_mark_centers(table):
    centers = {}
    with table.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            if line > 219:
                break
            gaps = [Decimal(row[f"ICI{i}"] or "NaN") for i in range(1, 41)]
            for k in range(min(int(Decimal(row["nClicks"])), 41)):
                if any(not g.is_finite() or g <= 0 for g in gaps[:k]):
                    break
                centers[line, k + 1] = round(60000 + 120000 * sum(gaps[:k]))
    return centers


def decompose(blocks):
    blocks = blocks.reshape(-1, 240, 2).astype(float)
    coeff = DFT @ (blocks - np.mean(blocks, axis=1, keepdims=True))
    left = coeff[:, :, 0]
    right = coeff[:, :, 1]
    cos_term = left.real * right.real + left.imag * right.imag
    sin_term = left.imag * right.real - left.real * right.imag
    energies = np.einsum("abc,abc->a", coeff.real, coeff.real) + np.einsum("abc,abc->a", coeff.imag, coeff.imag)
    return cos_term.sum(axis=0), sin_term.sum(axis=0), energies


def phase_profile(a, b, e):
    return 2 * (np.cos(DELAY_PHASE) @ a + np.sin(DELAY_PHASE) @ b) / sum(e)


def phase_at(a, b, e, lag):
    angle = lag * 1e-6 * 2 * np.pi * F
    return 2 * (np.cos(angle) @ a + np.sin(angle) @ b) / sum(e)


def recount(crops, marks, centers):
    coordinates, bad, uncertain, match_count = overlap_check(crops)
    pool = []
    for crop in crops:
        if crop.clip in bad or not crop.complete:
            continue
        root, origin = coordinates[crop.clip]
        data = np.frombuffer(crop.raw, dtype="<i2").reshape(-1, 2)
        for k, t in enumerate(crop.marks, 1):
            center = centers[crop.line, k]
            if center < 6000 or center + 6000 > len(data):
                continue
            if any(center - 6000 < hi and center + 6000 > lo for lo, hi in uncertain[crop.clip]):
                continue
            if sum(abs(mark - t) <= Decimal(".055") for mark in marks[crop.rec]) != 1:
                continue
            region = data[center - 6000:center + 6000].astype(np.int32)
            if abs(region).max() >= 32735:
                continue
            pool.append((root, origin + center, crop.line, k, crop, t, data, center))

    unique = []
    for _, component in groupby(sorted(pool), key=lambda x: x[0]):
        group = list(component)
        breaks = [0] + [i for i in range(1, len(group)) if group[i][1] - group[i - 1][1] > 240] + [len(group)]
        unique.extend(min(group[i:j], key=lambda x: x[2:4]) for i, j in zip(breaks, breaks[1:]))

    rec_groups = defaultdict(list)
    for root, coordinate, line, mark, crop, t, x, j in unique:
        anchor = decompose(x[j - 120:j + 120])
        pre = (decompose(x[j - 6000:j - 3600]), decompose(x[j - 3600:j - 1200]))
        med = median([*pre[0][2], *pre[1][2]])
        if med <= 0 or anchor[2][0] < 4 * med:
            continue
        curve = phase_profile(*anchor)
        value = max(curve)
        almost = D[curve >= value - 1e-12]
        lag = min(almost, key=lambda d: (abs(d), d))
        if abs(lag) == 40 or value < .65 or any(abs(D[curve >= value - .02] - lag) >= 4):
            continue
        rec_groups[crop.rec].append((line, mark, crop, t, x, j, lag, pre, root, coordinate))

    outcomes = defaultdict(dict)
    for rec, group in rec_groups.items():
        for line, mark, crop, t, x, j, lag, pre, root, coordinate in group:
            alternatives = [a for a in group if Decimal(0) < t - a[3] <= 60 and line != a[0] and abs(lag - a[6]) >= 8]
            if not alternatives:
                continue
            alt = min(alternatives, key=lambda a: (-a[3], a[0], a[1]))
            windows = (*pre, decompose(x[j + 1200:j + 3600]), decompose(x[j + 3600:j + 6000]))
            powers = [sum(w[2]) for w in windows]
            if not all(p > 0 for p in powers):
                continue
            far, near, first, last = [phase_at(*w, lag) - phase_at(*w, alt[6]) for w in windows]
            early, late = first - near, last - far
            values = (mean((early, late)), early, late, near - far, far, near,
                      10 * np.log10((powers[2] + powers[3]) / (powers[0] + powers[1])))
            outcomes[rec][line, mark] = (values, root, coordinate, lag, alt, crop.clip, j)
    return outcomes, coordinates, match_count


def collect_means(outcomes):
    groups = defaultdict(list)
    for (line, _), (values, *_) in outcomes.items():
        groups[line].append(values)
    codas = {line: tuple(map(mean, zip(*row))) for line, row in groups.items()}
    return codas, tuple(map(mean, zip(*codas.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("table", type=Path)
    args = parser.parse_args()
    scorer = runpy.run_path(str(Path(__file__).with_name("run.py")))
    crops, marks, _ = scorer["load"](args.audio, args.table)
    observed, positions, links = recount(crops, marks, exact_mark_centers(args.table))
    result, audit = scorer["analyze"](args.audio, args.table, detailed=True)
    expected = result["offsets"]["0"]
    assert links == result["overlap"]["verified_pairs"]
    assert len({root for root, _ in positions.values()}) == result["overlap"]["components"]
    assert set(observed) == set(expected["recs"])
    records = {(a["row"], a["mark"]): a for a in audit}
    assert len(records) == sum(map(len, observed.values()))
    for group in observed.values():
        for key, (values, root, coordinate, lag, alt, clip, center) in group.items():
            a = records[key]
            assert (root, coordinate, lag, alt[0], alt[1], alt[6], clip, center) == (
                a["component"], a["coordinate"], a["lag"], a["rival_row"], a["rival_mark"], a["rival_lag"], a["clip"], a["center"])
            np.testing.assert_allclose(values, a["values"], rtol=0, atol=1e-9)
    assert sorted(rec for rec, items in observed.items() if len({line for line, _ in items}) >= 5) == expected["supported_recs"]
    rec_arrays = []
    n_codas = n_anchors = miss_count = 0
    for rec, outcomes in sorted(observed.items()):
        codas, rec_values = collect_means(outcomes)
        rec_expected = expected["recs"][rec]
        misses = sum(bool(values[0] <= 0) for values in codas.values())
        assert (len(outcomes), len(codas), misses) == (rec_expected["anchors"], rec_expected["codas"], rec_expected["nonpositive"])
        np.testing.assert_allclose(rec_values, rec_expected["mean"], rtol=0, atol=1e-9)
        if rec in expected["supported_recs"]:
            n_codas += len(codas)
            n_anchors += len(outcomes)
            miss_count += misses
            rec_arrays.append(rec_values)
    actual = list(map(mean, zip(*rec_arrays))) if rec_arrays else None
    assert (n_anchors, n_codas) == (expected["anchors"], expected["codas"])
    if actual is not None:
        np.testing.assert_allclose(actual, expected["mean"], rtol=0, atol=1e-9)
    print(json.dumps(dict(verified_links=links, supported_recs=len(rec_arrays),
                          supported_codas=n_codas, supported_anchors=n_anchors,
                          supported_nonpositive_codas=miss_count, mean=actual)))


if __name__ == "__main__":
    main()
