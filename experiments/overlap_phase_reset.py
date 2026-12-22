"""T-643: Does an overlapping call shift the interrupted whale's next return interval?

Implements the pre-registered plan in experiments/overlap-phase-reset-plan.md
using Python's standard library only. Checks pinned SHA-256 digests before
reading S01 (Sharma et al.) and S19A (Assayag et al.).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import random
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import median

S01_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

# Seven S01 launch development dates and their tags.
DATE_TAGS: dict[str, tuple[str, ...]] = {
    "2014-04-16": ("sw106a", "sw106b"),
    "2014-04-24": ("sw114a", "sw114b"),
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-02": ("sw061b",),
    "2015-03-19": ("sw078a", "sw078b", "sw078c"),
    "2015-03-26": ("sw085a",),
    "2015-03-31": ("sw090a", "sw090b"),
}

TAG_TO_DATE: dict[str, str] = {
    tag: date for date, tags in DATE_TAGS.items() for tag in tags
}

PRIMARY_TAGS: tuple[str, ...] = (
    "sw106a",
    "sw114b",
    "sw119a",
    "sw061b",
    "sw078a",
    "sw085a",
    "sw090a",
)

ALTERNATE_TAGS: tuple[str, ...] = (
    "sw106b",
    "sw114b",
    "sw119b",
    "sw061b",
    "sw078c",
    "sw085a",
    "sw090b",
)

# W02 suspected tag release times in file seconds (experiments/dive.py).
RELEASE_TIMES: dict[str, float] = {
    "sw061b": 26830.0,
    "sw078a": 35600.0,
    "sw085a": 34260.0,
    "sw090b": 32485.0,
    "sw106a": 30655.0,
    "sw106b": 32175.0,
    "sw114b": 23390.0,
    "sw119a": 33470.0,
    "sw119b": 31620.0,
}


@dataclass(frozen=True)
class Coda:
    row_num: int
    date: str
    tag: str
    rec: str
    whale: str
    is_wearer: bool
    n_clicks: int
    start: float
    icis: tuple[float, ...]
    duration: float
    end: float
    valid_basic: bool


@dataclass(frozen=True)
class Opportunity:
    date: str
    tag: str
    rec: str
    b_prev_row: int
    b0_row: int
    a_row: int
    b1_row: int
    t_b0_start: float
    t_b0_end: float
    t_cut: float
    t_a_start: float
    t_b1_start: float
    overlap: int
    i_prev: float
    d_b0: float
    n_b0: int
    rate_16s: int
    other_active_before: int
    lag_a: float
    y: float
    ioi_next: float


def check_sha256(path: Path, expected: str) -> None:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise ValueError(
            f"SHA-256 mismatch for {path}: got {digest}, expected {expected}"
        )


def parse_icis(row: dict[str, str], n_clicks: int) -> tuple[tuple[float, ...], bool]:
    if n_clicks < 3:
        return (), False
    icis: list[float] = []
    for k in range(1, n_clicks):
        val_str = row.get(f"ICI{k}", "").strip()
        if not val_str:
            return (), False
        try:
            v = float(val_str)
        except ValueError:
            return (), False
        if not math.isfinite(v) or v <= 0.0:
            return (), False
        icis.append(v)
    return tuple(icis), True


def load_s01(path: Path) -> list[Coda]:
    check_sha256(path, S01_SHA256)
    codas: list[Coda] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row_num, row in enumerate(csv.DictReader(f), start=2):
            rec = row["REC"].strip()
            tag = rec[:6]
            if tag not in TAG_TO_DATE:
                continue
            date = TAG_TO_DATE[tag]
            whale = row["Whale"].strip()
            is_wearer = whale == "1"
            try:
                n_clicks = int(float(row["nClicks"]))
                start = float(row["TsTo"])
            except ValueError:
                n_clicks = 0
                start = float("nan")
            icis, ok = parse_icis(row, n_clicks)
            dur = math.fsum(icis) if ok else float("nan")
            valid_basic = (
                ok
                and math.isfinite(start)
                and math.isfinite(dur)
                and 0.05 <= dur <= 5.0
            )
            codas.append(
                Coda(
                    row_num=row_num,
                    date=date,
                    tag=tag,
                    rec=rec,
                    whale=whale,
                    is_wearer=is_wearer,
                    n_clicks=n_clicks,
                    start=start,
                    icis=icis,
                    duration=dur,
                    end=start + dur if valid_basic else float("nan"),
                    valid_basic=valid_basic,
                )
            )
    return codas


def load_s19a_103a(path: Path) -> list[Coda]:
    check_sha256(path, S19A_SHA256)
    codas: list[Coda] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row_num, row in enumerate(csv.DictReader(f), start=2):
            tag = row["Tag"].strip()
            if tag != "sw103a":
                continue
            rec = row["REC"].strip()
            whale = row["Whale"].strip()
            focal = row["Focal"].strip()
            is_wearer = focal in ("1", "1.0") and whale == "1"
            try:
                n_clicks = int(float(row["nClicks"]))
                start = float(row["TsTo"])
            except ValueError:
                n_clicks = 0
                start = float("nan")
            icis, ok = parse_icis(row, n_clicks)
            dur = math.fsum(icis) if ok else float("nan")
            valid_basic = (
                ok
                and math.isfinite(start)
                and math.isfinite(dur)
                and 0.05 <= dur <= 5.0
            )
            codas.append(
                Coda(
                    row_num=row_num,
                    date="2016-04-12",
                    tag="sw103a",
                    rec=rec,
                    whale=whale,
                    is_wearer=is_wearer,
                    n_clicks=n_clicks,
                    start=start,
                    icis=icis,
                    duration=dur,
                    end=start + dur if valid_basic else float("nan"),
                    valid_basic=valid_basic,
                )
            )
    return codas


def find_disputed_role1(codas: list[Coda]) -> set[int]:
    """Flag role-1 codas whose exact click count and every ICI match another
    same-date tag's role-1 coda within 2 ms."""
    disputed: set[int] = set()
    by_date_len: dict[tuple[str, int], list[Coda]] = defaultdict(list)
    for c in codas:
        if c.is_wearer and c.valid_basic:
            by_date_len[(c.date, c.n_clicks)].append(c)
    for group in by_date_len.values():
        n = len(group)
        for i in range(n):
            ci = group[i]
            for j in range(i + 1, n):
                cj = group[j]
                if ci.tag == cj.tag:
                    continue
                if all(abs(a - b) < 0.002 for a, b in zip(ci.icis, cj.icis)):
                    disputed.add(ci.row_num)
                    disputed.add(cj.row_num)
    return disputed


