"""S590Z terminal-pause conservation test, comeback_buzz forecast, and out-of-time CETI 2024 transfer."""
import argparse
import csv
import hashlib
import json
import math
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


def bval(s: str) -> float:
    if s == "True":
        return 1.0
    if s == "False":
        return 0.0
    return float("nan")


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
    """Weighted FE OLS: demean within fe_groups, bootstrap & LOIO by boot_clusters."""
    ok = mask & np.isfinite(y) & np.all(np.isfinite(X), axis=1)
    idx = np.flatnonzero(ok)
    if len(idx) == 0:
        return {"n_rows": 0, "n_clusters": 0, "coefs": {}}
    w = equal_cluster_weights(boot_clusters, ok)[idx]
    w = w / w.sum()
    yy, XX = y[idx], X[idx]
    feg, bcl = fe_groups[idx], boot_clusters[idx]

    # Demean within fe_groups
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
    if sd < 1e-12:
        return np.zeros_like(arr)
    return (arr - mu) / sd


def load_dswp(path: Path) -> dict:
    if sha256_file(path) != DSWP_DIGEST:
        raise ValueError(f"Checksum mismatch: {path.name}")
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    n = len(rows)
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
    mrate = np.array([fval(r["median_click_rate_hz"]) for r in rows])
    xrate = np.array([fval(r["max_click_rate_hz"]) for r in rows])
    cb = np.array([bval(r["comeback_buzz"]) for r in rows])
    ref_cb = np.array([bval(r["reference_comeback"]) for r in rows])
    vdb_pos = np.array([1.0 if fval(r["vertical_direction_before"]) > 0 else 0.0 for r in rows])
    bstart = np.array([fval(r["deployment_buzz_start_s"]) for r in rows])
    bend = np.array([fval(r["buzz_end_s"]) - fval(r["buzz_start_s"]) for r in rows]) + bstart

    # Compute time_to_next_buzz_s strictly within same (individual_id, dive_id)
    ttnb = np.full(n, np.nan, dtype=float)
    by_dive = defaultdict(list)
    for i in range(n):
        if np.isfinite(bstart[i]):
            by_dive[(str(ind[i]), str(dive[i]))].append((float(bstart[i]), float(bend[i]), i))
    for grp in by_dive.values():
        grp.sort(key=lambda x: x[0])
        for a, b in zip(grp[:-1], grp[1:]):
            dt = b[0] - a[0]
            gap = b[0] - a[1]
            if 0.0 < dt <= 600.0 and gap >= 0.0:
                ttnb[a[2]] = dt

    return {
        "n_raw": n, "ind": ind, "dive": dive,
        "ramp": ramp, "plat": plat, "term": term, "bdur": bdur, "post_ramp": np.maximum(bdur - ramp, 0.0),
        "pause": pause, "depth": depth, "spd": spd, "roll": roll,
        "mrate": mrate, "xrate": xrate, "cb": cb, "ref_cb": ref_cb,
        "vdb_pos": vdb_pos, "ttnb": ttnb,
    }


def load_ceti(path: Path) -> dict:
    if sha256_file(path) != CETI_DIGEST:
        raise ValueError(f"Checksum mismatch: {path.name}")
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    ramp = np.array([fval(r["ramp_up_duration_s"]) for r in rows])
    bdur = np.array([fval(r["buzz_duration_s"]) for r in rows])
    return {
        "n_raw": len(rows),
        "unit": np.array([r["unit_id"] for r in rows]),
        "ramp": ramp,
        "bdur": bdur,
        "post_ramp": np.maximum(bdur - ramp, 0.0),
        "pause": np.array([fval(r["post_buzz_pause_s"]) for r in rows]),
        "depth": np.array([fval(r["depth_mean_m"]) for r in rows]),
        "ttnb": np.array([fval(r["time_to_next_buzz_s"]) for r in rows]),
        "str_b10": np.array([fval(r["straightness_before_10m"]) for r in rows]),
        "str_a10": np.array([fval(r["straightness_after_10m"]) for r in rows]),
        "str_b20": np.array([fval(r["straightness_before_20m"]) for r in rows]),
        "str_a20": np.array([fval(r["straightness_after_20m"]) for r in rows]),
    }


