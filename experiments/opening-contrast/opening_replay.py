"""Replay S28V opening-order tables from the pinned FULL.xlsx (Python 3.12+, NumPy).

Usage: python opening_replay.py FULL.xlsx [--dates]
Reports only aggregates. Losses are squared natural logs of seconds.
Joint daily losses use the endpoints selected on the full test year, not a
day-wise optimum. Omissions reselect the endpoints on the retained dates.
"""

import argparse
import hashlib
import json
import math
import re
from bisect import bisect_left
from collections import Counter, defaultdict
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from typing import TypedDict
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
from numpy.typing import NDArray

SHA = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
TICKS = 10_000_000
NX, NZ = 6, 4
CELLS = NX * NZ
SIGNS = 3  # Columns -1, 0, +1; the exact bound requires binary support.
SEED, DRAWS = 2005, 199
YEARS = ("2019", "2020")
EXCLUSIONS = (
    "length",
    "invalid_gap",
    "rounded_zero",
    "repeated_vector",
    "REC_day",
    "REC_area",
    "shared_time_stem",
)
FULL_HEADER = (
    "coda# REC SGUnit SGUnitNum THUnit FVUnit Year Month Day LocName FVgvOLD FVgrp "
    "NumClicks TotalDur ICI1 ICI2 ICI3 ICI4 ICI5 ICI6 ICI7 ICI8 ICI9"
).split()

type Ints = NDArray[np.int64]
type Floats = NDArray[np.float64]
type Mask = NDArray[np.bool_]
type Coda = tuple[str, str, str, int, tuple[int, ...]]  # date, REC, area, group, gaps


class Bound(TypedDict):
    worst: float
    floor_pct: float
    retained: float | None
    passed: bool


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def sheet_rows(
    book: ZipFile, sheet: int, strings: list[str]
) -> Iterator[dict[str, str]]:
    # The pinned workbook maps csv to sheet1 and FULL to sheet2.
    with book.open(f"xl/worksheets/sheet{sheet}.xml") as stream:
        for _, row in ET.iterparse(stream):
            if not row.tag.endswith("}row"):
                continue
            values = {}
            for cell in row:
                value = cell.findtext("{*}v")
                if value is not None:
                    col = cell.attrib["r"].rstrip("0123456789")
                    values[col] = strings[int(value)] if cell.get("t") == "s" else value
            row.clear()
            yield values


def quantize(row: dict[str, str], counts: Counter[str]) -> tuple[int, ...]:
    n = float(row.get("M", "nan"))
    if not 3 <= n <= 10 or int(n) != n:
        counts["length"] += 1
        return ()
    raw = [float(row.get(k, "nan")) for k in "OPQRSTUVW"[: int(n) - 1]]
    if not all(math.isfinite(x) and x > 0 for x in raw):
        counts["invalid_gap"] += 1
        return ()
    # T-1922: float -> shortest decimal -> 0.1 microsecond ticks.
    ticks = tuple(round(Decimal(str(x)) * TICKS) for x in raw)
    if min(ticks) <= 0:
        counts["rounded_zero"] += 1
        return ()
    return ticks


