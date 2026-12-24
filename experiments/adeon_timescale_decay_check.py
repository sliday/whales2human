#!/usr/bin/env python3
"""Independent companion verifier and sensitivity suite for experiments/adeon_timescale_decay.py.

Imports nothing from adeon_timescale_decay.py. Re-implements pair construction, L2 logistic
regression (L-BFGS-B), exact Mann-Whitney AUC (scipy.stats.rankdata), and exact 2^N whole-date
sign-flip (itertools.product) on top of merged T-1435 adeon_attribution_check.py (`flac -dc`
24-bit WAV pipe, strict=True 6-DOF calibration, independent mono-Ch1 features, and both
`primary1060` and `#1060` blind 3D tracker `checker1060`).

Checks BOTH aggregate AND per-date parity, and executes all post-hoc scripted sensitivities:
  1. Pre-matching vs evaluated non-overlapping track counts; fixed ±10 s + span-overlap control
  2. Strict both-endpoints simultaneous-track control (both tracks active at BOTH t_i and t_j, ±10 s)
  3. Single frozen SHORT-trained LODO model evaluated across SHORT -> MEDIUM -> LONG
  4. 1:1 dt-matched SHORT (0.25 s bins), equal-date training weights, and per-date RNG re-seeding
  5. Track-composition-balanced comparison matching per-track / ordered-track-pair counts across SHORT & LONG
  6. True leave-one-date-out refit deletion ranges + drop_2019_05_01 + exclude_adeon4_sav
  7. Raw feature & 3D-DOA angular drift, in-band 2.0-7.5 kHz (`M_SPEC_BP`), and `checker1060` cross-tracker

Usage:
  python3 -I experiments/adeon_timescale_decay_check.py --adeon-dir "$ADEON_DIR" \
    --sha256 experiments/adeon-listener.sha256 --primary-json experiments/adeon-timescale-decay.json \
    --out-json experiments/adeon-timescale-decay-check.json
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import pathlib
import sys
import time
from collections import defaultdict

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata
from scipy.stats import t as student_t

_THIS_DIR = str(pathlib.Path(__file__).resolve().parent)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)
import adeon_attribution_check as aac  # noqa: E402
import adeon_listener as al  # noqa: E402

SEED = 42
MIN_PAIRS = 50
FILE_PRECAP = 6000
MAX_CAP = 4000
L2 = 1.0


def auc_mw(y: np.ndarray, s: np.ndarray) -> float:
    y = np.asarray(y, dtype=int)
    n1, n0 = int(np.sum(y == 1)), int(np.sum(y == 0))
    if n1 == 0 or n0 == 0:
        return 0.5
    r = rankdata(s)
    return float((np.sum(r[y == 1]) - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def fit_lbfgs(X: np.ndarray, y: np.ndarray, sw: np.ndarray | None = None) -> tuple[np.ndarray, float, np.ndarray, np.ndarray]:
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd = np.where(sd > 1e-9, sd, 1.0)
    Xs = (X - mu) / sd
    Xa = np.c_[Xs, np.ones(len(Xs))]
    if sw is None:
        n1, n0 = int(np.sum(y == 1)), int(np.sum(y == 0))
        sw = np.where(y == 1, 0.5 / max(1, n1), 0.5 / max(1, n0)) * len(y)

    scale = float(len(y))

    def obj(w):
        z = Xa @ w
        p = expit(z)
        loss = float(np.sum(sw * (np.logaddexp(0.0, z) - y * z)) + 0.5 * L2 * np.sum(w[:-1] ** 2) + 0.5e-6 * w[-1] ** 2) / scale
        grad = (Xa.T @ (sw * (p - y)) + np.r_[L2 * w[:-1], 1e-6 * w[-1]]) / scale
        return loss, grad

    res = minimize(obj, np.zeros(Xa.shape[1]), jac=True, method="L-BFGS-B", options={"ftol": 1e-11, "gtol": 1e-8})
    if not res.success:
        raise RuntimeError(f"L-BFGS-B did not converge: {res.message}")
    return res.x[:-1], float(res.x[-1]), mu, sd


def pred_prob(X: np.ndarray, w: np.ndarray, b: float, mu: np.ndarray, sd: np.ndarray) -> np.ndarray:
    return expit(((X - mu) / sd) @ w + b)


def sign_flip_exact(vals: list[float]) -> float:
    n = len(vals)
    if n == 0:
        raise ValueError("sign_flip_exact requires non-empty input")
    obs = abs(sum(vals) / n)
    ge = sum(1 for sg in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(a * b for a, b in zip(sg, vals)) / n) >= obs - 1e-12)
    return ge / (2 ** n)


def ci95(vals: list[float]) -> list[float]:
    x = np.asarray(vals, dtype=np.float64)
    n = len(x)
    if n < 2:
        raise ValueError(f"ci95 requires at least 2 observations, got {n}")
    m = float(np.mean(x))
    half = float(student_t.ppf(0.975, n - 1)) * float(np.std(x, ddof=1) / math.sqrt(n))
    return [m - half, m + half]


def ang_deg(u1: np.ndarray, u2: np.ndarray) -> float:
    return float(math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(u1, u2)))))))


def build_date_records(audio_dir: pathlib.Path, sha_path: pathlib.Path, tracker_backend: str) -> tuple[dict, str, bool]:
    sha_map = aac.load_sha256_manifest(sha_path)
    specs = al.HOLDOUT_MANIFEST
    file_records, _, calib_all_ok, decoder = aac.extract_cohort_3d_tracks(specs, audio_dir, sha_map, tracker_backend=tracker_backend)
    if not calib_all_ok:
        raise RuntimeError(f"6-DOF calibration failed under {tracker_backend}")

    by_date = {}
    for rec in file_records:
        sw_tracks = rec["sw_tracks"]
        if len(sw_tracks) < 2:
            continue
        spans = {wi: (float(w["ts"][0]), float(w["ts"][-1])) for wi, w in enumerate(sw_tracks)}
        rows = []
        for wi, w in enumerate(sw_tracks):
            s_idxs = np.round(w["ts"] * aac.FS).astype(np.int64)
            feats = aac.extract_click_ch1_features(s_idxs, rec["x_raw0"], rec["x_bp0"], rec["env0"])
            for k in range(len(w["ts"])):
                rows.append(dict(
                    t=float(w["ts"][k]),
                    whale=wi,
                    u=w["us"][k],
                    pk=float(feats["amp_pk_db"][k]),
                    rms=float(feats["amp_rms_db"][k]),
                    sf=feats["spec_full"][k],
                    sb=feats["spec_bp"][k],
                    cent=float(feats["cent_bp"][k]),
                    ipi_e=float(feats["ipi_env_ms"][k]),
                    ipi_c=float(feats["ipi_cep_ms"][k]),
                ))
        rows.sort(key=lambda z: z["t"])
        if len(rows) >= 30:
            by_date[rec["date"]] = dict(
                clicks=rows,
                mp=rec["mp_pairs"],
                spans=spans,
                site=rec["site"],
                dep=f"{rec['deployment']}_{rec['site']}",
            )
    return by_date, decoder, calib_all_ok


def pair_vec(a: dict, b: dict) -> np.ndarray:
    c_full = 1.0 - float(np.clip(np.dot(a["sf"], b["sf"]) / (np.linalg.norm(a["sf"]) * np.linalg.norm(b["sf"]) + 1e-12), -1.0, 1.0))
    c_bp = 1.0 - float(np.clip(np.dot(a["sb"], b["sb"]) / (np.linalg.norm(a["sb"]) * np.linalg.norm(b["sb"]) + 1e-12), -1.0, 1.0))
    return np.array([
        abs(b["pk"] - a["pk"]),
        abs(b["rms"] - a["rms"]),
        c_full,
        float(np.linalg.norm(b["sf"] - a["sf"])),
        c_bp,
        float(np.linalg.norm(b["sb"] - a["sb"])),
        abs(b["cent"] - a["cent"]),
        abs(b["ipi_e"] - a["ipi_e"]),
        abs(b["ipi_c"] - a["ipi_c"]),
    ], dtype=np.float64)


def build_regime(
    by_date: dict,
    dmin: float,
    dmax: float,
    mdt: bool,
    ov_w: float,
    require_span_overlap: bool = False,
    require_both_endpoints_active: bool = False,
    reseed_per_date: bool = False,
) -> tuple[dict, dict]:
    rng_shared = np.random.default_rng(SEED)
    dd = {}
    stats_by_date: dict[str, dict[str, int]] = {}
    for d_str, fobj in sorted(by_date.items()):
        rng = np.random.default_rng(SEED) if reseed_per_date else rng_shared
        cs, mp, spans = fobj["clicks"], fobj["mp"], fobj["spans"]
        n = len(cs)
        ts = np.array([c["t"] for c in cs], float)
        ws = np.array([c["whale"] for c in cs], int)
        ov = np.zeros(n, dtype=bool)
        for i in range(n):
            lo = int(np.searchsorted(ts, ts[i] - ov_w, "left"))
            hi = int(np.searchsorted(ts, ts[i] + ov_w, "right"))
            for j in range(lo, hi):
                if ws[j] != ws[i] and (ws[i], ws[j]) not in mp and ang_deg(cs[i]["u"], cs[j]["u"]) >= 15.0:
                    ov[i] = True
                    break
        pi, ni = [], []
        for i in np.where(ov)[0]:
            lo = int(np.searchsorted(ts, ts[i] + dmin, "left"))
            hi = int(np.searchsorted(ts, ts[i] + dmax, "right"))
            for j in range(lo, hi):
                if not ov[j]:
                    continue
                if ws[j] == ws[i]:
                    pi.append((i, j))
                elif (ws[i], ws[j]) not in mp and ang_deg(cs[i]["u"], cs[j]["u"]) >= 15.0:
                    sa, sb = spans[ws[i]], spans[ws[j]]
                    if require_span_overlap and min(sa[1], sb[1]) < max(sa[0], sb[0]):
                        continue
                    if require_both_endpoints_active:
                        ti, tj = cs[i]["t"], cs[j]["t"]
                        if not (sb[0] <= ti <= sb[1] and sa[0] <= tj <= sa[1]):
                            continue
                    ni.append((i, j))
        if not pi or not ni:
            continue
        if len(pi) > FILE_PRECAP:
            pi = [pi[k] for k in rng.choice(len(pi), FILE_PRECAP, replace=False)]
        if len(ni) > FILE_PRECAP:
            ni = [ni[k] for k in rng.choice(len(ni), FILE_PRECAP, replace=False)]
        d_stats = dict(
            pre_match_non_ov_neg=0,
            pre_match_tot_neg=0,
            eval_non_ov_neg=0,
            eval_outside_shared_span_neg=0,
            eval_tot_neg=0,
        )
        for i, j in ni:
            d_stats["pre_match_tot_neg"] += 1
            sa, sb = spans[ws[i]], spans[ws[j]]
            if min(sa[1], sb[1]) < max(sa[0], sb[0]):
                d_stats["pre_match_non_ov_neg"] += 1
        pf = [pair_vec(cs[i], cs[j]) for i, j in pi]
        pd = [cs[j]["t"] - cs[i]["t"] for i, j in pi]
        pang = [ang_deg(cs[i]["u"], cs[j]["u"]) for i, j in pi]
        ptp = [(ws[i], ws[j]) for i, j in pi]
        nf = [pair_vec(cs[i], cs[j]) for i, j in ni]
        nd = [cs[j]["t"] - cs[i]["t"] for i, j in ni]
        nang = [ang_deg(cs[i]["u"], cs[j]["u"]) for i, j in ni]
        ntp = [(ws[i], ws[j]) for i, j in ni]
        if len(pf) < MIN_PAIRS or len(nf) < MIN_PAIRS:
            continue
        if mdt:
            bw = 2.0 if dmax > 3.0 else 0.25
            pb, nb = {}, {}
            for k, dv in enumerate(pd):
                pb.setdefault(int(dv // bw), []).append(k)
            for k, dv in enumerate(nd):
                nb.setdefault(int(dv // bw), []).append(k)
            mpi, mni = [], []
            for bk in sorted(set(pb) & set(nb)):
                cnt = min(len(pb[bk]), len(nb[bk]))
                mpi.extend(rng.choice(pb[bk], cnt, replace=False).tolist())
                mni.extend(rng.choice(nb[bk], cnt, replace=False).tolist())
            if len(mpi) < MIN_PAIRS:
                continue
            if len(mpi) > MAX_CAP:
                sel = rng.choice(len(mpi), MAX_CAP, replace=False)
                mpi, mni = [mpi[k] for k in sel], [mni[k] for k in sel]
            sel_ni = [ni[k] for k in mni]
            dd[d_str] = dict(
                X=np.vstack([pf[k] for k in mpi] + [nf[k] for k in mni]),
                y=np.array([1] * len(mpi) + [0] * len(mni), int),
                dt=np.array([pd[k] for k in mpi] + [nd[k] for k in mni], float),
                ang_pos=np.array([pang[k] for k in mpi], float),
                ang_neg=np.array([nang[k] for k in mni], float),
                tp=[ptp[k] for k in mpi] + [ntp[k] for k in mni],
            )
        else:
            sel_p = rng.choice(len(pf), MAX_CAP, replace=False).tolist() if len(pf) > MAX_CAP else list(range(len(pf)))
            sel_n = rng.choice(len(nf), MAX_CAP, replace=False).tolist() if len(nf) > MAX_CAP else list(range(len(nf)))
            sel_ni = [ni[k] for k in sel_n]
            dd[d_str] = dict(
                X=np.vstack([pf[k] for k in sel_p] + [nf[k] for k in sel_n]),
                y=np.array([1] * len(sel_p) + [0] * len(sel_n), int),
                dt=np.array([pd[k] for k in sel_p] + [nd[k] for k in sel_n], float),
                ang_pos=np.array([pang[k] for k in sel_p], float),
                ang_neg=np.array([nang[k] for k in sel_n], float),
                tp=[ptp[k] for k in sel_p] + [ntp[k] for k in sel_n],
            )
        for i, j in sel_ni:
            d_stats["eval_tot_neg"] += 1
            sa, sb = spans[ws[i]], spans[ws[j]]
            if min(sa[1], sb[1]) < max(sa[0], sb[0]):
                d_stats["eval_non_ov_neg"] += 1
            ti, tj = cs[i]["t"], cs[j]["t"]
            if not (sb[0] <= ti <= sb[1] and sa[0] <= tj <= sa[1]):
                d_stats["eval_outside_shared_span_neg"] += 1
        stats_by_date[d_str] = d_stats
    return dd, stats_by_date


def agg_stats(stats_by_date: dict[str, dict[str, int]], dates: list[str]) -> dict[str, int]:
    keys = (
        "pre_match_non_ov_neg",
        "pre_match_tot_neg",
        "eval_non_ov_neg",
        "eval_outside_shared_span_neg",
        "eval_tot_neg",
    )
    return {k: int(sum(stats_by_date[d][k] for d in dates if d in stats_by_date)) for k in keys}


def lodo_eval(
    dd: dict,
    cols: list[int],
    dates: list[str],
    equal_date_weights: bool = False,
    return_probs: bool = False,
) -> dict:
    if len(dates) < 2:
        raise ValueError(f"lodo_eval requires at least 2 dates, got {len(dates)}")
    out = {}
    for te in dates:
        tr_dates = [d for d in dates if d != te]
        Xtr = np.vstack([dd[d]["X"][:, cols] for d in tr_dates])
        ytr = np.concatenate([dd[d]["y"] for d in tr_dates])
        sw = None
        if equal_date_weights:
            ws = []
            for d in tr_dates:
                yd = dd[d]["y"]
                n1, n0 = int(np.sum(yd == 1)), int(np.sum(yd == 0))
                ws.append(np.where(yd == 1, 0.5 / max(1, n1), 0.5 / max(1, n0)))
            sw = np.concatenate(ws)
            sw = sw * (len(ytr) / float(np.sum(sw)))
        w, b, mu, sd = fit_lbfgs(Xtr, ytr, sw=sw)
        p = pred_prob(dd[te]["X"][:, cols], w, b, mu, sd)
        y = dd[te]["y"]
        ber = 0.5 * (float(np.mean(p[y == 1] < 0.5)) + float(np.mean(p[y == 0] >= 0.5)))
        out[te] = (ber, auc_mw(y, p), p) if return_probs else (ber, auc_mw(y, p))
    return out


def summarize_decay(sh_per: dict, lg_per: dict, dates: list[str]) -> dict:
    if len(dates) < 2:
        raise ValueError(f"summarize_decay requires at least 2 dates, got {len(dates)}")
    drops = [sh_per[d][1] - lg_per[d][1] for d in dates]
    rises = [lg_per[d][0] - sh_per[d][0] for d in dates]
    return dict(
        n_dates=len(dates),
        auc_short=float(np.mean([sh_per[d][1] for d in dates])),
        auc_long=float(np.mean([lg_per[d][1] for d in dates])),
        mean_auc_drop=float(np.mean(drops)),
        ci95_auc_drop=ci95(drops),
        p_auc=sign_flip_exact(drops),
        ber_short=float(np.mean([sh_per[d][0] for d in dates])),
        ber_long=float(np.mean([lg_per[d][0] for d in dates])),
        mean_ber_rise=float(np.mean(rises)),
        ci95_ber_rise=ci95(rises),
        p_ber=sign_flip_exact(rises),
        n_decayed=int(sum(v > 0 for v in drops)),
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--adeon-dir", type=pathlib.Path, required=True)
    ap.add_argument("--sha256", type=pathlib.Path, required=True)
    ap.add_argument("--primary-json", type=pathlib.Path, required=True)
    ap.add_argument("--out-json", type=pathlib.Path, required=True)
    args = ap.parse_args()

    t0 = time.time()
    prim = json.loads(args.primary_json.read_text())
    m_cols = {
        "M_AMP": [0, 1],
        "M_SPEC_16K": [2, 3, 4, 5, 6],
        "M_IPI_16K": [7, 8],
        "M_ACOUST_16K": list(range(9)),
    }
    m_cols_ext = {**m_cols, "M_SPEC_BP": [4, 5, 6]}

    # 1) Primary backend (primary1060) via flac -dc + strict=True cal + independent Ch1 features + L-BFGS-B
    by_date, decoder_p, _ = build_date_records(args.adeon_dir, args.sha256, "primary1060")
    dd_s, _ = build_regime(by_date, 0.05, 2.50, False, 10.0)
    dd_m, _ = build_regime(by_date, 5.0, 20.0, True, 20.0)
    dd_l, stats_l_by_d = build_regime(by_date, 20.0, 60.0, True, 60.0)
    both = sorted(set(dd_s) & set(dd_l))
    stats_l = agg_stats(stats_l_by_d, both)

    max_diff_amp_spec_agg = 0.0
    max_diff_amp_spec_per_date = 0.0
    max_diff_ipi_means = 0.0
    max_diff_ipi_secondary_diag = 0.0
    max_diff_ipi_per_date = 0.0
    max_ipi_per_date_where = ""
    per_model_diffs = {}
    n_checks_strict = 0
    n_checks_ipi_means = 0
    n_diag_ipi_secondary = 0
    lodo_p = {}
    lodo_probs_s = {}
    lodo_probs_l = {}
    dt_aucs_primary = {}

    for rn, dd in (("SHORT", dd_s), ("MEDIUM", dd_m), ("LONG", dd_l)):
        dates = sorted(dd.keys())
        if dates != prim["regimes"][rn]["dates"]:
            raise RuntimeError(f"{rn} date mismatch: {dates}")
        dt_aucs_primary[rn] = float(np.mean([auc_mw(dd[d]["y"], dd[d]["dt"]) for d in dates]))
        lodo_p[rn] = {}
        for mn, cols in m_cols.items():
            need_p = rn in ("SHORT", "LONG") and mn in ("M_AMP", "M_SPEC_16K", "M_ACOUST_16K")
            per_raw = lodo_eval(dd, cols, dates, return_probs=need_p)
            per = {d: (v[0], v[1]) for d, v in per_raw.items()}
            if need_p and rn == "SHORT":
                lodo_probs_s[mn] = {d: v[2] for d, v in per_raw.items()}
            if need_p and rn == "LONG":
                lodo_probs_l[mn] = {d: v[2] for d, v in per_raw.items()}
            for d in dates:
                n1_chk, n0_chk = int(np.sum(dd[d]["y"] == 1)), int(np.sum(dd[d]["y"] == 0))
                pd_ref = prim["regimes"][rn]["lodo"][mn]["per_date"][d]
                if n1_chk != pd_ref["n1"] or n0_chk != pd_ref["n0"]:
                    raise RuntimeError(f"{rn}.{mn}@{d} pair count mismatch: ({n1_chk},{n0_chk}) vs ({pd_ref['n1']},{pd_ref['n0']})")
                n_checks_strict += 2
            bers_d = [per[d][0] for d in dates]
            aucs_d = [per[d][1] for d in dates]
            m_ber = float(np.mean(bers_d))
            m_auc = float(np.mean(aucs_d))
            c_ber = ci95(bers_d)
            c_auc = ci95(aucs_d)
            ref_lodo = prim["regimes"][rn]["lodo"][mn]
            d_ber = abs(m_ber - ref_lodo["mean_ber"])
            d_auc = abs(m_auc - ref_lodo["mean_auc"])
            d_ci = max(
                abs(c_ber[0] - ref_lodo["ci95_ber"][0]),
                abs(c_ber[1] - ref_lodo["ci95_ber"][1]),
                abs(c_auc[0] - ref_lodo["ci95_auc"][0]),
                abs(c_auc[1] - ref_lodo["ci95_auc"][1]),
            )
            pd_ber, pd_ber_d = max((abs(per[d][0] - ref_lodo["per_date"][d]["ber"]), d) for d in dates)
            pd_auc, pd_auc_d = max((abs(per[d][1] - ref_lodo["per_date"][d]["auc"]), d) for d in dates)
            per_model_diffs[f"{rn}.{mn}"] = dict(
                d_ber=d_ber,
                d_auc=d_auc,
                d_ci=d_ci,
                max_per_date_ber=pd_ber,
                max_per_date_ber_at=pd_ber_d,
                max_per_date_auc=pd_auc,
                max_per_date_auc_at=pd_auc_d,
            )
            if mn in ("M_AMP", "M_SPEC_16K"):
                max_diff_amp_spec_agg = max(max_diff_amp_spec_agg, d_ber, d_auc, d_ci)
                max_diff_amp_spec_per_date = max(max_diff_amp_spec_per_date, pd_ber, pd_auc)
                n_checks_strict += 6 + 2 * len(dates)
            else:
                max_diff_ipi_means = max(max_diff_ipi_means, d_ber, d_auc)
                max_diff_ipi_secondary_diag = max(max_diff_ipi_secondary_diag, d_ci)
                n_checks_ipi_means += 2
                n_diag_ipi_secondary += 4 + 2 * len(dates)
                if pd_ber > max_diff_ipi_per_date:
                    max_diff_ipi_per_date = pd_ber
                    max_ipi_per_date_where = f"{rn}.{mn}.ber@{pd_ber_d}"
                if pd_auc > max_diff_ipi_per_date:
                    max_diff_ipi_per_date = pd_auc
                    max_ipi_per_date_where = f"{rn}.{mn}.auc@{pd_auc_d}"
            lodo_p[rn][mn] = per
        if rn in ("MEDIUM", "LONG"):
            d_dt = abs(dt_aucs_primary[rn] - prim["regimes"][rn]["dt_sanity_auc_mean"])
            max_diff_amp_spec_agg = max(max_diff_amp_spec_agg, d_dt)
            per_model_diffs[f"{rn}.dt_sanity_auc"] = d_dt
            n_checks_strict += 1

    dt_ok_chk = bool(0.48 <= dt_aucs_primary["MEDIUM"] <= 0.52 and 0.48 <= dt_aucs_primary["LONG"] <= 0.52)
    for mn in m_cols:
        s = summarize_decay(lodo_p["SHORT"][mn], lodo_p["LONG"][mn], both)
        ref_dec = prim["decay_tests"][mn]
        drops_d = [lodo_p["SHORT"][mn][d][1] - lodo_p["LONG"][mn][d][1] for d in both]
        ble_drop = float(np.mean([lodo_p["SHORT"][mn][d][1] - lodo_p["LONG"][mn][d][1] for d in both if by_date[d]["site"] == "BLE"]))
        sav_drop = float(np.mean([lodo_p["SHORT"][mn][d][1] - lodo_p["LONG"][mn][d][1] for d in both if by_date[d]["site"] == "SAV"]))
        del_m = [float(np.mean([drops_d[k] for k in range(len(drops_d)) if k != i])) for i in range(len(drops_d))]
        max_lev = max(abs(m - s["mean_auc_drop"]) / abs(s["mean_auc_drop"]) for m in del_m) if abs(s["mean_auc_drop"]) > 1e-12 else 0.0
        exp_verdict = "PASS_DECAY" if (len(both) >= 10 and dt_ok_chk and s["mean_auc_drop"] >= 0.10 and s["p_auc"] < 0.05) else "FAIL_OR_UNDERPOWERED"
        if exp_verdict != ref_dec["verdict"]:
            raise RuntimeError(f"DECAY.{mn} verdict mismatch: {exp_verdict} vs {ref_dec['verdict']}")
        if s["n_decayed"] != ref_dec["n_decayed"]:
            raise RuntimeError(f"DECAY.{mn} n_decayed mismatch: {s['n_decayed']} vs {ref_dec['n_decayed']}")
        n_checks_strict += 2
        d_drop = abs(s["mean_auc_drop"] - ref_dec["mean_auc_drop"])
        d_rise = abs(s["mean_ber_rise"] - ref_dec["mean_ber_rise"])
        d_p = max(abs(s["p_auc"] - ref_dec["p_auc"]), abs(s["p_ber"] - ref_dec["p_ber"]))
        d_ci_d = max(abs(s["ci95_auc_drop"][0] - ref_dec["ci95_auc_drop"][0]), abs(s["ci95_auc_drop"][1] - ref_dec["ci95_auc_drop"][1]))
        d_ci_b = max(abs(s["ci95_ber_rise"][0] - ref_dec["ci95_ber_rise"][0]), abs(s["ci95_ber_rise"][1] - ref_dec["ci95_ber_rise"][1]))
        d_site = max(abs(ble_drop - ref_dec["ble_mean_drop"]), abs(sav_drop - ref_dec["sav_mean_drop"]))
        d_lev = max(
            abs(min(del_m) - ref_dec["posthoc_date_deletion_range"][0]),
            abs(max(del_m) - ref_dec["posthoc_date_deletion_range"][1]),
            abs(max_lev - ref_dec["max_leverage"]),
        )
        per_model_diffs[f"DECAY.{mn}"] = dict(
            d_drop=d_drop,
            d_rise=d_rise,
            d_p=d_p,
            d_ci_drop=d_ci_d,
            d_ci_ber=d_ci_b,
            d_site=d_site,
            d_lev=d_lev,
            verdict_match=True,
        )
        if mn in ("M_AMP", "M_SPEC_16K"):
            max_diff_amp_spec_agg = max(max_diff_amp_spec_agg, d_drop, d_rise, d_p, d_ci_d, d_ci_b, d_site, d_lev)
            n_checks_strict += 13
        else:
            max_diff_ipi_means = max(max_diff_ipi_means, d_drop, d_rise)
            max_diff_ipi_secondary_diag = max(max_diff_ipi_secondary_diag, d_p, d_ci_d, d_ci_b, d_site, d_lev)
            n_checks_ipi_means += 2
            n_diag_ipi_secondary += 11

    tol_amp_spec = 1e-4
    tol_ipi_means = 1e-2  # covers documented T-1435 Hanning vs untapered cepstrum diff (incl. opposite-sign BER rise 5.13e-3)
    if max_diff_amp_spec_agg >= tol_amp_spec or max_diff_amp_spec_per_date >= tol_amp_spec:
        raise RuntimeError(f"M_AMP/M_SPEC/dt discrepancy too large: agg={max_diff_amp_spec_agg}, per_date={max_diff_amp_spec_per_date}")
    if max_diff_ipi_means >= tol_ipi_means:
        raise RuntimeError(f"M_IPI/M_ACOUST mean discrepancy too large: {max_diff_ipi_means} >= {tol_ipi_means}")
    print(
        f"[OK] primary1060 parity ({decoder_p}, {n_checks_strict} strict M_AMP/M_SPEC/dt/count/verdict checks + "
        f"{n_checks_ipi_means} IPI-mean checks + {n_diag_ipi_secondary} IPI secondary diagnostics: "
        f"M_AMP/M_SPEC/dt agg={max_diff_amp_spec_agg:.2e} per_date={max_diff_amp_spec_per_date:.2e}, "
        f"IPI-inc means={max_diff_ipi_means:.2e} secondary_diag={max_diff_ipi_secondary_diag:.4f} "
        f"per_date={max_diff_ipi_per_date:.4f} at {max_ipi_per_date_where})",
        flush=True,
    )

    # 2) Post-hoc scripted sensitivities
    sens = dict(
        primary_short_dt_sanity_auc_mean=dt_aucs_primary["SHORT"],
        primary_long_neg_overlap_stats=stats_l,
    )

    # 2a) Fixed ±10s overlap + any-time track-span overlap (0 non-overlapping tracks, still allows clicks outside shared span)
    dd_l_span, stats_span_by_d = build_regime(by_date, 20.0, 60.0, True, 10.0, require_span_overlap=True)
    both_span = sorted(set(dd_s) & set(dd_l_span))
    stats_span = agg_stats(stats_span_by_d, both_span)
    if stats_span["eval_non_ov_neg"] != 0:
        raise RuntimeError("Non-overlapping tracks leaked into span-overlap control")
    sh_bp = lodo_eval(dd_s, m_cols_ext["M_SPEC_BP"], both)
    lg_bp_pr = lodo_eval(dd_l, m_cols_ext["M_SPEC_BP"], both)
    lg_bp_span = lodo_eval(dd_l_span, m_cols_ext["M_SPEC_BP"], both_span)
    sens["fixed_10s_any_span_overlap"] = dict(
        n_dates=len(both_span),
        neg_overlap_stats=stats_span,
        dt_sanity_auc_mean=float(np.mean([auc_mw(dd_l_span[d]["y"], dd_l_span[d]["dt"]) for d in both_span])),
        models={
            **{mn: summarize_decay(lodo_p["SHORT"][mn], lodo_eval(dd_l_span, m_cols[mn], both_span), both_span) for mn in ("M_AMP", "M_SPEC_16K", "M_ACOUST_16K")},
            "M_SPEC_BP": summarize_decay(sh_bp, lg_bp_span, both_span),
        },
    )
    sens["inband_spec_bp_primary_regimes"] = summarize_decay(sh_bp, lg_bp_pr, both)

    # 2b) Stricter both-endpoints active simultaneous-track control (both tracks span BOTH t_i and t_j, ±10s)
    dd_s_end, stats_s_end_by_d = build_regime(by_date, 0.05, 2.50, False, 10.0, require_both_endpoints_active=True)
    dd_l_end, stats_l_end_by_d = build_regime(by_date, 20.0, 60.0, True, 10.0, require_both_endpoints_active=True)
    both_end = sorted(set(dd_s_end) & set(dd_l_end))
    stats_s_end = agg_stats(stats_s_end_by_d, both_end)
    stats_l_end = agg_stats(stats_l_end_by_d, both_end)
    if stats_l_end["eval_outside_shared_span_neg"] != 0:
        raise RuntimeError("Outside-span negative pair leaked into both-endpoints control")
    strict_models = {}
    for mn in ("M_AMP", "M_SPEC_16K", "M_ACOUST_16K"):
        sh_e = lodo_eval(dd_s_end, m_cols[mn], both_end)
        lg_e = lodo_eval(dd_l_end, m_cols[mn], both_end)
        sm_e = summarize_decay(sh_e, lg_e, both_end)
        sm_e["per_date_auc_drop"] = {d: sh_e[d][1] - lg_e[d][1] for d in both_end}
        sm_e["per_date_auc_short_long"] = {d: [sh_e[d][1], lg_e[d][1]] for d in both_end}
        strict_models[mn] = sm_e
    sens["strict_both_endpoints_active_10s"] = dict(
        n_dates=len(both_end),
        dates=both_end,
        dropped_dates=sorted(set(both) - set(both_end)),
        short_neg_stats=stats_s_end,
        long_neg_stats=stats_l_end,
        dt_sanity_auc_mean=float(np.mean([auc_mw(dd_l_end[d]["y"], dd_l_end[d]["dt"]) for d in both_end])),
        models=strict_models,
    )

    # 2c) Single frozen SHORT-trained LODO model across ALL THREE regimes (SHORT -> MEDIUM -> LONG, primary & span-overlap)
    frozen_res = {}
    for target_name, dd_tgt in (("primary_MEDIUM", dd_m), ("primary_LONG", dd_l), ("span_ov10_LONG", dd_l_span)):
        d_list = sorted(set(dd_s) & set(dd_tgt))
        frozen_res[target_name] = {}
        for mn in ("M_AMP", "M_SPEC_16K", "M_ACOUST_16K"):
            cols = m_cols[mn]
            per_sh, per_tg = {}, {}
            for te in d_list:
                w, b, mu, sd = fit_lbfgs(np.vstack([dd_s[d]["X"][:, cols] for d in d_list if d != te]), np.concatenate([dd_s[d]["y"] for d in d_list if d != te]))
                for tgt_dd, dst in ((dd_s, per_sh), (dd_tgt, per_tg)):
                    p = pred_prob(tgt_dd[te]["X"][:, cols], w, b, mu, sd)
                    y = tgt_dd[te]["y"]
                    dst[te] = (0.5 * (float(np.mean(p[y == 1] < 0.5)) + float(np.mean(p[y == 0] >= 0.5))), auc_mw(y, p))
            frozen_res[target_name][mn] = summarize_decay(per_sh, per_tg, d_list)
    sens["frozen_short_model"] = frozen_res

    # 2d) 1:1 dt-matched SHORT, equal-date training weights, and per-date RNG re-seeding
    dd_s_dt, _ = build_regime(by_date, 0.05, 2.50, True, 10.0)
    both_sdt = sorted(set(dd_s_dt) & set(dd_l))
    sens["dt_matched_short"] = dict(
        n_dates=len(both_sdt),
        short_dt_sanity_auc_mean=float(np.mean([auc_mw(dd_s_dt[d]["y"], dd_s_dt[d]["dt"]) for d in both_sdt])),
        models={mn: summarize_decay(lodo_eval(dd_s_dt, m_cols[mn], both_sdt), lodo_eval(dd_l, m_cols[mn], both_sdt), both_sdt) for mn in ("M_AMP", "M_SPEC_16K", "M_ACOUST_16K")},
    )
    sens["equal_date_train_weights"] = {
        mn: summarize_decay(lodo_eval(dd_s, m_cols[mn], both, equal_date_weights=True), lodo_eval(dd_l, m_cols[mn], both, equal_date_weights=True), both)
        for mn in ("M_AMP", "M_SPEC_16K", "M_ACOUST_16K")
    }
    dd_s_reseed, _ = build_regime(by_date, 0.05, 2.50, False, 10.0, reseed_per_date=True)
    dd_l_reseed, _ = build_regime(by_date, 20.0, 60.0, True, 60.0, reseed_per_date=True)
    both_rs = sorted(set(dd_s_reseed) & set(dd_l_reseed))
    sens["per_date_rng_reseed"] = {
        mn: summarize_decay(lodo_eval(dd_s_reseed, m_cols[mn], both_rs), lodo_eval(dd_l_reseed, m_cols[mn], both_rs), both_rs)
        for mn in ("M_AMP", "M_SPEC_16K", "M_ACOUST_16K")
    }

    # 2e) Track-composition-balanced comparison (match exact ordered track-pair counts between SHORT & LONG using primary LODO probs)
    rng_bal = np.random.default_rng(SEED)
    bal_out = {}
    for mn in ("M_AMP", "M_SPEC_16K", "M_ACOUST_16K"):
        per_sh_b, per_lg_b, bal_dates = {}, {}, []
        for d in both:
            gs = defaultdict(list)
            gl = defaultdict(list)
            for idx, k_tp in enumerate(dd_s[d]["tp"]):
                gs[(int(dd_s[d]["y"][idx]), k_tp)].append(idx)
            for idx, k_tp in enumerate(dd_l[d]["tp"]):
                gl[(int(dd_l[d]["y"][idx]), k_tp)].append(idx)
            is_sel, il_sel = [], []
            for key in sorted(set(gs) & set(gl)):
                cnt = min(len(gs[key]), len(gl[key]))
                is_sel.extend(rng_bal.choice(gs[key], cnt, replace=False).tolist())
                il_sel.extend(rng_bal.choice(gl[key], cnt, replace=False).tolist())
            ys_b, ps_b = dd_s[d]["y"][is_sel], lodo_probs_s[mn][d][is_sel]
            yl_b, pl_b = dd_l[d]["y"][il_sel], lodo_probs_l[mn][d][il_sel]
            if not (np.any(ys_b == 1) and np.any(ys_b == 0) and np.any(yl_b == 1) and np.any(yl_b == 0)):
                continue
            bs = 0.5 * (float(np.mean(ps_b[ys_b == 1] < 0.5)) + float(np.mean(ps_b[ys_b == 0] >= 0.5)))
            bl = 0.5 * (float(np.mean(pl_b[yl_b == 1] < 0.5)) + float(np.mean(pl_b[yl_b == 0] >= 0.5)))
            per_sh_b[d] = (bs, auc_mw(ys_b, ps_b))
            per_lg_b[d] = (bl, auc_mw(yl_b, pl_b))
            bal_dates.append(d)
        if len(bal_dates) < 2:
            raise RuntimeError(f"track_pair_composition_balanced retained < 2 valid dates for {mn}: {len(bal_dates)}")
        summ = summarize_decay(per_sh_b, per_lg_b, bal_dates)
        summ["per_date_auc_drop"] = {d: per_sh_b[d][1] - per_lg_b[d][1] for d in bal_dates}
        bal_out[mn] = summ
    sens["track_pair_composition_balanced"] = bal_out

    # 2f) True leave-one-date-out refit deletion ranges (re-fitting 15-date LODO on checker features when omitting each date!)
    true_del = {}
    for mn in m_cols:
        cols = m_cols[mn]
        full_drop = float(np.mean([lodo_p["SHORT"][mn][d][1] - lodo_p["LONG"][mn][d][1] for d in both]))
        refit_means = {}
        for omit in both:
            sub = [d for d in both if d != omit]
            sh_sub = lodo_eval(dd_s, cols, sub)
            lg_sub = lodo_eval(dd_l, cols, sub)
            refit_means[omit] = float(np.mean([sh_sub[d][1] - lg_sub[d][1] for d in sub]))
        vals = list(refit_means.values())
        refit_lev = max(abs(v - full_drop) / abs(full_drop) for v in vals) if abs(full_drop) > 1e-12 else 0.0
        true_del[mn] = dict(
            feature_source="checker_ch1_untapered_cepstrum",
            full_drop=full_drop,
            min_drop=min(vals),
            max_drop=max(vals),
            max_leverage=float(refit_lev),
        )
    sens["true_lodo_refit_deletion_ranges"] = true_del

    # 2f-bis) Deployment-cluster exact 2^4 sign-flip sensitivity (4 pooled-calibration deployments)
    dep_groups = defaultdict(list)
    for d in both:
        dep_groups[by_date[d]["dep"]].append(d)
    dep_names = sorted(dep_groups.keys())
    dep_cluster = {}
    for mn in ("M_AMP", "M_SPEC_16K", "M_ACOUST_16K"):
        dep_drops = {
            dep: float(np.mean([lodo_p["SHORT"][mn][d][1] - lodo_p["LONG"][mn][d][1] for d in dep_groups[dep]]))
            for dep in dep_names
        }
        dv = [dep_drops[dep] for dep in dep_names]
        dep_cluster[mn] = dict(
            n_deployments=len(dep_names),
            mean_deployment_drop=float(np.mean(dv)),
            per_deployment_drop=dep_drops,
            n_decayed=int(sum(v > 0 for v in dv)),
            p_deploy_exact=sign_flip_exact(dv),
        )
    sens["deployment_cluster_sign_flip"] = dep_cluster

    # 2g) Raw feature & 3D angular drift
    drift = {}
    for lbl, dd in (("SHORT", dd_s), ("MEDIUM", dd_m), ("LONG_primary", dd_l), ("LONG_span_ov10", dd_l_span), ("LONG_both_endpoints_10s", dd_l_end)):
        ds_list = sorted(dd.keys())
        drift[lbl] = dict(
            n_dates=len(ds_list),
            same_pk_db_med=float(np.mean([np.median(dd[d]["X"][dd[d]["y"] == 1, 0]) for d in ds_list])),
            diff_pk_db_med=float(np.mean([np.median(dd[d]["X"][dd[d]["y"] == 0, 0]) for d in ds_list])),
            same_spec_full_cos_med=float(np.mean([np.median(dd[d]["X"][dd[d]["y"] == 1, 2]) for d in ds_list])),
            diff_spec_full_cos_med=float(np.mean([np.median(dd[d]["X"][dd[d]["y"] == 0, 2]) for d in ds_list])),
            same_spec_full_l2_med=float(np.mean([np.median(dd[d]["X"][dd[d]["y"] == 1, 3]) for d in ds_list])),
            diff_spec_full_l2_med=float(np.mean([np.median(dd[d]["X"][dd[d]["y"] == 0, 3]) for d in ds_list])),
            same_spec_bp_l2_med=float(np.mean([np.median(dd[d]["X"][dd[d]["y"] == 1, 5]) for d in ds_list])),
            diff_spec_bp_l2_med=float(np.mean([np.median(dd[d]["X"][dd[d]["y"] == 0, 5]) for d in ds_list])),
            same_3d_ang_deg_med=float(np.mean([np.median(dd[d]["ang_pos"]) for d in ds_list])),
            diff_3d_ang_deg_med=float(np.mean([np.median(dd[d]["ang_neg"]) for d in ds_list])),
        )
    sens["raw_feature_and_3d_drift"] = drift

    # 2h) True LODO refits: drop_2019_05_01 & exclude_adeon4_sav
    for label, drop_set in (
        ("drop_2019_05_01", {"2019-05-01"}),
        ("exclude_adeon4_sav", {d for d, obj in by_date.items() if obj["dep"] == "ADEON4_SAV"}),
    ):
        sub_d = [d for d in both if d not in drop_set]
        sens[label] = {
            mn: summarize_decay(lodo_eval(dd_s, m_cols[mn], sub_d), lodo_eval(dd_l, m_cols[mn], sub_d), sub_d)
            for mn in ("M_AMP", "M_SPEC_16K", "M_ACOUST_16K")
        }

    # 3) Cross-tracker verification on #1060 blind 3D tracker (`checker1060`)
    print("\n=== Running cross-tracker sensitivity on #1060 blind 3D tracker (checker1060) ===", flush=True)
    by_date_c, decoder_c, _ = build_date_records(args.adeon_dir, args.sha256, "checker1060")
    dd_sc, _ = build_regime(by_date_c, 0.05, 2.50, False, 10.0)
    dd_mc, _ = build_regime(by_date_c, 5.0, 20.0, True, 20.0)
    dd_lc, _ = build_regime(by_date_c, 20.0, 60.0, True, 60.0)
    both_c = sorted(set(dd_sc) & set(dd_lc))
    chk1060_out = dict(
        decoder=decoder_c,
        n_dates=len(both_c),
        dates=both_c,
        med_dt_sanity_auc_15d=float(np.mean([auc_mw(dd_mc[d]["y"], dd_mc[d]["dt"]) for d in both_c if d in dd_mc])),
        long_dt_sanity_auc_15d=float(np.mean([auc_mw(dd_lc[d]["y"], dd_lc[d]["dt"]) for d in both_c])),
        models={mn: summarize_decay(lodo_eval(dd_sc, m_cols[mn], both_c), lodo_eval(dd_lc, m_cols[mn], both_c), both_c) for mn in m_cols},
    )

    report = dict(
        primary_parity=dict(
            decoder=decoder_p,
            n_checks_strict_amp_spec_dt_counts_verdicts=n_checks_strict,
            n_checks_ipi_means=n_checks_ipi_means,
            n_diag_ipi_secondary_unchecked=n_diag_ipi_secondary,
            max_diff_amp_spec_dt_agg=max_diff_amp_spec_agg,
            max_diff_amp_spec_per_date=max_diff_amp_spec_per_date,
            tol_amp_spec_dt=tol_amp_spec,
            max_diff_ipi_means_checked=max_diff_ipi_means,
            tol_ipi_means=tol_ipi_means,
            max_diff_ipi_secondary_diag_unchecked=max_diff_ipi_secondary_diag,
            max_diff_ipi_per_date_diag_unchecked=max_diff_ipi_per_date,
            max_ipi_per_date_where=max_ipi_per_date_where,
            per_model_diffs=per_model_diffs,
            passed=True,
        ),
        post_hoc_sensitivities=sens,
        cross_tracker_checker1060=chk1060_out,
        elapsed_s=round(time.time() - t0, 1),
    )
    args.out_json.write_text(json.dumps(report, indent=2) + "\n")
    print(f"\n=== ALL CHECKS & SENSITIVITIES COMPLETED in {report['elapsed_s']}s ===")


if __name__ == "__main__":
    main()
