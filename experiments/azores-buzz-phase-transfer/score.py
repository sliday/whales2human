#!/usr/bin/env python3
"""Independent ocean-basin transfer test on Azores male sw17_196a:
do buzz phases (ramp_up vs plateau vs terminal) show the same opposing
associations with vertical speed, pitch maneuvering, and downstream
post-buzz pause as Dominica S590Z (DSWP 2014-2018 & CETI 2024)?

Implements experiments/azores-buzz-phase-transfer/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy.io

SHA_BUZZ = "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2"
SHA_DIVE = "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"
SHA_DATA = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
SEED = 20261226
N_BOOT = 2000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def segment_buzz(clbz: np.ndarray, frac: float = 0.75) -> dict | None:
    cl = np.sort(np.asarray(clbz, dtype=float).ravel())
    cl = cl[np.isfinite(cl)]
    if len(cl) < 6:
        return None
    ici = np.diff(cl)
    valid = ici > 0.0
    cl = np.r_[cl[0], cl[1:][valid]]
    ici = np.diff(cl)
    if len(ici) < 5:
        return None
    rate = np.array([1.0 / float(np.median(ici[max(0, i - 2) : min(len(ici), i + 3)])) for i in range(len(ici))])
    t_mid = 0.5 * (cl[:-1] + cl[1:])
    thr = frac * float(np.percentile(rate, 90))
    hi = np.flatnonzero(rate >= thr)
    if len(hi) == 0:
        return None
    t0, t1 = float(cl[0]), float(cl[-1])
    ps, pe = float(t_mid[hi[0]]), float(t_mid[hi[-1]])
    return {
        "ramp": ps - t0,
        "plat": pe - ps,
        "term": t1 - pe,
        "post_ramp": t1 - ps,
        "dur": t1 - t0,
    }


def extract_rows(buzz_path: Path, dive_path: Path, data_path: Path, frac: float = 0.75) -> tuple[list[dict], dict]:
    if sha256_file(buzz_path) != SHA_BUZZ:
        raise ValueError(f"SHA-256 mismatch for {buzz_path.name}")
    if sha256_file(dive_path) != SHA_DIVE:
        raise ValueError(f"SHA-256 mismatch for {dive_path.name}")
    if sha256_file(data_path) != SHA_DATA:
        raise ValueError(f"SHA-256 mismatch for {data_path.name}")

    bz = scipy.io.loadmat(str(buzz_path), simplify_cells=True)["buzz"]
    dv = scipy.io.loadmat(str(dive_path), simplify_cells=True)["diving"]
    wh = scipy.io.loadmat(str(data_path), simplify_cells=True)["whale"]

    rows = []
    dropped_seg = 0
    dropped_pause = 0
    dropped_kin = 0
    dropped_nonpos = 0
    for b in bz:
        seg = segment_buzz(b["CLbz"], frac=frac)
        if seg is None:
            dropped_seg += 1
            continue
        dn = int(b["dive_no"]) - 1
        d = dv[dn]
        w = wh[dn]
        bs, be = float(b["start"]), float(b["end"])
        clreg = np.sort(np.asarray(w["CLreg"], dtype=float).ravel())
        clreg = clreg[np.isfinite(clreg)]
        after = clreg[clreg > be]
        if len(after) == 0:
            dropped_pause += 1
            continue
        pause = float(after[0] - be)

        fs = float(d["depth_fs"])
        ds0 = float(d["dive_start"])
        dep = np.asarray(d["depth_data"], dtype=float).ravel()
        pit_deg = np.asarray(d["pitch_data"], dtype=float).ravel()
        n = len(dep)
        i0 = max(0, int(round((bs - ds0) * fs)))
        i1 = min(n, int(round((be - ds0) * fs)))
        if i1 - i0 < 2:
            dropped_kin += 1
            continue
        dz_dt = np.abs(np.diff(dep[i0:i1])) * fs
        dp_dt = np.abs(np.diff(pit_deg[i0:i1])) * fs
        pit_mid = 0.5 * (pit_deg[i0 : i1 - 1] + pit_deg[i0 + 1 : i1])
        denom = np.maximum(np.abs(np.sin(np.deg2rad(pit_mid))), 0.25)
        ok = np.isfinite(dz_dt) & np.isfinite(dp_dt) & np.isfinite(denom)
        if int(ok.sum()) < 2:
            dropped_kin += 1
            continue

        p0 = max(0, int(round((bs - 10.0 - ds0) * fs)))
        p1 = min(n, int(round((bs - 2.0 - ds0) * fs)))
        pre_v = None
        if p1 - p0 >= 2:
            pdz = np.abs(np.diff(dep[p0:p1])) * fs
            pdz = pdz[np.isfinite(pdz)]
            if len(pdz) >= 2:
                pre_v = float(pdz.mean())

        if seg["ramp"] <= 0.0 or seg["post_ramp"] <= 0.0 or pause < 0.0:
            dropped_nonpos += 1
            continue
        depth_v = float(b["depth"])
        if not math.isfinite(depth_v):
            dropped_kin += 1
            continue

        rows.append(
            {
                "dive": str(int(b["dive_no"])),
                "ramp": seg["ramp"],
                "plat": seg["plat"],
                "term": seg["term"],
                "post_ramp": seg["post_ramp"],
                "dur": seg["dur"],
                "depth": depth_v,
                "pause": pause,
                "log_pause": math.log1p(pause),
                "log_ramp": math.log(seg["ramp"]),
                "log_post_ramp": math.log(seg["post_ramp"]),
                "log_plat": math.log(seg["plat"]) if seg["plat"] > 0.0 else None,
                "log_term": math.log(seg["term"]) if seg["term"] > 0.0 else None,
                "vertical_speed": float(dz_dt[ok].mean()),
                "abs_dpitch_deg_s": float(dp_dt[ok].mean()),
                "speed_proxy": float((dz_dt[ok] / denom[ok]).mean()),
                "pre_v": pre_v,
            }
        )
    stats = {
        "total": int(len(bz)),
        "kept_2phase": int(len(rows)),
        "kept_3phase": int(sum(1 for r in rows if r["log_plat"] is not None and r["log_term"] is not None)),
        "dropped_seg": dropped_seg,
        "dropped_pause": dropped_pause,
        "dropped_kin": dropped_kin,
        "dropped_nonpos": dropped_nonpos,
    }
    return rows, stats


def zscore_copy(rows: list[dict], cols: list[str]) -> list[dict]:
    out = [dict(r) for r in rows]
    for c in cols:
        a = np.array([r[c] for r in out], dtype=float)
        mu, sd = float(a.mean()), float(a.std(ddof=0))
        if sd <= 0.0:
            raise ValueError(f"Zero SD for {c}")
        for r in out:
            r[f"z_{c}"] = (r[c] - mu) / sd
    return out


def ols_cluster_boot(
    rows: list[dict],
    y_col: str,
    x_cols: list[str],
    rng: np.random.Generator,
    use_fe: bool = True,
    diff_pair: tuple[str, str] | None = None,
) -> dict:
    valid = [r for r in rows if r.get(y_col) is not None and all(r.get(c) is not None for c in x_cols)]
    by_d: dict[str, list[dict]] = defaultdict(list)
    for r in valid:
        by_d[r["dive"]].append(r)

    p = len(x_cols) + (0 if use_fe else 1)
    y_parts, x_parts = [], []
    cl_xtx, cl_xty = [], []
    n_obs = 0
    for dk in sorted(by_d.keys()):
        ds = by_d[dk]
        if use_fe and len(ds) < 2:
            continue
        yv = np.array([r[y_col] for r in ds], dtype=float)
        xv = np.column_stack([np.array([r[c] for r in ds], dtype=float) for c in x_cols])
        if use_fe:
            yc = yv - yv.mean()
            xc = xv - xv.mean(axis=0)
        else:
            yc = yv
            xc = np.column_stack([xv, np.ones(len(ds))])
        y_parts.append(yc)
        x_parts.append(xc)
        cl_xtx.append(xc.T @ xc)
        cl_xty.append(xc.T @ yc)
        n_obs += len(ds)

    beta, *_ = np.linalg.lstsq(np.vstack(x_parts), np.concatenate(y_parts), rcond=None)
    xtx_all = np.asarray(cl_xtx, dtype=float)
    xty_all = np.asarray(cl_xty, dtype=float)
    n_cl = len(cl_xtx)
    boots = []
    for _ in range(N_BOOT):
        pick = rng.integers(0, n_cl, size=n_cl)
        wt = np.bincount(pick, minlength=n_cl).astype(float)
        try:
            bb = np.linalg.solve(np.tensordot(wt, xtx_all, axes=(0, 0)), wt @ xty_all)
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

    out = {"n_obs": int(n_obs), "n_dives": int(n_cl), "coefs": coefs}
    if diff_pair is not None:
        ia, ib = x_cols.index(diff_pair[0]), x_cols.index(diff_pair[1])
        d_boot = arr[:, ia] - arr[:, ib]
        lo, hi = np.percentile(d_boot, [2.5, 97.5])
        out["diff"] = {
            "label": f"{diff_pair[0]} - {diff_pair[1]}",
            "est": float(beta[ia] - beta[ib]),
            "ci95": [float(lo), float(hi)],
            "boot_p": float(2.0 * min(np.mean(d_boot <= 0.0), np.mean(d_boot >= 0.0))),
        }
    return out


def lodo_diff_range(rows: list[dict], y_col: str, x_cols: list[str], diff_pair: tuple[str, str]) -> list[float]:
    dives = sorted({r["dive"] for r in rows})
    ia, ib = x_cols.index(diff_pair[0]), x_cols.index(diff_pair[1])
    vals = []
    for drop_d in dives:
        by_d: dict[str, list[dict]] = defaultdict(list)
        for r in rows:
            if r["dive"] != drop_d and r.get(y_col) is not None and all(r.get(c) is not None for c in x_cols):
                by_d[r["dive"]].append(r)
        ys, xs = [], []
        for ds in by_d.values():
            if len(ds) < 2:
                continue
            yv = np.array([r[y_col] for r in ds], dtype=float)
            xv = np.column_stack([np.array([r[c] for r in ds], dtype=float) for c in x_cols])
            ys.append(yv - yv.mean())
            xs.append(xv - xv.mean(axis=0))
        b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
        vals.append(float(b[ia] - b[ib]))
    return [min(vals), max(vals)]


def compute_verdict(t1: dict) -> str:
    d = t1["diff"]
    if d["est"] < 0.0 and d["ci95"][1] < 0.0 and d["boot_p"] < 0.05:
        return "TRANSFERRED_TO_AZORES"
    if d["est"] < 0.0:
        return "SAME_SIGN_UNDERPOWERED"
    return "NOT_TRANSFERRED"


def run_at_frac(buzz_path: Path, dive_path: Path, data_path: Path, frac: float, rng: np.random.Generator) -> dict:
    raw_rows, stats = extract_rows(buzz_path, dive_path, data_path, frac=frac)
    r2 = zscore_copy(raw_rows, ["log_ramp", "log_post_ramp", "depth", "log_pause"])
    r3_in = [r for r in raw_rows if r["log_plat"] is not None and r["log_term"] is not None]
    r3 = zscore_copy(r3_in, ["log_ramp", "log_plat", "log_term", "depth", "log_pause"])

    x2 = ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause"]
    x3_np = ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth"]
    d2 = ("z_log_post_ramp", "z_log_ramp")
    d3 = ("z_log_term", "z_log_plat")

    t1 = ols_cluster_boot(r2, "vertical_speed", x2, rng, use_fe=True, diff_pair=d2)
    t2 = ols_cluster_boot(r2, "abs_dpitch_deg_s", x2, rng, use_fe=True, diff_pair=d2)
    t3 = ols_cluster_boot(r3, "log_pause", x3_np, rng, use_fe=True, diff_pair=d3)
    pre_v = ols_cluster_boot(r2, "pre_v", x2, rng, use_fe=True, diff_pair=d2)
    t3_kin = ols_cluster_boot(r3, "vertical_speed", ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth", "z_log_pause"], rng, use_fe=True)

    return {
        "frac": frac,
        "stats": stats,
        "phase_corrs": {
            "ramp_vs_post_ramp": float(np.corrcoef([r["ramp"] for r in raw_rows], [r["post_ramp"] for r in raw_rows])[0, 1]),
            "plat_vs_term": float(np.corrcoef([r["plat"] for r in r3_in], [r["term"] for r in r3_in])[0, 1]),
        },
        "test1_vertical_speed_fe": t1,
        "test2_abs_dpitch_fe": t2,
        "test3_log_pause_3phase_fe": t3,
        "test3_vertical_speed_3phase_fe": t3_kin,
        "pre_v_causal_fe": pre_v,
        "g1_pooled": {
            "test1_vertical_speed": ols_cluster_boot(r2, "vertical_speed", x2, rng, use_fe=False, diff_pair=d2),
            "test2_abs_dpitch": ols_cluster_boot(r2, "abs_dpitch_deg_s", x2, rng, use_fe=False, diff_pair=d2),
            "test3_log_pause_3phase": ols_cluster_boot(r3, "log_pause", x3_np, rng, use_fe=False, diff_pair=d3),
        },
        "g2_speed_proxy_fe": ols_cluster_boot(r2, "speed_proxy", x2, rng, use_fe=True, diff_pair=d2),
        "g4_lodo": {
            "test1_diff": lodo_diff_range(r2, "vertical_speed", x2, d2),
            "test2_diff": lodo_diff_range(r2, "abs_dpitch_deg_s", x2, d2),
            "test3_diff_term_minus_plat": lodo_diff_range(r3, "log_pause", x3_np, d3),
        },
    }


def run_all(buzz_path: Path, dive_path: Path, data_path: Path) -> dict:
    rng = np.random.default_rng(SEED)
    primary = run_at_frac(buzz_path, dive_path, data_path, 0.75, rng)
    g3_065 = run_at_frac(buzz_path, dive_path, data_path, 0.65, rng)
    g3_085 = run_at_frac(buzz_path, dive_path, data_path, 0.85, rng)
    verdict = compute_verdict(primary["test1_vertical_speed_fe"])
    return {
        "verdict": verdict,
        "checksums": {
            "sw17_196a_buzz.mat": SHA_BUZZ,
            "sw17_196a_dive.mat": SHA_DIVE,
            "sw17_196a_data.mat": SHA_DATA,
        },
        "primary_075": primary,
        "g3_frac_065": {
            "stats": g3_065["stats"],
            "test1": g3_065["test1_vertical_speed_fe"],
            "test2": g3_065["test2_abs_dpitch_fe"],
            "test3": g3_065["test3_log_pause_3phase_fe"],
        },
        "g3_frac_085": {
            "stats": g3_085["stats"],
            "test1": g3_085["test1_vertical_speed_fe"],
            "test2": g3_085["test2_abs_dpitch_fe"],
            "test3": g3_085["test3_log_pause_3phase_fe"],
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--buzz", required=True, type=Path)
    ap.add_argument("--dive", required=True, type=Path)
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    res = run_all(args.buzz, args.dive, args.data)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    p = res["primary_075"]
    t1 = p["test1_vertical_speed_fe"]
    t2 = p["test2_abs_dpitch_fe"]
    t3 = p["test3_log_pause_3phase_fe"]
    print(f"VERDICT: {res['verdict']}")
    print(
        f"Test 1 vertical_speed FE ({t1['n_obs']}b/{t1['n_dives']}d): "
        f"ramp={t1['coefs']['z_log_ramp']['est']:+.4f} "
        f"post={t1['coefs']['z_log_post_ramp']['est']:+.4f} "
        f"diff={t1['diff']['est']:+.4f} [{t1['diff']['ci95'][0]:+.4f}, {t1['diff']['ci95'][1]:+.4f}] p={t1['diff']['boot_p']:.4f}"
    )
    print(
        f"Test 2 abs_dpitch FE: "
        f"ramp={t2['coefs']['z_log_ramp']['est']:+.4f} "
        f"post={t2['coefs']['z_log_post_ramp']['est']:+.4f} "
        f"diff={t2['diff']['est']:+.4f} [{t2['diff']['ci95'][0]:+.4f}, {t2['diff']['ci95'][1]:+.4f}] p={t2['diff']['boot_p']:.4f}"
    )
    print(
        f"Test 3 log_pause 3-phase FE ({t3['n_obs']}b/{t3['n_dives']}d): "
        f"plat={t3['coefs']['z_log_plat']['est']:+.4f} "
        f"term={t3['coefs']['z_log_term']['est']:+.4f} "
        f"diff(t-p)={t3['diff']['est']:+.4f} [{t3['diff']['ci95'][0]:+.4f}, {t3['diff']['ci95'][1]:+.4f}] p={t3['diff']['boot_p']:.4f}"
    )


if __name__ == "__main__":
    main()
