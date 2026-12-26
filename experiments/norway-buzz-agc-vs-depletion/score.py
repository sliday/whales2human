#!/usr/bin/env python3
"""Within-buzz biosonar gain control (AGC) vs pneumatic air depletion vs
discrete dual-power phase switch across ~2.06M unclipped buzz clicks on
28 Northern Norway male tags (S101B btab.csv x S243C C_table_*.mat).

Implements experiments/norway-buzz-agc-vs-depletion/plan.md verbatim.
Stage 3 within-whale biosonar mechanics; zero listener claim; derived
summaries only. Never loads R objects (primitive XDR SON timestamps only).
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
LAGS = (-2, -1, 0, 1, 2)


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


def precompute_rate(cl: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
    """Compute (keep, ici, rate, t_mid) once per buzz."""
    if len(cl) < 6:
        return None
    d = np.diff(cl)
    keep = np.empty(len(cl), dtype=bool)
    keep[0] = True
    keep[1:] = d > 0.0
    cl_k = cl[keep]
    ici = np.diff(cl_k)
    n = len(ici)
    if n < 5:
        return None
    med = np.empty(n, dtype=float)
    med[0] = float(np.median(ici[:3]))
    med[1] = float(np.median(ici[:4]))
    med[2 : n - 2] = np.sort(np.lib.stride_tricks.sliding_window_view(ici, 5), axis=1)[:, 2]
    med[n - 2] = float(np.median(ici[n - 4 :]))
    med[n - 1] = float(np.median(ici[n - 3 :]))
    rate = 1.0 / med
    t_mid = 0.5 * (cl_k[:-1] + cl_k[1:])
    return keep, ici, rate, t_mid


def segment_buzz(cl: np.ndarray, frac: float = 0.75) -> tuple[np.ndarray, np.ndarray, float, float] | None:
    """Return (keep_mask_on_input_cl, ici, ps, pe) on strictly increasing clicks."""
    pc = precompute_rate(cl)
    if pc is None:
        return None
    keep, ici, rate, t_mid = pc
    thr = frac * float(np.percentile(rate, 90))
    hi = np.flatnonzero(rate >= thr)
    if len(hi) == 0:
        return None
    return keep, ici, float(t_mid[hi[0]]), float(t_mid[hi[-1]])


def demeaned_solve(y: np.ndarray, X: np.ndarray) -> tuple[np.ndarray, float] | None:
    yc = y - y.mean()
    Xc = X - X.mean(axis=0)
    sst = float(yc @ yc)
    if sst <= 0.0:
        return None
    xtx = Xc.T @ Xc
    try:
        cond = float(np.linalg.cond(xtx))
    except np.linalg.LinAlgError:
        return None
    if not math.isfinite(cond) or cond >= 1e8:
        return None
    try:
        beta = np.linalg.solve(xtx, Xc.T @ yc)
    except np.linalg.LinAlgError:
        return None
    if not np.all(np.isfinite(beta)):
        return None
    resid = yc - Xc @ beta
    r2 = 1.0 - float(resid @ resid) / sst
    return beta, float(r2)


def analyze_buzz(
    cl_raw: np.ndarray,
    y_raw: np.ndarray,
    clip_raw: np.ndarray,
    frac: float = 0.75,
    jump_clean: bool = False,
    seg: tuple[np.ndarray, np.ndarray, float, float] | None = None,
) -> dict | None:
    if seg is None:
        seg = segment_buzz(cl_raw, frac=frac)
    if seg is None:
        return None
    keep, ici, ps, pe = seg
    cl = cl_raw[keep]
    yv = y_raw[keep][1:]
    cv = clip_raw[keep][1:]
    tv = cl[1:]
    dur = float(cl[-1] - cl[0])
    if dur <= 0.0:
        return None
    u = (tv - cl[0]) / dur
    log_ici = np.log10(ici)

    if jump_clean:
        dL_prev = np.zeros(len(log_ici), dtype=float)
        dL_prev[1:] = np.abs(np.diff(log_ici))
        valid = (ici >= 0.005) & (ici <= 0.15) & (dL_prev <= 0.25) & (cv == 0) & np.isfinite(yv)
    else:
        valid = (ici > 0.0) & (ici <= 0.5) & (cv == 0) & np.isfinite(yv)

    out: dict[str, float | int | None] = {"n_valid": int(valid.sum()), "n_clicks": int(len(yv))}
    if int(valid.sum()) < 10:
        return out

    m_r = tv < ps
    m_p = (tv >= ps) & (tv <= pe)
    m_t = tv > pe

    # Part 1: Joint within-buzz decomposition
    v_r = valid & m_r
    v_p = valid & m_p
    v_t = valid & m_t
    if (
        int(valid.sum()) >= 30
        and int(v_r.sum()) >= 5
        and int(v_p.sum()) >= 10
        and int(v_t.sum()) >= 5
        and float(np.std(log_ici[valid])) >= 0.05
    ):
        ys = yv[valid]
        ls = log_ici[valid]
        us = u[valid]
        ip = m_p[valid].astype(float)
        it = m_t[valid].astype(float)
        res0 = demeaned_solve(ys, np.column_stack([ip, it]))
        res1 = demeaned_solve(ys, np.column_stack([ls, us, ip, it]))
        if res0 is not None and res1 is not None:
            b0, r2_0 = res0
            b1, r2_1 = res1
            out["d_plat"] = float(b0[0])
            out["d_term"] = float(b0[1])
            out["r2_m0"] = float(r2_0)
            out["b_ici"] = float(b1[0])
            out["b_time"] = float(b1[1])
            out["d_plat_adj"] = float(b1[2])
            out["d_term_adj"] = float(b1[3])
            out["r2_m1"] = float(r2_1)
            out["d_plat_drop"] = float(b0[0] - b1[2])

    # Part 2: Pure within-phase slopes
    for tag_ph, mask in (("ramp", v_r), ("plat", v_p), ("term", v_t)):
        if int(mask.sum()) >= 10 and float(np.std(log_ici[mask])) >= 0.02:
            tp = tv[mask]
            sp = float(tp[-1] - tp[0])
            if sp > 0.0:
                uph = (tp - tp[0]) / sp
                rp = demeaned_solve(yv[mask], np.column_stack([log_ici[mask], uph]))
                if rp is not None:
                    bp, _ = rp
                    out[f"b_ici_{tag_ph}"] = float(bp[0])
                    out[f"b_time_{tag_ph}"] = float(bp[1])
    if out.get("b_ici_term") is not None and out.get("b_ici_ramp") is not None:
        out["b_ici_term_minus_ramp"] = float(out["b_ici_term"]) - float(out["b_ici_ramp"])

    # Part 3: First differences & lead-lag
    n_p = len(yv) - 1
    if n_p >= 20:
        dp_all = np.diff(yv)
        dL_all = np.diff(log_ici)
        p_ok = valid[:-1] & valid[1:]
        if jump_clean:
            p_ok = p_ok & (np.abs(dL_all) <= 0.25)
        if int(p_ok.sum()) >= 20:
            dp = dp_all[p_ok]
            dL = dL_all[p_ok]
            dLc = dL - dL.mean()
            var_L = float(dLc @ dLc) / len(dLc)
            if var_L > 1e-8:
                out["b_fd"] = float((dLc @ (dp - dp.mean())) / (dLc @ dLc))
            for k in LAGS:
                if k == 0:
                    a, b = dp_all[p_ok], dL_all[p_ok]
                elif k > 0:
                    m = p_ok[:-k] & p_ok[k:]
                    if int(m.sum()) < 20:
                        continue
                    a, b = dp_all[:-k][m], dL_all[k:][m]
                else:
                    s = -k
                    m = p_ok[s:] & p_ok[:-s]
                    if int(m.sum()) < 20:
                        continue
                    a, b = dp_all[s:][m], dL_all[:-s][m]
                sa, sb = float(np.std(a)), float(np.std(b))
                if sa > 1e-12 and sb > 1e-12:
                    ac, bc = a - a.mean(), b - b.mean()
                    out[f"r_k{k:+d}"] = float((ac @ bc) / (math.sqrt(float(ac @ ac) * float(bc @ bc))))
            if out.get("r_k-1") is not None and out.get("r_k+1") is not None:
                out["r_asym"] = float(out["r_k-1"]) - float(out["r_k+1"])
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
    if "d_plat" in out and "d_plat_adj" in out and out["d_plat"]["n_tags"] > 0 and out["d_plat_adj"]["n_tags"] > 0:
        dp = out["d_plat"]["mean"]
        da = out["d_plat_adj"]["mean"]
        out["attenuation_pct"] = float(100.0 * (1.0 - da / dp)) if dp != 0.0 else None
    return out


def compute_verdicts(p1: dict, p2: dict, p3: dict) -> tuple[str, str, str]:
    def pos_ok(d: dict) -> bool:
        return d["n_tags"] > 0 and d["mean"] > 0.0 and d["p_tag"] <= 0.01 and d["p_date"] <= 0.05

    def neg_ok(d: dict) -> bool:
        return d["n_tags"] > 0 and d["mean"] < 0.0 and d["p_tag"] <= 0.01 and d["p_date"] <= 0.05

    agc_flags = (pos_ok(p1["b_ici"]), pos_ok(p2["b_ici_plat"]), pos_ok(p3["b_fd"]))
    if all(agc_flags):
        v_agc = "CONTINUOUS_AGC_CONFIRMED"
    elif any(agc_flags):
        v_agc = "PARTIAL_AGC_ONLY"
    else:
        v_agc = "NO_CONTINUOUS_AGC"

    bt_ok = neg_ok(p1["b_time"])
    btp_ok = neg_ok(p2["b_time_plat"])
    if bt_ok and btp_ok:
        v_dep = "PNEUMATIC_DEPLETION_CONFIRMED"
    elif bt_ok:
        v_dep = "PARTIAL_TIME_DRIFT"
    else:
        v_dep = "NO_PNEUMATIC_DEPLETION"

    raw = p1["d_plat"]
    adj = p1["d_plat_adj"]
    att = p1.get("attenuation_pct")
    if raw["n_tags"] == 0 or raw["mean"] >= 0.0 or raw["p_tag"] > 0.01:
        v_step = "STEP_NOT_NEGATIVE"
    elif (att is not None and att >= 50.0) or adj["p_tag"] > 0.01 or adj["mean"] >= 0.0:
        v_step = "EXPLAINED_BY_CONTINUOUS_FACTORS"
    elif neg_ok(adj):
        v_step = "RESIDUAL_DISCRETE_STEP"
    else:
        v_step = "EXPLAINED_BY_CONTINUOUS_FACTORS"
    return v_agc, v_dep, v_step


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
    rows_065: list[dict] = []
    rows_085: list[dict] = []
    rows_jc: list[dict] = []
    rows_sel: list[dict] = []
    n_btab = n_missing = n_seg_fail = n_clicks_valid = 0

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
            meta = {
                "tag": tg,
                "date": tg[:8],
                "filt1": r.get("filtBool1") == "TRUE",
                "buzztype": r.get("buzztype", "NA"),
                "pre_son": t1 < fs,
            }
            pc = precompute_rate(c_sub)
            if pc is None:
                n_seg_fail += 1
                continue
            kp_p, ici_p, rate_p, tmid_p = pc
            p90_r = float(np.percentile(rate_p, 90))
            segs: dict[float, tuple[np.ndarray, np.ndarray, float, float] | None] = {}
            for fr in (0.75, 0.65, 0.85):
                hi = np.flatnonzero(rate_p >= fr * p90_r)
                segs[fr] = (kp_p, ici_p, float(tmid_p[hi[0]]), float(tmid_p[hi[-1]])) if len(hi) else None
            if segs[0.75] is None:
                n_seg_fail += 1
                continue
            a75 = analyze_buzz(c_sub, p_sub, k_sub, frac=0.75, jump_clean=False, seg=segs[0.75])
            if a75 is None:
                n_seg_fail += 1
                continue
            n_clicks_valid += int(a75["n_valid"])
            rows_075.append({**meta, **a75})
            if segs[0.65] is not None:
                a65 = analyze_buzz(c_sub, p_sub, k_sub, frac=0.65, jump_clean=False, seg=segs[0.65])
                if a65 is not None:
                    rows_065.append({**meta, **a65})
            if segs[0.85] is not None:
                a85 = analyze_buzz(c_sub, p_sub, k_sub, frac=0.85, jump_clean=False, seg=segs[0.85])
                if a85 is not None:
                    rows_085.append({**meta, **a85})
            ajc = analyze_buzz(c_sub, p_sub, k_sub, frac=0.75, jump_clean=True, seg=segs[0.75])
            if ajc is not None:
                rows_jc.append({**meta, **ajc})
            asl = analyze_buzz(c_sub, s_sub, k_sub, frac=0.75, jump_clean=False, seg=segs[0.75])
            if asl is not None:
                rows_sel.append({**meta, **asl})

    rng = np.random.default_rng(SEED)
    p1_cols = ("d_plat", "d_term", "r2_m0", "b_ici", "b_time", "d_plat_adj", "d_term_adj", "r2_m1", "d_plat_drop")
    p2_cols = ("b_ici_ramp", "b_time_ramp", "b_ici_plat", "b_time_plat", "b_ici_term", "b_time_term", "b_ici_term_minus_ramp")
    p3_cols = ("b_fd", "r_k-2", "r_k-1", "r_k+0", "r_k+1", "r_k+2", "r_asym")
    g_cols = ("b_ici", "b_time", "d_plat", "d_plat_adj", "b_ici_plat", "b_time_plat", "b_fd")

    part1 = summarize_block(rows_075, p1_cols, rng)
    part2 = summarize_block(rows_075, p2_cols, rng)
    part3 = summarize_block(rows_075, p3_cols, rng)
    v_agc, v_dep, v_step = compute_verdicts(part1, part2, part3)

    g1_pre = summarize_block([r for r in rows_075 if r["pre_son"]], g_cols, rng)
    g2_filt = summarize_block([r for r in rows_075 if r["filt1"]], g_cols, rng)
    g2_types = {}
    for bt in ("shallow-sparse", "mid-active", "deep", "deep-descent"):
        sub = [r for r in rows_075 if r["filt1"] and r["buzztype"] == bt]
        if len(sub) >= 20:
            g2_types[bt] = summarize_block(sub, ("b_ici", "b_time", "d_plat", "d_plat_adj", "b_ici_plat", "b_fd"), rng)
    g3_jc = summarize_block(rows_jc, ("b_ici", "b_time", "d_plat", "d_plat_adj", "b_ici_plat", "b_fd", "r_k-1", "r_k+0", "r_k+1", "r_asym"), rng)
    g3_sel = summarize_block(rows_sel, ("b_ici", "b_time", "d_plat", "d_plat_adj", "b_ici_plat", "b_fd"), rng)
    g4 = {
        "frac_065": summarize_block(rows_065, ("b_ici", "b_time", "d_plat", "d_plat_adj", "b_ici_plat", "b_time_plat", "b_fd"), rng),
        "frac_085": summarize_block(rows_085, ("b_ici", "b_time", "d_plat", "d_plat_adj", "b_ici_plat", "b_time_plat", "b_fd"), rng),
    }

    return {
        "verdict_agc": v_agc,
        "verdict_depletion": v_dep,
        "verdict_phase_step": v_step,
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
            "n_segmented_buzzes": len(rows_075),
            "n_valid_clicks_sum": n_clicks_valid,
            "n_part1_buzzes": part1["b_ici"]["n_buzzes"],
            "n_pre_son_buzzes": sum(1 for r in rows_075 if r["pre_son"]),
            "n_filt1_buzzes": sum(1 for r in rows_075 if r["filt1"]),
        },
        "part1_joint": part1,
        "part2_within_phase": part2,
        "part3_fd_and_lag": part3,
        "g1_preson": g1_pre,
        "g2_filt1": g2_filt,
        "g2_by_buzztype": g2_types,
        "g3_jump_cleaned": g3_jc,
        "g3_sel90": g3_sel,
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
    p1, p2, p3 = res["part1_joint"], res["part2_within_phase"], res["part3_fd_and_lag"]
    print(f"VERDICTS: {res['verdict_agc']} | {res['verdict_depletion']} | {res['verdict_phase_step']}")
    print(f"P1 b_ici={p1['b_ici']['mean']:+.3f} dB/dec (p_tag={p1['b_ici']['p_tag']:.4f}, p_date={p1['b_ici']['p_date']:.4f}) b_time={p1['b_time']['mean']:+.3f} dB (p_tag={p1['b_time']['p_tag']:.4f}, p_date={p1['b_time']['p_date']:.4f})")
    print(f"P1 d_plat={p1['d_plat']['mean']:+.3f} -> d_plat_adj={p1['d_plat_adj']['mean']:+.3f} (att={p1['attenuation_pct']:.1f}%, p_tag={p1['d_plat_adj']['p_tag']:.4f}) R2: {p1['r2_m0']['mean']:.3f} -> {p1['r2_m1']['mean']:.3f}")
    print(f"P2 b_ici_plat={p2['b_ici_plat']['mean']:+.3f} (p_tag={p2['b_ici_plat']['p_tag']:.4f}) b_time_plat={p2['b_time_plat']['mean']:+.3f} (p_tag={p2['b_time_plat']['p_tag']:.4f}) b_ici_ramp={p2['b_ici_ramp']['mean']:+.3f} b_ici_term={p2['b_ici_term']['mean']:+.3f}")
    print(f"P3 b_fd={p3['b_fd']['mean']:+.3f} (p_tag={p3['b_fd']['p_tag']:.4f}) r(-1)={p3['r_k-1']['mean']:+.4f} r(0)={p3['r_k+0']['mean']:+.4f} r(+1)={p3['r_k+1']['mean']:+.4f} r_asym={p3['r_asym']['mean']:+.4f} (p_tag={p3['r_asym']['p_tag']:.4f})")


if __name__ == "__main__":
    main()