def analyze(dswp: dict, ceti: dict) -> dict:
    # Part 1: Conservation test (DSWP)
    fin_p1 = (
        np.isfinite(dswp["ramp"]) & (dswp["ramp"] >= 0)
        & np.isfinite(dswp["plat"]) & (dswp["plat"] >= 0)
        & np.isfinite(dswp["term"]) & (dswp["term"] >= 0)
        & np.isfinite(dswp["pause"]) & (dswp["pause"] >= 0)
        & np.isfinite(dswp["depth"]) & np.isfinite(dswp["spd"]) & np.isfinite(dswp["roll"])
    )
    m_p1 = fin_p1 & (dswp["pause"] <= 60.0)
    names_p1 = ("ramp_s", "plat_s", "term_s", "depth_m", "speed_3d", "roll_deg")
    X_p1 = np.column_stack((dswp["ramp"], dswp["plat"], dswp["term"], dswp["depth"], dswp["spd"], dswp["roll"]))
    from_pe = dswp["term"] + dswp["pause"]
    log_p = np.log(np.maximum(dswp["pause"], 0.0) + 0.1)
    log_fpe = np.log(np.maximum(from_pe, 0.0) + 0.1)

    p1_res = {
        "raw_s_le60_ind_fe": {
            "post_buzz_pause_s": within_cluster_ols(dswp["pause"], X_p1, dswp["ind"], dswp["ind"], m_p1, names_p1),
            "from_plateau_end_s": within_cluster_ols(from_pe, X_p1, dswp["ind"], dswp["ind"], m_p1, names_p1),
        },
        "raw_s_unfilt_ind_fe": {
            "post_buzz_pause_s": within_cluster_ols(dswp["pause"], X_p1, dswp["ind"], dswp["ind"], fin_p1, names_p1),
            "from_plateau_end_s": within_cluster_ols(from_pe, X_p1, dswp["ind"], dswp["ind"], fin_p1, names_p1),
        },
        "raw_s_le60_dive_fe": {
            "post_buzz_pause_s": within_cluster_ols(dswp["pause"], X_p1, dswp["dive"], dswp["ind"], m_p1, names_p1),
            "from_plateau_end_s": within_cluster_ols(from_pe, X_p1, dswp["dive"], dswp["ind"], m_p1, names_p1),
        },
        "log_le60_ind_fe": {
            "log_pause": within_cluster_ols(log_p, X_p1, dswp["ind"], dswp["ind"], m_p1, names_p1),
            "log_from_plat_end": within_cluster_ols(log_fpe, X_p1, dswp["ind"], dswp["ind"], m_p1, names_p1),
        },
    }

    # DSWP log(time_to_next_buzz_s) with matching (log1p_ramp, log1p_post_ramp, depth_m) predictors for CETI transfer
    m_ttnb_d = (
        np.isfinite(dswp["ttnb"]) & (dswp["ttnb"] > 0) & (dswp["ttnb"] <= 600.0)
        & np.isfinite(dswp["ramp"]) & (dswp["ramp"] >= 0)
        & np.isfinite(dswp["post_ramp"]) & (dswp["post_ramp"] >= 0)
        & np.isfinite(dswp["depth"])
    )
    names_tr = ("log1p_ramp", "log1p_post_ramp", "depth_m")
    X_tr_d = np.column_stack((np.log1p(dswp["ramp"]), np.log1p(dswp["post_ramp"]), dswp["depth"]))
    dswp_ttnb_ols = within_cluster_ols(np.log(np.maximum(dswp["ttnb"], 1e-6)), X_tr_d, dswp["ind"], dswp["ind"], m_ttnb_d, names_tr)
    dswp_ttnb_3ph = within_cluster_ols(
        np.log(np.maximum(dswp["ttnb"], 1e-6)),
        np.column_stack((np.log1p(np.maximum(dswp["ramp"], 0)), np.log1p(np.maximum(dswp["plat"], 0)), np.log1p(np.maximum(dswp["term"], 0)), dswp["depth"])),
        dswp["ind"], dswp["ind"], m_ttnb_d & np.isfinite(dswp["plat"]) & np.isfinite(dswp["term"]),
        ("log1p_ramp", "log1p_plat", "log1p_term", "depth_m"),
    )

    # Part 2: comeback_buzz LPM (DSWP)
    m_cb = (
        fin_p1 & np.isfinite(dswp["mrate"]) & np.isfinite(dswp["xrate"]) & np.isfinite(dswp["cb"])
    )
    m_cb_noref = m_cb & (dswp["ref_cb"] == 0.0)
    names_cb = (
        "z_log1p_ramp", "z_log1p_plat", "z_log1p_term",
        "z_mrate", "z_xrate", "z_depth", "z_spd", "z_roll", "vdb_pos",
    )
    X_cb = np.column_stack((
        zscore_on(np.log1p(np.maximum(dswp["ramp"], 0)), m_cb),
        zscore_on(np.log1p(np.maximum(dswp["plat"], 0)), m_cb),
        zscore_on(np.log1p(np.maximum(dswp["term"], 0)), m_cb),
        zscore_on(dswp["mrate"], m_cb),
        zscore_on(dswp["xrate"], m_cb),
        zscore_on(dswp["depth"], m_cb),
        zscore_on(dswp["spd"], m_cb),
        zscore_on(dswp["roll"], m_cb),
        dswp["vdb_pos"],
    ))
    cb_all = within_cluster_ols(dswp["cb"], X_cb, dswp["ind"], dswp["ind"], m_cb, names_cb)
    cb_noref = within_cluster_ols(dswp["cb"], X_cb, dswp["ind"], dswp["ind"], m_cb_noref, names_cb)
    cb_pause = within_cluster_ols(
        dswp["cb"],
        np.column_stack((zscore_on(log_p, m_cb), X_cb[:, 5:])),
        dswp["ind"], dswp["ind"], m_cb,
        ("z_log_pause",) + names_cb[5:],
    )

    # Part 3: CETI 2024 out-of-time transfer
    fin_c = (
        np.isfinite(ceti["ramp"]) & (ceti["ramp"] >= 0)
        & np.isfinite(ceti["post_ramp"]) & (ceti["post_ramp"] >= 0)
        & np.isfinite(ceti["depth"])
    )
    X_tr_c = np.column_stack((np.log1p(ceti["ramp"]), np.log1p(ceti["post_ramp"]), ceti["depth"]))
    X_cr_c = np.column_stack((ceti["ramp"], ceti["post_ramp"], ceti["depth"]))
    m_cp = fin_c & np.isfinite(ceti["pause"]) & (ceti["pause"] >= 0) & (ceti["pause"] <= 60.0)
    m_ct = fin_c & np.isfinite(ceti["ttnb"]) & (ceti["ttnb"] > 0) & (ceti["ttnb"] <= 600.0)
    ds10 = ceti["str_a10"] - ceti["str_b10"]
    ds20 = ceti["str_a20"] - ceti["str_b20"]
    ceti_res = {
        "raw_s_le60_pause": within_cluster_ols(ceti["pause"], X_cr_c, ceti["unit"], ceti["unit"], m_cp, ("ramp_s", "post_ramp_s", "depth_m")),
        "raw_s_le60_post_ramp_plus_pause": within_cluster_ols(ceti["post_ramp"] + ceti["pause"], X_cr_c, ceti["unit"], ceti["unit"], m_cp, ("ramp_s", "post_ramp_s", "depth_m")),
        "log_pause": within_cluster_ols(np.log(np.maximum(ceti["pause"], 0.0) + 0.1), X_tr_c, ceti["unit"], ceti["unit"], m_cp, names_tr),
        "log_time_to_next_buzz_s": within_cluster_ols(np.log(np.maximum(ceti["ttnb"], 1e-6)), X_tr_c, ceti["unit"], ceti["unit"], m_ct, names_tr),
        "d_straightness_10m": within_cluster_ols(ds10, X_tr_c, ceti["unit"], ceti["unit"], fin_c & np.isfinite(ds10), names_tr),
        "d_straightness_20m": within_cluster_ols(ds20, X_tr_c, ceti["unit"], ceti["unit"], fin_c & np.isfinite(ds20), names_tr),
    }

    # Frozen verdicts
    bp = p1_res["raw_s_le60_ind_fe"]["post_buzz_pause_s"]["coefs"]["term_s"]
    bt = p1_res["raw_s_le60_ind_fe"]["from_plateau_end_s"]["coefs"]["term_s"]
    if bt["ci95"][1] < 0.0:
        v_cons = "TRUE_SHORTENING_AFTER_TERMINAL"
    elif bp["ci95"][1] < 0.0 and (bt["ci95"][0] <= 0.0 <= bt["ci95"][1]):
        v_cons = "FIXED_REFRACTORY_TIMER"
    elif bp["ci95"][1] < 0.0 and bt["ci95"][0] > 0.0:
        v_cons = "PARTIAL_COMPENSATION"
    else:
        v_cons = "NO_TERMINAL_PAUSE_EFFECT"

    def phase_sig(cd):
        for k in ("z_log1p_ramp", "z_log1p_plat", "z_log1p_term"):
            c = cd[k]
            if (c["ci95"][1] < 0.0 and c["loio_range"][1] < 0.0) or (c["ci95"][0] > 0.0 and c["loio_range"][0] > 0.0):
                return True
        return False

    v_cb = "PHASE_PREDICTS_COMEBACK" if phase_sig(cb_all["coefs"]) else "NO_PHASE_COMEBACK_SIGNAL"

    dc = dswp_ttnb_ols["coefs"]
    cc = ceti_res["log_time_to_next_buzz_s"]["coefs"]
    same_signs = (dc["log1p_ramp"]["beta"] * cc["log1p_ramp"]["beta"] > 0) and (dc["log1p_post_ramp"]["beta"] * cc["log1p_post_ramp"]["beta"] > 0)
    dom_key = "log1p_ramp" if abs(dc["log1p_ramp"]["beta"]) >= abs(dc["log1p_post_ramp"]["beta"]) else "log1p_post_ramp"
    dom_ci = cc[dom_key]["ci95"]
    v_tr = "TRANSFERRED" if (same_signs and (dom_ci[1] < 0.0 or dom_ci[0] > 0.0)) else "NOT_TRANSFERRED_OR_UNDERPOWERED"

    return {
        "verdict_conservation": v_cons,
        "verdict_comeback": v_cb,
        "verdict_ceti_transfer": v_tr,
        "checksums": {"buzz_events.csv": DSWP_DIGEST, "ceti2024_buzz_features.csv": CETI_DIGEST},
        "dswp_n_raw": dswp["n_raw"],
        "dswp_n_comeback_true": int(np.nansum(dswp["cb"][m_cb])),
        "ceti_n_raw": ceti["n_raw"],
        "part1_conservation": p1_res,
        "dswp_log_time_to_next_2ph": dswp_ttnb_ols,
        "dswp_log_time_to_next_3ph": dswp_ttnb_3ph,
        "part2_comeback_all": cb_all,
        "part2_comeback_noref": cb_noref,
        "part2_comeback_pause": cb_pause,
        "part3_ceti_transfer": ceti_res,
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

    print(f"VERDICT_CONSERVATION: {res['verdict_conservation']} | VERDICT_COMEBACK: {res['verdict_comeback']} | VERDICT_TRANSFER: {res['verdict_ceti_transfer']}")
    for nm, blk in res["part1_conservation"].items():
        print(f"=== P1 {nm} ===")
        for out_k, od in blk.items():
            parts = " ".join(f"{k}={od['coefs'][k]['beta']:+.4f}[{od['coefs'][k]['ci95'][0]:+.3f},{od['coefs'][k]['ci95'][1]:+.3f}]" for k in ("ramp_s", "plat_s", "term_s"))
            print(f"  {out_k:20s} n={od['n_rows']}/{od['n_clusters']}c: {parts}")
    print("=== DSWP log(time_to_next_buzz_s) ===")
    for nm, od in (("2ph", res["dswp_log_time_to_next_2ph"]), ("3ph", res["dswp_log_time_to_next_3ph"])):
        parts = " ".join(f"{k}={v['beta']:+.4f}[{v['ci95'][0]:+.3f},{v['ci95'][1]:+.3f}]" for k, v in od["coefs"].items())
        print(f"  {nm} n={od['n_rows']}/{od['n_clusters']}c: {parts}")
    print(f"=== P2 comeback_buzz (True={res['dswp_n_comeback_true']}/{res['part2_comeback_all']['n_rows']}) ===")
    for nm, od in (("all", res["part2_comeback_all"]), ("noref", res["part2_comeback_noref"])):
        parts = " ".join(f"{k}={od['coefs'][k]['beta']:+.4f}[{od['coefs'][k]['ci95'][0]:+.3f},{od['coefs'][k]['ci95'][1]:+.3f}]" for k in ("z_log1p_ramp", "z_log1p_plat", "z_log1p_term", "z_mrate", "z_xrate"))
        print(f"  {nm:6s} n={od['n_rows']}: {parts}")
    print(f"  pause_only: {res['part2_comeback_pause']['coefs']['z_log_pause']}")
    print("=== P3 CETI 2024 ===")
    for ok, od in res["part3_ceti_transfer"].items():
        parts = " ".join(f"{k}={v['beta']:+.4f}[{v['ci95'][0]:+.3f},{v['ci95'][1]:+.3f}]" for k, v in od["coefs"].items())
        print(f"  {ok:30s} n={od['n_rows']}/{od['n_clusters']}u: {parts}")


if __name__ == "__main__":
    main()
