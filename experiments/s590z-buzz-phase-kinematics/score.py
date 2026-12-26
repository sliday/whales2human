#!/usr/bin/env python3
"""Decompose S590Z buzz duration into approach (ramp_up) vs capture
(post_ramp = plateau + terminal) phases across DSWP 2014-2018 and CETI 2024.

Implements experiments/s590z-buzz-phase-kinematics/plan.md verbatim.
Does NOT deanonymize D001.. deployment IDs.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_DSWP = "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a"
SHA_CETI = "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"
SHA_TRAJ = "441ccdbbab0d4a366d9880d16ede9486b8e693c8eaf6204dc189c78e42bb81c6"
SEED = 20261226
N_BOOT = 2000
N_FLIPS = 10000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(val: str | None) -> float | None:
    if val is None or val == "":
        return None
    try:
        x = float(val)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def load_dswp(path: Path) -> tuple[list[dict], dict]:
    if sha256_file(path) != SHA_DSWP:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    rows = []
    total = 0
    dropped_missing = 0
    dropped_nonpos = 0
    with path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            total += 1
            ramp = parse_float(r.get("ramp_up_duration_s"))
            plat = parse_float(r.get("plateau_duration_s"))
            term = parse_float(r.get("terminal_duration_s"))
            bdur = parse_float(r.get("buzz_duration_s"))
            spd = parse_float(r.get("avg_speed_3d_m_s"))
            pspd = parse_float(r.get("pitch_adaptive_speed_3d_m_s"))
            vspd = parse_float(r.get("avg_vertical_speed_m_s"))
            roll = parse_float(r.get("avg_roll_speed_deg_s"))
            pause = parse_float(r.get("post_buzz_pause_s"))
            depth = parse_float(r.get("avg_depth_m"))
            if any(x is None for x in (ramp, plat, term, bdur, spd, vspd, roll, pause, depth)):
                dropped_missing += 1
                continue
            post_ramp = bdur - ramp
            if ramp <= 0.0 or plat <= 0.0 or term <= 0.0 or post_ramp <= 0.0 or pause < 0.0:
                dropped_nonpos += 1
                continue
            vb = parse_float(r.get("vertical_direction_before"))
            va = parse_float(r.get("vertical_direction_after"))
            v_rev = (vb is not None and va is not None and vb != va)
            rows.append(
                {
                    "cluster": r["individual_id"],
                    "dive": r["dive_id"],
                    "ramp": ramp,
                    "plat": plat,
                    "term": term,
                    "post_ramp": post_ramp,
                    "bdur": bdur,
                    "pause": pause,
                    "depth": depth,
                    "speed_3d": spd,
                    "pitch_speed_3d": pspd,
                    "vertical_speed": vspd,
                    "roll_speed_deg_s": roll,
                    "log_pause": math.log1p(pause),
                    "log_ramp": math.log(ramp),
                    "log_post_ramp": math.log(post_ramp),
                    "log_plat": math.log(plat),
                    "log_term": math.log(term),
                    "pre_v": parse_float(r.get("pre_buzz_vertical_velocity_m_s")),
                    "post_v": parse_float(r.get("post_buzz_vertical_velocity_m_s")),
                    "comeback": r.get("comeback_buzz") == "True",
                    "v_rev": v_rev,
                }
            )
    stats = {"total": total, "kept": len(rows), "dropped_missing": dropped_missing, "dropped_nonpos": dropped_nonpos}
    return rows, stats


def load_ceti(path: Path) -> tuple[list[dict], dict]:
    if sha256_file(path) != SHA_CETI:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    rows = []
    total = 0
    dropped_no_kin = 0
    dropped_missing = 0
    dropped_nonpos = 0
    with path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            total += 1
            if r.get("has_kinematics") != "True":
                dropped_no_kin += 1
                continue
            ramp = parse_float(r.get("ramp_up_duration_s"))
            bdur = parse_float(r.get("buzz_duration_s"))
            spd = parse_float(r.get("speed_3d_mps"))
            vspd = parse_float(r.get("vertical_speed_mps"))
            roll_rad = parse_float(r.get("roll_speed_radps"))
            pause = parse_float(r.get("post_buzz_pause_s"))
            depth = parse_float(r.get("depth_mean_m"))
            if any(x is None for x in (ramp, bdur, spd, vspd, roll_rad, pause, depth)):
                dropped_missing += 1
                continue
            post_ramp = bdur - ramp
            if ramp <= 0.0 or post_ramp <= 0.0 or pause < 0.0:
                dropped_nonpos += 1
                continue
            rows.append(
                {
                    "cluster": r["unit_id"],
                    "dive": r["dive_id"],
                    "ramp": ramp,
                    "post_ramp": post_ramp,
                    "bdur": bdur,
                    "pause": pause,
                    "depth": depth,
                    "speed_3d": spd,
                    "vertical_speed": vspd,
                    "roll_speed_deg_s": roll_rad * (180.0 / math.pi),
                    "log_pause": math.log1p(pause),
                    "log_ramp": math.log(ramp),
                    "log_post_ramp": math.log(post_ramp),
                    "pre_v": parse_float(r.get("pre_buzz_vertical_speed_mps")),
                }
            )
    stats = {
        "total": total,
        "kept": len(rows),
        "dropped_no_kin": dropped_no_kin,
        "dropped_missing": dropped_missing,
        "dropped_nonpos": dropped_nonpos,
    }
    return rows, stats


def zscore_inplace(rows: list[dict], fields: list[str]) -> dict[str, dict]:
    meta = {}
    for k in fields:
        arr = np.array([r[k] for r in rows], dtype=float)
        mu = float(arr.mean())
        sd = float(arr.std(ddof=0))
        if sd <= 0.0:
            raise ValueError(f"Zero SD for {k}")
        meta[k] = {"mean": mu, "sd": sd}
        zk = f"z_{k}"
        for r in rows:
            r[zk] = (r[k] - mu) / sd
    return meta


def fe_ols_cluster_boot(
    rows: list[dict],
    y_col: str,
    x_cols: list[str],
    group_col: str,
    boot_col: str,
    rng: np.random.Generator,
    diff_pair: tuple[str, str] | None = None,
) -> dict:
    """Exact Frisch-Waugh-Lovell fixed effects within group_col, bootstrapped by boot_col."""
    valid = [r for r in rows if r.get(y_col) is not None and all(r.get(c) is not None for c in x_cols)]
    by_grp: dict[str, list[dict]] = defaultdict(list)
    for r in valid:
        by_grp[r[group_col]].append(r)

    # Center each group once, then bucket centered arrays by boot_col for fast cluster bootstrap
    y_parts, x_parts = [], []
    by_boot: dict[str, tuple[list[np.ndarray], list[np.ndarray]]] = defaultdict(lambda: ([], []))
    n_obs = 0
    for gk in sorted(by_grp.keys()):
        ds = by_grp[gk]
        if len(ds) < 2:
            continue
        yv = np.array([r[y_col] for r in ds], dtype=float)
        xv = np.column_stack([np.array([r[c] for r in ds], dtype=float) for c in x_cols])
        yc = yv - yv.mean()
        xc = xv - xv.mean(axis=0)
        y_parts.append(yc)
        x_parts.append(xc)
        n_obs += len(ds)
        # Group-level bootstrap cluster (when group_col == boot_col, 1-to-1; for dive-FE, group by boot_col)
        bk = ds[0][boot_col]
        by_boot[bk][0].append(yc)
        by_boot[bk][1].append(xc)

    Y = np.concatenate(y_parts)
    X = np.vstack(x_parts)
    beta, *_ = np.linalg.lstsq(X, Y, rcond=None)
    boot_keys = sorted(by_boot.keys())
    # Exact sufficient statistics per cluster (XtX_c, Xty_c): mathematically identical to vstack lstsq, ~1000x faster
    n_cl = len(boot_keys)
    p = len(x_cols)
    xtx_all = np.empty((n_cl, p, p), dtype=float)
    xty_all = np.empty((n_cl, p), dtype=float)
    for i, bk in enumerate(boot_keys):
        yb = np.concatenate(by_boot[bk][0])
        xb = np.vstack(by_boot[bk][1])
        xtx_all[i] = xb.T @ xb
        xty_all[i] = xb.T @ yb

    boots = []
    for _ in range(N_BOOT):
        pick = rng.integers(0, n_cl, size=n_cl)
        wt = np.bincount(pick, minlength=n_cl).astype(float)
        xtx = np.tensordot(wt, xtx_all, axes=(0, 0))
        xty = wt @ xty_all
        try:
            bb = np.linalg.solve(xtx, xty)
        except np.linalg.LinAlgError:
            continue
        if np.all(np.isfinite(bb)):
            boots.append(bb)
    arr = np.asarray(boots, dtype=float)

    coefs = {}
    for j, c in enumerate(x_cols):
        lo, hi = np.percentile(arr[:, j], [2.5, 97.5])
        coefs[c] = {
            "est": float(beta[j]),
            "ci95": [float(lo), float(hi)],
            "boot_p": float(2.0 * min(np.mean(arr[:, j] <= 0.0), np.mean(arr[:, j] >= 0.0))),
        }

    out = {
        "n_obs": int(n_obs),
        "n_groups": int(len(y_parts)),
        "n_boot_clusters": int(len(boot_keys)),
        "coefs": coefs,
    }
    if diff_pair is not None:
        a_col, b_col = diff_pair
        ia = x_cols.index(a_col)
        ib = x_cols.index(b_col)
        est = float(beta[ia] - beta[ib])
        d_boot = arr[:, ia] - arr[:, ib]
        lo, hi = np.percentile(d_boot, [2.5, 97.5])
        out["diff"] = {
            "label": f"{a_col} - {b_col}",
            "est": est,
            "ci95": [float(lo), float(hi)],
            "boot_p": float(2.0 * min(np.mean(d_boot <= 0.0), np.mean(d_boot >= 0.0))),
        }
    return out


def loco_diff_range(rows: list[dict], y_col: str, x_cols: list[str], diff_pair: tuple[str, str]) -> list[float]:
    clusters = sorted({r["cluster"] for r in rows})
    ia, ib = x_cols.index(diff_pair[0]), x_cols.index(diff_pair[1])
    vals = []
    for drop_c in clusters:
        by_grp: dict[str, list[dict]] = defaultdict(list)
        for r in rows:
            if r["cluster"] != drop_c and r.get(y_col) is not None:
                by_grp[r["cluster"]].append(r)
        ys, xs = [], []
        for gk, ds in by_grp.items():
            if len(ds) < 2:
                continue
            yv = np.array([r[y_col] for r in ds], dtype=float)
            xv = np.column_stack([np.array([r[c] for r in ds], dtype=float) for c in x_cols])
            ys.append(yv - yv.mean())
            xs.append(xv - xv.mean(axis=0))
        b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
        vals.append(float(b[ia] - b[ib]))
    return [min(vals), max(vals)]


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


def paired_event_contrast(rows: list[dict], flag_col: str, val_cols: list[str], rng: np.random.Generator) -> dict:
    by_cl: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_cl[r["cluster"]].append(r)
    out = {}
    for vc in val_cols:
        diffs = []
        for cl in sorted(by_cl.keys()):
            ds = by_cl[cl]
            tr = [r[vc] for r in ds if r[flag_col]]
            fa = [r[vc] for r in ds if not r[flag_col]]
            if tr and fa:
                diffs.append(float(np.mean(tr) - np.mean(fa)))
        arr = np.asarray(diffs, dtype=float)
        if len(arr) == 0:
            out[vc] = {"n_clusters": 0}
            continue
        boot = rng.choice(arr, size=(N_BOOT, len(arr)), replace=True).mean(axis=1)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        out[vc] = {
            "n_clusters": int(len(arr)),
            "mean": float(arr.mean()),
            "pos": int(np.sum(arr > 0.0)),
            "neg": int(np.sum(arr < 0.0)),
            "ci95": [float(lo), float(hi)],
            "p_flip": sign_flip_p(arr, rng),
        }
    return out


def compute_verdict(dswp_spd: dict, ceti_spd: dict) -> str:
    dd = dswp_spd["diff"]
    cd = ceti_spd["diff"]
    d_pos = dd["est"] > 0.0 and dd["ci95"][0] > 0.0
    d_neg = dd["est"] < 0.0 and dd["ci95"][1] < 0.0
    c_pos = cd["est"] > 0.0 and cd["ci95"][0] > 0.0
    c_neg = cd["est"] < 0.0 and cd["ci95"][1] < 0.0
    if d_pos and c_pos:
        return "POST_RAMP_CHASE_TRANSFERRED"
    if d_neg and c_neg:
        return "RAMP_UP_APPROACH_TRANSFERRED"
    if d_pos or d_neg:
        return "DSWP_ONLY_OR_OPPOSITE"
    return "SHARED_OR_MIXED"


def run_all(dswp_path: Path, ceti_path: Path, traj_path: Path | None = None) -> dict:
    rng = np.random.default_rng(SEED)
    dswp, d_stats = load_dswp(dswp_path)
    ceti, c_stats = load_ceti(ceti_path)
    if traj_path is not None and sha256_file(traj_path) != SHA_TRAJ:
        raise ValueError(f"SHA-256 mismatch for {traj_path.name}")

    d_meta = zscore_inplace(dswp, ["log_ramp", "log_post_ramp", "log_plat", "log_term", "depth", "log_pause"])
    c_meta = zscore_inplace(ceti, ["log_ramp", "log_post_ramp", "depth", "log_pause"])

    x2 = ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause"]
    x2_np = ["z_log_ramp", "z_log_post_ramp", "z_depth"]
    x2_unadj = ["z_log_ramp", "z_log_post_ramp"]
    x3 = ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth", "z_log_pause"]
    x3_np = ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth"]
    diff2 = ("z_log_post_ramp", "z_log_ramp")

    dswp_2p = {
        y: fe_ols_cluster_boot(dswp, y, x2_np if y == "log_pause" else x2, "cluster", "cluster", rng, diff2)
        for y in ("speed_3d", "vertical_speed", "roll_speed_deg_s", "log_pause")
    }
    ceti_2p = {
        y: fe_ols_cluster_boot(ceti, y, x2_np if y == "log_pause" else x2, "cluster", "cluster", rng, diff2)
        for y in ("speed_3d", "vertical_speed", "roll_speed_deg_s", "log_pause")
    }

    # G1: DSWP 3-phase decomposition
    g1_3p = {
        y: fe_ols_cluster_boot(dswp, y, x3_np if y == "log_pause" else x3, "cluster", "cluster", rng)
        for y in ("speed_3d", "vertical_speed", "roll_speed_deg_s", "log_pause")
    }

    # G2: raw seconds
    g2_dswp_raw = fe_ols_cluster_boot(
        dswp, "speed_3d", ["ramp", "post_ramp", "z_depth", "z_log_pause"], "cluster", "cluster", rng, ("post_ramp", "ramp")
    )
    g2_ceti_raw = fe_ols_cluster_boot(
        ceti, "speed_3d", ["ramp", "post_ramp", "z_depth", "z_log_pause"], "cluster", "cluster", rng, ("post_ramp", "ramp")
    )

    # G3: unadjusted & dive-FE
    g3 = {
        "dswp_unadj": fe_ols_cluster_boot(dswp, "speed_3d", x2_unadj, "cluster", "cluster", rng, diff2),
        "ceti_unadj": fe_ols_cluster_boot(ceti, "speed_3d", x2_unadj, "cluster", "cluster", rng, diff2),
        "dswp_dive_fe": fe_ols_cluster_boot(dswp, "speed_3d", x2, "dive", "cluster", rng, diff2),
        "ceti_dive_fe": fe_ols_cluster_boot(ceti, "speed_3d", x2, "dive", "cluster", rng, diff2),
    }

    # G4: DSWP behavioral events
    g4 = {
        "comeback_buzz": paired_event_contrast(dswp, "comeback", ["ramp", "plat", "term", "speed_3d", "pause"], rng),
        "vertical_reversal": paired_event_contrast(dswp, "v_rev", ["ramp", "plat", "term", "speed_3d", "pause"], rng),
    }

    # G5: pitch-adaptive speed, pre/post vertical velocity, and LOCO
    g5 = {
        "dswp_pitch_adaptive_speed_3d": fe_ols_cluster_boot(dswp, "pitch_speed_3d", x2, "cluster", "cluster", rng, diff2),
        "dswp_pre_v": fe_ols_cluster_boot(dswp, "pre_v", x2, "cluster", "cluster", rng, diff2),
        "dswp_post_v": fe_ols_cluster_boot(dswp, "post_v", x2, "cluster", "cluster", rng, diff2),
        "ceti_pre_v": fe_ols_cluster_boot(ceti, "pre_v", x2, "cluster", "cluster", rng, diff2),
        "dswp_loco_speed_diff": loco_diff_range(dswp, "speed_3d", x2, diff2),
        "ceti_loco_speed_diff": loco_diff_range(ceti, "speed_3d", x2, diff2),
    }

    verdict = compute_verdict(dswp_2p["speed_3d"], ceti_2p["speed_3d"])
    return {
        "verdict": verdict,
        "checksums": {
            "buzz_events.csv": SHA_DSWP,
            "ceti2024_buzz_features.csv": SHA_CETI,
            "trajectory_index.csv": SHA_TRAJ,
        },
        "dswp_stats": d_stats,
        "ceti_stats": c_stats,
        "dswp_z_meta": d_meta,
        "ceti_z_meta": c_meta,
        "dswp_2phase": dswp_2p,
        "ceti_2phase": ceti_2p,
        "g1_dswp_3phase": g1_3p,
        "g2_raw_seconds": {"dswp": g2_dswp_raw, "ceti": g2_ceti_raw},
        "g3_unadj_and_dive_fe": g3,
        "g4_dswp_events": g4,
        "g5_robustness": g5,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dswp", required=True, type=Path)
    ap.add_argument("--ceti", required=True, type=Path)
    ap.add_argument("--traj", default=None, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    res = run_all(args.dswp, args.ceti, args.traj)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    ds = res["dswp_2phase"]["speed_3d"]
    cs = res["ceti_2phase"]["speed_3d"]
    print(f"VERDICT: {res['verdict']}")
    print(
        f"DSWP speed_3d ({ds['n_obs']}b/{ds['n_groups']}ind): "
        f"ramp={ds['coefs']['z_log_ramp']['est']:+.4f} "
        f"post_ramp={ds['coefs']['z_log_post_ramp']['est']:+.4f} "
        f"diff={ds['diff']['est']:+.4f} [{ds['diff']['ci95'][0]:+.4f}, {ds['diff']['ci95'][1]:+.4f}]"
    )
    print(
        f"CETI speed_3d ({cs['n_obs']}b/{cs['n_groups']}u): "
        f"ramp={cs['coefs']['z_log_ramp']['est']:+.4f} "
        f"post_ramp={cs['coefs']['z_log_post_ramp']['est']:+.4f} "
        f"diff={cs['diff']['est']:+.4f} [{cs['diff']['ci95'][0]:+.4f}, {cs['diff']['ci95'][1]:+.4f}]"
    )
    g1s = res["g1_dswp_3phase"]["speed_3d"]["coefs"]
    print(
        f"G1 DSWP 3-phase speed_3d: ramp={g1s['z_log_ramp']['est']:+.4f} "
        f"plat={g1s['z_log_plat']['est']:+.4f} term={g1s['z_log_term']['est']:+.4f}"
    )


if __name__ == "__main__":
    main()
