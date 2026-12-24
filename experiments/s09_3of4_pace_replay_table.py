"""Fast (<5 s) offline forecast and click-to-window replay script for T-1469 (S09 3-of-4 pace coupling).

Recomputes every reported forecast score, baseline, circular-shift permutation p-value,
reverse-time future-A placebo, leave-one-date-out jackknife, dominant-pair deletion,
trimmed-tail sensitivity, 4-of-4 vs 3-of-4 split, date-cluster bootstrap 95% CI, and
cluster-robust OLS beta_A directly from the committed derived summary table
experiments/s09-3of4-pace-rows.tsv without downloading any S09 audio.

When experiments/s09-3of4-pace-clicks.tsv (and optionally experiments/s09-3of4-pace-buoys.tsv)
are present, also rebuilds all 202 window pace features (a1, a2, b1, b2, b3, da, y, da_fut,
3-of-4 counts/fractions, track tails, TDOA separation) and 3D closure / dual-solver causal
lags (res_a_ms, res_b_ms, d_ab_m, dcausal_trf_s, dcausal_lbfgs_s, causal_verified) directly
from the tracked clicks without downloading audio.

Pass --power to also recompute the 500-draw synthetic power calibration curve.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy import optimize
from scipy.stats import t as student_t

WEIGHT_CAP = 10.0
RIDGE_LAMBDA = 20.0
CAUSAL_MAX_S = 4.0
SOLVER_AGREE_S = 0.5
C_SOUND = 1469.1
BUOYS = ("A", "B", "C", "D")
W_SEC = 10
G_SEC = 4
CLIP_DA = 0.5


def load_rows(tsv_path):
    rows = []
    with tsv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for r in reader:
            da_fut_raw = r["da_fut_raw"].strip()
            da_fut = r["da_fut"].strip()
            rows.append({
                "wave": r["wave"],
                "date": r["date"],
                "file": r["file"],
                "seg_start": int(r["seg_start"]),
                "t0_rel": int(r["t0_rel"]),
                "t0_abs": int(r["t0_abs"]),
                "ref": r["ref"],
                "tid_a": int(r["tid_a"]),
                "tid_b": int(r["tid_b"]),
                "b1": float(r["b1"]),
                "b2": float(r["b2"]),
                "b3": float(r["b3"]),
                "db_prev": float(r["db_prev"]),
                "a1": float(r["a1"]),
                "a2": float(r["a2"]),
                "da_raw": float(r["da_raw"]),
                "da": float(r["da"]),
                "y": float(r["y"]),
                "da_fut_raw": None if not da_fut_raw else float(da_fut_raw),
                "da_fut": None if not da_fut else float(da_fut),
                "sep_ms": float(r["sep_ms"]),
                "res_a_ms": float(r["res_a_ms"]),
                "res_b_ms": float(r["res_b_ms"]),
                "d_ab_m": float(r["d_ab_m"]),
                "dcausal_trf_s": float(r["dcausal_trf_s"]),
                "dcausal_lbfgs_s": float(r["dcausal_lbfgs_s"]),
                "causal_verified": int(r["causal_verified"]),
                "n4_a_win": int(r["n4_a_win"]),
                "n_a_win": int(r["n_a_win"]),
                "n4_b_win": int(r["n4_b_win"]),
                "n_b_win": int(r["n_b_win"]),
                "frac4_min": float(r["frac4_min"]),
                "strict_4of4": int(r["strict_4of4"]),
                "a_tail_s": float(r["a_tail_s"]),
                "b_tail_s": float(r["b_tail_s"]),
            })
    return rows


def verify_row_arithmetic(rows):
    seen = set()
    max_arith = 0.0
    for r in rows:
        key = (r["date"], r["file"], r["t0_abs"], r["tid_b"])
        if key in seen:
            raise ValueError(f"Duplicate window key: {key}")
        seen.add(key)
        max_arith = max(
            max_arith,
            abs((r["b2"] - r["b1"]) - r["db_prev"]),
            abs((r["b3"] - r["b2"]) - r["y"]),
            abs((r["a2"] - r["a1"]) - r["da_raw"]),
            abs(max(-0.5, min(0.5, r["da_raw"])) - r["da"]),
        )
        expected_cv = int(
            max(r["dcausal_trf_s"], r["dcausal_lbfgs_s"]) <= CAUSAL_MAX_S
            and abs(r["dcausal_trf_s"] - r["dcausal_lbfgs_s"]) <= SOLVER_AGREE_S
        )
        if expected_cv != r["causal_verified"]:
            raise ValueError(f"causal_verified flag mismatch at {key}")
    if max_arith > 1e-12:
        raise ValueError(f"Row arithmetic mismatch: max_err={max_arith}")
    return max_arith


def capped_weights(dates_arr):
    uniq, cnts = np.unique(dates_arr, return_counts=True)
    cmap = dict(zip(uniq, cnts))
    return np.array([min(cmap[d], WEIGHT_CAP) / cmap[d] for d in dates_arr], dtype=np.float64)


def fit_ridge(x_tr, y_tr, d_tr):
    w = capped_weights(d_tr)
    w = w * (len(y_tr) / np.sum(w))
    ws = np.sum(w)
    mu = np.sum(w[:, None] * x_tr, axis=0) / ws
    sd = np.maximum(np.sqrt(np.sum(w[:, None] * (x_tr - mu) ** 2, axis=0) / ws), 1e-8)
    z = (x_tr - mu) / sd
    D = np.column_stack([np.ones(len(y_tr)), z])
    Dw = D * w[:, None]
    pen = np.diag([0.0] + [RIDGE_LAMBDA] * x_tr.shape[1])
    beta = np.linalg.solve(D.T @ Dw + pen, Dw.T @ y_tr)
    return mu, sd, beta


def lodo(rows, keys):
    dates = np.array([r["date"] for r in rows])
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    x = np.column_stack([[r[k] for r in rows] for k in keys]).astype(np.float64)
    uniq = sorted(set(dates))
    preds = np.zeros(len(rows), dtype=np.float64)
    per_d = {}
    slopes = []
    for d in uniq:
        te = dates == d
        mu, sd, beta = fit_ridge(x[~te], y[~te], dates[~te])
        p = beta[0] + ((x[te] - mu) / sd) @ beta[1:]
        preds[te] = p
        err = y[te] - p
        sl = float(beta[-1] / sd[-1])
        per_d[d] = {"n": int(te.sum()), "mse": float(np.mean(err ** 2)),
                    "mae": float(np.mean(np.abs(err))), "slope": sl}
        slopes.append(sl)
    return per_d, preds, slopes


def agg(per_d, key="mse"):
    ds = sorted(per_d)
    ws = np.array([min(per_d[d]["n"], WEIGHT_CAP) for d in ds], dtype=np.float64)
    vs = np.array([per_d[d][key] for d in ds], dtype=np.float64)
    return float(np.sum(ws * vs) / np.sum(ws))


def cluster_ols(rows):
    dates = np.array([r["date"] for r in rows])
    uniq = sorted(set(dates))
    if len(uniq) < 3:
        return None
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    X = np.column_stack([
        np.ones(len(rows)),
        [r["b2"] for r in rows],
        [r["db_prev"] for r in rows],
        [r["da"] for r in rows],
    ]).astype(np.float64)
    w = capped_weights(dates)
    Xw = X * w[:, None]
    bread = np.linalg.inv(Xw.T @ X)
    beta = bread @ (Xw.T @ y)
    resid = y - X @ beta
    meat = np.zeros((4, 4), dtype=np.float64)
    for d in uniq:
        m = dates == d
        g = Xw[m].T @ resid[m]
        meat += np.outer(g, g)
    nc = len(uniq)
    n = len(rows)
    cov = ((nc / (nc - 1.0)) * ((n - 1.0) / max(n - 4.0, 1.0))) * (bread @ meat @ bread)
    se = math.sqrt(max(float(cov[3, 3]), 0.0))
    b_a = float(beta[3])
    t975 = float(student_t.ppf(0.975, df=nc - 1))
    t95 = float(student_t.ppf(0.95, df=nc - 1))
    return {"beta_a": b_a, "se_cluster": se, "ci95_t": [b_a - t975 * se, b_a + t975 * se],
            "upper95_1sided_t": b_a + t95 * se, "df_dates": nc - 1}


def score_subset(rows, run_power=False):
    ds = sorted({r["date"] for r in rows})
    if len(ds) < 2:
        return {"n_dates": len(ds), "n_rows": len(rows)}
    pd0, p0, _ = lodo(rows, ["b2", "db_prev"])
    pd1, p1, slopes = lodo(rows, ["b2", "db_prev", "da"])
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    da = np.array([r["da"] for r in rows], dtype=np.float64)
    dates = np.array([r["date"] for r in rows])

    def c_mse(pv):
        return agg({d: {"n": int(np.sum(dates == d)),
                        "mse": float(np.mean((y[dates == d] - pv[dates == d]) ** 2))} for d in ds})

    m0 = agg(pd0)
    m1 = agg(pd1)
    sav = m0 - m1
    pers = c_mse(np.zeros_like(y))
    p05 = c_mse(0.05 * da)
    p10 = c_mse(0.10 * da)
    n10 = c_mse(-0.10 * da)
    m0_p10 = c_mse(p0 + 0.10 * da)
    m0_n10 = c_mse(p0 - 0.10 * da)

    d_ge5 = [d for d in ds if pd0[d]["n"] >= 5]
    d_ge10 = [d for d in ds if pd0[d]["n"] >= 10]
    dsav = {d: pd0[d]["mse"] - pd1[d]["mse"] for d in ds}

    rng_b = np.random.default_rng(20261222)
    dw = np.array([min(pd0[d]["n"], WEIGHT_CAP) for d in ds], dtype=np.float64)
    dv = np.array([dsav[d] for d in ds], dtype=np.float64)
    dm0 = np.array([pd0[d]["mse"] for d in ds], dtype=np.float64)
    bi = rng_b.integers(0, len(ds), size=(2000, len(ds)))
    wb = dw[bi]
    bs = np.sum(wb * dv[bi], axis=1) / np.sum(wb, axis=1)
    brel = bs / np.maximum(np.sum(wb * dm0[bi], axis=1) / np.sum(wb, axis=1), 1e-12)

    rng_p = np.random.default_rng(20261221)
    by_d = {d: np.flatnonzero(dates == d) for d in ds}
    ge_r = ge_10 = ge_05 = 0
    obs10, obs05 = pers - p10, pers - p05
    for _ in range(999):
        pr = [dict(r) for r in rows]
        dp = da.copy()
        for d, inds in by_d.items():
            vals = np.roll(da[inds], int(rng_p.integers(0, len(inds))))
            dp[inds] = vals
            for ii, v in zip(inds, vals):
                pr[ii]["da"] = float(v)
        ps1, _, _ = lodo(pr, ["b2", "db_prev", "da"])
        if (m0 - agg(ps1)) >= sav:
            ge_r += 1
        if (pers - c_mse(0.10 * dp)) >= obs10:
            ge_10 += 1
        if (pers - c_mse(0.05 * dp)) >= obs05:
            ge_05 += 1

    lodo_drop = {}
    for dd in ds:
        sub = [r for r in rows if r["date"] != dd]
        if len({r["date"] for r in sub}) >= 2:
            lodo_drop[dd] = agg(lodo(sub, ["b2", "db_prev"])[0]) - agg(lodo(sub, ["b2", "db_prev", "da"])[0])

    kept = []
    for d in ds:
        dr = [r for r in rows if r["date"] == d]
        cnt = {}
        for r in dr:
            k = (r["file"], r["tid_a"], r["tid_b"])
            cnt[k] = cnt.get(k, 0) + 1
        dom = max(sorted(cnt), key=lambda k: cnt[k])
        kept.extend([r for r in dr if (r["file"], r["tid_a"], r["tid_b"]) != dom])
    dom_drop = None
    if len({r["date"] for r in kept}) >= 2:
        dom_drop = {"n_rows": len(kept), "n_dates": len({r["date"] for r in kept}),
                    "saving": agg(lodo(kept, ["b2", "db_prev"])[0]) - agg(lodo(kept, ["b2", "db_prev", "da"])[0])}

    trm = [r for r in rows if r["a_tail_s"] >= 10.0 and r["b_tail_s"] >= 10.0]
    trim_tail = None
    if len({r["date"] for r in trm}) >= 2:
        trim_tail = {"n_rows": len(trm), "n_dates": len({r["date"] for r in trm}),
                     "saving": agg(lodo(trm, ["b2", "db_prev"])[0]) - agg(lodo(trm, ["b2", "db_prev", "da"])[0])}

    splits = {}
    for lbl, sub in (("strict_4of4", [r for r in rows if r["strict_4of4"] == 1]),
                     ("rescued_3of4", [r for r in rows if r["strict_4of4"] == 0])):
        if len({r["date"] for r in sub}) >= 2:
            s0 = lodo(sub, ["b2", "db_prev"])[0]
            s1, _, sls = lodo(sub, ["b2", "db_prev", "da"])
            splits[lbl] = {"n_dates": len(s0), "n_rows": len(sub), "saving": agg(s0) - agg(s1),
                           "median_slope": float(np.median(sls))}
        else:
            splits[lbl] = {"n_dates": len({r["date"] for r in sub}), "n_rows": len(sub), "saving": None}

    fut = [r for r in rows if r["da_fut"] is not None]
    placebo = None
    if len({r["date"] for r in fut}) >= 2:
        f0 = agg(lodo(fut, ["b2", "db_prev"])[0])
        placebo = {
            "n_dates": len({r["date"] for r in fut}),
            "n_rows": len(fut),
            "saving_past": f0 - agg(lodo(fut, ["b2", "db_prev", "da"])[0]),
            "saving_future": f0 - agg(lodo(fut, ["b2", "db_prev", "da_fut"])[0]),
        }

    power = None
    if run_power and len(ds) >= 3:
        rng_pw = np.random.default_rng(20261223)
        base_res = y - p0
        power = {}
        for beta_true in (0.05, 0.10, 0.20, 0.30, 0.50):
            pc = fc = 0
            for _ in range(500):
                ys = y.copy()
                for d, inds in by_d.items():
                    ys[inds] = p0[inds] + np.roll(base_res[inds], int(rng_pw.integers(0, len(inds)))) + beta_true * da[inds]
                sr = [dict(r, y=float(ys[i])) for i, r in enumerate(rows)]
                sd0 = lodo(sr, ["b2", "db_prev"])[0]
                sd1, _, sls = lodo(sr, ["b2", "db_prev", "da"])
                sm0, sm1 = agg(sd0), agg(sd1)
                sp = float(np.sum(dw * np.array([np.mean(ys[dates == d] ** 2) for d in ds])) / np.sum(dw))
                dss = np.array([sd0[d]["mse"] - sd1[d]["mse"] for d in ds])
                w5 = sum(dss[i] > 0 for i, d in enumerate(ds) if d in d_ge5)
                b_i = rng_pw.integers(0, len(ds), size=(200, len(ds)))
                bw = dw[b_i]
                lo = float(np.quantile(np.sum(bw * dss[b_i], axis=1) / np.sum(bw, axis=1), 0.025))
                if (sm0 - sm1 >= 0.0005 and sm1 < sp and sum(v > 0 for v in sls) > len(sls) / 2
                        and (not d_ge5 or w5 / len(d_ge5) >= 0.70) and lo > 0):
                    pc += 1
                if sm0 - sm1 <= 0 or sm1 >= sp:
                    fc += 1
            power[f"{beta_true:.2f}"] = {"pass_rate_no_perm": pc / 500.0, "fail_rate": fc / 500.0}

    return {
        "n_dates": len(ds), "n_dates_ge5": len(d_ge5), "n_dates_ge10": len(d_ge10), "n_rows": len(rows),
        "mse_pers": pers, "mse_pers_p05": p05, "mse_pers_p10": p10, "mse_pers_n10": n10,
        "mse_m0_p10": m0_p10, "mse_m0_n10": m0_n10,
        "mse0": m0, "mse1": m1, "saving": sav, "rel_saving": sav / max(m0, 1e-12),
        "eq_ge10_saving": float(np.mean([dsav[d] for d in d_ge10])) if d_ge10 else None,
        "pooled_mse0": float(np.mean((y - p0) ** 2)), "pooled_mse1": float(np.mean((y - p1) ** 2)),
        "pooled_pers": float(np.mean(y ** 2)),
        "mae0": agg(pd0, "mae"), "mae1": agg(pd1, "mae"),
        "wins_all": sum(v > 0 for v in dsav.values()),
        "wins_ge5": sum(dsav[d] > 0 for d in d_ge5),
        "pos_folds": sum(v > 0 for v in slopes),
        "median_slope": float(np.median(slopes)),
        "ci_saving_95": [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))],
        "ci_rel_95": [float(np.quantile(brel, 0.025)), float(np.quantile(brel, 0.975))],
        "p_shift": (1 + ge_r) / 1000.0,
        "p_shift_p10": (1 + ge_10) / 1000.0,
        "p_shift_p05": (1 + ge_05) / 1000.0,
        "lodo_drop": lodo_drop,
        "dom_pair_drop": dom_drop,
        "trimmed_tail": trim_tail,
        "split_4of4_vs_3of4": splits,
        "placebo_future": placebo,
        "cluster_ols": cluster_ols(rows),
        "power_calibration": power,
        "per_date": {d: {"n": pd0[d]["n"], "mse0": pd0[d]["mse"], "mse1": pd1[d]["mse"],
                         "saving": dsav[d], "slope": pd1[d]["slope"]} for d in ds},
    }


def _win_stats_clicks(ts, t_start, t_end, min_n=3):
    dts = np.diff(ts)
    m = ((ts[1:] >= t_start) & (ts[1:] < t_end)
         & (ts[:-1] >= t_start - 2.0) & (dts >= 0.25) & (dts <= 2.0))
    n_ok = int(m.sum())
    if n_ok < min_n:
        return None
    return float(np.log(np.median(dts[m]))), n_ok


def _win_frac4_clicks(ts, is3, t_start, t_end):
    m = (ts >= t_start) & (ts < t_end)
    n_tot = int(m.sum())
    if n_tot == 0:
        return 0.0, 0, 0
    n4 = int(np.sum(is3[m] == 0))
    return n4 / n_tot, n4, n_tot


def _loc3d_both(taus_ms, pb):
    pinv = np.linalg.pinv(pb[1:] - pb[0])
    mean_p = pb.mean(axis=0)
    td = np.asarray(taus_ms, dtype=np.float64) / 1000.0 * C_SOUND
    u = pinv @ (-td)
    un = float(np.linalg.norm(u))
    u = (u / un) if un > 1e-6 else np.array([1.0, 0.0, 0.0])
    x0 = mean_p + 1500.0 * np.array([u[0], u[1], -abs(u[2]) - 0.1])
    x0[2] = float(np.clip(x0[2], -500.0, -5.0))
    lb = np.array([mean_p[0] - 25000.0, mean_p[1] - 25000.0, -600.0])
    ub = np.array([mean_p[0] + 25000.0, mean_p[1] + 25000.0, -1.0])
    p0, pi = pb[0], pb[1:]

    def fun(x):
        return (np.linalg.norm(pi - x, axis=1) - np.linalg.norm(p0 - x)) - td

    def jac(x):
        d0 = x - p0
        r0 = np.linalg.norm(d0) + 1e-9
        di = x[None, :] - pi
        ri = np.linalg.norm(di, axis=1)[:, None] + 1e-9
        return (di / ri) - (d0 / r0)[None, :]

    sol_trf = optimize.least_squares(fun, x0, jac=jac, bounds=(lb, ub), max_nfev=40)
    res_trf = float(np.linalg.norm(sol_trf.fun) / C_SOUND * 1000.0)

    def obj(x):
        d0 = x - p0
        r0 = math.sqrt(float(np.dot(d0, d0))) + 1e-9
        di = x[None, :] - pi
        ri = np.sqrt(np.sum(di * di, axis=1)) + 1e-9
        diff = (ri - r0) - td
        grad = 2.0 * np.sum(diff[:, None] * ((di / ri[:, None]) - (d0 / r0)[None, :]), axis=0)
        return float(np.dot(diff, diff)), grad

    sol_lb = optimize.minimize(
        obj, x0, jac=True, method="L-BFGS-B",
        bounds=[(lb[0], ub[0]), (lb[1], ub[1]), (lb[2], ub[2])],
        options={"ftol": 1e-13, "gtol": 1e-10},
    )
    res_lb = float(math.sqrt(max(sol_lb.fun, 0.0)) / C_SOUND * 1000.0)
    return sol_trf.x, res_trf, sol_lb.x, res_lb


def verify_clicks_and_closure(rows, clicks_tsv, buoys_tsv=None):
    """Rebuild all 202 window pace features and (if buoys_tsv given) 3D closure / causal lags."""
    clicks_by_tr = {}
    n_clicks = 0
    with clicks_tsv.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            n_clicks += 1
            key = (r["wave"], r["date"], r["file"], int(r["seg_start"]), int(r["tid"]))
            ref = r["ref"]
            others = [b for b in BUOYS if b != ref]
            taus = [float(r[f"tau_{b}_ms"]) if r[f"tau_{b}_ms"] != "" else math.nan for b in others]
            clicks_by_tr.setdefault(key, []).append(
                (float(r["t_rel_s"]), taus[0], taus[1], taus[2], int(r["is_3of4"]))
            )
    tr_arrs = {}
    for k, lst in clicks_by_tr.items():
        lst.sort(key=lambda z: z[0])
        tr_arrs[k] = np.array(lst, dtype=np.float64)

    buoys_map = {}
    buoy_sha = None
    if buoys_tsv is not None and buoys_tsv.exists():
        buoy_sha = hashlib.sha256(buoys_tsv.read_bytes()).hexdigest()
        with buoys_tsv.open("r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                key = (r["wave"], r["date"], r["file"], int(r["seg_start"]), int(r["t0_rel"]))
                ref = r["ref"]
                order = [ref] + [b for b in BUOYS if b != ref]
                buoys_map[key] = np.array(
                    [[float(r[f"{b}_x"]), float(r[f"{b}_y"]), float(r[f"{b}_z"])] for b in order],
                    dtype=np.float64,
                )

    max_pace_err = 0.0
    max_sep_err = 0.0
    max_tail_err = 0.0
    max_closure_err = 0.0
    max_dc_err = 0.0
    n_closure_checked = 0

    for r in rows:
        ka = (r["wave"], r["date"], r["file"], r["seg_start"], r["tid_a"])
        kb = (r["wave"], r["date"], r["file"], r["seg_start"], r["tid_b"])
        ra = tr_arrs[ka]
        rb = tr_arrs[kb]
        t0 = r["t0_rel"]
        pa = ra[ra[:, 0] < t0]
        pb = rb[rb[:, 0] < t0]

        a1 = _win_stats_clicks(pa[:, 0], t0 - 2 * W_SEC, t0 - W_SEC)[0]
        a2 = _win_stats_clicks(pa[:, 0], t0 - W_SEC, t0)[0]
        b1 = _win_stats_clicks(pb[:, 0], t0 - 2 * W_SEC, t0 - W_SEC)[0]
        b2 = _win_stats_clicks(pb[:, 0], t0 - W_SEC, t0)[0]
        b3 = _win_stats_clicks(rb[:, 0], t0 + G_SEC, t0 + G_SEC + W_SEC)[0]
        da_raw = a2 - a1
        da = float(np.clip(da_raw, -CLIP_DA, CLIP_DA))
        y = b3 - b2
        max_pace_err = max(
            max_pace_err,
            abs(a1 - r["a1"]), abs(a2 - r["a2"]),
            abs(b1 - r["b1"]), abs(b2 - r["b2"]), abs(b3 - r["b3"]),
            abs(da_raw - r["da_raw"]), abs(da - r["da"]), abs(y - r["y"]),
        )
        if r["da_fut_raw"] is not None:
            af1 = _win_stats_clicks(ra[:, 0], t0 + G_SEC + W_SEC, t0 + G_SEC + 2 * W_SEC)[0]
            af2 = _win_stats_clicks(ra[:, 0], t0 + G_SEC + 2 * W_SEC, t0 + G_SEC + 3 * W_SEC)[0]
            daf = af2 - af1
            max_pace_err = max(max_pace_err, abs(daf - r["da_fut_raw"]),
                               abs(float(np.clip(daf, -CLIP_DA, CLIP_DA)) - r["da_fut"]))

        f4_a1, n4_a1, na1 = _win_frac4_clicks(pa[:, 0], pa[:, 4], t0 - 2 * W_SEC, t0 - W_SEC)
        f4_a2, n4_a2, na2 = _win_frac4_clicks(pa[:, 0], pa[:, 4], t0 - W_SEC, t0)
        f4_b1, n4_b1, nb1 = _win_frac4_clicks(pb[:, 0], pb[:, 4], t0 - 2 * W_SEC, t0 - W_SEC)
        f4_b2, n4_b2, nb2 = _win_frac4_clicks(pb[:, 0], pb[:, 4], t0 - W_SEC, t0)
        f4_b3, n4_b3, nb3 = _win_frac4_clicks(rb[:, 0], rb[:, 4], t0 + G_SEC, t0 + G_SEC + W_SEC)
        if (n4_a1 + n4_a2 != r["n4_a_win"] or na1 + na2 != r["n_a_win"]
                or n4_b1 + n4_b2 + n4_b3 != r["n4_b_win"] or nb1 + nb2 + nb3 != r["n_b_win"]):
            raise ValueError(f"3-of-4 click count mismatch at {(r['date'], r['t0_abs'], r['tid_b'])}")
        f4_min = min(f4_a1, f4_a2, f4_b1, f4_b2, f4_b3)
        strict4 = int((n4_a1 + n4_a2) == (na1 + na2) and (n4_b1 + n4_b2 + n4_b3) == (nb1 + nb2 + nb3))
        if abs(f4_min - r["frac4_min"]) > 1e-12 or strict4 != r["strict_4of4"]:
            raise ValueError(f"frac4/strict4 mismatch at {(r['date'], r['t0_abs'], r['tid_b'])}")
        max_tail_err = max(
            max_tail_err,
            abs((ra[-1, 0] - t0) - r["a_tail_s"]),
            abs((rb[-1, 0] - (t0 + G_SEC + W_SEC)) - r["b_tail_s"]),
        )

        p4a = pa[pa[:, 4] == 0]
        p4b = pb[pb[:, 4] == 0]
        med_ta = np.median(p4a[-7:, 1:4], axis=0)
        med_tb = np.median(p4b[-7:, 1:4], axis=0)
        sep = float(np.linalg.norm(med_ta - med_tb))
        max_sep_err = max(max_sep_err, abs(sep - r["sep_ms"]))

        bkey = (r["wave"], r["date"], r["file"], r["seg_start"], t0)
        if bkey in buoys_map:
            pb_xyz = buoys_map[bkey]
            r_ref = pb_xyz[0]
            xa_trf, res_a, xa_lb, _ = _loc3d_both(med_ta, pb_xyz)
            xb_trf, res_b, xb_lb, _ = _loc3d_both(med_tb, pb_xyz)
            d_ab = float(np.linalg.norm(xa_trf - xb_trf))
            dc_trf = float((d_ab + np.linalg.norm(xb_trf - r_ref) - np.linalg.norm(xa_trf - r_ref)) / C_SOUND)
            dc_lb = float((np.linalg.norm(xa_lb - xb_lb) + np.linalg.norm(xb_lb - r_ref)
                           - np.linalg.norm(xa_lb - r_ref)) / C_SOUND)
            cv = int(max(dc_trf, dc_lb) <= CAUSAL_MAX_S and abs(dc_trf - dc_lb) <= SOLVER_AGREE_S)
            if cv != r["causal_verified"]:
                raise ValueError(f"causal_verified mismatch at {(r['date'], r['t0_abs'], r['tid_b'])}")
            max_closure_err = max(max_closure_err, abs(res_a - r["res_a_ms"]), abs(res_b - r["res_b_ms"]))
            max_dc_err = max(max_dc_err, abs(dc_trf - r["dcausal_trf_s"]), abs(dc_lb - r["dcausal_lbfgs_s"]),
                             abs(d_ab - r["d_ab_m"]) * 1e-6)
            n_closure_checked += 1

    if max_pace_err > 1e-11 or max_sep_err > 1e-11 or max_tail_err > 1e-11:
        raise ValueError(f"Click rebuild error too large: pace={max_pace_err} sep={max_sep_err} tail={max_tail_err}")
    if n_closure_checked and (max_closure_err > 1e-6 or max_dc_err > 1e-5):
        raise ValueError(f"3D closure rebuild error too large: closure={max_closure_err} dc={max_dc_err}")
    return {
        "clicks_sha256": hashlib.sha256(clicks_tsv.read_bytes()).hexdigest(),
        "buoys_sha256": buoy_sha,
        "n_tracks": len(tr_arrs),
        "n_clicks": n_clicks,
        "n_windows_rebuilt": len(rows),
        "n_closure_checked": n_closure_checked,
        "max_pace_err": max_pace_err,
        "max_sep_err": max_sep_err,
        "max_tail_err": max_tail_err,
        "max_closure_err_ms": max_closure_err,
        "max_dc_err_s": max_dc_err,
    }


def _has_multibuoy_shared_clicks(pa, pb, t_lo, t_hi, tol_bins=6):
    sa = pa[(pa[:, 0] >= t_lo) & (pa[:, 0] < t_hi)]
    sb = pb[(pb[:, 0] >= t_lo) & (pb[:, 0] < t_hi)]
    for ra in sa:
        ba0 = round(ra[0] * 2000.0)
        ba = [ba0] + [round(ra[0] * 2000.0 + ra[c] * 2.0) if math.isfinite(ra[c]) else -1 for c in (1, 2, 3)]
        for rb in sb:
            bb0 = round(rb[0] * 2000.0)
            if abs(ba0 - bb0) > 1000:
                continue
            bb = [bb0] + [round(rb[0] * 2000.0 + rb[c] * 2.0) if math.isfinite(rb[c]) else -1 for c in (1, 2, 3)]
            if sum((ba[k] >= 0 and bb[k] >= 0 and abs(ba[k] - bb[k]) <= tol_bins) for k in range(4)) >= 2:
                return True
    return False


def verify_zero_dates(base_dir):
    """Independently verify that all 5 segments on the 4 zero-window dates yield 0 eligible windows."""
    p_tr = base_dir / "s09-3of4-pace-zero-tracks.tsv"
    p_cl = base_dir / "s09-3of4-pace-zero-clicks.tsv"
    p_wn = base_dir / "s09-3of4-pace-zero-windows.tsv"
    p_nb = base_dir / "s09-3of4-pace-zero-neighbors.tsv"
    p_by = base_dir / "s09-3of4-pace-zero-buoys.tsv"
    if not all(p.exists() for p in (p_tr, p_cl, p_wn, p_nb, p_by)):
        return None

    seg_durs = {
        ("wave1", "2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 180): 1320,
        ("wave1", "2023-12-11", "2023-12-11--09-49-30--01-02-50.hdf5", 840): 1500,
        ("wave1", "2024-01-02", "2024-01-02--18-17-17--01-06-01.hdf5", 1740): 1800,
        ("wave2", "2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 3240): 600,
        ("wave2", "2024-01-08", "2024-01-08--16-57-00--00-51-16.hdf5", 840): 1200,
    }

    tracks_by_seg = {k: [] for k in seg_durs}
    raw_tracks = 0
    nonqual_tracks = 0
    qual_track_meta = {}
    with p_tr.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            raw_tracks += 1
            skey = (r["wave"], r["date"], r["file"], int(r["seg_start"]))
            n_cl = int(r["n_clicks"])
            n4 = int(r["n4_clicks"])
            n3 = int(r["n3_clicks"])
            is_q = int(r["is_qual"])
            if n4 + n3 != n_cl or is_q != int(n_cl >= 10 and n4 >= 6):
                raise ValueError(f"Zero track consistency mismatch: {skey} tid={r['tid']}")
            if not is_q:
                nonqual_tracks += 1
                exp_rule = ("track_lt10_clicks_and_n4_lt6" if (n_cl < 10 and n4 < 6)
                            else "track_lt10_clicks" if n_cl < 10 else "track_n4_lt6")
                if r["stop_rule"] != exp_rule:
                    raise ValueError(f"Non-qual stop_rule mismatch: {skey} tid={r['tid']}")
            else:
                tid = int(r["tid"])
                tracks_by_seg[skey].append(tid)
                qual_track_meta[(skey, tid)] = (n_cl, n4, n3, float(r["t_first_s"]), float(r["t_last_s"]), r["ref"])

    clicks_by_tr = {}
    n_clicks = 0
    with p_cl.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            n_clicks += 1
            skey = (r["wave"], r["date"], r["file"], int(r["seg_start"]))
            tid = int(r["tid"])
            ref = r["ref"]
            others = [b for b in BUOYS if b != ref]
            taus = [float(r[f"tau_{b}_ms"]) if r[f"tau_{b}_ms"] != "" else math.nan for b in others]
            clicks_by_tr.setdefault((skey, tid), []).append(
                (float(r["t_rel_s"]), taus[0], taus[1], taus[2], int(r["is_3of4"]))
            )
    if set(clicks_by_tr) != set(qual_track_meta):
        raise ValueError("Zero clicks track set does not match qualifying tracks")
    tr_arrs = {}
    for k, lst in clicks_by_tr.items():
        lst.sort(key=lambda z: z[0])
        arr = np.array(lst, dtype=np.float64)
        n_cl, n4, n3, t0s, t1s, _ = qual_track_meta[k]
        if (len(arr) != n_cl or int(np.sum(arr[:, 4] == 0)) != n4
                or int(np.sum(arr[:, 4] == 1)) != n3
                or abs(arr[0, 0] - t0s) > 1e-4 or abs(arr[-1, 0] - t1s) > 1e-4):
            raise ValueError(f"Zero clicks mismatch vs track table for {k}")
        tr_arrs[k] = arr

    buoys_map = {}
    with p_by.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            skey = (r["wave"], r["date"], r["file"], int(r["seg_start"]))
            ref = r["ref"]
            order = [ref] + [b for b in BUOYS if b != ref]
            buoys_map[(skey, int(r["t0_rel"]))] = np.array(
                [[float(r[f"{b}_x"]), float(r[f"{b}_y"]), float(r[f"{b}_z"])] for b in order],
                dtype=np.float64,
            )

    exp_wins = {}
    with p_wn.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            skey = (r["wave"], r["date"], r["file"], int(r["seg_start"]))
            exp_wins[(skey, int(r["t0_rel"]), int(r["tid_b"]))] = (r["stop_rule"], r["res_b_ms"])

    exp_nbs = {}
    with p_nb.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            skey = (r["wave"], r["date"], r["file"], int(r["seg_start"]))
            exp_nbs[(skey, int(r["t0_rel"]), int(r["tid_b"]), int(r["tid_a"]))] = (
                r["stop_rule"], r["sep_ms"], r["res_a_ms"]
            )

    got_wins = {}
    got_nbs = {}
    max_res_err = 0.0
    max_sep_err = 0.0
    n_elig = 0
    for skey, du in sorted(seg_durs.items()):
        tids = sorted(tracks_by_seg[skey])
        for t0 in range(20, du - G_SEC - W_SEC + 1, 10):
            for tid_b in tids:
                rb = tr_arrs[(skey, tid_b)]
                pb = rb[rb[:, 0] < t0]
                if len(pb) < 10:
                    continue
                p4b = pb[pb[:, 4] == 0]
                if len(p4b) < 6:
                    got_wins[(skey, t0, tid_b)] = "past_n4_lt_6"
                    continue
                if t0 - p4b[-1, 0] > 15.0:
                    got_wins[(skey, t0, tid_b)] = "last4_gt_15s"
                    continue
                b1 = _win_stats_clicks(pb[:, 0], t0 - 2 * W_SEC, t0 - W_SEC)
                b2 = _win_stats_clicks(pb[:, 0], t0 - W_SEC, t0)
                if b1 is None or b2 is None:
                    got_wins[(skey, t0, tid_b)] = (
                        "b1_and_b2_lt3_ici" if (b1 is None and b2 is None)
                        else "b1_lt3_ici" if b1 is None else "b2_lt3_ici"
                    )
                    continue
                f4_b1, _, _ = _win_frac4_clicks(pb[:, 0], pb[:, 4], t0 - 2 * W_SEC, t0 - W_SEC)
                f4_b2, _, _ = _win_frac4_clicks(pb[:, 0], pb[:, 4], t0 - W_SEC, t0)
                if f4_b1 < 0.40 or f4_b2 < 0.40:
                    got_wins[(skey, t0, tid_b)] = (
                        "frac4_b1_and_b2_lt_040" if (f4_b1 < 0.40 and f4_b2 < 0.40)
                        else "frac4_b1_lt_040" if f4_b1 < 0.40 else "frac4_b2_lt_040"
                    )
                    continue
                ici_b = np.diff(pb[:, 0])
                ici_b = ici_b[(ici_b >= 0.25) & (ici_b <= 2.0)]
                if len(ici_b) < 5 or not (0.30 <= float(np.median(ici_b)) <= 1.80):
                    got_wins[(skey, t0, tid_b)] = "ici_b_lt5" if len(ici_b) < 5 else "ici_b_out_of_range"
                    continue
                med_tb = np.median(p4b[-7:, 1:4], axis=0)
                _, res_b, _, _ = _loc3d_both(med_tb, buoys_map[(skey, t0)])
                if res_b > 2.5:
                    got_wins[(skey, t0, tid_b)] = "res3d_b_gt_2.5ms"
                    er = exp_wins[(skey, t0, tid_b)][1]
                    if er != "":
                        max_res_err = max(max_res_err, abs(res_b - float(er)))
                    continue
                cands_a = []
                for tid_a in tids:
                    if tid_a == tid_b:
                        continue
                    ra = tr_arrs[(skey, tid_a)]
                    pa = ra[ra[:, 0] < t0]
                    if len(pa) < 10:
                        continue
                    p4a = pa[pa[:, 4] == 0]
                    if len(p4a) < 6:
                        got_nbs[(skey, t0, tid_b, tid_a)] = "a_past_n4_lt_6"
                        continue
                    if t0 - p4a[-1, 0] > 15.0:
                        got_nbs[(skey, t0, tid_b, tid_a)] = "a_last4_gt_15s"
                        continue
                    a1 = _win_stats_clicks(pa[:, 0], t0 - 2 * W_SEC, t0 - W_SEC)
                    a2 = _win_stats_clicks(pa[:, 0], t0 - W_SEC, t0)
                    if a1 is None or a2 is None:
                        got_nbs[(skey, t0, tid_b, tid_a)] = (
                            "a1_and_a2_lt3_ici" if (a1 is None and a2 is None)
                            else "a1_lt3_ici" if a1 is None else "a2_lt3_ici"
                        )
                        continue
                    f4_a1, _, _ = _win_frac4_clicks(pa[:, 0], pa[:, 4], t0 - 2 * W_SEC, t0 - W_SEC)
                    f4_a2, _, _ = _win_frac4_clicks(pa[:, 0], pa[:, 4], t0 - W_SEC, t0)
                    if f4_a1 < 0.40 or f4_a2 < 0.40:
                        got_nbs[(skey, t0, tid_b, tid_a)] = (
                            "a_frac4_both_lt_040" if (f4_a1 < 0.40 and f4_a2 < 0.40)
                            else "a_frac4_1_lt_040" if f4_a1 < 0.40 else "a_frac4_2_lt_040"
                        )
                        continue
                    med_ta = np.median(p4a[-7:, 1:4], axis=0)
                    sep = float(np.linalg.norm(med_ta - med_tb))
                    if sep < 35.0:
                        got_nbs[(skey, t0, tid_b, tid_a)] = "a_sep_lt_35ms"
                        es = exp_nbs[(skey, t0, tid_b, tid_a)][1]
                        if es != "":
                            max_sep_err = max(max_sep_err, abs(sep - float(es)))
                        continue
                    ici_a = np.diff(pa[:, 0])
                    ici_a = ici_a[(ici_a >= 0.25) & (ici_a <= 2.0)]
                    if len(ici_a) < 5 or not (0.30 <= float(np.median(ici_a)) <= 1.80):
                        got_nbs[(skey, t0, tid_b, tid_a)] = "a_ici_lt5" if len(ici_a) < 5 else "a_ici_out_of_range"
                        continue
                    _, res_a, _, _ = _loc3d_both(med_ta, buoys_map[(skey, t0)])
                    if res_a > 2.5:
                        got_nbs[(skey, t0, tid_b, tid_a)] = "a_res3d_gt_2.5ms"
                        er = exp_nbs[(skey, t0, tid_b, tid_a)][2]
                        if er != "":
                            max_res_err = max(max_res_err, abs(res_a - float(er)))
                        continue
                    if _has_multibuoy_shared_clicks(pa, pb, t0 - 2 * W_SEC, t0):
                        got_nbs[(skey, t0, tid_b, tid_a)] = "a_shared_click"
                        continue
                    cands_a.append(tid_a)
                if not cands_a:
                    got_wins[(skey, t0, tid_b)] = "no_qual_neighbor"
                    er = exp_wins[(skey, t0, tid_b)][1]
                    if er != "":
                        max_res_err = max(max_res_err, abs(res_b - float(er)))
                    continue
                n_elig += 1

    if got_wins != {k: v[0] for k, v in exp_wins.items()}:
        diff_keys = sorted(set(got_wins) ^ set(exp_wins))[:5]
        raise ValueError(f"Zero window stop-rule mismatch! sample={diff_keys}")
    if got_nbs != {k: v[0] for k, v in exp_nbs.items()}:
        diff_keys = sorted(set(got_nbs) ^ set(exp_nbs))[:5]
        raise ValueError(f"Zero neighbor stop-rule mismatch! sample={diff_keys}")
    if n_elig != 0:
        raise ValueError(f"Expected 0 eligible windows on zero dates, got {n_elig}")
    if max_res_err > 1e-5 or max_sep_err > 1e-3:
        raise ValueError(f"Zero closure/sep error too large: res={max_res_err} sep={max_sep_err}")

    return {
        "raw_tracks": raw_tracks,
        "nonqual_tracks": nonqual_tracks,
        "qual_tracks": len(qual_track_meta),
        "qual_clicks": n_clicks,
        "window_checks": len(got_wins),
        "no_neighbor": sum(1 for v in got_wins.values() if v == "no_qual_neighbor"),
        "neighbor_checks": len(got_nbs),
        "sep_lt_35ms": sum(1 for v in got_nbs.values() if v == "a_sep_lt_35ms"),
        "eligible": n_elig,
        "max_res_err_ms": max_res_err,
        "max_sep_err_ms": max_sep_err,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("table", nargs="?", type=Path,
                    default=Path(__file__).with_name("s09-3of4-pace-rows.tsv"))
    ap.add_argument("--clicks-tsv", type=Path,
                    default=Path(__file__).with_name("s09-3of4-pace-clicks.tsv"))
    ap.add_argument("--buoys-tsv", type=Path,
                    default=Path(__file__).with_name("s09-3of4-pace-buoys.tsv"))
    ap.add_argument("--no-verify-clicks", action="store_true",
                    help="Skip rebuilding pace and 3D closure from tracked clicks")
    ap.add_argument("--power", action="store_true", help="Also run 500-draw synthetic power calibration")
    opts = ap.parse_args()

    digest = hashlib.sha256(opts.table.read_bytes()).hexdigest()
    rows = load_rows(opts.table)
    max_arith = verify_row_arithmetic(rows)
    causal = [r for r in rows if r["causal_verified"] == 1]

    print(f"Table: {opts.table.name} | SHA-256: {digest}")
    print(f"Rows: {len(rows)} eligible, {len(causal)} causally verified "
          f"across {len({r['date'] for r in causal})} dates | max_arith_err={max_arith:.2e}")
    if not opts.no_verify_clicks and opts.clicks_tsv.exists():
        ck = verify_clicks_and_closure(rows, opts.clicks_tsv, opts.buoys_tsv)
        print(f"Clicks rebuild: {ck['n_clicks']} clicks across {ck['n_tracks']} tracks -> "
              f"{ck['n_windows_rebuilt']} windows ({ck['n_closure_checked']} 3D closure checked) | "
              f"max_pace_err={ck['max_pace_err']:.2e} max_sep_err={ck['max_sep_err']:.2e} "
              f"max_closure_err={ck['max_closure_err_ms']:.2e} ms max_dc_err={ck['max_dc_err_s']:.2e} s")
        print(f"Clicks SHA-256: {ck['clicks_sha256']}")
        if ck["buoys_sha256"]:
            print(f"Buoys  SHA-256: {ck['buoys_sha256']}")
        zd = verify_zero_dates(opts.table.parent)
        if zd is not None:
            print(f"Zero dates replay: {zd['raw_tracks']} raw tracks ({zd['nonqual_tracks']} <10 clicks, "
                  f"{zd['qual_tracks']} qualifying / {zd['qual_clicks']} clicks) -> "
                  f"{zd['window_checks']} window checks ({zd['no_neighbor']} no_qual_neighbor), "
                  f"{zd['neighbor_checks']} neighbor checks ({zd['sep_lt_35ms']} sep<35 ms), "
                  f"eligible={zd['eligible']} | max_res_err={zd['max_res_err_ms']:.2e} ms "
                  f"max_sep_err={zd['max_sep_err_ms']:.2e} ms")
    res_c = score_subset(causal, run_power=opts.power)
    print("\n=== CAUSALLY VERIFIED (PRIMARY) ===")
    print(json.dumps(res_c, indent=2))
    res_a = score_subset(rows, run_power=False)
    print("\n=== ALL ELIGIBLE (SECONDARY SENSITIVITY) ===")
    print(json.dumps({k: v for k, v in res_a.items() if k not in ("lodo_drop", "per_date")}, indent=2))


if __name__ == "__main__":
    main()
