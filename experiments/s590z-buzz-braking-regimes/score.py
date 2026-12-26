#!/usr/bin/env python3
"""Test whether short-gap (5.0, 8.0] s vs. long-gap > 8.0 s Dominica feeding
buzzes (total_gap = buzz_duration_s + post_buzz_pause_s) differ in vertical
braking (|v_post| - |v_pre|), 3D/vertical speed, roll speed, direction flips,
or depth, on S590Z DSWP 2014-2018 (20 individuals) and out-of-time Project CETI
2024 (9 units).

Implements experiments/s590z-buzz-braking-regimes/plan.md verbatim.
Strictly respects S590Z restricted crosswalk boundary (no deanonymization).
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
SHA_TRAJ = "441ccdbbab0d4a366d9880d16ede9486b8e693c8eaf6204dc189c78e42bb81c6"
SHA_CETI = "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"
SEED = 20261226
RAD2DEG = 180.0 / math.pi


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pfloat(val: str | None) -> float | None:
    if val is None or val == "":
        return None
    try:
        x = float(val)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def load_dswp_rows(buzz_path: Path, traj_path: Path) -> list[dict]:
    if sha256_file(buzz_path) != SHA_DSWP:
        raise ValueError(f"SHA-256 mismatch for {buzz_path.name}")
    if sha256_file(traj_path) != SHA_TRAJ:
        raise ValueError(f"SHA-256 mismatch for {traj_path.name}")
    max_d: dict[str, float] = {}
    with traj_path.open("r", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            md = pfloat(r.get("max_depth_m"))
            if md is not None:
                max_d[r["dive_id"]] = md
    out = []
    with buzz_path.open("r", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            bd = pfloat(r.get("buzz_duration_s"))
            pb = pfloat(r.get("post_buzz_pause_s"))
            dp = pfloat(r.get("avg_depth_m"))
            md = max_d.get(r.get("dive_id", ""))
            if None in (bd, pb, dp, md):
                continue
            pre_v = pfloat(r.get("pre_buzz_vertical_velocity_m_s"))
            post_v = pfloat(r.get("post_buzz_vertical_velocity_m_s"))
            db = pfloat(r.get("vertical_direction_before"))
            da = pfloat(r.get("vertical_direction_after"))
            out.append(
                {
                    "id": r["individual_id"],
                    "dep": r["deployment_id"],
                    "buzz_dur": bd,
                    "post_pause": pb,
                    "total_gap": bd + pb,
                    "depth": dp,
                    "max_depth": md,
                    "is_transit": (md >= 200.0 and dp <= 0.75 * md),
                    "braking": (abs(post_v) - abs(pre_v)) if (pre_v is not None and post_v is not None) else None,
                    "speed3d": pfloat(r.get("avg_speed_3d_m_s")),
                    "vspeed": pfloat(r.get("avg_vertical_speed_m_s")),
                    "roll_deg": pfloat(r.get("avg_roll_speed_deg_s")),
                    "dir_flip": (1.0 if db != da else 0.0) if (db is not None and da is not None) else None,
                }
            )
    return out


def load_ceti_rows(path: Path) -> list[dict]:
    if sha256_file(path) != SHA_CETI:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    out = []
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            bd = pfloat(r.get("buzz_duration_s"))
            pb = pfloat(r.get("post_buzz_pause_s"))
            dp = pfloat(r.get("depth_mean_m"))
            md = pfloat(r.get("depth_max_dive_m"))
            if None in (bd, pb, dp, md):
                continue
            rr = pfloat(r.get("roll_speed_radps"))
            db = pfloat(r.get("vertical_direction_before"))
            da = pfloat(r.get("vertical_direction_after"))
            out.append(
                {
                    "id": r["unit_id"],
                    "dep": r["unit_id"],
                    "buzz_dur": bd,
                    "post_pause": pb,
                    "total_gap": bd + pb,
                    "depth": dp,
                    "max_depth": md,
                    "is_transit": (md >= 200.0 and dp <= 0.75 * md),
                    "braking": None,
                    "speed3d": pfloat(r.get("speed_3d_mps")),
                    "vspeed": pfloat(r.get("vertical_speed_mps")),
                    "roll_deg": (rr * RAD2DEG) if rr is not None else None,
                    "dir_flip": (1.0 if db != da else 0.0) if (db is not None and da is not None) else None,
                }
            )
    return out


def sign_flip_p(vals: np.ndarray, rng: np.random.Generator, n_mc: int = 10000) -> float:
    n = len(vals)
    if n == 0:
        return 1.0
    obs = abs(float(np.mean(vals)))
    if n <= 16:
        cnt = 0
        total = 1 << n
        for mask in range(total):
            s = 0.0
            for i in range(n):
                s += vals[i] if ((mask >> i) & 1) else -vals[i]
            if abs(s / n) >= obs - 1e-15:
                cnt += 1
        return cnt / total
    signs = rng.choice([-1.0, 1.0], size=(n_mc, n))
    means = np.abs(np.mean(signs * vals[None, :], axis=1))
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_mc + 1))


def boot_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> list[float]:
    if len(vals) == 0:
        return [math.nan, math.nan]
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return [float(lo), float(hi)]


def summarize(vals: list[float], rng: np.random.Generator) -> dict:
    a = np.asarray([x for x in vals if math.isfinite(x)], dtype=np.float64)
    return {
        "n": int(len(a)),
        "mean": float(np.mean(a)) if len(a) else math.nan,
        "neg": int(np.sum(a < 0.0)),
        "pos": int(np.sum(a > 0.0)),
        "p": sign_flip_p(a, rng),
        "ci95": boot_ci(a, rng),
    }


def depth_matched_diff(short_rows: list[dict], long_rows: list[dict], metric: str) -> float | None:
    bs: dict[int, list[float]] = defaultdict(list)
    bl: dict[int, list[float]] = defaultdict(list)
    for r in short_rows:
        if r[metric] is not None:
            bs[int(math.floor(r["depth"] / 100.0))].append(r[metric])
    for r in long_rows:
        if r[metric] is not None:
            bl[int(math.floor(r["depth"] / 100.0))].append(r[metric])
    w_tot = 0.0
    s_tot = 0.0
    for b in sorted(set(bs) & set(bl)):
        if len(bs[b]) >= 2 and len(bl[b]) >= 2:
            w = float(min(len(bs[b]), len(bl[b])))
            w_tot += w
            s_tot += w * (float(np.mean(bl[b])) - float(np.mean(bs[b])))
    return (s_tot / w_tot) if w_tot > 0.0 else None


def eval_contrast(
    rows: list[dict],
    metrics: tuple[str, ...],
    group_key: str = "id",
    split_field: str = "total_gap",
    zone: str = "all",
    seed: int = SEED,
) -> dict:
    """Evaluate paired (high - low) contrast within each group."""
    rng = np.random.default_rng(seed)
    by_grp_lo: dict[str, list[dict]] = defaultdict(list)
    by_grp_hi: dict[str, list[dict]] = defaultdict(list)
    n_lo = n_hi = 0
    for r in rows:
        if zone == "transit" and not r["is_transit"]:
            continue
        if zone == "bottom" and r["is_transit"]:
            continue
        val = r[split_field]
        if split_field == "total_gap":
            if 5.0 < val <= 8.0:
                by_grp_lo[r[group_key]].append(r); n_lo += 1
            elif val > 8.0:
                by_grp_hi[r[group_key]].append(r); n_hi += 1
        elif split_field == "buzz_dur":
            if val <= 5.0:
                by_grp_lo[r[group_key]].append(r); n_lo += 1
            else:
                by_grp_hi[r[group_key]].append(r); n_hi += 1
        elif split_field == "post_pause":
            if val <= 3.0:
                by_grp_lo[r[group_key]].append(r); n_lo += 1
            else:
                by_grp_hi[r[group_key]].append(r); n_hi += 1
        else:
            raise ValueError(f"Unknown split_field: {split_field}")

    grps = sorted(set(by_grp_lo) & set(by_grp_hi))
    out: dict = {
        "group_key": group_key,
        "split_field": split_field,
        "zone": zone,
        "n_groups": len(grps),
        "n_lo": n_lo,
        "n_hi": n_hi,
    }
    for m in metrics:
        lo_vals, hi_vals, diff_vals = [], [], []
        for g in grps:
            vs_l = [r[m] for r in by_grp_lo[g] if r[m] is not None]
            vs_h = [r[m] for r in by_grp_hi[g] if r[m] is not None]
            if vs_l and vs_h:
                ml = float(np.mean(vs_l))
                mh = float(np.mean(vs_h))
                lo_vals.append(ml)
                hi_vals.append(mh)
                diff_vals.append(mh - ml)
        out[f"lo_{m}"] = summarize(lo_vals, rng)
        out[f"hi_{m}"] = summarize(hi_vals, rng)
        out[f"d_{m}"] = summarize(diff_vals, rng)

    for m in ("braking", "speed3d", "dir_flip"):
        if m not in metrics:
            continue
        dm_vals = []
        for g in grps:
            dv = depth_matched_diff(by_grp_lo[g], by_grp_hi[g], m)
            if dv is not None:
                dm_vals.append(dv)
        out[f"dm_{m}"] = summarize(dm_vals, rng)
    return out


def classify(dswp: dict, ceti: dict) -> tuple[str, str]:
    db = dswp["d_braking"]
    ds = dswp["d_speed3d"]
    dmb = dswp["dm_braking"]
    dms = dswp["dm_speed3d"]
    if (
        db["mean"] >= 0.08
        and db["p"] <= 0.01
        and ds["mean"] >= 0.08
        and ds["p"] <= 0.01
        and dmb["mean"] > 0.0
        and dmb["p"] <= 0.05
        and dms["mean"] > 0.0
        and dms["p"] <= 0.05
    ):
        v_prim = "BUZZ_SHORT_BRAKES_MORE"
    elif (db["mean"] <= -0.08 and db["p"] <= 0.01) or (
        ds["mean"] <= -0.08 and ds["p"] <= 0.01 and db["mean"] <= 0.0
    ):
        v_prim = "BUZZ_LONG_BRAKES_MORE"
    else:
        v_prim = "BUZZ_REGIME_FLAT_OR_MIXED"

    shared = ("speed3d", "vspeed", "roll_deg", "dir_flip", "depth")
    sig_dswp = [m for m in shared if dswp[f"d_{m}"]["p"] <= 0.05]
    all_sig_match = all(
        dswp[f"d_{m}"]["mean"] * ceti[f"d_{m}"]["mean"] > 0.0 for m in sig_dswp
    )
    any_ceti_sig = any(ceti[f"d_{m}"]["p"] <= 0.05 for m in sig_dswp)
    non_depth = ("speed3d", "vspeed", "roll_deg", "dir_flip")
    nd_agree = sum(
        1 for m in non_depth if dswp[f"d_{m}"]["mean"] * ceti[f"d_{m}"]["mean"] > 0.0
    )
    v_ceti = (
        "TRANSFERRED"
        if (sig_dswp and all_sig_match and any_ceti_sig and nd_agree >= 3)
        else "DIVERGED_OR_UNDERPOWERED"
    )
    return v_prim, v_ceti


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s590z-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    dswp_rows = load_dswp_rows(args.s590z_dir / "buzz_events.csv", args.s590z_dir / "trajectory_index.csv")
    ceti_rows = load_ceti_rows(args.s590z_dir / "ceti2024_buzz_features.csv")
    m_dswp = ("braking", "speed3d", "vspeed", "roll_deg", "dir_flip", "depth")
    m_ceti = ("speed3d", "vspeed", "roll_deg", "dir_flip", "depth")

    dswp_prim = eval_contrast(dswp_rows, m_dswp, group_key="id", split_field="total_gap", zone="all")
    dswp_transit = eval_contrast(dswp_rows, m_dswp, group_key="id", split_field="total_gap", zone="transit")
    dswp_bottom = eval_contrast(dswp_rows, m_dswp, group_key="id", split_field="total_gap", zone="bottom")
    dswp_bdur = eval_contrast(dswp_rows, ("braking", "speed3d", "dir_flip"), group_key="id", split_field="buzz_dur", zone="all")
    dswp_ppause = eval_contrast(dswp_rows, ("braking", "speed3d", "dir_flip"), group_key="id", split_field="post_pause", zone="all")
    dswp_dep = eval_contrast(dswp_rows, m_dswp, group_key="dep", split_field="total_gap", zone="all")
    ceti_prim = eval_contrast(ceti_rows, m_ceti, group_key="id", split_field="total_gap", zone="all")
    ceti_transit = eval_contrast(ceti_rows, m_ceti, group_key="id", split_field="total_gap", zone="transit")

    v_prim, v_ceti = classify(dswp_prim, ceti_prim)
    payload = {
        "verdict_dswp": v_prim,
        "verdict_ceti_transfer": v_ceti,
        "dswp_primary": dswp_prim,
        "dswp_g1_transit": dswp_transit,
        "dswp_g1_bottom": dswp_bottom,
        "dswp_g3_buzz_dur": dswp_bdur,
        "dswp_g3_post_pause": dswp_ppause,
        "dswp_g4_deployment": dswp_dep,
        "ceti_primary": ceti_prim,
        "ceti_g1_transit": ceti_transit,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_DSWP: {v_prim} | VERDICT_CETI_TRANSFER: {v_ceti}")
    print(f"DSWP PRIMARY ({dswp_prim['n_groups']} id, s={dswp_prim['n_lo']}, l={dswp_prim['n_hi']}):")
    for m in m_dswp:
        lo, hi, d = dswp_prim[f"lo_{m}"], dswp_prim[f"hi_{m}"], dswp_prim[f"d_{m}"]
        dm_s = f" dm={dswp_prim[f'dm_{m}']['mean']:+.4f}(p={dswp_prim[f'dm_{m}']['p']:.4f})" if f"dm_{m}" in dswp_prim else ""
        print(f"  {m:8s}: lo={lo['mean']:+.4f} hi={hi['mean']:+.4f} diff={d['mean']:+.4f} [{d['ci95'][0]:+.4f},{d['ci95'][1]:+.4f}] p={d['p']:.4f} (pos={d['pos']}/{d['n']}){dm_s}")
    print(f"CETI 2024 ({ceti_prim['n_groups']} u, s={ceti_prim['n_lo']}, l={ceti_prim['n_hi']}):")
    for m in m_ceti:
        lo, hi, d = ceti_prim[f"lo_{m}"], ceti_prim[f"hi_{m}"], ceti_prim[f"d_{m}"]
        print(f"  {m:8s}: lo={lo['mean']:+.4f} hi={hi['mean']:+.4f} diff={d['mean']:+.4f} [{d['ci95'][0]:+.4f},{d['ci95'][1]:+.4f}] p={d['p']:.4f} (pos={d['pos']}/{d['n']})")
    for nm, blk in [("DSWP TRANSIT", dswp_transit), ("DSWP BOTTOM ", dswp_bottom), ("DSWP BUZZDUR", dswp_bdur), ("DSWP PAUSE  ", dswp_ppause), ("DSWP DEPLOY ", dswp_dep)]:
        extra = ""
        for m in ("braking", "speed3d", "dir_flip"):
            if f"d_{m}" in blk:
                extra += f" {m}={blk['d_'+m]['mean']:+.4f}(p={blk['d_'+m]['p']:.4f})"
        print(f"{nm} ({blk['n_groups']}g, lo={blk['n_lo']}, hi={blk['n_hi']}):{extra}")


if __name__ == "__main__":
    main()