def click_times(c: Coda) -> list[float]:
    times = [c.start]
    acc = 0.0
    for ici in c.icis:
        acc += ici
        times.append(c.start + acc)
    return times


def extract_opportunities(
    codas: list[Coda],
    selected_tags: tuple[str, ...],
    disputed: set[int],
    post_end_window: float = 0.5,
) -> tuple[list[Opportunity], dict[str, int]]:
    selected_set = set(selected_tags)
    by_rec: dict[str, list[Coda]] = defaultdict(list)
    for c in codas:
        if c.tag in selected_set:
            by_rec[c.rec].append(c)

    counts = {
        "candidates": 0,
        "tag_release": 0,
        "invalid_b0": 0,
        "disputed_b0": 0,
        "no_prior_b_prev": 0,
        "no_partner_cue": 0,
        "ambiguous_boundary": 0,
        "response_underway": 0,
        "no_return_b1": 0,
        "kept": 0,
    }
    opps: list[Opportunity] = []

    for rec in sorted(by_rec):
        rec_codas = sorted(by_rec[rec], key=lambda c: (c.start if math.isfinite(c.start) else float("inf"), c.row_num))
        valid_others = [c for c in rec_codas if (not c.is_wearer) and c.valid_basic]
        other_clicks: list[tuple[float, int]] = []
        for oc in valid_others:
            for ct in click_times(oc):
                other_clicks.append((ct, oc.row_num))
        wearers = [c for c in rec_codas if c.is_wearer]

        for idx, b0 in enumerate(wearers):
            counts["candidates"] += 1

            # 1. Tag release guard (if valid end is not finite, use start)
            t_end_est = b0.end if b0.valid_basic else b0.start
            t_cut = t_end_est + post_end_window
            if b0.tag in RELEASE_TIMES and math.isfinite(t_cut):
                if t_cut >= RELEASE_TIMES[b0.tag] - 30.0:
                    counts["tag_release"] += 1
                    continue

            # 2. Valid B0
            if not b0.valid_basic:
                counts["invalid_b0"] += 1
                continue

            # 3. Disputed B0
            if b0.row_num in disputed:
                counts["disputed_b0"] += 1
                continue

            # 4. Prior B_-1: latest preceding valid role-1 coda in same REC
            b_prev = None
            for prev_idx in range(idx - 1, -1, -1):
                cand = wearers[prev_idx]
                if cand.start < b0.start:
                    b_prev = cand
                    break
            if (
                b_prev is None
                or not b_prev.valid_basic
                or b_prev.row_num in disputed
            ):
                counts["no_prior_b_prev"] += 1
                continue
            i_prev = b0.start - b_prev.start
            if not (0.2 < i_prev <= 16.0) or b0.start < b_prev.end:
                counts["no_prior_b_prev"] += 1
                continue

            # 5. Partner cue A in (t_start(B0) + 0.02, t_cut]
            cue_cands = [
                oc
                for oc in valid_others
                if (b0.start + 0.02) < oc.start <= t_cut
            ]
            if not cue_cands:
                counts["no_partner_cue"] += 1
                continue
            cue_a = min(cue_cands, key=lambda c: (c.start, c.row_num))

            # 6. Ambiguous boundary: any other-role click within 2 ms of B0 start or end
            if any(
                abs(ct - b0.start) < 0.002 or abs(ct - b0.end) < 0.002
                for ct, _ in other_clicks
            ):
                counts["ambiguous_boundary"] += 1
                continue

            # 7. Response already underway: another role-1 coda starts in (B0.start, t_cut]
            underway = any(
                w.row_num != b0.row_num and b0.start < w.start <= t_cut
                for w in wearers
                if math.isfinite(w.start)
            )
            if underway:
                counts["response_underway"] += 1
                continue

            # 8. Measurable return B1 in (t_cut, B0.start + 16.0]
            b1 = None
            for next_idx in range(idx + 1, len(wearers)):
                cand = wearers[next_idx]
                if math.isfinite(cand.start) and cand.start > t_cut:
                    b1 = cand
                    break
            if (
                b1 is None
                or b1.start > b0.start + 16.0
                or b1.row_num in disputed
            ):
                counts["no_return_b1"] += 1
                continue

            # Features available strictly by t_cut
            overlap = 1 if cue_a.start < b0.end else 0
            rate_16s = sum(
                1
                for c in rec_codas
                if math.isfinite(c.start) and (b0.start - 16.0) <= c.start < b0.start
            )
            other_active_before = int(
                any(oc.start < b0.start < oc.end for oc in valid_others)
            )
            lag_a = cue_a.start - b0.start
            y = math.log10(b1.start - t_cut)
            ioi_next = b1.start - b0.start

            counts["kept"] += 1
            opps.append(
                Opportunity(
                    date=b0.date,
                    tag=b0.tag,
                    rec=b0.rec,
                    b_prev_row=b_prev.row_num,
                    b0_row=b0.row_num,
                    a_row=cue_a.row_num,
                    b1_row=b1.row_num,
                    t_b0_start=b0.start,
                    t_b0_end=b0.end,
                    t_cut=t_cut,
                    t_a_start=cue_a.start,
                    t_b1_start=b1.start,
                    overlap=overlap,
                    i_prev=i_prev,
                    d_b0=b0.duration,
                    n_b0=b0.n_clicks,
                    rate_16s=rate_16s,
                    other_active_before=other_active_before,
                    lag_a=lag_a,
                    y=y,
                    ioi_next=ioi_next,
                )
            )

    return opps, counts