def screen(path: Path) -> tuple[list[Coda], dict[str, object]]:
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        require(digest == SHA, f"Unexpected FULL.xlsx SHA-256: {digest}")
        stream.seek(0)
        with ZipFile(stream) as book:
            strings = [
                "".join(node.itertext())
                for node in ET.fromstring(book.read("xl/sharedStrings.xml"))
            ]
            full = sheet_rows(book, 2, strings)
            header = next(full)
            require(
                [header.get(k) for k in "ABCDEFGHIJKLMNOPQRSTUVW"] == FULL_HEADER,
                "FULL header",
            )
            rows = [r for r in full if r.get("G") in YEARS]
            keys = {r["A"]: (r["B"], int(r["L"])) for r in rows}
            require(len(keys) == len(rows), "Duplicate FULL coda#")
            csv = sheet_rows(book, 1, strings)
            header = next(csv)
            require(
                [header.get(k) for k in "ABC"] == ["coda#", "recording", "grpvar"],
                "csv header",
            )
            view = [(r["A"], (r["B"], int(r["C"]))) for r in csv if r.get("A") in keys]
            require(
                len(view) == len(keys) and dict(view) == keys, "FULL/csv key mismatch"
            )

    counts: Counter[str] = Counter()
    labels: dict[str, tuple[str, str, int]] = {}
    areas: dict[str, set[str]] = defaultdict(set)
    stems: dict[str, set[str]] = defaultdict(set)
    bad_day: set[str] = set()
    valid: list[Coda] = []
    for r in rows:
        day = date(*(int(r[k]) for k in "GHI")).isoformat()
        rec, unit, area, group = r["B"], r["F"], r["J"], int(r["L"])
        require(bool(rec and unit and area and group), "Incomplete recording metadata")
        label = (day, unit, group)
        require(labels.setdefault(rec, label) == label, "REC date/unit/group conflict")
        areas[rec].add(area)
        stem = re.search(r"(\d{8})_\d+", rec)
        if stem is None:
            raise ValueError("Missing embedded REC clock")
        stems[stem[0]].add(rec)
        if stem[1] != day.replace("-", ""):
            bad_day.add(rec)
        if ticks := quantize(r, counts):
            valid.append((day, rec, area, group, ticks))

    bad_area = {r for r, values in areas.items() if len(values) > 1}
    shared = {r for rs in stems.values() if len(rs) > 1 for r in rs}
    copies = Counter((day, gaps) for day, _, _, _, gaps in valid)
    clean = []
    for row in valid:
        day, rec, _, _, gaps = row
        if copies[day, gaps] > 1:
            counts["repeated_vector"] += 1
        elif rec in bad_day:
            counts["REC_day"] += 1
        elif rec in bad_area:
            counts["REC_area"] += 1
        elif rec in shared:
            counts["shared_time_stem"] += 1
        else:
            clean.append(row)
    return clean, {
        "sha256": digest,
        "selected_rows_matching_csv": len(rows),
        "reported_dates": len({d for d, _, _ in labels.values()}),
        "recordings_before_screen": len(labels),
        "FVgrp_before_screen": len({g for _, _, g in labels.values()}),
        "REC_flags_before_precedence": dict(
            REC_day=len(bad_day), REC_area=len(bad_area), shared_time_stem=len(shared)
        ),
        "excluded_rows_in_precedence_order": [[k, counts[k]] for k in EXCLUSIONS],
        "retained_codas": len(clean),
        "retained_recordings": len({r for _, r, _, _, _ in clean}),
        "retained_strata": len({(d, a, g) for d, _, a, g, _ in clean}),
    }


@dataclass(frozen=True)
class Sample:
    dates: list[str]
    day: Ints
    rec: Ints
    total: list[int]
    ratio: list[Fraction]
    sign: Ints
    y: Floats
    exact_weight: list[Fraction]
    w: Floats


def sample(clean: list[Coda], year: str) -> tuple[Sample, dict[str, int]]:
    fives = [(d, r, g) for d, r, _, _, g in clean if d.startswith(year) and len(g) == 4]
    rec_rows = Counter(r for _, r, _ in fives)
    rows = [(d, r, g) for d, r, g in fives if rec_rows[r] >= 5]
    dates = sorted({d for d, _, _ in rows})
    require(len(dates) >= 20, "Fewer than 20 eligible dates")
    day_idx = {d: i for i, d in enumerate(dates)}
    rec_idx = {r: i for i, r in enumerate(sorted({r for _, r, _ in rows}))}
    day_recs = Counter(d for d, _ in {(d, r) for d, r, _ in rows})
    w = [Fraction(1, len(dates) * day_recs[d] * rec_rows[r]) for d, r, _ in rows]
    require(sum(w) == 1, "Weights must sum to one")
    return Sample(
        dates,
        np.array([day_idx[d] for d, _, _ in rows], dtype=np.int64),
        np.array([rec_idx[r] for _, r, _ in rows], dtype=np.int64),
        [a + b for _, _, (a, b, _, _) in rows],
        [Fraction(max(a, b), min(a, b)) for _, _, (a, b, _, _) in rows],
        np.array([(b > a) - (b < a) for _, _, (a, b, _, _) in rows], dtype=np.int64),
        np.array([math.log(g[3] / TICKS) for _, _, g in rows]),
        w,
        np.array([float(x) for x in w]),
    ), dict(
        all_five_click_rows=len(fives),
        all_five_click_recordings=len(rec_rows),
        all_five_click_dates=len({d for d, _, _ in fives}),
        eligible_rows=len(rows),
        eligible_recordings=len(rec_idx),
        eligible_dates=len(dates),
    )


