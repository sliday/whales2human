#!/usr/bin/env python3
"""sel90 - ppeak window-censoring audit & amplitude-controlled audit of T-2513
(S101B btab.csv x S243C 28 C_table_*.mat files).

Implements experiments/norway-sel90-window-censoring/plan.md verbatim.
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

SEED = 20261226
N_BOOT = 2000
N_FLIPS = 10000
N_T2513_FLIPS = 999
T2513_FIELDS = ("sfromtot", "ppeak", "sel90", "clipped")
DESIGN_16 = np.column_stack((np.ones(16), np.arange(16, dtype=float)))
DESIGN_17 = np.column_stack((np.ones(17), np.arange(17, dtype=float)))
PARITY_16 = np.tile([1.0, -1.0], 8)
# Mark parity vectors for 17-mark halves (original indices 0..16 and 17..33):
# even original minus odd original.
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


def precompute_rate(cl: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    if len(cl) < 10:
        return None
    d = np.diff(cl)
    keep = np.empty(len(cl), dtype=bool)
    keep[0] = True
    keep[1:] = d > 0.0
    cl_k = cl[keep]
    if len(cl_k) < 10:
        return None
    ici = np.diff(cl_k)
    n = len(ici)
    med = np.empty(n, dtype=float)
    med[0] = float(np.median(ici[:3]))
    med[1] = float(np.median(ici[:4]))
    med[2 : n - 2] = np.sort(np.lib.stride_tricks.sliding_window_view(ici, 5), axis=1)[:, 2]
    med[n - 2] = float(np.median(ici[n - 4 :]))
    med[n - 1] = float(np.median(ici[n - 3 :]))
    return keep, 1.0 / med, 0.5 * (cl_k[:-1] + cl_k[1:])


def demeaned_solve_multi(Y: np.ndarray, X: np.ndarray) -> np.ndarray | None:
    Xc = X - X.mean(axis=0)
    Yc = Y - Y.mean(axis=0)
    xtx = Xc.T @ Xc
    try:
        cond = float(np.linalg.cond(xtx))
    except np.linalg.LinAlgError:
        return None
    if not math.isfinite(cond) or cond >= 1e8:
        return None
    try:
        B = np.linalg.solve(xtx, Xc.T @ Yc)
    except np.linalg.LinAlgError:
        return None
    return B if np.all(np.isfinite(B)) else None


def fit_dur_model(
    im2: np.ndarray,
    ipr: np.ndarray,
    inx: np.ndarray,
    ip2: np.ndarray,
    pm1: np.ndarray,
    pi: np.ndarray,
    pp1: np.ndarray,
    di: np.ndarray,
) -> dict[str, float] | None:
    """Model 1A-i: dur_proxy_i ~ [log10(ici_prev), log10(ici_next), p_i, p_{i-1}, p_{i+1}, log10(ici_m2), log10(ici_p2)]."""
    X = np.column_stack([
        np.log10(ipr),
        np.log10(inx),
        pi,
        pm1,
        pp1,
        np.log10(im2),
        np.log10(ip2),
    ])
    B = demeaned_solve_multi(di[:, None], X)
    if B is None:
        return None
    a_prev, a_next, a_ppeak = float(B[0, 0]), float(B[1, 0]), float(B[2, 0])
    return {
        "a_prev": a_prev,
        "a_next": a_next,
        "a_asym": a_next - a_prev,
        "a_ppeak": a_ppeak,
    }


def analyze_part1_buzz(
    cl: np.ndarray,
    pp: np.ndarray,
    s90: np.ndarray,
    ck: np.ndarray,
    ps: float,
    pe: float,
) -> tuple[dict | None, dict[str, dict]]:
    """Compute Test 1A (plateau) and Test 1B (full-buzz ICI bands) for one buzz."""
    m = len(cl)
    if m < 10:
        return None, {}
    t_i = cl[2 : m - 2]
    ici_m2 = cl[1 : m - 3] - cl[0 : m - 4]
    ici_prev = cl[2 : m - 2] - cl[1 : m - 3]
    ici_next = cl[3 : m - 1] - cl[2 : m - 2]
    ici_p2 = cl[4:m] - cl[3 : m - 1]

    p_m1, p_i, p_p1 = pp[1 : m - 3], pp[2 : m - 2], pp[3 : m - 1]
    s_m1, s_i, s_p1 = s90[1 : m - 3], s90[2 : m - 2], s90[3 : m - 1]
    k_m1, k_i, k_p1 = ck[1 : m - 3], ck[2 : m - 2], ck[3 : m - 1]

    base_ok = (
        (k_m1 == 0) & (k_i == 0) & (k_p1 == 0)
        & np.isfinite(p_m1) & np.isfinite(p_i) & np.isfinite(p_p1)
        & np.isfinite(s_m1) & np.isfinite(s_i) & np.isfinite(s_p1)
        & (ici_m2 >= 0.005) & (ici_prev >= 0.005) & (ici_next >= 0.005) & (ici_p2 >= 0.005)
    )
    jump_ok = base_ok & (
        (np.abs(np.log10(ici_prev / ici_m2)) <= 0.25)
        & (np.abs(np.log10(ici_next / ici_prev)) <= 0.25)
        & (np.abs(np.log10(ici_p2 / ici_next)) <= 0.25)
    )

    # Test 1A: plateau interior [0.005, 0.15] s
    m1a = (
        jump_ok
        & (t_i >= ps) & (t_i <= pe)
        & (ici_m2 <= 0.15) & (ici_prev <= 0.15) & (ici_next <= 0.15) & (ici_p2 <= 0.15)
    )
    res_1a: dict | None = None
    nq = int(m1a.sum())
    if nq >= 30:
        im2, ipr, inx, ip2 = ici_m2[m1a], ici_prev[m1a], ici_next[m1a], ici_p2[m1a]
        pm1, pi, pp1 = p_m1[m1a], p_i[m1a], p_p1[m1a]
        dm1, di, dp1 = s_m1[m1a] - pm1, s_i[m1a] - pi, s_p1[m1a] - pp1
        m_i = fit_dur_model(im2, ipr, inx, ip2, pm1, pi, pp1, di)
        if m_i is not None:
            res_1a = {"n_quintuples": nq, "dur_mean": float(di.mean()), **m_i}
            # Model 1A-ii: orthogonal ppeak + dur_proxy time-walk / recharge
            Xo = np.column_stack([pi, di, pm1, dm1, pp1, dp1, 1000.0 * im2, 1000.0 * ip2])
            Yo = 10000.0 * np.column_stack([ipr, inx, ipr + inx])
            Bo = demeaned_solve_multi(Yo, Xo)
            if Bo is not None:
                res_1a["g_prev_p"] = float(Bo[0, 0])
                res_1a["g_next_p"] = float(Bo[0, 1])
                res_1a["g_sum_p"] = float(Bo[0, 2])
                res_1a["tw_est_p"] = 0.5 * (float(Bo[0, 1]) - float(Bo[0, 0]))
                res_1a["g_prev_d"] = float(Bo[1, 0])
                res_1a["g_next_d"] = float(Bo[1, 1])
                res_1a["g_sum_d"] = float(Bo[1, 2])
                res_1a["tw_est_d"] = 0.5 * (float(Bo[1, 1]) - float(Bo[1, 0]))

    # Test 1B: full-buzz ICI-band saturation [0.005, 0.25] s
    m1b_base = jump_ok & (ici_m2 <= 0.25) & (ici_prev <= 0.25) & (ici_next <= 0.25) & (ici_p2 <= 0.25)
    bands: dict[str, dict] = {}
    for bname, lo, hi, inc_hi in (
        ("short", 0.005, 0.020, False),
        ("med", 0.020, 0.040, False),
        ("long", 0.040, 0.250, True),
    ):
        bm = m1b_base & (ici_next >= lo) & ((ici_next <= hi) if inc_hi else (ici_next < hi))
        nb = int(bm.sum())
        if nb >= 15:
            dm = s_i[bm] - p_i[bm]
            fb = fit_dur_model(
                ici_m2[bm], ici_prev[bm], ici_next[bm], ici_p2[bm],
                p_m1[bm], p_i[bm], p_p1[bm], dm,
            )
            if fb is not None:
                bands[bname] = {"n_quintuples": nb, "dur_mean": float(dm.mean()), **fb}
    return res_1a, bands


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


def summarize_tag_values(tmeans: dict[str, float], n_buzzes: int, rng: np.random.Generator) -> dict:
    if not tmeans:
        return {"n_tags": 0, "n_dates": 0, "n_buzzes": 0}
    tkeys = sorted(tmeans.keys())
    vals = np.array([tmeans[k] for k in tkeys], dtype=float)
    boot = rng.choice(vals, size=(N_BOOT, len(vals)), replace=True).mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    loto = [float(np.delete(vals, i).mean()) for i in range(len(vals))] if len(vals) > 1 else [float(vals[0])]

    by_d: dict[str, list[float]] = defaultdict(list)
    for k, mv in tmeans.items():
        by_d[k[:8]].append(mv)
    dkeys = sorted(by_d.keys())
    dvals = np.array([float(np.mean(by_d[k])) for k in dkeys], dtype=float)
    dboot = rng.choice(dvals, size=(N_BOOT, len(dvals)), replace=True).mean(axis=1)
    dlo, dhi = np.percentile(dboot, [2.5, 97.5])
    return {
        "n_tags": int(len(vals)),
        "n_dates": int(len(dvals)),
        "n_buzzes": int(n_buzzes),
        "mean": float(vals.mean()),
        "median": float(np.median(vals)),
        "pos": int(np.sum(vals > 0.0)),
        "neg": int(np.sum(vals < 0.0)),
        "ci95": [float(lo), float(hi)],
        "p_tag": sign_flip_p(vals, rng),
        "date_mean": float(dvals.mean()),
        "date_ci95": [float(dlo), float(dhi)],
        "p_date": sign_flip_p(dvals, rng),
        "loto_range": [min(loto), max(loto)],
    }


def tag_means(rows: list[dict], col: str) -> tuple[dict[str, float], int]:
    by_t: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        v = r.get(col)
        if v is not None and math.isfinite(float(v)):
            by_t[r["tag"]].append(float(v))
    return {k: float(np.mean(v)) for k, v in by_t.items()}, int(sum(len(v) for v in by_t.values()))


def summarize(rows: list[dict], col: str, rng: np.random.Generator) -> dict:
    tm, nb = tag_means(rows, col)
    return summarize_tag_values(tm, nb, rng)


def summarize_block(rows: list[dict], cols: tuple[str, ...], rng: np.random.Generator) -> dict:
    return {c: summarize(rows, c, rng) for c in cols}


def run_part1(zips_dir: Path, s2648r_path: Path) -> dict:
    unpacked = zips_dir / "unpacked"
    first_son = load_first_son(s2648r_path)

    btab_by_t: dict[str, list[dict]] = defaultdict(list)
    with (unpacked / "IsojunnoMiller_2018_btab.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ind = r.get("ind", "")
            if ind and ind != "NA":
                btab_by_t[ind].append(r)

    rows_1a: list[dict] = []
    band_rows: dict[str, list[dict]] = {"short": [], "med": [], "long": []}
    n_btab = n_missing = n_seg_fail = n_quintuples_1a = 0
    band_quints = {"short": 0, "med": 0, "long": 0}

    for tg in sorted(btab_by_t.keys()):
        mp = unpacked / f"C_table_{tg}.mat"
        if not mp.exists():
            continue
        mat = scipy.io.loadmat(str(mp), simplify_cells=True)
        st = np.asarray(mat["sfromtot"], dtype=float).ravel()
        pp = np.asarray(mat["ppeak"], dtype=float).ravel()
        s90 = np.asarray(mat["sel90"], dtype=float).ravel()
        cl = np.asarray(mat["clipped"], dtype=np.int64).ravel()
        ok = np.isfinite(st)
        st, pp, s90, cl = st[ok], pp[ok], s90[ok], cl[ok]
        ord_i = np.argsort(st, kind="stable")
        st, pp, s90, cl = st[ord_i], pp[ord_i], s90[ord_i], cl[ord_i]
        fs = first_son.get(tg, math.inf)

        for r in btab_by_t[tg]:
            n_btab += 1
            t0 = pf(r.get("sfromtot"))
            dur = pf(r.get("duration"))
            if t0 is None or dur is None or dur <= 0.0:
                n_missing += 1
                continue
            t1 = t0 + dur + 0.01
            i0, i1 = np.searchsorted(st, [t0, t1])
            c_sub, p_sub, s_sub, k_sub = st[i0:i1], pp[i0:i1], s90[i0:i1], cl[i0:i1]
            pc = precompute_rate(c_sub)
            if pc is None:
                n_seg_fail += 1
                continue
            kp, rate_p, tmid_p = pc
            ck_c, pp_c, s90_c, kl_c = c_sub[kp], p_sub[kp], s_sub[kp], k_sub[kp]
            p90_r = float(np.percentile(rate_p, 90))
            hi = np.flatnonzero(rate_p >= 0.75 * p90_r)
            if len(hi) == 0:
                n_seg_fail += 1
                continue
            ps, pe = float(tmid_p[hi[0]]), float(tmid_p[hi[-1]])
            meta = {
                "tag": tg,
                "date": tg[:8],
                "filt1": r.get("filtBool1") == "TRUE",
                "buzztype": r.get("buzztype", "NA"),
                "pre_son": t1 < fs,
            }
            r1a, bands = analyze_part1_buzz(ck_c, pp_c, s90_c, kl_c, ps, pe)
            if r1a is not None:
                n_quintuples_1a += int(r1a["n_quintuples"])
                rows_1a.append({**meta, **r1a})
            for bname, bres in bands.items():
                band_quints[bname] += int(bres["n_quintuples"])
                band_rows[bname].append({**meta, **bres})

    rng = np.random.default_rng(SEED)
    t1a_cols = ("a_prev", "a_next", "a_asym", "a_ppeak", "dur_mean")
    t1a_orth_cols = (
        "g_prev_p", "g_next_p", "g_sum_p", "tw_est_p",
        "g_prev_d", "g_next_d", "g_sum_d", "tw_est_d",
    )
    test1a = {
        "dur_model": summarize_block(rows_1a, t1a_cols, rng),
        "orth_decomp": summarize_block(rows_1a, t1a_orth_cols, rng),
    }

    band_summary = {}
    band_a_next_tm: dict[str, dict[str, float]] = {}
    for bname in ("short", "med", "long"):
        band_summary[bname] = summarize_block(band_rows[bname], ("a_prev", "a_next", "a_asym", "a_ppeak", "dur_mean"), rng)
        band_a_next_tm[bname], _ = tag_means(band_rows[bname], "a_next")

    paired_contrasts = {}
    for label, b_hi, b_lo in (("sl", "short", "long"), ("sm", "short", "med"), ("ml", "med", "long")):
        common = sorted(set(band_a_next_tm[b_hi]) & set(band_a_next_tm[b_lo]))
        diff_tm = {t: band_a_next_tm[b_hi][t] - band_a_next_tm[b_lo][t] for t in common}
        paired_contrasts[f"d_a_next_{label}"] = summarize_tag_values(diff_tm, len(common), rng)

    # G1: pre-SON
    g1_rows = [r for r in rows_1a if r["pre_son"]]
    g1 = {
        "dur_model": summarize_block(g1_rows, ("a_prev", "a_next", "a_asym", "a_ppeak"), rng),
        "orth_decomp": summarize_block(g1_rows, t1a_orth_cols, rng),
    }
    # G2: filtBool1 & buzztype
    g2_types = {}
    for bt in ("shallow-sparse", "mid-active", "deep", "deep-descent"):
        sub = [r for r in rows_1a if r["filt1"] and r["buzztype"] == bt]
        if len(sub) >= 20:
            g2_types[bt] = {
                "dur_model": summarize_block(sub, ("a_prev", "a_next", "a_asym", "a_ppeak"), rng),
                "orth_decomp": summarize_block(sub, ("g_sum_p", "tw_est_p", "g_sum_d", "tw_est_d"), rng),
            }
    g2 = {
        "filt1": summarize_block([r for r in rows_1a if r["filt1"]], ("a_prev", "a_next", "a_asym", "a_ppeak"), rng),
        "by_buzztype": g2_types,
    }

    # Verdict Censoring
    dm = test1a["dur_model"]
    a_next, a_prev, a_asym = dm["a_next"], dm["a_prev"], dm["a_asym"]
    d_sl = paired_contrasts["d_a_next_sl"]
    an_short = band_summary["short"]["a_next"]
    an_long = band_summary["long"]["a_next"]

    def sig_pos(d: dict) -> bool:
        return d["n_tags"] > 0 and d["mean"] > 0.0 and d["p_tag"] <= 0.01 and d["p_date"] <= 0.05

    def sig_neg(d: dict) -> bool:
        return d["n_tags"] > 0 and d["mean"] < 0.0 and d["p_tag"] <= 0.01 and d["p_date"] <= 0.05

    if sig_pos(a_next) and a_asym["mean"] > 0.0 and a_asym["p_tag"] <= 0.01:
        if sig_pos(d_sl) and an_short["n_tags"] > 0 and an_long["n_tags"] > 0 and an_long["mean"] < 0.5 * an_short["mean"]:
            verdict = "WINDOW_CENSORING_CONFIRMED"
        else:
            verdict = "SCALE_INVARIANT_DURATION_COUPLING"
    elif sig_pos(a_prev) and a_asym["mean"] < 0.0 and a_asym["p_tag"] <= 0.01:
        verdict = "TAIL_CONTAMINATION_ONLY"
    elif (a_next["p_tag"] > 0.05 and a_prev["p_tag"] > 0.05) or (abs(a_next["mean"]) < 0.2 and abs(a_prev["mean"]) < 0.2):
        verdict = "NO_DUR_PROXY_COUPLING"
    else:
        verdict = "MIXED_DURATION_COUPLING"

    return {
        "verdict_censoring": verdict,
        "stats": {
            "n_btab": n_btab,
            "n_missing": n_missing,
            "n_seg_fail": n_seg_fail,
            "n_buzzes_1a": len(rows_1a),
            "n_tags_1a": len({r["tag"] for r in rows_1a}),
            "n_dates_1a": len({r["date"] for r in rows_1a}),
            "n_quintuples_1a": n_quintuples_1a,
            "n_pre_son": len(g1_rows),
            "n_filt1": sum(1 for r in rows_1a if r["filt1"]),
            "band_buzzes": {b: len(band_rows[b]) for b in ("short", "med", "long")},
            "band_quintuples": band_quints,
        },
        "test1a": test1a,
        "test1b_bands": band_summary,
        "test1b_contrasts": paired_contrasts,
        "g1_preson": g1,
        "g2_context": g2,
    }


# ---------------------------------------------------------------------------
# Part 2: Amplitude/energy-controlled audit of T-2513
# ---------------------------------------------------------------------------

def batched_half_ols_resid(
    y: np.ndarray, X: np.ndarray, cond_limit: float = 1e10
) -> tuple[np.ndarray, int]:
    """Residualize y (N, 16) on X (N, 16, K) using batched normal equations
    with lstsq fallback when cond(XtX) >= cond_limit or nonfinite."""
    n = y.shape[0]
    resid = np.empty_like(y)
    n_fallback = 0
    chunk = 8192
    for i0 in range(0, n, chunk):
        i1 = min(i0 + chunk, n)
        yc = y[i0:i1]
        Xc = X[i0:i1]
        XtX = np.einsum("bik,bil->bkl", Xc, Xc)
        Xty = np.einsum("bik,bi->bk", Xc, yc)
        conds = np.linalg.cond(XtX)
        good = np.isfinite(conds) & (conds < cond_limit)
        if good.any():
            beta = np.linalg.solve(XtX[good], Xty[good, :, None])[..., 0]
            resid_g = yc[good] - np.einsum("bik,bk->bi", Xc[good], beta)
            good_idx = np.flatnonzero(good)
            resid[i0 + good_idx] = resid_g
        if (~good).any():
            bad_idx = np.flatnonzero(~good)
            n_fallback += int(len(bad_idx))
            for bi in bad_idx:
                b, *_ = np.linalg.lstsq(Xc[bi], yc[bi], rcond=None)
                resid[i0 + bi] = yc[bi] - Xc[bi] @ b
    return resid, n_fallback


def score_t2513_arrays(
    gaps: np.ndarray, ppeak: np.ndarray, sel90: np.ndarray
) -> dict[str, np.ndarray | int]:
    """Score N windows: gaps (N, 33), ppeak (N, 34), sel90 (N, 34).
    Returns window-level phase products, half differences, and fallback counts."""
    logs = np.log(gaps)
    y1 = logs[:, :16]
    y2 = logs[:, 17:33]
    p1 = ppeak[:, :17]
    p2 = ppeak[:, 17:34]
    s1 = sel90[:, :17]
    s2 = sel90[:, 17:34]
    d1 = s1 - p1
    d2 = s2 - p2

    def half_diff_gap(r1: np.ndarray, r2: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        dg1 = (r1 @ PARITY_16) / 8.0
        dg2 = -(r2 @ PARITY_16) / 8.0  # original gap 17 is odd
        sg1 = np.where(np.abs(dg1) <= 0.005, 0, np.sign(dg1)).astype(np.int8)
        sg2 = np.where(np.abs(dg2) <= 0.005, 0, np.sign(dg2)).astype(np.int8)
        return sg1 * sg2, dg1, dg2

    # Raw linear detrend using precomputed projection matrix Q = I - D @ pinv(D).
    Q16 = np.eye(16) - DESIGN_16 @ np.linalg.pinv(DESIGN_16)
    Q17 = np.eye(17) - DESIGN_17 @ np.linalg.pinv(DESIGN_17)
    r1_raw = y1 @ Q16
    r2_raw = y2 @ Q16
    sc_raw, dg1_raw, dg2_raw = half_diff_gap(r1_raw, r2_raw)

    # Residualized on [1, k, p_k, p_{k+1}]
    base_d = np.broadcast_to(DESIGN_16[None, :, :], (len(gaps), 16, 2))
    Xp1 = np.concatenate([base_d, p1[:, :16, None], p1[:, 1:17, None]], axis=2)
    Xp2 = np.concatenate([base_d, p2[:, :16, None], p2[:, 1:17, None]], axis=2)
    r1_p, fb_p1 = batched_half_ols_resid(y1, Xp1)
    r2_p, fb_p2 = batched_half_ols_resid(y2, Xp2)
    sc_p, _, _ = half_diff_gap(r1_p, r2_p)

    # Residualized on [1, k, p_k, p_{k+1}, s_k, s_{k+1}]
    Xb1 = np.concatenate([Xp1, s1[:, :16, None], s1[:, 1:17, None]], axis=2)
    Xb2 = np.concatenate([Xp2, s2[:, :16, None], s2[:, 1:17, None]], axis=2)
    r1_b, fb_b1 = batched_half_ols_resid(y1, Xb1)
    r2_b, fb_b2 = batched_half_ols_resid(y2, Xb2)
    sc_b, _, _ = half_diff_gap(r1_b, r2_b)

    # Test 2A: disjoint-half mark-level parity (threshold +/- 0.05 dB)
    def mark_parity(m1: np.ndarray, m2: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        dm1 = (m1 @ Q17) @ MARK_PARITY_H1
        dm2 = (m2 @ Q17) @ MARK_PARITY_H2
        sm1 = np.where(np.abs(dm1) <= 0.05, 0, np.sign(dm1)).astype(np.int8)
        sm2 = np.where(np.abs(dm2) <= 0.05, 0, np.sign(dm2)).astype(np.int8)
        return sm1 * sm2, dm1, dm2

    sc_mp, dp1, dp2 = mark_parity(p1, p2)
    sc_ms, ds1, ds2 = mark_parity(s1, s2)
    sc_md, dd1, dd2 = mark_parity(d1, d2)

    return {
        "sc_raw": sc_raw.astype(float),
        "sc_resid_ppeak": sc_p.astype(float),
        "sc_resid_both": sc_b.astype(float),
        "sc_mark_ppeak": sc_mp.astype(float),
        "sc_mark_sel90": sc_ms.astype(float),
        "sc_mark_dur": sc_md.astype(float),
        "dg1": dg1_raw,
        "dg2": dg2_raw,
        "dp1": dp1,
        "dp2": dp2,
        "ds1": ds1,
        "ds2": ds2,
        "dd1": dd1,
        "dd2": dd2,
        "n_fallback_ppeak": fb_p1 + fb_p2,
        "n_fallback_both": fb_b1 + fb_b2,
    }


def omission_flags(gaps: np.ndarray) -> np.ndarray:
    """True if window passes omission screen (no 1.85-2.15x isolated gap)."""
    n = gaps.shape[0]
    has_om = np.zeros(n, dtype=bool)
    for i in range(2, gaps.shape[1] - 2):
        nb = np.stack([gaps[:, i - 2], gaps[:, i - 1], gaps[:, i + 1], gaps[:, i + 2]], axis=1)
        nb_min = nb.min(axis=1)
        nb_max = nb.max(axis=1)
        nb_med = np.median(nb, axis=1)
        ratio = gaps[:, i] / nb_med
        has_om |= (nb_max / nb_min <= 1.20) & (ratio >= 1.85) & (ratio <= 2.15)
    return ~has_om


def pearson_r(a: np.ndarray, b: np.ndarray) -> float:
    if len(a) < 3:
        return math.nan
    ac = a - a.mean()
    bc = b - b.mean()
    den = math.sqrt(float(ac @ ac) * float(bc @ bc))
    return float((ac @ bc) / den) if den > 1e-18 else math.nan


def aggregate_t2513(
    win_vals: np.ndarray,
    tags: np.ndarray,
    run_ids: np.ndarray,
    mask: np.ndarray | None = None,
    rng_seed: int = SEED,
    check_year_boot: bool = False,
) -> dict:
    if mask is not None:
        win_vals = win_vals[mask]
        tags = tags[mask]
        run_ids = run_ids[mask]
    if len(win_vals) == 0:
        return {"n_windows": 0, "n_days": 0, "n_runs": 0}

    # Group windows by (tag, run_id)
    run_vals: dict[tuple[str, int], list[float]] = defaultdict(list)
    for v, tg, rid in zip(win_vals, tags, run_ids):
        run_vals[(str(tg), int(rid))].append(float(v))

    by_day: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for key in sorted(run_vals):
        by_day[key[0][:8]].append(key)

    days = [
        d for d, keys in sorted(by_day.items())
        if len(keys) >= 10 and sum(len(run_vals[k]) for k in keys) >= 20
    ]
    n_win_ret = int(sum(len(run_vals[k]) for d in days for k in by_day[d]))
    n_runs_ret = int(sum(len(by_day[d]) for d in days))
    if not days:
        return {"n_windows": 0, "n_days": 0, "n_runs": 0}

    daily = []
    weighted_runs = []
    sign_counts = [0, 0, 0]
    for d in days:
        keys = by_day[d]
        d_tags = {k[0] for k in keys}
        per_tag = {tg: sum(1 for k in keys if k[0] == tg) for tg in d_tags}
        agg = 0.0
        for k in keys:
            arr = np.asarray(run_vals[k], dtype=float)
            w = 1.0 / (len(d_tags) * per_tag[k[0]])
            contrib = float(arr.mean()) * w
            weighted_runs.append(contrib / len(days))
            agg += contrib
            for idx, sgn in enumerate((-1.0, 0.0, 1.0)):
                sign_counts[idx] += int(np.count_nonzero(arr == sgn))
        daily.append(agg)

    daily_arr = np.asarray(daily, dtype=float)
    w_arr = np.asarray(weighted_runs, dtype=float)
    obs = float(daily_arr.mean())

    rng = np.random.default_rng(rng_seed)
    day_boot = rng.choice(daily_arr, size=(N_BOOT, len(daily_arr)), replace=True).mean(axis=1)
    ci_lo, ci_hi = np.percentile(day_boot, [2.5, 97.5])

    rng_f = np.random.default_rng(rng_seed)
    flips = rng_f.choice((-1.0, 1.0), size=(N_T2513_FLIPS, len(w_arr))) @ w_arr
    p_upper = float((1 + np.count_nonzero(flips >= obs - 1e-12)) / (N_T2513_FLIPS + 1))
    p_2s = float((1 + np.count_nonzero(np.abs(flips) >= abs(obs) - 1e-12)) / (N_T2513_FLIPS + 1))

    lodo = [float(np.delete(daily_arr, i).mean()) for i in range(len(daily_arr))] if len(daily_arr) > 1 else [obs]
    years = sorted({d[:4] for d in days})
    loyo = [float(daily_arr[[not d.startswith(y) for d in days]].mean()) for y in years] if len(years) > 1 else [obs]

    out = {
        "n_windows": n_win_ret,
        "n_runs": n_runs_ret,
        "n_days": len(days),
        "n_years": len(years),
        "mean": obs,
        "ci95": [float(ci_lo), float(ci_hi)],
        "p_flip_upper": p_upper,
        "p_flip_2s": p_2s,
        "flip_mean": float(flips.mean()),
        "days_pos": int(np.sum(daily_arr > 0.0)),
        "days_neg": int(np.sum(daily_arr < 0.0)),
        "lodo_range": [min(lodo), max(lodo)],
        "loyo_range": [min(loyo), max(loyo)],
        "sign_counts_neg_zero_pos": sign_counts,
    }
    if check_year_boot and len(years) > 1:
        buckets = [daily_arr[[d.startswith(y) for d in days]] for y in years]
        sizes = np.array([len(b) for b in buckets])
        totals = np.array([b.sum() for b in buckets])
        ch = np.random.default_rng(20261224).integers(len(years), size=(10000, len(years)))
        ylo, yhi = np.percentile(totals[ch].sum(axis=1) / sizes[ch].sum(axis=1), [2.5, 97.5])
        out["t2513_year_ci95"] = [float(ylo), float(yhi)]
    return out


def run_g4_calibration() -> dict:
    """Synthetic T-2513 calibration:
    (1) Positive plant with true alternating gaps + independent ppeak/sel90 noise.
    (2) Negative plant with pure alternating ppeak detector time-walk (zero true timing alternation).
    """
    rng = np.random.default_rng(SEED)
    x = np.linspace(-1.0, 1.0, 40)
    trend = 0.040 * np.exp(0.30 * x + 0.15 * x * x)
    out = {}
    for case in ("true_alt_indep_amp", "pure_ppeak_timewalk"):
        gs, ps, ss = [], [], []
        for _ in range(2000):
            phase = int(rng.integers(2))
            if case == "true_alt_indep_amp":
                g = trend * np.exp(0.12 * (-1.0) ** (np.arange(40) + phase))
                p = rng.normal(180.0, 3.0, size=41)
                s = p + 6.0 + rng.normal(0.0, 1.0, size=41)
                t = np.r_[0.0, np.cumsum(g)] + rng.uniform(-0.001, 0.001, 41)
            else:
                p = 180.0 + 5.0 * (-1.0) ** (np.arange(41) + phase) + rng.normal(0.0, 0.5, size=41)
                s = p + 6.0 + rng.normal(0.0, 0.2, size=41)
                # 5 ms / 10 dB trigger time-walk: t_k = t_k* - 0.0005 * (p_k - 180)
                t = np.r_[0.0, np.cumsum(trend)] - 0.0005 * (p - 180.0) + rng.uniform(-0.0002, 0.0002, 41)
            obs_g = np.diff(t[:34])
            if np.all((obs_g >= 0.012) & (obs_g <= 0.100)):
                gs.append(obs_g)
                ps.append(p[:34])
                ss.append(s[:34])
        g_arr = np.asarray(gs, dtype=float)
        p_arr = np.asarray(ps, dtype=float)
        s_arr = np.asarray(ss, dtype=float)
        sc = score_t2513_arrays(g_arr, p_arr, s_arr)
        out[case] = {
            "n_valid": int(len(g_arr)),
            "score_raw": float(sc["sc_raw"].mean()),
            "score_resid_ppeak": float(sc["sc_resid_ppeak"].mean()),
            "score_resid_both": float(sc["sc_resid_both"].mean()),
            "n_fallback_ppeak": int(sc["n_fallback_ppeak"]),
            "n_fallback_both": int(sc["n_fallback_both"]),
        }
    return out


def run_part2(zips_dir: Path) -> dict:
    paths = (zips_dir / "data_sheet_2.zip", zips_dir / "data_sheet_3.zip")
    gaps_list, peak_list, sel_list = [], [], []
    tag_list, run_list, omit_list, level_list = [], [], [], []
    excluded = defaultdict(int)

    for zp in paths:
        with ZipFile(zp) as zf:
            for name in sorted(zf.namelist()):
                m = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)
                if m is None:
                    continue
                tag = m[1]
                mat = scipy.io.loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=T2513_FIELDS)
                times, peak, energy, clipped = (np.asarray(mat[f]) for f in T2513_FIELDS)
                if times.ndim != 1 or any(np.asarray(mat[f]).shape != times.shape for f in T2513_FIELDS):
                    raise ValueError(f"Malformed arrays: {tag}")
                if not np.isfinite(times).all() or not np.isin(clipped, [0, 1]).all():
                    raise ValueError(f"Malformed clock or clipping flags: {tag}")
                times = times.astype(float)
                peak = peak.astype(float)
                energy = energy.astype(float)
                clipped = clipped.astype(np.int64)
                excluded["marks"] += len(times)
                gaps = np.diff(times)
                cuts = np.r_[0, np.flatnonzero((gaps <= 0.0) | (gaps > 0.200)) + 1, len(times)]
                good = (clipped == 0) & np.isfinite(peak) & np.isfinite(energy)
                tag_level = float(np.median(peak[(clipped == 0) & np.isfinite(peak)]))
                excluded["run_cuts"] += len(cuts) - 2

                for start, stop in zip(cuts[:-1], cuts[1:]):
                    if stop - start < 73 or times[stop - 1] - times[start] < 3.0:
                        excluded["short_runs"] += 1
                        continue
                    first, end = np.searchsorted(
                        times[start:stop], [times[start] + 0.500, times[stop - 1] - 0.500]
                    ) + start
                    excluded["edge_marks"] += int((first - start) + (stop - end))
                    excluded["tail_marks"] += int((end - first) % 34)
                    for idx in range(first, end - 33, 34):
                        if not good[idx : idx + 34].all():
                            excluded["level_or_clipping"] += 1
                            continue
                        lg = gaps[idx : idx + 33]
                        if not np.all((lg >= 0.012) & (lg <= 0.100)):
                            excluded["gap_gate"] += 1
                            continue
                        pw = peak[idx : idx + 34]
                        sw = energy[idx : idx + 34]
                        gaps_list.append(lg)
                        peak_list.append(pw)
                        sel_list.append(sw)
                        tag_list.append(tag)
                        run_list.append(int(start))
                        lvl = (
                            float(np.median(pw)) >= tag_level
                            and abs(float(pw[::2].mean() - pw[1::2].mean())) <= 1.5
                            and abs(float(sw[::2].mean() - sw[1::2].mean())) <= 1.5
                        )
                        level_list.append(lvl)

    gaps_arr = np.asarray(gaps_list, dtype=float)
    peak_arr = np.asarray(peak_list, dtype=float)
    sel_arr = np.asarray(sel_list, dtype=float)
    tags_arr = np.asarray(tag_list)
    runs_arr = np.asarray(run_list, dtype=np.int64)
    level_mask = np.asarray(level_list, dtype=bool)
    omit_mask = omission_flags(gaps_arr)

    sc = score_t2513_arrays(gaps_arr, peak_arr, sel_arr)
    diff_p = sc["sc_resid_ppeak"] - sc["sc_raw"]
    diff_b = sc["sc_resid_both"] - sc["sc_raw"]

    agg_raw = aggregate_t2513(sc["sc_raw"], tags_arr, runs_arr, check_year_boot=True)
    agg_rp = aggregate_t2513(sc["sc_resid_ppeak"], tags_arr, runs_arr)
    agg_rb = aggregate_t2513(sc["sc_resid_both"], tags_arr, runs_arr)
    agg_dp = aggregate_t2513(diff_p, tags_arr, runs_arr)
    agg_db = aggregate_t2513(diff_b, tags_arr, runs_arr)

    # Test 2A: disjoint-half mark parity
    t2a = {
        "ppeak": aggregate_t2513(sc["sc_mark_ppeak"], tags_arr, runs_arr),
        "sel90": aggregate_t2513(sc["sc_mark_sel90"], tags_arr, runs_arr),
        "dur_proxy": aggregate_t2513(sc["sc_mark_dur"], tags_arr, runs_arr),
    }

    # Test 2C: within-half correlation between d_gap and d_p / d_s / d_dur
    dg_all = np.concatenate([sc["dg1"], sc["dg2"]])
    dp_all = np.concatenate([sc["dp1"], sc["dp2"]])
    ds_all = np.concatenate([sc["ds1"], sc["ds2"]])
    dd_all = np.concatenate([sc["dd1"], sc["dd2"]])
    t2c = {
        "pooled": {
            "r_gap_p": pearson_r(dg_all, dp_all),
            "r_gap_s": pearson_r(dg_all, ds_all),
            "r_gap_d": pearson_r(dg_all, dd_all),
        },
        "half1": {
            "r_gap_p": pearson_r(sc["dg1"], sc["dp1"]),
            "r_gap_s": pearson_r(sc["dg1"], sc["ds1"]),
            "r_gap_d": pearson_r(sc["dg1"], sc["dd1"]),
        },
        "half2": {
            "r_gap_p": pearson_r(sc["dg2"], sc["dp2"]),
            "r_gap_s": pearson_r(sc["dg2"], sc["ds2"]),
            "r_gap_d": pearson_r(sc["dg2"], sc["dd2"]),
        },
    }
    # Tag-level and day-level sign counts for r_gap_p, r_gap_s, r_gap_d
    by_tag_r: dict[str, dict[str, float]] = {}
    for tg in sorted(set(tag_list)):
        tm = tags_arr == tg
        by_tag_r[tg] = {
            "r_gap_p": pearson_r(np.r_[sc["dg1"][tm], sc["dg2"][tm]], np.r_[sc["dp1"][tm], sc["dp2"][tm]]),
            "r_gap_s": pearson_r(np.r_[sc["dg1"][tm], sc["dg2"][tm]], np.r_[sc["ds1"][tm], sc["ds2"][tm]]),
            "r_gap_d": pearson_r(np.r_[sc["dg1"][tm], sc["dg2"][tm]], np.r_[sc["dd1"][tm], sc["dd2"][tm]]),
        }
    for k in ("r_gap_p", "r_gap_s", "r_gap_d"):
        vals = np.array([v[k] for v in by_tag_r.values() if math.isfinite(v[k])], dtype=float)
        t2c[f"tag_summary_{k}"] = {
            "n_tags": int(len(vals)),
            "mean": float(vals.mean()),
            "median": float(np.median(vals)),
            "pos": int(np.sum(vals > 0.0)),
            "neg": int(np.sum(vals < 0.0)),
        }

    # G3: omission-clean and level-balanced subsets
    g3 = {
        "omit_clean": {
            "score_raw": aggregate_t2513(sc["sc_raw"], tags_arr, runs_arr, omit_mask),
            "score_resid_ppeak": aggregate_t2513(sc["sc_resid_ppeak"], tags_arr, runs_arr, omit_mask),
            "score_resid_both": aggregate_t2513(sc["sc_resid_both"], tags_arr, runs_arr, omit_mask),
            "delta_both": aggregate_t2513(diff_b, tags_arr, runs_arr, omit_mask),
        },
        "level_balanced": {
            "score_raw": aggregate_t2513(sc["sc_raw"], tags_arr, runs_arr, level_mask),
            "score_resid_ppeak": aggregate_t2513(sc["sc_resid_ppeak"], tags_arr, runs_arr, level_mask),
            "score_resid_both": aggregate_t2513(sc["sc_resid_both"], tags_arr, runs_arr, level_mask),
            "delta_both": aggregate_t2513(diff_b, tags_arr, runs_arr, level_mask),
        },
    }

    # G4: synthetic calibration
    g4 = run_g4_calibration()
    g4_pass = (
        g4["true_alt_indep_amp"]["n_valid"] >= 1000
        and g4["true_alt_indep_amp"]["score_resid_both"] >= 0.70
    )

    # Verdict T-2513 audit
    raw_ok = agg_raw["mean"] > 0.0 and agg_raw["p_flip_upper"] <= 0.05 and agg_raw["ci95"][0] > 0.0
    rb_gone = agg_rb["mean"] <= 0.010 or agg_rb["ci95"][0] <= 0.0 or agg_rb["p_flip_upper"] > 0.05
    db_drop = agg_db["mean"] < 0.0 and agg_db["p_flip_2s"] <= 0.05
    if raw_ok and rb_gone and db_drop:
        verdict = "T2513_EXPLAINED_BY_AMPLITUDE"
    elif (
        agg_rb["mean"] >= 0.020
        and agg_rb["ci95"][0] > 0.0
        and agg_rb["p_flip_upper"] <= 0.01
        and min(agg_rb["loyo_range"]) > 0.0
        and g4_pass
    ):
        verdict = "T2513_SURVIVES_AMPLITUDE_CONTROL"
    else:
        verdict = "T2513_MIXED_OR_INCONCLUSIVE"

    return {
        "verdict_t2513_audit": verdict,
        "coverage": dict(excluded),
        "n_windows_total": int(len(gaps_arr)),
        "n_fallback_ppeak": int(sc["n_fallback_ppeak"]),
        "n_fallback_both": int(sc["n_fallback_both"]),
        "test2b": {
            "score_raw": agg_raw,
            "score_resid_ppeak": agg_rp,
            "score_resid_both": agg_rb,
            "delta_ppeak": agg_dp,
            "delta_both": agg_db,
        },
        "test2a_mark_parity": t2a,
        "test2c_corr": t2c,
        "g3_subsets": g3,
        "g4_calibration": g4,
        "g4_pass": g4_pass,
    }


def run_all(zips_dir: Path, s2648r_path: Path) -> dict:
    assert sha256_file(zips_dir / "Data_Sheet_1.ZIP") == SHA_ZIP1
    assert sha256_file(zips_dir / "data_sheet_2.zip") == SHA_ZIP2
    assert sha256_file(zips_dir / "data_sheet_3.zip") == SHA_ZIP3
    p1 = run_part1(zips_dir, s2648r_path)
    p2 = run_part2(zips_dir)
    return {
        "verdict_censoring": p1["verdict_censoring"],
        "verdict_t2513_audit": p2["verdict_t2513_audit"],
        "checksums": {
            "Data_Sheet_1.ZIP": SHA_ZIP1,
            "data_sheet_2.zip": SHA_ZIP2,
            "data_sheet_3.zip": SHA_ZIP3,
            "experiment_clean.RData": SHA_S2648R,
        },
        "part1": p1,
        "part2": p2,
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

    p1 = res["part1"]
    dm = p1["test1a"]["dur_model"]
    print(f"VERDICT_CENSORING: {res['verdict_censoring']} ({p1['stats']['n_buzzes_1a']}b/{p1['stats']['n_tags_1a']}t, {p1['stats']['n_quintuples_1a']} quintuples)")
    for k in ("a_prev", "a_next", "a_asym", "a_ppeak"):
        v = dm[k]
        print(f"P1A {k}: {v['mean']:+.4f} [{v['ci95'][0]:+.4f}, {v['ci95'][1]:+.4f}] pos={v['pos']}/{v['n_tags']} p_tag={v['p_tag']:.4f} p_date={v['p_date']:.4f}")
    for b in ("short", "med", "long"):
        v = p1["test1b_bands"][b]["a_next"]
        print(f"P1B {b:5s} a_next: {v['mean']:+.4f} (pos={v['pos']}/{v['n_tags']}, p_tag={v['p_tag']:.4f}, b={v['n_buzzes']})")
    dsl = p1["test1b_contrasts"]["d_a_next_sl"]
    print(f"P1B d_a_next_sl: {dsl['mean']:+.4f} (pos={dsl['pos']}/{dsl['n_tags']}, p_tag={dsl['p_tag']:.4f}, p_date={dsl['p_date']:.4f})")

    p2 = res["part2"]
    print(f"VERDICT_T2513_AUDIT: {res['verdict_t2513_audit']} (n_win={p2['test2b']['score_raw']['n_windows']}, days={p2['test2b']['score_raw']['n_days']}, g4_pass={p2['g4_pass']})")
    for k in ("score_raw", "score_resid_ppeak", "score_resid_both", "delta_ppeak", "delta_both"):
        v = p2["test2b"][k]
        print(f"P2B {k:18s}: {v['mean']:+.6f} [{v['ci95'][0]:+.6f}, {v['ci95'][1]:+.6f}] p_up={v['p_flip_upper']:.4f} p_2s={v['p_flip_2s']:.4f}")
    tc = p2["test2c_corr"]["pooled"]
    print(f"P2C pooled: r_gap_p={tc['r_gap_p']:+.4f} r_gap_s={tc['r_gap_s']:+.4f} r_gap_d={tc['r_gap_d']:+.4f}")


if __name__ == "__main__":
    main()
