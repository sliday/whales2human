"""S590Z buzz-phase vertical reversal (turn_around), next-buzz depth jump (|Δdepth|),
and cross-phase carryover matrix (k -> k+1) in DSWP 2014-2018 and CETI 2024.
"""
import argparse
import csv
import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np

DSWP_DIGEST = "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a"
CETI_DIGEST = "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"
SEED = 20261227
N_BOOT = 2_000


def sha256_file(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fval(s: str) -> float:
    if s in ("", "NA", "NaN", "nan", "None"):
        return float("nan")
    return float(s)


def equal_cluster_weights(clusters: np.ndarray, mask: np.ndarray) -> np.ndarray:
    by_c = defaultdict(list)
    for i in np.flatnonzero(mask):
        by_c[str(clusters[i])].append(int(i))
    w = np.zeros(len(clusters), dtype=float)
    nc = len(by_c)
    if nc == 0:
        return w
    for ii in by_c.values():
        ww = 1.0 / (nc * len(ii))
        for i in ii:
            w[i] = ww
    return w


def within_cluster_ols(
    y: np.ndarray,
    X: np.ndarray,
    fe_groups: np.ndarray,
    boot_clusters: np.ndarray,
    mask: np.ndarray,
    names: tuple[str, ...],
    seed: int = SEED,
) -> dict:
    ok = mask & np.isfinite(y) & np.all(np.isfinite(X), axis=1)
    idx = np.flatnonzero(ok)
    if len(idx) == 0:
        return {"n_rows": 0, "n_clusters": 0, "coefs": {}}
    w = equal_cluster_weights(boot_clusters, ok)[idx]
    w = w / w.sum()
    yy, XX = y[idx], X[idx]
    feg, bcl = fe_groups[idx], boot_clusters[idx]

    Xc = np.empty_like(XX, dtype=float)
    yc = np.empty_like(yy, dtype=float)
    for g in sorted(set(feg.tolist())):
        m = feg == g
        wm = w[m] / w[m].sum()
        Xc[m] = XX[m] - (wm @ XX[m])[None, :]
        yc[m] = yy[m] - float(np.dot(wm, yy[m]))

    u_cl = sorted(set(bcl.tolist()))
    p = XX.shape[1]
    c_xtx = np.zeros((len(u_cl), p, p), dtype=float)
    c_xty = np.zeros((len(u_cl), p), dtype=float)
    for k, c in enumerate(u_cl):
        m = bcl == c
        wxc = Xc[m] * w[m, None]
        c_xtx[k] = wxc.T @ Xc[m]
        c_xty[k] = wxc.T @ yc[m]

    tot_xtx = c_xtx.sum(axis=0)
    tot_xty = c_xty.sum(axis=0)
    beta = np.linalg.solve(tot_xtx, tot_xty)
    ch = np.random.default_rng(seed).integers(len(u_cl), size=(N_BOOT, len(u_cl)))
    boots = np.empty((N_BOOT, p), dtype=float)
    for b in range(N_BOOT):
        boots[b] = np.linalg.solve(c_xtx[ch[b]].sum(axis=0), c_xty[ch[b]].sum(axis=0))
    loio = np.empty((len(u_cl), p), dtype=float)
    for k in range(len(u_cl)):
        loio[k] = np.linalg.solve(tot_xtx - c_xtx[k], tot_xty - c_xty[k])

    coefs = {}
    for j, nm in enumerate(names):
        lo, hi = np.percentile(boots[:, j], [2.5, 97.5])
        coefs[nm] = {
            "beta": float(beta[j]),
            "ci95": [float(lo), float(hi)],
            "p_boot_2s": min(1.0, float(2.0 * min(np.mean(boots[:, j] >= 0), np.mean(boots[:, j] <= 0)))),
            "loio_range": [float(loio[:, j].min()), float(loio[:, j].max())],
        }
    return {"n_rows": int(len(idx)), "n_clusters": int(len(u_cl)), "n_fe": int(len(set(feg.tolist()))), "coefs": coefs}


def zscore_on(arr: np.ndarray, mask: np.ndarray) -> np.ndarray:
    ok = mask & np.isfinite(arr)
    mu = float(np.mean(arr[ok]))
    sd = float(np.std(arr[ok], ddof=0))
    return np.zeros_like(arr) if sd < 1e-12 else (arr - mu) / sd


def build_dswp_pairs(ind, dive, bstart, bend) -> list[tuple[int, int, float]]:
    """Return sorted (idx_k, idx_k1, ttnb_s) consecutive same-dive pairs."""
    by_dive = defaultdict(list)
    for i in range(len(ind)):
        if np.isfinite(bstart[i]) and np.isfinite(bend[i]):
            by_dive[(str(ind[i]), str(dive[i]))].append((float(bstart[i]), float(bend[i]), i))
    pairs = []
    for grp in by_dive.values():
        grp.sort(key=lambda x: x[0])
        for a, b in zip(grp[:-1], grp[1:]):
            dt = b[0] - a[0]
            gap = b[0] - a[1]
            if 0.0 < dt <= 600.0 and gap >= 0.0:
                pairs.append((a[2], b[2], dt))
    pairs.sort(key=lambda x: (x[0], x[1]))
    return pairs


def load_dswp(path: Path) -> dict:
    if sha256_file(path) != DSWP_DIGEST:
        raise ValueError(f"Checksum mismatch: {path.name}")
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    ind = np.array([r["individual_id"] for r in rows])
    dive = np.array([r["dive_id"] for r in rows])
    ramp = np.array([fval(r["ramp_up_duration_s"]) for r in rows])
    plat = np.array([fval(r["plateau_duration_s"]) for r in rows])
    term = np.array([fval(r["terminal_duration_s"]) for r in rows])
    bdur = np.array([fval(r["buzz_duration_s"]) for r in rows])
    pause = np.array([fval(r["post_buzz_pause_s"]) for r in rows])
    depth = np.array([fval(r["avg_depth_m"]) for r in rows])
    spd = np.array([fval(r["avg_speed_3d_m_s"]) for r in rows])
    roll = np.array([fval(r["avg_roll_speed_deg_s"]) for r in rows])
    pre_vv = np.array([fval(r["pre_buzz_vertical_velocity_m_s"]) for r in rows])
    vdb = np.array([fval(r["vertical_direction_before"]) for r in rows])
    vda = np.array([fval(r["vertical_direction_after"]) for r in rows])
    bstart = np.array([fval(r["deployment_buzz_start_s"]) for r in rows])
    bend = np.array([fval(r["buzz_end_s"]) - fval(r["buzz_start_s"]) for r in rows]) + bstart
    return {
        "n_raw": len(rows), "ind": ind, "dive": dive,
        "ramp": ramp, "plat": plat, "term": term, "post_ramp": np.maximum(bdur - ramp, 0.0),
        "pause": pause, "depth": depth, "spd": spd, "roll": roll,
        "abs_pre_vv": np.abs(pre_vv),
        "turn_around": np.where(np.isfinite(vdb) & np.isfinite(vda), (vdb != vda).astype(float), np.nan),
        "pairs": build_dswp_pairs(ind, dive, bstart, bend),
    }


def load_ceti(path: Path) -> dict:
    if sha256_file(path) != CETI_DIGEST:
        raise ValueError(f"Checksum mismatch: {path.name}")
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    unit = np.array([r["unit_id"] for r in rows])
    dive = np.array([r["dive_id"] for r in rows])
    order = np.array([int(fval(r["buzz_order_in_dive"])) if np.isfinite(fval(r["buzz_order_in_dive"])) else -1 for r in rows])
    ramp = np.array([fval(r["ramp_up_duration_s"]) for r in rows])
    bdur = np.array([fval(r["buzz_duration_s"]) for r in rows])
    depth = np.array([fval(r["depth_mean_m"]) for r in rows])
    ttnb = np.array([fval(r["time_to_next_buzz_s"]) for r in rows])

    by_dive = defaultdict(list)
    for i in range(len(rows)):
        if order[i] >= 0:
            by_dive[(str(unit[i]), str(dive[i]))].append((int(order[i]), i))
    pairs = []
    for grp in by_dive.values():
        grp.sort(key=lambda x: x[0])
        for a, b in zip(grp[:-1], grp[1:]):
            if b[0] == a[0] + 1 and np.isfinite(ttnb[a[1]]) and 0.0 < ttnb[a[1]] <= 600.0:
                pairs.append((a[1], b[1], float(ttnb[a[1]])))
    pairs.sort(key=lambda x: (x[0], x[1]))
    return {
        "n_raw": len(rows), "unit": unit, "dive": dive,
        "ramp": ramp, "post_ramp": np.maximum(bdur - ramp, 0.0), "depth": depth,
        "pairs": pairs,
    }


def analyze(dswp: dict, ceti: dict) -> dict:
    # Part 1: turn_around LPM & stratified pause
    fin_p1 = (
        np.isfinite(dswp["ramp"]) & (dswp["ramp"] >= 0)
        & np.isfinite(dswp["plat"]) & (dswp["plat"] >= 0)
        & np.isfinite(dswp["term"]) & (dswp["term"] >= 0)
        & np.isfinite(dswp["depth"]) & np.isfinite(dswp["spd"]) & np.isfinite(dswp["roll"])
        & np.isfinite(dswp["abs_pre_vv"]) & np.isfinite(dswp["turn_around"])
    )
    names_t = ("z_log1p_ramp", "z_log1p_plat", "z_log1p_term", "z_depth", "z_spd", "z_roll", "z_abs_pre_vv")
    Xt = np.column_stack((
        zscore_on(np.log1p(np.maximum(dswp["ramp"], 0)), fin_p1),
        zscore_on(np.log1p(np.maximum(dswp["plat"], 0)), fin_p1),
        zscore_on(np.log1p(np.maximum(dswp["term"], 0)), fin_p1),
        zscore_on(dswp["depth"], fin_p1),
        zscore_on(dswp["spd"], fin_p1),
        zscore_on(dswp["roll"], fin_p1),
        zscore_on(dswp["abs_pre_vv"], fin_p1),
    ))
    turn_ind = within_cluster_ols(dswp["turn_around"], Xt, dswp["ind"], dswp["ind"], fin_p1, names_t)
    turn_dive = within_cluster_ols(dswp["turn_around"], Xt, dswp["dive"], dswp["ind"], fin_p1, names_t)

    # Stratified post_buzz_pause_s by turn_around
    m_pa = fin_p1 & np.isfinite(dswp["pause"]) & (dswp["pause"] >= 0) & (dswp["pause"] <= 60.0)
    Xp = np.column_stack((dswp["ramp"], dswp["plat"], dswp["term"], dswp["depth"], dswp["spd"], dswp["roll"]))
    np_ = ("ramp_s", "plat_s", "term_s", "depth_m", "speed_3d", "roll_deg")
    pause_turn = {
        "turn_1": within_cluster_ols(dswp["pause"], Xp, dswp["ind"], dswp["ind"], m_pa & (dswp["turn_around"] == 1.0), np_),
        "turn_0": within_cluster_ols(dswp["pause"], Xp, dswp["ind"], dswp["ind"], m_pa & (dswp["turn_around"] == 0.0), np_),
    }

    # Build DSWP pair arrays
    ik = np.array([p[0] for p in dswp["pairs"]], dtype=np.int64)
    ik1 = np.array([p[1] for p in dswp["pairs"]], dtype=np.int64)
    dt_d = np.array([p[2] for p in dswp["pairs"]], dtype=float)
    ind_p = dswp["ind"][ik]
    dive_p = dswp["dive"][ik]
    rk, pk, tk = dswp["ramp"][ik], dswp["plat"][ik], dswp["term"][ik]
    prk = dswp["post_ramp"][ik]
    rk1, pk1, tk1 = dswp["ramp"][ik1], dswp["plat"][ik1], dswp["term"][ik1]
    dk, dk1 = dswp["depth"][ik], dswp["depth"][ik1]
    y_dj_d = np.log1p(np.abs(dk1 - dk))
    lttnb_d = np.log(dt_d)
    fin_pd = (
        np.isfinite(rk) & (rk >= 0) & np.isfinite(pk) & (pk >= 0) & np.isfinite(tk) & (tk >= 0)
        & np.isfinite(rk1) & (rk1 >= 0) & np.isfinite(pk1) & (pk1 >= 0) & np.isfinite(tk1) & (tk1 >= 0)
        & np.isfinite(dk) & np.isfinite(dk1) & np.isfinite(prk) & (prk >= 0)
    )
    lrk, lpk, ltk, lprk = np.log1p(np.maximum(rk, 0)), np.log1p(np.maximum(pk, 0)), np.log1p(np.maximum(tk, 0)), np.log1p(np.maximum(prk, 0))
    lrk1, lpk1, ltk1 = np.log1p(np.maximum(rk1, 0)), np.log1p(np.maximum(pk1, 0)), np.log1p(np.maximum(tk1, 0))

    X_3w = np.column_stack((lrk, lpk, ltk, dk, lttnb_d))
    X_3nw = np.column_stack((lrk, lpk, ltk, dk))
    X_2w = np.column_stack((lrk, lprk, dk, lttnb_d))
    n_3w = ("log1p_ramp", "log1p_plat", "log1p_term", "depth_m", "log_ttnb")
    n_3nw = ("log1p_ramp", "log1p_plat", "log1p_term", "depth_m")
    n_2w = ("log1p_ramp", "log1p_post_ramp", "depth_m", "log_ttnb")

    depth_jump_dswp = {
        "3ph_with_wait": within_cluster_ols(y_dj_d, X_3w, ind_p, ind_p, fin_pd, n_3w),
        "3ph_no_wait": within_cluster_ols(y_dj_d, X_3nw, ind_p, ind_p, fin_pd, n_3nw),
        "3ph_with_wait_dive_fe": within_cluster_ols(y_dj_d, X_3w, dive_p, ind_p, fin_pd, n_3w),
        "2ph_with_wait": within_cluster_ols(y_dj_d, X_2w, ind_p, ind_p, fin_pd, n_2w),
    }

    carry_dswp_ind = {
        "next_ramp": within_cluster_ols(lrk1, X_3w, ind_p, ind_p, fin_pd, n_3w),
        "next_plat": within_cluster_ols(lpk1, X_3w, ind_p, ind_p, fin_pd, n_3w),
        "next_term": within_cluster_ols(ltk1, X_3w, ind_p, ind_p, fin_pd, n_3w),
    }
    carry_dswp_dive = {
        "next_ramp": within_cluster_ols(lrk1, X_3w, dive_p, ind_p, fin_pd, n_3w),
        "next_plat": within_cluster_ols(lpk1, X_3w, dive_p, ind_p, fin_pd, n_3w),
        "next_term": within_cluster_ols(ltk1, X_3w, dive_p, ind_p, fin_pd, n_3w),
    }

    # Build CETI 2024 pair arrays
    ck = np.array([p[0] for p in ceti["pairs"]], dtype=np.int64)
    ck1 = np.array([p[1] for p in ceti["pairs"]], dtype=np.int64)
    dt_c = np.array([p[2] for p in ceti["pairs"]], dtype=float)
    unit_p = ceti["unit"][ck]
    crk, cprk = ceti["ramp"][ck], ceti["post_ramp"][ck]
    crk1, cprk1 = ceti["ramp"][ck1], ceti["post_ramp"][ck1]
    cdk, cdk1 = ceti["depth"][ck], ceti["depth"][ck1]
    fin_pc = (
        np.isfinite(crk) & (crk >= 0) & np.isfinite(cprk) & (cprk >= 0)
        & np.isfinite(crk1) & (crk1 >= 0) & np.isfinite(cprk1) & (cprk1 >= 0)
        & np.isfinite(cdk) & np.isfinite(cdk1)
    )
    Xc = np.column_stack((np.log1p(np.maximum(crk, 0)), np.log1p(np.maximum(cprk, 0)), cdk, np.log(dt_c)))
    ceti_out = {
        "depth_jump_2ph": within_cluster_ols(np.log1p(np.abs(cdk1 - cdk)), Xc, unit_p, unit_p, fin_pc, n_2w),
        "next_ramp": within_cluster_ols(np.log1p(np.maximum(crk1, 0)), Xc, unit_p, unit_p, fin_pc, n_2w),
        "next_post_ramp": within_cluster_ols(np.log1p(np.maximum(cprk1, 0)), Xc, unit_p, unit_p, fin_pc, n_2w),
    }

    # Frozen verdicts
    def sig_same_loio(cd, key):
        c = cd[key]
        return (c["ci95"][1] < 0 and c["loio_range"][1] < 0) or (c["ci95"][0] > 0 and c["loio_range"][0] > 0)

    v_turn = "PHASE_PREDICTS_TURN" if any(sig_same_loio(turn_ind["coefs"], k) for k in ("z_log1p_ramp", "z_log1p_plat", "z_log1p_term")) else "NO_PHASE_TURN_SIGNAL"

    dj_c = depth_jump_dswp["3ph_with_wait"]["coefs"]
    if dj_c["log1p_plat"]["ci95"][1] < 0 or dj_c["log1p_term"]["ci95"][1] < 0:
        v_dj = "PATCH_HOLD_BY_PHASE"
    elif dj_c["log1p_plat"]["ci95"][0] > 0 or dj_c["log1p_term"]["ci95"][0] > 0:
        v_dj = "PHASE_INCREASES_JUMP"
    else:
        v_dj = "NO_PHASE_DEPTH_JUMP"

    tr_c = carry_dswp_ind["next_ramp"]["coefs"]["log1p_term"]
    n_diag_pos = sum(
        carry_dswp_ind[ok]["coefs"][pk_]["ci95"][0] > 0
        for ok, pk_ in (("next_ramp", "log1p_ramp"), ("next_plat", "log1p_plat"), ("next_term", "log1p_term"))
    )
    if tr_c["ci95"][1] < 0:
        v_car = "QUICK_REATTEMPT_SWITCH"
    elif n_diag_pos >= 2 and (tr_c["ci95"][0] <= 0 <= tr_c["ci95"][1]):
        v_car = "SELF_AUTOCORRELATION_ONLY"
    else:
        v_car = "MIXED_CARRYOVER"

    return {
        "verdict_turn": v_turn,
        "verdict_depth_jump": v_dj,
        "verdict_carryover": v_car,
        "checksums": {"buzz_events.csv": DSWP_DIGEST, "ceti2024_buzz_features.csv": CETI_DIGEST},
        "dswp_n_pairs": int(np.count_nonzero(fin_pd)),
        "dswp_n_turn_true": int(np.nansum(dswp["turn_around"][fin_p1])),
        "ceti_n_pairs": int(np.count_nonzero(fin_pc)),
        "part1_turn_ind_fe": turn_ind,
        "part1_turn_dive_fe": turn_dive,
        "part1_pause_by_turn": pause_turn,
        "part2_depth_jump_dswp": depth_jump_dswp,
        "part3_carry_dswp_ind_fe": carry_dswp_ind,
        "part3_carry_dswp_dive_fe": carry_dswp_dive,
        "ceti_2024": ceti_out,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dswp-csv", type=Path, required=True)
    ap.add_argument("--ceti-csv", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    res = analyze(load_dswp(args.dswp_csv), load_ceti(args.ceti_csv))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_TURN: {res['verdict_turn']} | VERDICT_DEPTH_JUMP: {res['verdict_depth_jump']} | VERDICT_CARRYOVER: {res['verdict_carryover']}")
    print(f"DSWP turn={res['dswp_n_turn_true']}/{res['part1_turn_ind_fe']['n_rows']} | DSWP pairs={res['dswp_n_pairs']} | CETI pairs={res['ceti_n_pairs']}")
    for nm, od in (("turn_ind", res["part1_turn_ind_fe"]), ("turn_dive", res["part1_turn_dive_fe"])):
        parts = " ".join(f"{k}={od['coefs'][k]['beta']:+.4f}[{od['coefs'][k]['ci95'][0]:+.3f},{od['coefs'][k]['ci95'][1]:+.3f}]" for k in ("z_log1p_ramp", "z_log1p_plat", "z_log1p_term"))
        print(f"  {nm:10s}: {parts}")
    for nm, od in res["part1_pause_by_turn"].items():
        parts = " ".join(f"{k}={od['coefs'][k]['beta']:+.4f}[{od['coefs'][k]['ci95'][0]:+.3f},{od['coefs'][k]['ci95'][1]:+.3f}]" for k in ("ramp_s", "plat_s", "term_s"))
        print(f"  pause_{nm:6s} n={od['n_rows']:4d}: {parts}")
    print("=== P2 log1p(|Δdepth|) DSWP ===")
    for nm, od in res["part2_depth_jump_dswp"].items():
        parts = " ".join(f"{k}={v['beta']:+.4f}[{v['ci95'][0]:+.3f},{v['ci95'][1]:+.3f}]" for k, v in od["coefs"].items())
        print(f"  {nm:22s}: {parts}")
    print("=== P3 Carryover DSWP (ind FE) ===")
    for ok, od in res["part3_carry_dswp_ind_fe"].items():
        parts = " ".join(f"{k}={od['coefs'][k]['beta']:+.4f}[{od['coefs'][k]['ci95'][0]:+.3f},{od['coefs'][k]['ci95'][1]:+.3f}]" for k in ("log1p_ramp", "log1p_plat", "log1p_term"))
        print(f"  {ok:10s}: {parts}")
    print("=== CETI 2024 ===")
    for ok, od in res["ceti_2024"].items():
        parts = " ".join(f"{k}={od['coefs'][k]['beta']:+.4f}[{od['coefs'][k]['ci95'][0]:+.3f},{od['coefs'][k]['ci95'][1]:+.3f}]" for k in ("log1p_ramp", "log1p_post_ramp", "log_ttnb"))
        print(f"  {ok:15s} n={od['n_rows']}/{od['n_clusters']}u: {parts}")


if __name__ == "__main__":
    main()