def cutpoints[T: (int, Fraction)](
    values: Sequence[T], weights: list[Fraction], bins: int
) -> list[T]:
    mass: dict[T, Fraction] = defaultdict(Fraction)
    for v, w in zip(values, weights, strict=True):
        mass[v] += w
    cuts: list[T] = []
    cumulative = Fraction()
    for v, w in sorted(mass.items()):
        cumulative += w
        while len(cuts) < bins - 1 and cumulative >= Fraction(len(cuts) + 1, bins):
            cuts.append(v)
    require(len(cuts) == bins - 1, "Missing weighted quantile")
    return cuts


def cells(s: Sample, xcuts: list[int], zcuts: list[Fraction]) -> Ints:
    # Values equal to a cut go in the lower bin, with no floating-point comparison.
    return np.array(
        [
            NZ * bisect_left(xcuts, x) + bisect_left(zcuts, z)
            for x, z in zip(s.total, s.ratio, strict=True)
        ],
        dtype=np.int64,
    )


def groups(*keys: Ints) -> list[Ints]:
    result: dict[tuple[int, ...], list[int]] = defaultdict(list)
    for i, key in enumerate(zip(*(k.tolist() for k in keys), strict=True)):
        result[key].append(i)
    return [np.array(result[key], dtype=np.int64) for key in sorted(result)]


def means(s: Sample, index: Ints, fallback: Floats) -> Floats:
    mass = np.bincount(index, weights=s.w, minlength=len(fallback))
    total = np.bincount(index, weights=s.w * s.y, minlength=len(fallback))
    return np.divide(total, mass, out=fallback.copy(), where=mass > 0)


def ordered(s: Sample, cell: Ints, sign: Ints, base: Floats) -> Floats:
    return means(s, SIGNS * cell + sign + 1, np.repeat(base, SIGNS)).reshape(
        CELLS, SIGNS
    )


def assess_support(
    s: Sample, blocks: list[Ints], mobile: list[Ints]
) -> dict[str, int | float]:
    rows = sum(len(g) for g in mobile)
    return dict(
        total_blocks=len(blocks),
        mixed_sign_blocks=len(mobile),
        rows_with_possible_sign_change=rows,
        row_fraction_with_possible_sign_change=rows / len(s.y),
        weight_with_possible_sign_change=sum(float(s.w[g].sum()) for g in mobile),
    )


def refit_draws(
    tr: Sample,
    te: Sample,
    a: Ints,
    b: Ints,
    base: Floats,
    tr_mobile: list[Ints],
    te_mobile: list[Ints],
    baseline: float,
) -> list[float]:
    rng = np.random.default_rng(SEED)

    def shuffle(sign: Ints, blocks: list[Ints]) -> Ints:
        out = sign.copy()
        for g in blocks:
            out[g] = rng.permutation(sign[g])
        return out

    draws = []
    # Workbook row order and sorted REC/cell block order are part of the seeded replay.
    for _ in range(DRAWS):
        table = ordered(tr, a, shuffle(tr.sign, tr_mobile), base)
        pred = table[b, shuffle(te.sign, te_mobile) + 1]
        draws.append(100 * (baseline - float(te.w @ (te.y - pred) ** 2)) / baseline)
    return draws


def endpoints(y: Floats, sign: Ints, blocks: list[Ints]) -> tuple[Ints, Ints]:
    """Place the plus signs on the smallest or largest targets in each block."""
    low, high = sign.copy(), sign.copy()
    for g in blocks:
        idx = g[np.argsort(y[g], kind="stable")]
        high[idx] = np.sort(sign[g])
        low[idx] = high[idx][::-1]
    return low, high


def extreme_losses(
    y: Floats, minus: Floats, plus: Floats, low: Ints, high: Ints, *, worst: bool = True
) -> Floats:
    # Equal weight in a block: oppose predictions and targets for maximum loss.
    sign = np.where((plus >= minus) == worst, low, high)
    return (y - np.where(sign > 0, plus, minus)) ** 2


