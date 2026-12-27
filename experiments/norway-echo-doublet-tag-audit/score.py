#!/usr/bin/env python3
"""Echo/doublet candidate tag audit (ECHO_4 vs OTHER_24, S101B x S243C).

Implements experiments/norway-echo-doublet-tag-audit/plan.md verbatim.
Never loads R objects; derived summaries only; zero row locators printed.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import os
import re
import struct
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np
import scipy.io

SHA_ZIP1 = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
SHA_ZIP2 = "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476"
SHA_ZIP3 = "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4"
SHA_S2648R = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"

ECHO_4 = ("sw09_153a", "sw16_136a", "sw09_142a", "sw09_160a")
ECHO_4_SET = set(ECHO_4)

SEED = 20261226
N_BOOT = 2000
N_FLIPS = 10000
N_T2513_FLIPS = 999
T2513_FIELDS = ("sfromtot", "ppeak", "sel90", "clipped")

DESIGN_16 = np.column_stack((np.ones(16), np.arange(16, dtype=float)))
DESIGN_17 = np.column_stack((np.ones(17), np.arange(17, dtype=float)))
Q16 = np.eye(16) - DESIGN_16 @ np.linalg.pinv(DESIGN_16)
Q17 = np.eye(17) - DESIGN_17 @ np.linalg.pinv(DESIGN_17)
PARITY_16 = np.tile([1.0, -1.0], 8)
_E17 = np.array([1.0 if i % 2 == 0 else 0.0 for i in range(17)])
_O17 = 1.0 - _E17
MARK_PARITY_H1 = _E17 / _E17.sum() - _O17 / _O17.sum()
MARK_PARITY_H2 = _O17 / _O17.sum() - _E17 / _E17.sum()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pf(val: str | None) -> float | None:
    if val is None or val in ("", "NA", "NaN"):
        return None
    try:
        x = float(val)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def batched_centered_ols_resid(
    y: np.ndarray, X_noint: np.ndarray, cond_limit: float = 1e10
) -> tuple[np.ndarray, int]:
    """Residualize y (N, 16) on [1, X_noint (N, 16, K)] by centering y and X_noint."""
    n = y.shape[0]
    resid = np.empty_like(y)
    n_fallback = 0
    chunk = 8192
    for i0 in range(0, n, chunk):
        i1 = min(i0 + chunk, n)
        yc = y[i0:i1] - y[i0:i1].mean(axis=1, keepdims=True)
        Xc = X_noint[i0:i1] - X_noint[i0:i1].mean(axis=1, keepdims=True)
        XtX = np.einsum("bik,bil->bkl", Xc, Xc)
        Xty = np.einsum("bik,bi->bk", Xc, yc)
        conds = np.linalg.cond(XtX)
        good = np.isfinite(conds) & (conds < cond_limit)
        if good.any():
            beta = np.linalg.solve(XtX[good], Xty[good, :, None])[..., 0]
            gi = np.flatnonzero(good)
            resid[i0 + gi] = yc[good] - np.einsum("bik,bk->bi", Xc[good], beta)
        if (~good).any():
            bi_arr = np.flatnonzero(~good)
            n_fallback += int(len(bi_arr))
            for bi in bi_arr:
                b, *_ = np.linalg.lstsq(Xc[bi], yc[bi], rcond=None)
                resid[i0 + bi] = yc[bi] - Xc[bi] @ b
    return resid, n_fallback


def analyze_t2513_windows(
    gaps: np.ndarray, ppeak: np.ndarray, sel90: np.ndarray
) -> dict[str, np.ndarray | int]:
    """Compute window-level T-2513 scores, mark parity, opener-closer asymmetry, and delay errors."""
    n = len(gaps)
    logs = np.log(gaps)
    y1, y2 = logs[:, :16], logs[:, 17:33]
    p1, p2 = ppeak[:, :17], ppeak[:, 17:34]
    s1, s2 = sel90[:, :17], sel90[:, 17:34]
    d1, d2 = s1 - p1, s2 - p2

    def gap_scores(r1: np.ndarray, r2: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        dg1 = (r1 @ PARITY_16) / 8.0
        dg2 = -(r2 @ PARITY_16) / 8.0
        sg1 = np.where(np.abs(dg1) <= 0.005, 0, np.sign(dg1)).astype(np.int8)
        sg2 = np.where(np.abs(dg2) <= 0.005, 0, np.sign(dg2)).astype(np.int8)
        return sg1 * sg2, dg1, dg2, sg1, sg2

    sc_raw, dg1, dg2, sg1, sg2 = gap_scores(y1 @ Q16, y2 @ Q16)

    k_col = np.broadcast_to(np.arange(16, dtype=float)[None, :, None], (n, 16, 1))
    Xp1 = np.concatenate([k_col, p1[:, :16, None], p1[:, 1:17, None]], axis=2)
    Xp2 = np.concatenate([k_col, p2[:, :16, None], p2[:, 1:17, None]], axis=2)
    r1p, fb1p = batched_centered_ols_resid(y1, Xp1)
    r2p, fb2p = batched_centered_ols_resid(y2, Xp2)
    sc_rp, *_ = gap_scores(r1p, r2p)

    Xb1 = np.concatenate([Xp1, s1[:, :16, None], s1[:, 1:17, None]], axis=2)
    Xb2 = np.concatenate([Xp2, s2[:, :16, None], s2[:, 1:17, None]], axis=2)
    r1b, fb1b = batched_centered_ols_resid(y1, Xb1)
    r2b, fb2b = batched_centered_ols_resid(y2, Xb2)
    sc_rb, *_ = gap_scores(r1b, r2b)

    def mark_parity(m1: np.ndarray, m2: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        dm1 = (m1 @ Q17) @ MARK_PARITY_H1
        dm2 = (m2 @ Q17) @ MARK_PARITY_H2
        sm1 = np.where(np.abs(dm1) <= 0.05, 0, np.sign(dm1)).astype(np.int8)
        sm2 = np.where(np.abs(dm2) <= 0.05, 0, np.sign(dm2)).astype(np.int8)
        return sm1 * sm2, dm1, dm2

    sc_mp, dp1, dp2 = mark_parity(p1, p2)
    sc_ms, ds1, ds2 = mark_parity(s1, s2)
    sc_md, dd1, dd2 = mark_parity(d1, d2)

    # Test 1C: Opener-vs-closer peak & duration asymmetry inside each half where |d_gap| > 0.005
    # Half 1: dg1 < 0 -> even gaps (0,2..14) shorter -> opener p1[0:16:2], closer p1[1:17:2]
    #         dg1 > 0 -> odd gaps  (1,3..15) shorter -> opener p1[1:16:2], closer p1[2:17:2]
    # Half 2: dg2 < 0 -> orig even (local odd 1,3..15) shorter -> opener p2[1:16:2], closer p2[2:17:2]
    #         dg2 > 0 -> orig odd  (local even 0,2..14) shorter -> opener p2[0:16:2], closer p2[1:17:2]
    def oc_diff(m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        even_oc = (m[:, 0:16:2] - m[:, 1:17:2]).mean(axis=1)
        odd_oc = (m[:, 1:16:2] - m[:, 2:17:2]).mean(axis=1)
        return even_oc, odd_oc

    ep1, op1 = oc_diff(p1)
    ep2, op2 = oc_diff(p2)
    ed1, od1 = oc_diff(d1)
    ed2, od2 = oc_diff(d2)

    dp_open1 = np.where(sg1 < 0, ep1, np.where(sg1 > 0, op1, np.nan))
    dp_open2 = np.where(sg2 < 0, op2, np.where(sg2 > 0, ep2, np.nan))
    dd_open1 = np.where(sg1 < 0, ed1, np.where(sg1 > 0, od1, np.nan))
    dd_open2 = np.where(sg2 < 0, od2, np.where(sg2 > 0, ed2, np.nan))

    # Test 1B: Fixed-delay vs proportional paired-period errors
    g1, g2 = gaps[:, :16], gaps[:, 17:33]
    pair1 = g1.reshape(n, 8, 2).sum(axis=2)
    pair2 = g2.reshape(n, 8, 2).sum(axis=2)
    med_p1 = np.median(pair1, axis=1)
    med_p2 = np.median(pair2, axis=1)
    period_shift = np.maximum(med_p1, med_p2) / np.minimum(med_p1, med_p2) >= 1.15

    # Short-gap medians for sp=0 and sp=1 in each half
    d1_e, d1_o = np.median(g1[:, 0::2], axis=1), np.median(g1[:, 1::2], axis=1)
    d2_e, d2_o = np.median(g2[:, 0::2], axis=1), np.median(g2[:, 1::2], axis=1)

    def delay_errs(sp1_is_odd: np.ndarray, valid: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        da = np.where(sp1_is_odd, d1_o, d1_e)
        db = np.where(sp1_is_odd, d2_e, d2_o)
        ldr = np.log(db / da)
        ef = np.where(valid, np.abs(ldr), np.nan)
        ep = np.where(valid, np.abs(ldr - np.log(med_p2 / med_p1)), np.nan)
        return ef, ep, ep - ef  # positive => fixed-delay echo wins

    valid_gap = (sg1 * sg2 == 1) & period_shift
    ef_gap, ep_gap, dfp_gap = delay_errs(sg1 > 0, valid_gap)

    # Amplitude-selected (louder mark opens the short gap)
    valid_amp = (np.abs(dp1) > 0.25) & (np.abs(dp2) > 0.25) & (np.sign(dp1) == np.sign(dp2)) & period_shift
    ef_amp, ep_amp, dfp_amp = delay_errs(dp1 < 0.0, valid_amp)

    return {
        "sc_raw": sc_raw.astype(float),
        "sc_resid_ppeak": sc_rp.astype(float),
        "sc_resid_both": sc_rb.astype(float),
        "sc_mark_ppeak": sc_mp.astype(float),
        "sc_mark_sel90": sc_ms.astype(float),
        "sc_mark_dur": sc_md.astype(float),
        "dg1": dg1, "dg2": dg2,
        "dp1": dp1, "dp2": dp2,
        "ds1": ds1, "ds2": ds2,
        "dd1": dd1, "dd2": dd2,
        "dp_open1": dp_open1, "dp_open2": dp_open2,
        "dd_open1": dd_open1, "dd_open2": dd_open2,
        "ef_gap": ef_gap, "ep_gap": ep_gap, "dfp_gap": dfp_gap,
        "ef_amp": ef_amp, "ep_amp": ep_amp, "dfp_amp": dfp_amp,
        "n_fallback_ppeak": fb1p + fb2p,
        "n_fallback_both": fb1b + fb2b,
    }


def aggregate_t2513(
    win_vals: np.ndarray, tags: np.ndarray, run_ids: np.ndarray,
    mask: np.ndarray | None = None, rng_seed: int = SEED,
) -> dict:
    if mask is not None:
        win_vals, tags, run_ids = win_vals[mask], tags[mask], run_ids[mask]
    ok = np.isfinite(win_vals)
    win_vals, tags, run_ids = win_vals[ok], tags[ok], run_ids[ok]
    if len(win_vals) == 0:
        return {"n_windows": 0, "n_days": 0, "n_runs": 0}
    run_vals: dict[tuple[str, int], list[float]] = defaultdict(list)
    for v, tg, rid in zip(win_vals, tags, run_ids):
        run_vals[(str(tg), int(rid))].append(float(v))
    by_day: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for k in sorted(run_vals):
        by_day[k[0][:8]].append(k)
    days = [d for d, ks in sorted(by_day.items()) if len(ks) >= 10 and sum(len(run_vals[k]) for k in ks) >= 20]
    if not days:
        # Still report raw day stats if small group (e.g., delay-error subset in ECHO_4)
        days = sorted(by_day.keys())
        floor_met = False
    else:
        floor_met = True
    daily, weighted_runs = [], []
    for d in days:
        ks = by_day[d]
        d_tags = {k[0] for k in ks}
        pt = {tg: sum(1 for k in ks if k[0] == tg) for tg in d_tags}
        agg = 0.0
        for k in ks:
            arr = np.asarray(run_vals[k], float)
            w = 1.0 / (len(d_tags) * pt[k[0]])
            c = float(arr.mean()) * w
            weighted_runs.append(c / len(days))
            agg += c
        daily.append(agg)
    daily_arr = np.asarray(daily, float)
    w_arr = np.asarray(weighted_runs, float)
    obs = float(daily_arr.mean())
    rng = np.random.default_rng(rng_seed)
    boot = rng.choice(daily_arr, size=(N_BOOT, len(daily_arr)), replace=True).mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    rng_f = np.random.default_rng(rng_seed)
    flips = rng_f.choice((-1.0, 1.0), size=(N_T2513_FLIPS, len(w_arr))) @ w_arr
    p_up = float((1 + np.count_nonzero(flips >= obs - 1e-12)) / (N_T2513_FLIPS + 1))
    p_2s = float((1 + np.count_nonzero(np.abs(flips) >= abs(obs) - 1e-12)) / (N_T2513_FLIPS + 1))
    lodo = [float(np.delete(daily_arr, i).mean()) for i in range(len(daily_arr))] if len(daily_arr) > 1 else [obs]
    years = sorted({d[:4] for d in days})
    loyo = [float(daily_arr[[not d.startswith(y) for d in days]].mean()) for y in years] if len(years) > 1 else [obs]
    return {
        "floor_met": floor_met,
        "n_windows": int(sum(len(run_vals[k]) for d in days for k in by_day[d])),
        "n_runs": int(sum(len(by_day[d]) for d in days)),
        "n_days": len(days),
        "n_years": len(years),
        "mean": obs,
        "ci95": [float(lo), float(hi)],
        "p_flip_upper": p_up,
        "p_flip_2s": p_2s,
        "days_pos": int(np.sum(daily_arr > 0.0)),
        "days_neg": int(np.sum(daily_arr < 0.0)),
        "lodo_range": [min(lodo), max(lodo)],
        "loyo_range": [min(loyo), max(loyo)],
    }


def pearson_r(a: np.ndarray, b: np.ndarray) -> float:
    if len(a) < 3:
        return math.nan
    ac, bc = a - a.mean(), b - b.mean()
    den = math.sqrt(float(ac @ ac) * float(bc @ bc))
    return float((ac @ bc) / den) if den > 1e-18 else math.nan


def finite_mean(x: np.ndarray) -> float:
    m = np.isfinite(x)
    return float(x[m].mean()) if m.any() else math.nan


def run_part1(zips_dir: Path) -> tuple[dict, dict[str, dict]]:
    paths = (zips_dir / "data_sheet_2.zip", zips_dir / "data_sheet_3.zip")
    gaps_l, peak_l, sel_l, tag_l, run_l = [], [], [], [], []
    for zp in paths:
        with ZipFile(zp) as zf:
            for name in sorted(zf.namelist()):
                m = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)
                if not m:
                    continue
                tag = m[1]
                mat = scipy.io.loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=T2513_FIELDS)
                ts, pp, s9, ck = (np.asarray(mat[f], float if f != "clipped" else np.int64) for f in T2513_FIELDS)
                gaps = np.diff(ts)
                cuts = np.r_[0, np.flatnonzero((gaps <= 0.0) | (gaps > 0.200)) + 1, len(ts)]
                good = (ck == 0) & np.isfinite(pp) & np.isfinite(s9)
                for st_i, en_i in zip(cuts[:-1], cuts[1:]):
                    if en_i - st_i < 73 or ts[en_i - 1] - ts[st_i] < 3.0:
                        continue
                    fi, ei = np.searchsorted(ts[st_i:en_i], [ts[st_i] + 0.500, ts[en_i - 1] - 0.500]) + st_i
                    for w0 in range(fi, ei - 33, 34):
                        if not good[w0 : w0 + 34].all():
                            continue
                        lg = gaps[w0 : w0 + 33]
                        if not np.all((lg >= 0.012) & (lg <= 0.100)):
                            continue
                        gaps_l.append(lg)
                        peak_l.append(pp[w0 : w0 + 34])
                        sel_l.append(s9[w0 : w0 + 34])
                        tag_l.append(tag)
                        run_l.append(int(st_i))

    gaps_a = np.asarray(gaps_l, float)
    peak_a = np.asarray(peak_l, float)
    sel_a = np.asarray(sel_l, float)
    tags_a = np.asarray(tag_l)
    runs_a = np.asarray(run_l, np.int64)

    sc = analyze_t2513_windows(gaps_a, peak_a, sel_a)
    diff_b = sc["sc_resid_both"] - sc["sc_raw"]

    # Per-tag diagnostics (for threshold groups + reporting)
    per_tag: dict[str, dict] = {}
    all_tags = sorted(set(tag_l))
    for tg in all_tags:
        tm = tags_a == tg
        dg = np.r_[sc["dg1"][tm], sc["dg2"][tm]]
        dp = np.r_[sc["dp1"][tm], sc["dp2"][tm]]
        ds = np.r_[sc["ds1"][tm], sc["ds2"][tm]]
        dd = np.r_[sc["dd1"][tm], sc["dd2"][tm]]
        dpo = np.r_[sc["dp_open1"][tm], sc["dp_open2"][tm]]
        ddo = np.r_[sc["dd_open1"][tm], sc["dd_open2"][tm]]
        per_tag[tg] = {
            "n_win": int(tm.sum()),
            "is_echo4": tg in ECHO_4_SET,
            "r_gap_p": pearson_r(dg, dp),
            "r_gap_s": pearson_r(dg, ds),
            "r_gap_d": pearson_r(dg, dd),
            "sd_dg": float(dg.std()),
            "sd_dp": float(dp.std()),
            "dp_open_mean": finite_mean(dpo),
            "dd_open_mean": finite_mean(ddo),
            "n_dp_open": int(np.isfinite(dpo).sum()),
            "n_gap_delay": int(np.isfinite(sc["dfp_gap"][tm]).sum()),
            "ef_gap": finite_mean(sc["ef_gap"][tm]),
            "ep_gap": finite_mean(sc["ep_gap"][tm]),
            "dfp_gap": finite_mean(sc["dfp_gap"][tm]),
            "n_amp_delay": int(np.isfinite(sc["dfp_amp"][tm]).sum()),
            "ef_amp": finite_mean(sc["ef_amp"][tm]),
            "ep_amp": finite_mean(sc["ep_amp"][tm]),
            "dfp_amp": finite_mean(sc["dfp_amp"][tm]),
            "score_raw": float(sc["sc_raw"][tm].mean()),
            "score_resid_both": float(sc["sc_resid_both"][tm].mean()),
        }

    all_neg_r = {t for t, v in per_tag.items() if math.isfinite(v["r_gap_p"]) and v["r_gap_p"] <= -0.20}
    pos_r = {t for t, v in per_tag.items() if math.isfinite(v["r_gap_p"]) and v["r_gap_p"] > 0.0}
    groups = {
        "ALL_28": set(all_tags),
        "ECHO_4": ECHO_4_SET,
        "OTHER_24": set(all_tags) - ECHO_4_SET,
        "ALL_NEG_R": all_neg_r,
        "POS_R": pos_r,
    }

    group_out = {}
    for gname, gset in groups.items():
        gm = np.isin(tags_a, sorted(gset))
        dg = np.r_[sc["dg1"][gm], sc["dg2"][gm]]
        dp = np.r_[sc["dp1"][gm], sc["dp2"][gm]]
        ds = np.r_[sc["ds1"][gm], sc["ds2"][gm]]
        dd = np.r_[sc["dd1"][gm], sc["dd2"][gm]]
        dpo = np.r_[sc["dp_open1"][gm], sc["dp_open2"][gm]]
        ddo = np.r_[sc["dd_open1"][gm], sc["dd_open2"][gm]]
        tg_sub = [per_tag[t] for t in sorted(gset)]
        dp_vals = [v["dp_open_mean"] for v in tg_sub if math.isfinite(v["dp_open_mean"])]
        dd_vals = [v["dd_open_mean"] for v in tg_sub if math.isfinite(v["dd_open_mean"])]
        dfp_g_vals = [v["dfp_gap"] for v in tg_sub if math.isfinite(v["dfp_gap"])]
        dfp_a_vals = [v["dfp_amp"] for v in tg_sub if math.isfinite(v["dfp_amp"])]

        group_out[gname] = {
            "n_tags": len(gset),
            "tags": sorted(gset),
            "score_raw": aggregate_t2513(sc["sc_raw"], tags_a, runs_a, gm),
            "score_resid_ppeak": aggregate_t2513(sc["sc_resid_ppeak"], tags_a, runs_a, gm),
            "score_resid_both": aggregate_t2513(sc["sc_resid_both"], tags_a, runs_a, gm),
            "delta_both": aggregate_t2513(diff_b, tags_a, runs_a, gm),
            "mark_ppeak": aggregate_t2513(sc["sc_mark_ppeak"], tags_a, runs_a, gm),
            "mark_sel90": aggregate_t2513(sc["sc_mark_sel90"], tags_a, runs_a, gm),
            "mark_dur": aggregate_t2513(sc["sc_mark_dur"], tags_a, runs_a, gm),
            "delay_gap": {
                "agg_ef": aggregate_t2513(sc["ef_gap"], tags_a, runs_a, gm),
                "agg_ep": aggregate_t2513(sc["ep_gap"], tags_a, runs_a, gm),
                "agg_dfp": aggregate_t2513(sc["dfp_gap"], tags_a, runs_a, gm),
                "tag_mean_dfp": float(np.mean(dfp_g_vals)) if dfp_g_vals else math.nan,
                "tags_fixed_win": int(sum(1 for x in dfp_g_vals if x > 0)),
                "tags_prop_win": int(sum(1 for x in dfp_g_vals if x < 0)),
            },
            "delay_amp": {
                "agg_ef": aggregate_t2513(sc["ef_amp"], tags_a, runs_a, gm),
                "agg_ep": aggregate_t2513(sc["ep_amp"], tags_a, runs_a, gm),
                "agg_dfp": aggregate_t2513(sc["dfp_amp"], tags_a, runs_a, gm),
                "tag_mean_dfp": float(np.mean(dfp_a_vals)) if dfp_a_vals else math.nan,
                "tags_fixed_win": int(sum(1 for x in dfp_a_vals if x > 0)),
                "tags_prop_win": int(sum(1 for x in dfp_a_vals if x < 0)),
            },
            "corr_pooled": {
                "r_gap_p": pearson_r(dg, dp),
                "r_gap_s": pearson_r(dg, ds),
                "r_gap_d": pearson_r(dg, dd),
            },
            "opener_closer": {
                "dp_open_pooled": finite_mean(dpo),
                "dd_open_pooled": finite_mean(ddo),
                "dp_open_tag_mean": float(np.mean(dp_vals)) if dp_vals else math.nan,
                "dd_open_tag_mean": float(np.mean(dd_vals)) if dd_vals else math.nan,
                "dp_open_tags_pos": int(sum(1 for x in dp_vals if x > 0)),
                "dp_open_tags_neg": int(sum(1 for x in dp_vals if x < 0)),
                "n_halfwin_valid": int(np.isfinite(dpo).sum()),
            },
        }

    return {
        "n_windows_total": int(len(gaps_a)),
        "n_fallback_ppeak": int(sc["n_fallback_ppeak"]),
        "n_fallback_both": int(sc["n_fallback_both"]),
        "groups": group_out,
    }, per_tag


# ---------------------------------------------------------------------------
# Part 2: Iteration 50 (span_2) and Iteration 51 (dur_proxy) split by ECHO_4
# ---------------------------------------------------------------------------

def precompute_rate(cl: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    if len(cl) < 10:
        return None
    keep = np.r_[True, np.diff(cl) > 0.0]
    ck = cl[keep]
    if len(ck) < 10:
        return None
    ici = np.diff(ck)
    n = len(ici)
    med = np.empty(n, float)
    med[0] = float(np.median(ici[:3]))
    med[1] = float(np.median(ici[:4]))
    med[2 : n - 2] = np.sort(np.lib.stride_tricks.sliding_window_view(ici, 5), axis=1)[:, 2]
    med[n - 2] = float(np.median(ici[n - 4 :]))
    med[n - 1] = float(np.median(ici[n - 3 :]))
    return keep, 1.0 / med, 0.5 * (ck[:-1] + ck[1:])


def demeaned_solve_multi(Y: np.ndarray, X: np.ndarray) -> np.ndarray | None:
    Xc = X - X.mean(axis=0)
    Yc = Y - Y.mean(axis=0)
    xtx = Xc.T @ Xc
    cond = float(np.linalg.cond(xtx))
    if not math.isfinite(cond) or cond >= 1e8:
        return None
    B = np.linalg.solve(xtx, Xc.T @ Yc)
    return B if np.all(np.isfinite(B)) else None


def analyze_plateau_buzz(
    cl: np.ndarray, pp: np.ndarray, s90: np.ndarray, ck: np.ndarray, ps: float, pe: float,
) -> dict | None:
    m = len(cl)
    if m < 10:
        return None
    t_i = cl[2 : m - 2]
    im2, ipr, inx, ip2 = cl[1:m-3] - cl[0:m-4], cl[2:m-2] - cl[1:m-3], cl[3:m-1] - cl[2:m-2], cl[4:m] - cl[3:m-1]
    pm1, pi, pp1 = pp[1:m-3], pp[2:m-2], pp[3:m-1]
    sm1, si, sp1 = s90[1:m-3], s90[2:m-2], s90[3:m-1]
    km1, ki, kp1 = ck[1:m-3], ck[2:m-2], ck[3:m-1]

    mask = (
        (t_i >= ps) & (t_i <= pe)
        & (im2 >= 0.005) & (im2 <= 0.15)
        & (ipr >= 0.005) & (ipr <= 0.15)
        & (inx >= 0.005) & (inx <= 0.15)
        & (ip2 >= 0.005) & (ip2 <= 0.15)
        & (km1 == 0) & (ki == 0) & (kp1 == 0)
        & np.isfinite(pm1) & np.isfinite(pi) & np.isfinite(pp1)
        & np.isfinite(sm1) & np.isfinite(si) & np.isfinite(sp1)
        & (np.abs(np.log10(ipr / im2)) <= 0.25)
        & (np.abs(np.log10(inx / ipr)) <= 0.25)
        & (np.abs(np.log10(ip2 / inx)) <= 0.25)
    )
    nq = int(mask.sum())
    if nq < 30:
        return None
    im2, ipr, inx, ip2 = im2[mask], ipr[mask], inx[mask], ip2[mask]
    pm1, pi, pp1 = pm1[mask], pi[mask], pp1[mask]
    di = si[mask] - pi

    # Iter 50: span_2 decomposition
    X50 = np.column_stack([pi, pm1, pp1, 1000.0 * im2, 1000.0 * ip2])
    Y50 = 10000.0 * np.column_stack([ipr, inx, ipr + inx])
    B50 = demeaned_solve_multi(Y50, X50)
    # Iter 51: dur_proxy regression
    X51 = np.column_stack([np.log10(ipr), np.log10(inx), pi, pm1, pp1, np.log10(im2), np.log10(ip2)])
    B51 = demeaned_solve_multi(di[:, None], X51)
    if B50 is None or B51 is None:
        return None

    sa, sb = float(np.std(ipr)), float(np.std(inx))
    ac1 = float(((ipr - ipr.mean()) @ (inx - inx.mean())) / (len(ipr) * sa * sb)) if sa > 1e-12 and sb > 1e-12 else math.nan
    gp, gn, gs = float(B50[0, 0]), float(B50[0, 1]), float(B50[0, 2])
    ap, an, app = float(B51[0, 0]), float(B51[1, 0]), float(B51[2, 0])
    return {
        "n_quintuples": nq,
        "g_prev": gp, "g_next": gn, "g_sum": gs, "tw_est": 0.5 * (gn - gp),
        "ici_ac1": ac1,
        "a_prev": ap, "a_next": an, "a_asym": an - ap, "a_ppeak": app,
    }


def load_first_son(s2648r_path: Path) -> dict[str, float]:
    if sha256_file(s2648r_path) != SHA_S2648R:
        raise ValueError(f"SHA-256 mismatch for {s2648r_path.name}")
    base = 527381899
    with gzip.open(s2648r_path) as s:
        s.seek(base)
        blob = s.read(534988661 - base + 1024)
    assert struct.unpack_from(">II", blob) == (0x313, 17)
    n_ev = 53567

    def rstr(pos: int, cnt: int) -> list[str]:
        out = []
        for _ in range(cnt):
            flag, sz = struct.unpack_from(">Ii", blob, pos)
            assert (flag & 255) == 9 and -1 <= sz < 65536
            pos += 8
            out.append((blob[pos : pos + sz] if sz >= 0 else b"").decode("utf-8", "replace"))
            pos += max(sz, 0)
        return out

    lv = blob.index(struct.pack(">II", 16, 44), 16 + 4 * n_ev, 527596981 - base)
    atags = rstr(lv + 8, 44)
    aids = np.frombuffer(blob, ">i4", count=n_ev, offset=527381907 - base + 8)
    at = np.frombuffer(blob, ">f8", count=n_ev, offset=527596981 - base + 8)
    alb = rstr(528882689 - base + 8, n_ev)
    fs = {tg: math.inf for tg in atags}
    for idx, tv, lb in zip(aids, at, alb):
        if lb == "SON" and math.isfinite(float(tv)):
            tg = atags[int(idx) - 1]
            if float(tv) < fs[tg]:
                fs[tg] = float(tv)
    return fs


def sign_flip_p(vals: np.ndarray, rng: np.random.Generator) -> float:
    n = len(vals)
    if n == 0:
        return math.nan
    obs = abs(float(np.mean(vals)))
    if n <= 16:
        idx = np.arange(1 << n, dtype=np.uint32)[:, None]
        signs = np.where((idx >> np.arange(n, dtype=np.uint32)) & 1, 1.0, -1.0)
        return float(np.mean(np.abs(signs @ vals) / n >= obs - 1e-15))
    signs = rng.choice((-1.0, 1.0), size=(N_FLIPS, n))
    return float((np.sum(np.abs(signs @ vals) / n >= obs - 1e-15) + 1) / (N_FLIPS + 1))


def summarize_rows(rows: list[dict], cols: tuple[str, ...], rng: np.random.Generator) -> tuple[dict, dict[str, dict[str, float]]]:
    out = {}
    tmeans_by_col: dict[str, dict[str, float]] = {}
    for col in cols:
        by_t: dict[str, list[float]] = defaultdict(list)
        for r in rows:
            v = r.get(col)
            if v is not None and math.isfinite(float(v)):
                by_t[r["tag"]].append(float(v))
        tkeys = sorted(by_t)
        tm = {k: float(np.mean(by_t[k])) for k in tkeys}
        tmeans_by_col[col] = tm
        if not tm:
            out[col] = {"n_tags": 0, "n_dates": 0, "n_buzzes": 0}
            continue
        vals = np.array([tm[k] for k in tkeys], float)
        boot = rng.choice(vals, size=(N_BOOT, len(vals)), replace=True).mean(axis=1)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        by_d: dict[str, list[float]] = defaultdict(list)
        for k, mv in tm.items():
            by_d[k[:8]].append(mv)
        dvals = np.array([float(np.mean(by_d[d])) for d in sorted(by_d)], float)
        out[col] = {
            "n_tags": int(len(vals)),
            "n_dates": int(len(dvals)),
            "n_buzzes": int(sum(len(by_t[k]) for k in tkeys)),
            "mean": float(vals.mean()),
            "median": float(np.median(vals)),
            "pos": int(np.sum(vals > 0.0)),
            "neg": int(np.sum(vals < 0.0)),
            "ci95": [float(lo), float(hi)],
            "p_tag": sign_flip_p(vals, rng),
            "date_mean": float(dvals.mean()),
            "p_date": sign_flip_p(dvals, rng),
        }
    if "g_sum" in out and "g_next" in out and out["g_next"].get("n_tags", 0) > 0 and out["g_next"]["mean"] != 0.0:
        out["frac_real"] = float(out["g_sum"]["mean"] / out["g_next"]["mean"])
    return out, tmeans_by_col


def perm_diff_test(tm: dict[str, float], rng: np.random.Generator) -> dict:
    keys = sorted(tm)
    vals = np.array([tm[k] for k in keys], float)
    is_e = np.array([k in ECHO_4_SET for k in keys], bool)
    n_e = int(is_e.sum())
    if n_e == 0 or n_e == len(vals):
        return {"diff": math.nan, "p_perm_2s": math.nan}
    obs = float(vals[is_e].mean() - vals[~is_e].mean())
    cnt = 0
    for _ in range(N_FLIPS):
        perm = rng.permutation(len(vals))
        d = float(vals[perm[:n_e]].mean() - vals[perm[n_e:]].mean())
        if abs(d) >= abs(obs) - 1e-12:
            cnt += 1
    return {
        "echo4_mean": float(vals[is_e].mean()),
        "other24_mean": float(vals[~is_e].mean()),
        "diff": obs,
        "p_perm_2s": float((cnt + 1) / (N_FLIPS + 1)),
    }


def run_part2(zips_dir: Path, s2648r_path: Path) -> dict:
    unpacked = zips_dir / "unpacked"
    first_son = load_first_son(s2648r_path)
    btab = defaultdict(list)
    with (unpacked / "IsojunnoMiller_2018_btab.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("ind") and r["ind"] != "NA":
                btab[r["ind"]].append(r)

    rows = []
    for tg in sorted(btab):
        mp = unpacked / f"C_table_{tg}.mat"
        if not mp.exists():
            continue
        mat = scipy.io.loadmat(str(mp), simplify_cells=True)
        st = np.asarray(mat["sfromtot"], float).ravel()
        pp = np.asarray(mat["ppeak"], float).ravel()
        s9 = np.asarray(mat["sel90"], float).ravel()
        ck = np.asarray(mat["clipped"], np.int64).ravel()
        ok = np.isfinite(st)
        st, pp, s9, ck = st[ok], pp[ok], s9[ok], ck[ok]
        idx = np.argsort(st, kind="stable")
        st, pp, s9, ck = st[idx], pp[idx], s9[idx], ck[idx]
        fs = first_son.get(tg, math.inf)
        for r in btab[tg]:
            t0, dur = pf(r.get("sfromtot")), pf(r.get("duration"))
            if t0 is None or dur is None or dur <= 0.0:
                continue
            t1 = t0 + dur + 0.01
            i0, i1 = np.searchsorted(st, [t0, t1])
            c_sub, p_sub, s_sub, k_sub = st[i0:i1], pp[i0:i1], s9[i0:i1], ck[i0:i1]
            pc = precompute_rate(c_sub)
            if pc is None:
                continue
            kp, rate_p, tmid_p = pc
            hi = np.flatnonzero(rate_p >= 0.75 * np.percentile(rate_p, 90))
            if len(hi) == 0:
                continue
            res = analyze_plateau_buzz(c_sub[kp], p_sub[kp], s_sub[kp], k_sub[kp], float(tmid_p[hi[0]]), float(tmid_p[hi[-1]]))
            if res is not None:
                rows.append({"tag": tg, "is_echo4": tg in ECHO_4_SET, "pre_son": t1 < fs, "filt1": r.get("filtBool1") == "TRUE", **res})

    rng = np.random.default_rng(SEED)
    cols = ("g_prev", "g_next", "g_sum", "tw_est", "ici_ac1", "a_prev", "a_next", "a_asym", "a_ppeak")
    all_sum, all_tm = summarize_rows(rows, cols, rng)
    e4_sum, _ = summarize_rows([r for r in rows if r["is_echo4"]], cols, rng)
    o24_sum, _ = summarize_rows([r for r in rows if not r["is_echo4"]], cols, rng)
    perm_tests = {c: perm_diff_test(all_tm[c], rng) for c in cols}

    g1_e4, _ = summarize_rows([r for r in rows if r["pre_son"] and r["is_echo4"]], ("g_sum", "tw_est", "a_asym"), rng)
    g1_o24, _ = summarize_rows([r for r in rows if r["pre_son"] and not r["is_echo4"]], ("g_sum", "tw_est", "a_asym"), rng)
    g2_e4, _ = summarize_rows([r for r in rows if r["filt1"] and r["is_echo4"]], ("g_sum", "tw_est", "a_asym"), rng)
    g2_o24, _ = summarize_rows([r for r in rows if r["filt1"] and not r["is_echo4"]], ("g_sum", "tw_est", "a_asym"), rng)

    return {
        "n_buzzes_total": len(rows),
        "n_quintuples_total": int(sum(r["n_quintuples"] for r in rows)),
        "ALL_28": all_sum,
        "ECHO_4": e4_sum,
        "OTHER_24": o24_sum,
        "perm_echo4_minus_other24": perm_tests,
        "g1_preson": {"ECHO_4": g1_e4, "OTHER_24": g1_o24},
        "g2_filt1": {"ECHO_4": g2_e4, "OTHER_24": g2_o24},
    }


def compute_verdicts(p1: dict, p2: dict) -> tuple[str, str]:
    e4 = p1["groups"]["ECHO_4"]
    o24 = p1["groups"]["OTHER_24"]
    oc = e4["opener_closer"]
    dg = e4["delay_gap"]
    if oc["dp_open_tags_pos"] == 4 and dg["tags_fixed_win"] >= 3:
        v_e4 = "ECHO_CONFIRMED_IN_ECHO4"
    elif oc["dp_open_tags_pos"] == 4 and dg["tags_prop_win"] >= 3:
        v_e4 = "PROPORTIONAL_OPPOSITE_PHASE_IN_ECHO4"
    else:
        v_e4 = "MIXED_ECHO4_MECHANISM"

    sr = o24["score_raw"]
    o24_p2 = p2["OTHER_24"]
    tw_ok = o24_p2["tw_est"]["mean"] > 0 and o24_p2["tw_est"]["p_tag"] <= 0.01 and o24_p2["tw_est"]["p_date"] <= 0.05
    gs_ok = o24_p2["g_sum"]["mean"] > 0 and o24_p2["g_sum"]["p_tag"] <= 0.01 and o24_p2["g_sum"]["p_date"] <= 0.05
    sr_ok = sr["mean"] > 0 and sr["p_flip_upper"] <= 0.01 and sr["ci95"][0] > 0
    sr_gone = sr["mean"] <= 0.010 or sr["ci95"][0] <= 0 or sr["p_flip_upper"] > 0.05

    if sr_ok and tw_ok and gs_ok:
        v_o24 = "BOTH_SURVIVE_IN_OTHER24"
    elif tw_ok and gs_ok and sr_gone:
        v_o24 = "TIMEWALK_SURVIVES_T2513_COLLAPSES"
    elif tw_ok and gs_ok:
        v_o24 = "T2513_ATTENUATED_TIMEWALK_INTACT"
    else:
        v_o24 = "MIXED_OR_COLLAPSED"
    return v_e4, v_o24


def run_all(zips_dir: Path, s2648r_path: Path) -> dict:
    assert sha256_file(zips_dir / "Data_Sheet_1.ZIP") == SHA_ZIP1
    assert sha256_file(zips_dir / "data_sheet_2.zip") == SHA_ZIP2
    assert sha256_file(zips_dir / "data_sheet_3.zip") == SHA_ZIP3
    p1, per_tag = run_part1(zips_dir)
    p2 = run_part2(zips_dir, s2648r_path)
    v_e4, v_o24 = compute_verdicts(p1, p2)
    return {
        "verdict_echo4_mechanism": v_e4,
        "verdict_other24_survival": v_o24,
        "checksums": {
            "Data_Sheet_1.ZIP": SHA_ZIP1,
            "data_sheet_2.zip": SHA_ZIP2,
            "data_sheet_3.zip": SHA_ZIP3,
            "experiment_clean.RData": SHA_S2648R,
        },
        "part1_t2513_groups": p1,
        "part1_per_tag": per_tag,
        "part2_plateau_groups": p2,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s243c-dir", required=True, type=Path)
    ap.add_argument("--s2648r", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    res = run_all(args.s243c_dir, args.s2648r)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_ECHO4_MECHANISM: {res['verdict_echo4_mechanism']}")
    print(f"VERDICT_OTHER24_SURVIVAL: {res['verdict_other24_survival']}")
    for gn in ("ECHO_4", "OTHER_24", "ALL_NEG_R", "POS_R"):
        g = res["part1_t2513_groups"]["groups"][gn]
        print(f"P1 {gn:9s} ({g['n_tags']:2d}t, {g['score_raw']['n_windows']:5d}w): raw={g['score_raw']['mean']:+.5f} (p={g['score_raw']['p_flip_upper']:.3f}) resid_both={g['score_resid_both']['mean']:+.5f} (p={g['score_resid_both']['p_flip_upper']:.3f}) r_gp={g['corr_pooled']['r_gap_p']:+.4f} dp_open={g['opener_closer']['dp_open_tag_mean']:+.4f} ({g['opener_closer']['dp_open_tags_pos']}/{g['n_tags']} pos) dfp_gap={g['delay_gap']['tag_mean_dfp']:+.4f} (fix={g['delay_gap']['tags_fixed_win']},prop={g['delay_gap']['tags_prop_win']})")
    p2 = res["part2_plateau_groups"]
    for gn in ("ECHO_4", "OTHER_24"):
        g = p2[gn]
        print(f"P2 {gn:9s} ({g['g_sum']['n_buzzes']:4d}b): g_sum={g['g_sum']['mean']:+.4f} (p={g['g_sum']['p_tag']:.4f}) tw={g['tw_est']['mean']:+.4f} a_asym={g['a_asym']['mean']:+.4f}")


if __name__ == "__main__":
    main()
