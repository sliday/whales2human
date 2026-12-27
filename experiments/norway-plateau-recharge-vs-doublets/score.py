#!/usr/bin/env python3
"""Click-by-click pneumatic recharge vs detector trigger time-walk and doublet
alternation inside Northern Norway buzz plateaus (S101B btab.csv x S243C
28 C_table_*.mat files).

Uses the exact algebraic cancellation invariant:
  span_2 = ici_prev + ici_next = t_{i+1} - t_{i-1}
Pure detector time-walk (t_i = t_i* - alpha * p_i) gives gamma_prev = -alpha,
gamma_next = +alpha, and gamma_sum = gamma_prev + gamma_next == 0 identically.

Implements experiments/norway-plateau-recharge-vs-doublets/plan.md verbatim.
Never loads R objects; derived summaries only; zero listener claim.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy.io

SHA_ZIP1 = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
SHA_ZIP2 = "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476"
SHA_ZIP3 = "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4"
SHA_S2648R = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
SEED = 20261226
N_BOOT = 2000
N_FLIPS = 10000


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
    rate = 1.0 / med
    t_mid = 0.5 * (cl_k[:-1] + cl_k[1:])
    return keep, rate, t_mid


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


def analyze_plateau_buzz(
    cl: np.ndarray,
    pp: np.ndarray,
    s90: np.ndarray,
    ck: np.ndarray,
    ps: float,
    pe: float,
    jump_clean: bool = True,
    do_extras: bool = False,
) -> dict | None:
    """Analyze interior plateau click quintuples on strictly increasing clicks."""
    m = len(cl)
    if m < 10:
        return None
    t_i = cl[2 : m - 2]
    ici_m2 = cl[1 : m - 3] - cl[0 : m - 4]
    ici_prev = cl[2 : m - 2] - cl[1 : m - 3]
    ici_next = cl[3 : m - 1] - cl[2 : m - 2]
    ici_p2 = cl[4:m] - cl[3 : m - 1]

    p_m1, p_i, p_p1, p_p2 = pp[1 : m - 3], pp[2 : m - 2], pp[3 : m - 1], pp[4:m]
    k_m1, k_i, k_p1, k_p2 = ck[1 : m - 3], ck[2 : m - 2], ck[3 : m - 1], ck[4:m]
    s_m1, s_i, s_p1 = s90[1 : m - 3], s90[2 : m - 2], s90[3 : m - 1]

    mask = (
        (t_i >= ps)
        & (t_i <= pe)
        & (ici_m2 >= 0.005) & (ici_m2 <= 0.15)
        & (ici_prev >= 0.005) & (ici_prev <= 0.15)
        & (ici_next >= 0.005) & (ici_next <= 0.15)
        & (ici_p2 >= 0.005) & (ici_p2 <= 0.15)
        & (k_m1 == 0) & (k_i == 0) & (k_p1 == 0)
        & np.isfinite(p_m1) & np.isfinite(p_i) & np.isfinite(p_p1)
    )
    if jump_clean:
        mask = (
            mask
            & (np.abs(np.log10(ici_prev / ici_m2)) <= 0.25)
            & (np.abs(np.log10(ici_next / ici_prev)) <= 0.25)
            & (np.abs(np.log10(ici_p2 / ici_next)) <= 0.25)
        )
    nq = int(mask.sum())
    if nq < 30:
        return None

    im2 = ici_m2[mask]
    ipr = ici_prev[mask]
    inx = ici_next[mask]
    ip2 = ici_p2[mask]
    sp2 = ipr + inx
    pm1 = p_m1[mask]
    pi = p_i[mask]
    pp1 = p_p1[mask]

    X = np.column_stack([pi, pm1, pp1, 1000.0 * im2, 1000.0 * ip2])
    Y = 10000.0 * np.column_stack([ipr, inx, sp2])
    B = demeaned_solve_multi(Y, X)
    if B is None:
        return None
    g_prev, g_next, g_sum = float(B[0, 0]), float(B[0, 1]), float(B[0, 2])
    out: dict[str, float | int | None] = {
        "n_quintuples": nq,
        "g_prev": g_prev,
        "g_next": g_next,
        "g_sum": g_sum,
        "tw_est": 0.5 * (g_next - g_prev),
    }

    # ICI lag-1 autocorrelation for alternation stratification
    sp_a, sp_b = float(np.std(ipr)), float(np.std(inx))
    if sp_a > 1e-12 and sp_b > 1e-12:
        ac = ipr - ipr.mean()
        bc = inx - inx.mean()
        out["ici_ac1"] = float((ac @ bc) / math.sqrt(float(ac @ ac) * float(bc @ bc)))
    else:
        out["ici_ac1"] = None

    if not do_extras:
        return out

    # Part 2: lag-2 regression on quintuples also having valid p_{i+2}
    m2 = mask & (k_p2 == 0) & np.isfinite(p_p2)
    if int(m2.sum()) >= 30:
        X2 = np.column_stack([p_i[m2], p_m1[m2], p_p1[m2], p_p2[m2], 1000.0 * ici_m2[m2]])
        Y2 = 10000.0 * ici_p2[m2][:, None]
        B2 = demeaned_solve_multi(Y2, X2)
        if B2 is not None:
            out["g_lag2"] = float(B2[0, 0])

    # Part 3: Joint ppeak + sel90 regression
    ms = mask & np.isfinite(s_m1) & np.isfinite(s_i) & np.isfinite(s_p1)
    if int(ms.sum()) >= 30:
        Xs = np.column_stack([p_i[ms], s_i[ms], p_m1[ms], s_m1[ms], p_p1[ms], s_p1[ms], 1000.0 * ici_m2[ms], 1000.0 * ici_p2[ms]])
        Ys = 10000.0 * np.column_stack([ici_prev[ms], ici_next[ms], ici_prev[ms] + ici_next[ms]])
        Bs = demeaned_solve_multi(Ys, Xs)
        if Bs is not None:
            out["g_prev_p"] = float(Bs[0, 0])
            out["g_next_p"] = float(Bs[0, 1])
            out["g_sum_p"] = float(Bs[0, 2])
            out["tw_est_p"] = 0.5 * (float(Bs[0, 1]) - float(Bs[0, 0]))
            out["g_prev_s"] = float(Bs[1, 0])
            out["g_next_s"] = float(Bs[1, 1])
            out["g_sum_s"] = float(Bs[1, 2])
            out["tw_est_s"] = 0.5 * (float(Bs[1, 1]) - float(Bs[1, 0]))

    # G1: log10(ICI) multiplicative model (10 * dlog10(ICI) / dp_i per +10 dB)
    lp = np.log10(ipr)
    ln = np.log10(inx)
    Yl = 10.0 * np.column_stack([lp, ln, lp + ln])
    Bl = demeaned_solve_multi(Yl, X)
    if Bl is not None:
        out["log_g_prev"] = float(Bl[0, 0])
        out["log_g_next"] = float(Bl[0, 1])
        out["log_g_sum"] = float(Bl[0, 2])

    # G3a: quadratic neighbor-amplitude controls (centered before squaring)
    pm1c = pm1 - pm1.mean()
    pp1c = pp1 - pp1.mean()
    Xq = np.column_stack([pi, pm1, pp1, pm1c * pm1c, pp1c * pp1c, 1000.0 * im2, 1000.0 * ip2])
    Bq = demeaned_solve_multi(Y, Xq)
    if Bq is not None:
        out["q_g_prev"] = float(Bq[0, 0])
        out["q_g_next"] = float(Bq[0, 1])
        out["q_g_sum"] = float(Bq[0, 2])
    return out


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


def summarize(rows: list[dict], col: str, rng: np.random.Generator) -> dict:
    by_t: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        v = r.get(col)
        if v is not None and math.isfinite(float(v)):
            by_t[r["tag"]].append(float(v))
    if not by_t:
        return {"n_tags": 0, "n_dates": 0, "n_buzzes": 0}
    tkeys = sorted(by_t.keys())
    tmeans = {k: float(np.mean(by_t[k])) for k in tkeys}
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
        "n_buzzes": int(sum(len(by_t[k]) for k in tkeys)),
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


def summarize_block(rows: list[dict], cols: tuple[str, ...], rng: np.random.Generator) -> dict:
    out = {c: summarize(rows, c, rng) for c in cols}
    if "g_sum" in out and "g_next" in out and out["g_next"]["n_tags"] > 0 and out["g_next"]["mean"] != 0.0:
        out["frac_real"] = float(out["g_sum"]["mean"] / out["g_next"]["mean"])
    return out


def compute_verdict(p1: dict) -> str:
    def sig_pos(d: dict) -> bool:
        return d["n_tags"] > 0 and d["mean"] > 0.0 and d["p_tag"] <= 0.01 and d["p_date"] <= 0.05

    def sig_neg(d: dict) -> bool:
        return d["n_tags"] > 0 and d["mean"] < 0.0 and d["p_tag"] <= 0.01 and d["p_date"] <= 0.05

    gp, gn, gs = p1["g_prev"], p1["g_next"], p1["g_sum"]
    ratio = (gs["mean"] / gn["mean"]) if (gn["n_tags"] > 0 and gn["mean"] != 0.0) else 0.0

    if sig_pos(gn) and sig_neg(gp) and (not sig_pos(gs) or abs(ratio) < 0.20):
        return "PURE_DETECTOR_TIME_WALK"
    if sig_pos(gn) and sig_pos(gs) and ratio >= 0.70 and not sig_neg(gp):
        return "PURE_PNEUMATIC_RECHARGE"
    if sig_pos(gn) and sig_neg(gp) and sig_pos(gs) and ratio >= 0.20:
        return "HYBRID_TIME_WALK_AND_RECHARGE"
    if sig_neg(gp) and sig_neg(gs) and not sig_pos(gn):
        return "REVERB_OR_BACKWARD_ONLY"
    return "MIXED_OR_NULL"


def run_all(zips_dir: Path, s2648r_path: Path) -> dict:
    assert sha256_file(zips_dir / "Data_Sheet_1.ZIP") == SHA_ZIP1
    assert sha256_file(zips_dir / "data_sheet_2.zip") == SHA_ZIP2
    assert sha256_file(zips_dir / "data_sheet_3.zip") == SHA_ZIP3
    unpacked = zips_dir / "unpacked"
    first_son = load_first_son(s2648r_path)

    btab_by_t: dict[str, list[dict]] = defaultdict(list)
    with (unpacked / "IsojunnoMiller_2018_btab.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ind = r.get("ind", "")
            if ind and ind != "NA":
                btab_by_t[ind].append(r)

    rows_075: list[dict] = []
    rows_unf: list[dict] = []
    rows_065: list[dict] = []
    rows_085: list[dict] = []
    n_btab = n_missing = n_seg_fail = n_quintuples_sum = 0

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
            meta = {
                "tag": tg,
                "date": tg[:8],
                "filt1": r.get("filtBool1") == "TRUE",
                "buzztype": r.get("buzztype", "NA"),
                "pre_son": t1 < fs,
            }

            hi75 = np.flatnonzero(rate_p >= 0.75 * p90_r)
            if len(hi75) == 0:
                n_seg_fail += 1
                continue
            ps75, pe75 = float(tmid_p[hi75[0]]), float(tmid_p[hi75[-1]])
            a75 = analyze_plateau_buzz(ck_c, pp_c, s90_c, kl_c, ps75, pe75, jump_clean=True, do_extras=True)
            if a75 is not None:
                n_quintuples_sum += int(a75["n_quintuples"])
                rows_075.append({**meta, **a75})
            a_unf = analyze_plateau_buzz(ck_c, pp_c, s90_c, kl_c, ps75, pe75, jump_clean=False, do_extras=False)
            if a_unf is not None:
                rows_unf.append({**meta, **a_unf})

            for fr, target in ((0.65, rows_065), (0.85, rows_085)):
                hi = np.flatnonzero(rate_p >= fr * p90_r)
                if len(hi):
                    af = analyze_plateau_buzz(ck_c, pp_c, s90_c, kl_c, float(tmid_p[hi[0]]), float(tmid_p[hi[-1]]), jump_clean=True, do_extras=False)
                    if af is not None:
                        target.append({**meta, **af})

    rng = np.random.default_rng(SEED)
    p1_cols = ("g_prev", "g_next", "g_sum", "tw_est", "ici_ac1")
    part1 = summarize_block(rows_075, p1_cols, rng)
    verdict = compute_verdict(part1)

    low_alt = [r for r in rows_075 if r.get("ici_ac1") is not None and float(r["ici_ac1"]) > -0.20]
    high_alt = [r for r in rows_075 if r.get("ici_ac1") is not None and float(r["ici_ac1"]) <= -0.20]
    part2 = {
        "low_alt": summarize_block(low_alt, ("g_prev", "g_next", "g_sum", "tw_est"), rng),
        "high_alt": summarize_block(high_alt, ("g_prev", "g_next", "g_sum", "tw_est"), rng),
        "g_lag2": summarize(rows_075, "g_lag2", rng),
    }
    part3 = summarize_block(rows_075, ("g_prev_p", "g_next_p", "g_sum_p", "tw_est_p", "g_prev_s", "g_next_s", "g_sum_s", "tw_est_s"), rng)
    g1 = {
        "log10_ici": summarize_block(rows_075, ("log_g_prev", "log_g_next", "log_g_sum"), rng),
        "pre_son": summarize_block([r for r in rows_075 if r["pre_son"]], ("g_prev", "g_next", "g_sum", "tw_est"), rng),
    }
    g2_types = {}
    for bt in ("shallow-sparse", "mid-active", "deep", "deep-descent"):
        sub = [r for r in rows_075 if r["filt1"] and r["buzztype"] == bt]
        if len(sub) >= 20:
            g2_types[bt] = summarize_block(sub, ("g_prev", "g_next", "g_sum", "tw_est"), rng)
    g2 = {
        "filt1": summarize_block([r for r in rows_075 if r["filt1"]], ("g_prev", "g_next", "g_sum", "tw_est"), rng),
        "by_buzztype": g2_types,
    }
    g3 = {
        "quadratic_neighbor": summarize_block(rows_075, ("q_g_prev", "q_g_next", "q_g_sum"), rng),
        "unfiltered_no_jump_cut": summarize_block(rows_unf, ("g_prev", "g_next", "g_sum", "tw_est"), rng),
    }
    g4 = {
        "frac_065": summarize_block(rows_065, ("g_prev", "g_next", "g_sum", "tw_est"), rng),
        "frac_085": summarize_block(rows_085, ("g_prev", "g_next", "g_sum", "tw_est"), rng),
    }

    return {
        "verdict_mechanism": verdict,
        "checksums": {
            "Data_Sheet_1.ZIP": SHA_ZIP1,
            "data_sheet_2.zip": SHA_ZIP2,
            "data_sheet_3.zip": SHA_ZIP3,
            "experiment_clean.RData": SHA_S2648R,
        },
        "stats": {
            "n_tags": len({r["tag"] for r in rows_075}),
            "n_dates": len({r["date"] for r in rows_075}),
            "n_btab": n_btab,
            "n_missing": n_missing,
            "n_seg_fail": n_seg_fail,
            "n_buzzes_kept": len(rows_075),
            "n_quintuples_sum": n_quintuples_sum,
            "n_low_alt_buzzes": len(low_alt),
            "n_high_alt_buzzes": len(high_alt),
            "n_pre_son_buzzes": sum(1 for r in rows_075 if r["pre_son"]),
            "n_filt1_buzzes": sum(1 for r in rows_075 if r["filt1"]),
        },
        "part1_primary": part1,
        "part2_alternation_and_lag2": part2,
        "part3_ppeak_vs_sel90": part3,
        "g1_log10_and_preson": g1,
        "g2_context": g2,
        "g3_controls": g3,
        "g4_cutoffs": g4,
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
    p1 = res["part1_primary"]
    p2 = res["part2_alternation_and_lag2"]
    p3 = res["part3_ppeak_vs_sel90"]
    print(f"VERDICT_MECHANISM: {res['verdict_mechanism']} ({res['stats']['n_buzzes_kept']}b/{res['stats']['n_tags']}t, {res['stats']['n_quintuples_sum']} quintuples)")
    for k in ("g_prev", "g_next", "g_sum", "tw_est"):
        v = p1[k]
        print(f"P1 {k}: {v['mean']:+.4f} [{v['ci95'][0]:+.4f}, {v['ci95'][1]:+.4f}] pos={v['pos']}/{v['n_tags']} p_tag={v['p_tag']:.4f} p_date={v['p_date']:.4f}")
    print(f"P1 frac_real={p1.get('frac_real', float('nan')):.3f}")
    print(f"P2 low_alt ({res['stats']['n_low_alt_buzzes']}b) g_sum={p2['low_alt']['g_sum']['mean']:+.4f} (p={p2['low_alt']['g_sum']['p_tag']:.4f}) | high_alt ({res['stats']['n_high_alt_buzzes']}b) g_sum={p2['high_alt']['g_sum']['mean']:+.4f} (p={p2['high_alt']['g_sum']['p_tag']:.4f}) | g_lag2={p2['g_lag2']['mean']:+.4f} (p={p2['g_lag2']['p_tag']:.4f})")
    print(f"P3 ppeak: g_next={p3['g_next_p']['mean']:+.4f} g_sum={p3['g_sum_p']['mean']:+.4f} | sel90: g_next={p3['g_next_s']['mean']:+.4f} g_sum={p3['g_sum_s']['mean']:+.4f}")


if __name__ == "__main__":
    main()