def daily(s: Sample, loss: Floats) -> Floats:
    return np.bincount(s.day, weights=len(s.dates) * s.w * loss, minlength=len(s.dates))


def contributions(s: Sample, cell: Ints, loss: Floats) -> Floats:
    """Day-conditional losses by cell; sum across cells for the daily loss."""
    n = len(s.dates)
    return np.bincount(
        CELLS * s.day + cell, weights=n * s.w * loss, minlength=n * CELLS
    ).reshape(n, CELLS)


def decompose(
    te: Sample, e: Floats, f: Floats, blocks: list[Ints]
) -> tuple[Floats, Floats]:
    between, within = np.empty_like(e), np.empty_like(e)
    for g in blocks:
        m, n = e[g].mean(), f[g].mean()  # constant row weights within REC
        between[g] = m * m - n * n
        within[g] = (e[g] - m) ** 2 - (f[g] - n) ** 2
    np.testing.assert_allclose(
        daily(te, between + within), daily(te, e**2 - f**2), rtol=0, atol=1e-12
    )
    return between, within


def bound(base: float, own: float, worst: float) -> Bound:
    require(worst >= own - 1e-12 and base > 0, "Invalid worst bound or baseline")
    return Bound(
        worst=worst,
        floor_pct=100 * (base - worst) / base,
        retained=(base - worst) / (base - own) if base > own else None,
        passed=base > own and 2 * (base - worst) > base - own,
    )


def worst_for_dates(candidate: Floats, keep: Mask) -> tuple[float, Ints]:
    # Sum retained dates FIRST. Each cell has one training endpoint, not one per date.
    by_cell = candidate[:, keep, :].mean(axis=1)
    return float(by_cell.max(axis=0).sum()), by_cell.argmax(axis=0)