def solve_linear_system(a: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting."""
    n = len(b)
    mat = [row[:] + [rhs] for row, rhs in zip(a, b)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(mat[r][col]))
        if abs(mat[pivot][col]) < 1e-15:
            raise ValueError("Singular matrix in ridge solve")
        mat[col], mat[pivot] = mat[pivot], mat[col]
        piv_val = mat[col][col]
        for j in range(col, n + 1):
            mat[col][j] /= piv_val
        for r in range(n):
            if r == col:
                continue
            factor = mat[r][col]
            if factor != 0.0:
                for j in range(col, n + 1):
                    mat[r][j] -= factor * mat[col][j]
    return [mat[i][n] for i in range(n)]


def fit_ridge(
    x_rows: list[list[float]], y_vals: list[float], lam: float = 1.0
) -> tuple[list[float], list[float], list[float]]:
    """Standardize features on training data and fit ridge regression with
    unpenalized intercept."""
    n = len(x_rows)
    p = len(x_rows[0])
    means = [sum(row[j] for row in x_rows) / n for j in range(p)]
    stds = []
    for j in range(p):
        var = sum((row[j] - means[j]) ** 2 for row in x_rows) / n
        stds.append(math.sqrt(var) if var > 1e-18 else 1.0)

    z = [
        [1.0] + [(row[j] - means[j]) / stds[j] for j in range(p)]
        for row in x_rows
    ]
    dim = p + 1
    xtx = [[0.0] * dim for _ in range(dim)]
    xty = [0.0] * dim
    for zi, yi in zip(z, y_vals):
        for r in range(dim):
            xty[r] += zi[r] * yi
            for c in range(dim):
                xtx[r][c] += zi[r] * zi[c]
    for j in range(1, dim):
        xtx[j][j] += lam
    beta = solve_linear_system(xtx, xty)
    return beta, means, stds


def predict_ridge(
    x_rows: list[list[float]],
    beta: list[float],
    means: list[float],
    stds: list[float],
) -> list[float]:
    preds: list[float] = []
    p = len(means)
    for row in x_rows:
        val = beta[0]
        for j in range(p):
            val += beta[j + 1] * ((row[j] - means[j]) / stds[j])
        preds.append(val)
    return preds


def base_features(o: Opportunity, include_lag: bool = False) -> list[float]:
    feats = [
        math.log10(o.i_prev),
        o.d_b0,
        float(o.n_b0),
        float(o.rate_16s),
        float(o.other_active_before),
    ]
    if include_lag:
        feats.append(o.lag_a)
    return feats


def evaluate_lodo(
    opps: list[Opportunity],
    overlap_override: list[int] | None = None,
    include_lag: bool = False,
    lam: float = 1.0,
) -> dict:
    ov = [o.overlap for o in opps] if overlap_override is None else overlap_override
    dates = sorted(set(o.date for o in opps))
    per_date: dict[str, dict] = {}
    all_preds_base: dict[int, float] = {}
    all_preds_cue: dict[int, float] = {}

    for d in dates:
        train_idx = [i for i, o in enumerate(opps) if o.date != d]
        test_idx = [i for i, o in enumerate(opps) if o.date == d]

        x_tr_base = [base_features(opps[i], include_lag) for i in train_idx]
        x_tr_cue = [x + [float(ov[i])] for x, i in zip(x_tr_base, train_idx)]
        y_tr = [opps[i].y for i in train_idx]

        x_te_base = [base_features(opps[i], include_lag) for i in test_idx]
        x_te_cue = [x + [float(ov[i])] for x, i in zip(x_te_base, test_idx)]
        y_te = [opps[i].y for i in test_idx]

        b_base, m_base, s_base = fit_ridge(x_tr_base, y_tr, lam)
        b_cue, m_cue, s_cue = fit_ridge(x_tr_cue, y_tr, lam)

        p_base = predict_ridge(x_te_base, b_base, m_base, s_base)
        p_cue = predict_ridge(x_te_cue, b_cue, m_cue, s_cue)

        p_rep = [
            math.log10(max(opps[i].t_b0_start + opps[i].i_prev, opps[i].t_cut + 0.05) - opps[i].t_cut)
            for i in test_idx
        ]

        mse_rep = sum((p - y) ** 2 for p, y in zip(p_rep, y_te)) / len(y_te)
        mse_base = sum((p - y) ** 2 for p, y in zip(p_base, y_te)) / len(y_te)
        mse_cue = sum((p - y) ** 2 for p, y in zip(p_cue, y_te)) / len(y_te)

        for idx, pb, pc in zip(test_idx, p_base, p_cue):
            all_preds_base[idx] = pb
            all_preds_cue[idx] = pc

        per_date[d] = {
            "n": len(test_idx),
            "n_ov1": sum(ov[i] for i in test_idx),
            "n_ov0": sum(1 - ov[i] for i in test_idx),
            "mse_rep": mse_rep,
            "mse_base": mse_base,
            "mse_cue": mse_cue,
            "gain": mse_base - mse_cue,
            "slope": b_cue[-1],
        }

    eq_rep = sum(v["mse_rep"] for v in per_date.values()) / len(dates)
    eq_base = sum(v["mse_base"] for v in per_date.values()) / len(dates)
    eq_cue = sum(v["mse_cue"] for v in per_date.values()) / len(dates)
    eq_gain = eq_base - eq_cue

    pooled_base = (
        sum((all_preds_base[i] - opps[i].y) ** 2 for i in range(len(opps))) / len(opps)
    )
    pooled_cue = (
        sum((all_preds_cue[i] - opps[i].y) ** 2 for i in range(len(opps))) / len(opps)
    )
    pooled_gain = pooled_base - pooled_cue

    return {
        "dates": dates,
        "per_date": per_date,
        "eq_rep": eq_rep,
        "eq_base": eq_base,
        "eq_cue": eq_cue,
        "eq_gain": eq_gain,
        "pooled_base": pooled_base,
        "pooled_cue": pooled_cue,
        "pooled_gain": pooled_gain,
        "preds_base": all_preds_base,
        "preds_cue": all_preds_cue,
    }


def permutation_control(
    opps: list[Opportunity],
    obs_gain: float,
    n_perm: int = 999,
    seed: int = 20261221,
    include_lag: bool = False,
) -> tuple[float, int, int, int]:
    """Shuffle overlap labels within each REC that contains both arms."""
    rng = random.Random(seed)
    rec_groups: dict[str, list[int]] = defaultdict(list)
    for i, o in enumerate(opps):
        rec_groups[o.rec].append(i)

    movable_groups = [
        idxs
        for idxs in rec_groups.values()
        if len(set(opps[i].overlap for i in idxs)) == 2
    ]
    base_ov = [o.overlap for o in opps]
    ge_count = 1  # add-one observed
    perm_gains: list[float] = []
    for _ in range(n_perm):
        perm_ov = base_ov[:]
        for idxs in movable_groups:
            vals = [base_ov[i] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                perm_ov[i] = v
        res = evaluate_lodo(opps, overlap_override=perm_ov, include_lag=include_lag)
        perm_gains.append(res["eq_gain"])
        if res["eq_gain"] >= obs_gain - 1e-15:
            ge_count += 1
    p_val = ge_count / (n_perm + 1)
    mean_perm = sum(perm_gains) / len(perm_gains)
    movable_turns = sum(len(g) for g in movable_groups)
    return p_val, ge_count, len(movable_groups), movable_turns, mean_perm


def print_summary(
    label: str,
    opps: list[Opportunity],
    counts: dict[str, int],
    res: dict,
    run_perm: bool = True,
    include_lag: bool = False,
) -> None:
    print(f"=== {label} ===")
    print("Exclusions:")
    for k, v in counts.items():
        print(f"  {k:20s}: {v}")
    n_ov1 = sum(o.overlap for o in opps)
    n_ov0 = len(opps) - n_ov1
    print(f"Scored: {len(opps)} turns (overlap=1: {n_ov1}, overlap=0: {n_ov0}) across {len(res['dates'])} dates")
    if opps:
        ov1_waits = [o.t_b1_start - o.t_cut for o in opps if o.overlap == 1]
        ov0_waits = [o.t_b1_start - o.t_cut for o in opps if o.overlap == 0]
        ov1_ioi = [o.ioi_next for o in opps if o.overlap == 1]
        ov0_ioi = [o.ioi_next for o in opps if o.overlap == 0]
        if ov1_waits and ov0_waits:
            print(
                f"Median remaining wait (t_B1 - t_cut): overlap=1 {median(ov1_waits):.4f} s vs overlap=0 {median(ov0_waits):.4f} s"
            )
            print(
                f"Median next IOI (t_B1 - t_B0):        overlap=1 {median(ov1_ioi):.4f} s vs overlap=0 {median(ov0_ioi):.4f} s"
            )
    print("Per-date LODO results:")
    print(
        f"  {'Date':10s} {'N':>4s} {'Ov1':>4s} {'Ov0':>4s} {'RepMSE':>9s} {'HistMSE':>9s} {'CueMSE':>9s} {'Gain':>10s} {'Slope':>9s}"
    )
    pos_dates = 0
    slopes = []
    for d in res["dates"]:
        v = res["per_date"][d]
        if v["gain"] > 0:
            pos_dates += 1
        slopes.append(v["slope"])
        print(
            f"  {d:10s} {v['n']:4d} {v['n_ov1']:4d} {v['n_ov0']:4d} "
            f"{v['mse_rep']:9.6f} {v['mse_base']:9.6f} {v['mse_cue']:9.6f} "
            f"{v['gain']:+10.6f} {v['slope']:+9.5f}"
        )
    print(
        f"Equal-date MSE: repeat={res['eq_rep']:.6f}, history={res['eq_base']:.6f}, "
        f"history+overlap={res['eq_cue']:.6f}, gain={res['eq_gain']:+.6f}"
    )
    print(
        f"Pooled MSE:     history={res['pooled_base']:.6f}, "
        f"history+overlap={res['pooled_cue']:.6f}, gain={res['pooled_gain']:+.6f}"
    )
    print(
        f"Positive dates: {pos_dates}/{len(res['dates'])}; "
        f"slope range: [{min(slopes):+.5f}, {max(slopes):+.5f}]"
    )

    # Leave-one-date-out sensitivity (drop each date, refit LODO)
    print("Drop-one-date sensitivity:")
    for drop_d in res["dates"]:
        sub = [o for o in opps if o.date != drop_d]
        sub_res = evaluate_lodo(sub, include_lag=include_lag)
        print(f"  drop {drop_d}: eq_gain={sub_res['eq_gain']:+.6f} (n={len(sub)})")

    if run_perm:
        p_val, ge_cnt, n_grp, n_mov, mean_perm = permutation_control(
            opps, res["eq_gain"], include_lag=include_lag
        )
        print(
            f"Within-REC permutation (999 shuffles): p={p_val:.4f} ({ge_cnt}/1000 >= obs), "
            f"mean_perm_gain={mean_perm:+.6f}, movable={n_mov} turns in {n_grp} RECs"
        )
    print()


def evaluate_transfer(
    dev_opps: list[Opportunity], transfer_opps: list[Opportunity], counts: dict[str, int]
) -> None:
    print("=== Transfer: S19A sw103a (2016-04-12) ===")
    print("Exclusions:")
    for k, v in counts.items():
        print(f"  {k:20s}: {v}")
    n_ov1 = sum(o.overlap for o in transfer_opps)
    n_ov0 = len(transfer_opps) - n_ov1
    print(f"Scored: {len(transfer_opps)} turns (overlap=1: {n_ov1}, overlap=0: {n_ov0})")
    if not transfer_opps:
        print("No eligible transfer turns.\n")
        return

    x_tr_base = [base_features(o) for o in dev_opps]
    x_tr_cue = [x + [float(o.overlap)] for x, o in zip(x_tr_base, dev_opps)]
    y_tr = [o.y for o in dev_opps]

    b_base, m_base, s_base = fit_ridge(x_tr_base, y_tr, lam=1.0)
    b_cue, m_cue, s_cue = fit_ridge(x_tr_cue, y_tr, lam=1.0)

    x_te_base = [base_features(o) for o in transfer_opps]
    x_te_cue = [x + [float(o.overlap)] for x, o in zip(x_te_base, transfer_opps)]
    y_te = [o.y for o in transfer_opps]

    p_base = predict_ridge(x_te_base, b_base, m_base, s_base)
    p_cue = predict_ridge(x_te_cue, b_cue, m_cue, s_cue)
    p_rep = [
        math.log10(max(o.t_b0_start + o.i_prev, o.t_cut + 0.05) - o.t_cut)
        for o in transfer_opps
    ]

    mse_rep = sum((p - y) ** 2 for p, y in zip(p_rep, y_te)) / len(y_te)
    mse_base = sum((p - y) ** 2 for p, y in zip(p_base, y_te)) / len(y_te)
    mse_cue = sum((p - y) ** 2 for p, y in zip(p_cue, y_te)) / len(y_te)
    print(f"Full-dev overlap slope: {b_cue[-1]:+.5f}")
    print(
        f"Transfer MSE: repeat={mse_rep:.6f}, history={mse_base:.6f}, "
        f"history+overlap={mse_cue:.6f}, gain={mse_base - mse_cue:+.6f}\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s01", type=Path, required=True, help="Path to S01 sperm-whale-dialogues.csv")
    parser.add_argument("--s19a", type=Path, required=True, help="Path to S19A dswp-2014-2016-retagged-maor-2025.csv")
    parser.add_argument("--details", action="store_true", help="Print per-turn details for primary run")
    args = parser.parse_args()

    s01_codas = load_s01(args.s01)
    disputed = find_disputed_role1(s01_codas)
    print(f"S01 development codas loaded: {len(s01_codas)} (disputed role-1 rows: {len(disputed)})\n")

    # Primary run
    opps_pri, cnt_pri = extract_opportunities(s01_codas, PRIMARY_TAGS, disputed, post_end_window=0.5)
    res_pri = evaluate_lodo(opps_pri)
    print_summary("PRIMARY: S01 7 development dates (post_end=0.5s, primary tags)", opps_pri, cnt_pri, res_pri)

    # Sensitivity 1: Continuous arrival-lag control
    res_lag = evaluate_lodo(opps_pri, include_lag=True)
    print_summary(
        "SENSITIVITY 1: Continuous arrival-lag control (lag_A in both models)",
        opps_pri,
        cnt_pri,
        res_lag,
        include_lag=True,
    )

    # Sensitivity 2: Broader clean-reply window (1.0s)
    opps_1s, cnt_1s = extract_opportunities(s01_codas, PRIMARY_TAGS, disputed, post_end_window=1.0)
    res_1s = evaluate_lodo(opps_1s)
    print_summary("SENSITIVITY 2: Broader clean-reply window (post_end=1.0s)", opps_1s, cnt_1s, res_1s)

    # Sensitivity 3: Alternate tags per date
    opps_alt, cnt_alt = extract_opportunities(s01_codas, ALTERNATE_TAGS, disputed, post_end_window=0.5)
    res_alt = evaluate_lodo(opps_alt)
    print_summary("SENSITIVITY 3: Alternate tags per date (post_end=0.5s)", opps_alt, cnt_alt, res_alt)

    # Transfer: S19A sw103a
    s19a_codas = load_s19a_103a(args.s19a)
    opps_tr, cnt_tr = extract_opportunities(s19a_codas, ("sw103a",), set(), post_end_window=0.5)
    evaluate_transfer(opps_pri, opps_tr, cnt_tr)

    if args.details:
        print("=== PRIMARY DETAILS (top 15 largest cue-vs-history error diffs) ===")
        diffs = []
        for i, o in enumerate(opps_pri):
            e_base = (res_pri["preds_base"][i] - o.y) ** 2
            e_cue = (res_pri["preds_cue"][i] - o.y) ** 2
            diffs.append((e_base - e_cue, i, o, e_base, e_cue))
        diffs.sort(key=lambda x: abs(x[0]), reverse=True)
        print(
            f"{'Date':10s} {'REC':18s} {'Rows(Bp/B0/A/B1)':22s} {'Ov':>2s} {'Wait(s)':>7s} {'IOI(s)':>7s} {'HistSE':>8s} {'CueSE':>8s} {'Diff':>9s}"
        )
        for diff, i, o, eb, ec in diffs[:15]:
            rows_s = f"{o.b_prev_row}/{o.b0_row}/{o.a_row}/{o.b1_row}"
            print(
                f"{o.date:10s} {o.rec:18s} {rows_s:22s} {o.overlap:2d} "
                f"{o.t_b1_start - o.t_cut:7.3f} {o.ioi_next:7.3f} {eb:8.5f} {ec:8.5f} {diff:+9.5f}"
            )


if __name__ == "__main__":
    main()