def direction(tr: Sample, te: Sample, show_dates: bool) -> dict[str, object]:
    xcuts = cutpoints(tr.total, tr.exact_weight, NX)
    zcuts = cutpoints(tr.ratio, tr.exact_weight, NZ)
    a, b = cells(tr, xcuts, zcuts), cells(te, xcuts, zcuts)
    base = means(tr, a, np.full(CELLS, float(tr.w @ tr.y)))
    fit = ordered(tr, a, tr.sign, base)
    p, q = groups(tr.rec, a), groups(te.rec, b)
    p_mixed = [g for g in p if np.ptp(tr.sign[g]) > 0]
    q_mixed = [g for g in q if np.ptp(te.sign[g]) > 0]
    for s, blocks in ((tr, p), (te, q)):
        require(bool(np.all(np.abs(s.sign) == 1)), "Exact bound requires binary signs")
        require(
            all(np.ptp(s.w[g]) == 0 for g in blocks),
            "Exact bound requires equal weights inside REC/cell",
        )
    tr_index = SIGNS * a + tr.sign + 1
    sign_dates = np.bincount(
        [i for i, _ in set(zip(tr_index.tolist(), tr.day.tolist(), strict=True))],
        minlength=SIGNS * CELLS,
    ).reshape(CELLS, SIGNS)
    cell_dates = np.bincount(
        [i for i, _ in set(zip(a.tolist(), tr.day.tolist(), strict=True))],
        minlength=CELLS,
    )
    require(
        bool(np.all(sign_dates[:, [0, 2]] > 0)),
        "Exact joint replay requires both training signs in each cell",
    )

    e, f = te.y - base[b], te.y - fit[b, te.sign + 1]
    basic, own = e**2, f**2
    baseline = float(te.w @ basic)
    require(baseline > 0, "Zero table baseline MSE")
    draws = refit_draws(tr, te, a, b, base, p_mixed, q_mixed, baseline)
    rank = (95 * DRAWS + 99) // 100

    low, high = endpoints(te.y, te.sign, q)
    minus, plus = fit[b, 0], fit[b, 2]
    frozen = extreme_losses(te.y, minus, plus, low, high)
    best = extreme_losses(te.y, minus, plus, low, high, worst=False)
    expected = np.empty_like(te.y)
    changed = np.empty_like(te.y)
    kinds = np.empty_like(te.sign)
    for g in q:
        fraction_plus = float(np.mean(te.sign[g] > 0))
        # Average squared loss, not the squared loss of the average prediction.
        expected[g] = (1 - fraction_plus) * (
            te.y[g] - minus[g]
        ) ** 2 + fraction_plus * (te.y[g] - plus[g]) ** 2
        changed[g] = np.where(te.sign[g] > 0, 1 - fraction_plus, fraction_plus)
        kinds[g] = 0 if len(g) == 1 else 1 + int(0 < fraction_plus < 1)

    # Sign masses are fixed. In each cell both fitted means are affine in the
    # weighted sum of training y on plus rows. The maximum over test assignments
    # of squared loss is convex in that sum, so one of its two endpoints suffices.
    candidates = []
    for sign in endpoints(tr.y, tr.sign, p):
        m = ordered(tr, a, sign, base)
        candidates.append(
            contributions(te, b, extreme_losses(te.y, m[b, 0], m[b, 2], low, high))
        )
    joint = np.stack(candidates)  # training endpoint x test date x cell
    all_dates = np.ones(len(te.dates), dtype=np.bool_)
    joint_worst, choice = worst_for_dates(joint, all_dates)
    joint_daily = joint[choice, :, np.arange(CELLS)].sum(axis=0)

    r_between, r_within = decompose(te, e, f, groups(te.rec))
    c_between, c_within = decompose(te, e, f, q)
    losses = dict(
        simple=(te.y - np.log(np.array(te.total) / (2 * TICKS))) ** 2,
        base=basic,
        order=own,
        delta=basic - own,
        rec_between=r_between,
        rec_within=r_within,
        rec_cell_between=c_between,
        rec_cell_within=c_within,
        fixed_best=best,
        fixed_expected=expected,
        fixed_worst=frozen,
    )
    days = {k: daily(te, v) for k, v in losses.items()}
    days["joint_worst"] = joint_daily
    full = {k: float(v.mean()) for k, v in days.items()}
    np.testing.assert_allclose(full["joint_worst"], joint_worst, rtol=0, atol=1e-12)

    def bound_set(scores: dict[str, float]) -> dict[str, Bound]:
        require(
            scores["joint_worst"] >= scores["fixed_worst"] - 1e-12,
            "Joint bound below frozen bound",
        )
        return {
            k: bound(scores["base"], scores["order"], scores[k + "_worst"])
            for k in ("fixed", "joint")
        }

    omitted = []
    for i in range(len(te.dates)):
        keep = np.arange(len(te.dates)) != i
        entry = {
            k: float(v[keep].mean()) for k, v in days.items() if k != "joint_worst"
        }
        entry["joint_worst"], _ = worst_for_dates(joint, keep)
        omitted.append(entry)
    omit_bounds = [bound_set(entry) for entry in omitted]
    breakdown = {}
    for i, name in enumerate(("singleton", "homogeneous_repeat", "mixed")):
        g = kinds == i
        w = float(te.w[g].sum())
        breakdown[name] = dict(
            rows=int(g.sum()),
            row_fraction=float(g.mean()),
            weight=w,
            contribution_to_gain_pp=100
            * float(te.w[g] @ losses["delta"][g])
            / baseline,
            mse={
                k: float(te.w[g] @ losses[k][g]) / w
                for k in (
                    "base",
                    "order",
                    "fixed_best",
                    "fixed_expected",
                    "fixed_worst",
                )
            }
            if w
            else None,
        )
    report: dict[str, object] = {
        "x_cut_ticks": xcuts,
        "z_cut_ratios": [str(z) for z in zcuts],
        "training_dates_by_cell": cell_dates.reshape(NX, NZ).tolist(),
        "training_dates_by_cell_and_sign": sign_dates.reshape(NX, NZ, SIGNS).tolist(),
        "mse_and_delta": full,
        "gain_pct": 100 * full["delta"] / full["base"],
        "date_se": {
            k: float(v.std(ddof=1) / math.sqrt(len(v))) for k, v in days.items()
        },
        "refit_shuffle": dict(
            seed=SEED,
            draws=DRAWS,
            p95_rank_one_indexed=rank,
            p95_gain_pct=sorted(draws)[rank - 1],
            median_gain_pct=float(np.median(draws)),
            training=assess_support(tr, p, p_mixed),
            test=assess_support(te, q, q_mixed),
        ),
        "fixed_shuffle_support": breakdown,
        "expected_weight_changed": float(te.w @ changed),
        "bounds": bound_set(full),
        "omit_one_summary": {
            k: dict(
                fails=sum(not row[k]["passed"] for row in omit_bounds),
                min_retained=min(
                    (v for row in omit_bounds if (v := row[k]["retained"]) is not None),
                    default=None,
                ),
                min_floor_pct=min(row[k]["floor_pct"] for row in omit_bounds),
            )
            for k in ("fixed", "joint")
        },
    }
    if show_dates:
        report["by_date"] = {
            d: {k: float(v[i]) for k, v in days.items()} for i, d in enumerate(te.dates)
        }
        report["without_test_date"] = {
            d: dict(mse_and_delta=omitted[i], bounds=omit_bounds[i])
            for i, d in enumerate(te.dates)
        }
    return report


def small_checks() -> int:
    """Compare both bounds to enumeration on small one-cell problems."""
    rng = np.random.default_rng(814)
    blocks = [np.arange(3, dtype=np.int64), np.arange(3, 7, dtype=np.int64)]
    w = np.array([1 / 6] * 3 + [1 / 8] * 4)

    def assignments(sign: Ints) -> Iterator[Ints]:
        for choices in product(
            *(combinations(g.tolist(), int(np.sum(sign[g] > 0))) for g in blocks)
        ):
            out = np.full(len(sign), -1, dtype=np.int64)
            for subset in choices:
                out[list(subset)] = 1
            yield out

    def check(y: Floats, u: Floats, s: Ints, t: Ints) -> None:
        lo, hi = endpoints(u, t, blocks)

        def train(sign: Ints) -> tuple[float, float]:
            minus, plus = sign < 0, sign > 0
            return float(np.average(y[minus], weights=w[minus])), float(
                np.average(y[plus], weights=w[plus])
            )

        def fast(sign: Ints) -> float:
            a, b = train(sign)
            return float(w @ extreme_losses(u, np.full(7, a), np.full(7, b), lo, hi))

        def brute(sign: Ints) -> float:
            a, b = train(sign)
            return max(
                float(w @ (u - np.where(z > 0, b, a)) ** 2) for z in assignments(t)
            )

        np.testing.assert_allclose(fast(s), brute(s), rtol=0, atol=1e-12)
        np.testing.assert_allclose(
            max(map(fast, endpoints(y, s, blocks))),
            max(map(brute, assignments(s))),
            rtol=0,
            atol=1e-12,
        )

    for _ in range(25):
        y, u = rng.normal(size=(2, 7))
        s, t = rng.choice(np.array([-1, 1], dtype=np.int64), (2, 7))
        s[:2] = t[:2] = [-1, 1]
        check(y, u, s, t)
    # The best endpoint can differ by day. Exhaust over one choice per cell.
    candidate = np.array([[[10.0, 0.0], [0.0, 10.0]], [[0.0, 5.0], [10.0, 0.0]]])
    for keep in (
        np.array([True, True]),
        np.array([True, False]),
        np.array([False, True]),
    ):
        brute_max = max(
            float(candidate[i, keep, 0].mean() + candidate[j, keep, 1].mean())
            for i, j in product(range(2), repeat=2)
        )
        np.testing.assert_allclose(
            worst_for_dates(candidate, keep)[0], brute_max, rtol=0, atol=1e-12
        )
    return 25


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path, help="Path to the pinned FULL.xlsx")
    parser.add_argument(
        "--dates",
        action="store_true",
        help="Include daily and leave-one-test-date-out aggregates",
    )
    args = parser.parse_args()
    try:
        clean, screening = screen(args.workbook)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    first, first_support = sample(clean, YEARS[0])
    second, second_support = sample(clean, YEARS[1])
    # The screening check gives each REC exactly one date, hence one year.
    report = dict(
        screening=screening,
        support={YEARS[0]: first_support, YEARS[1]: second_support},
        cell_index="4*x_bin+z_bin, bins zero-based",
        sign_columns=[-1, 0, 1],
        small_exhaustive_cases=small_checks(),
    )
    report["2020_to_2019"] = direction(second, first, args.dates)
    report["2019_to_2020"] = direction(first, second, args.dates)
    print(json.dumps(report, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
