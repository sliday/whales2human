#!/usr/bin/env python3
"""Within-dive bottom-phase depth-click-pace coupling across 7 regions (S429C).

Implements experiments/s429c-bottom-depth-click-pace/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_tag_meta(path: Path) -> dict[str, dict]:
    if sha256_file(path) != SHA_TAGS:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    meta = {}
    with path.open("r", encoding="utf-8-sig") as f:
        header = f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) < 5:
                continue
            tag = parts[1].strip('"')
            loc = parts[2].strip('"')
            year = parts[3].strip('"')
            sex = parts[4].strip('"')
            meta[tag] = {"region": loc, "year": year, "sex": sex}
    return meta


def load_clall(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw_t: dict[str, list[float]] = defaultdict(list)
    raw_z: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
        header = f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            ts = parts[1]
            zs = parts[3]
            if ts == "NA" or zs == "NA":
                continue
            try:
                tv = float(ts)
                zv = float(zs)
            except ValueError:
                continue
            if not (math.isfinite(tv) and math.isfinite(zv)):
                continue
            tag = parts[2].strip('"')
            raw_t[tag].append(tv)
            raw_z[tag].append(zv)
    out = {}
    for tag in sorted(raw_t.keys()):
        t = np.asarray(raw_t[tag], dtype=np.float64)
        z = np.asarray(raw_z[tag], dtype=np.float64)
        order = np.argsort(t, kind="mergesort")
        out[tag] = (t[order], z[order])
    return out


def extract_bottom_dives(
    tags_data: dict[str, tuple[np.ndarray, np.ndarray]],
    tag_subset: set[str] | None,
    z_frac: float = 0.75,
    min_span_m: float = 50.0,
) -> dict[str, list[tuple[np.ndarray, np.ndarray]]]:
    """Return {tag: [(depth_km_arr, ln_ici_arr), ...]} for eligible bottom-phase dives."""
    by_tag: dict[str, list[tuple[np.ndarray, np.ndarray]]] = {}
    for tag, (t, z) in tags_data.items():
        if tag_subset is not None and tag not in tag_subset:
            continue
        n = len(t)
        if n < 35:
            continue
        g = np.diff(t)
        # Dive IDs from raw-click breaks > 600 s
        breaks = np.where(g > 600.0)[0]
        dive_starts = np.r_[0, breaks + 1]
        dive_ends = np.r_[breaks + 1, n]
        dive_id = np.empty(n, dtype=np.int32)
        dive_max_z = np.empty(len(dive_starts), dtype=np.float64)
        for d_idx, (s, e) in enumerate(zip(dive_starts, dive_ends)):
            dive_id[s:e] = d_idx
            dive_max_z[d_idx] = float(np.max(z[s:e]))

        # Uniform usual() regular-click filter
        keep = (np.r_[9.0, g] > 0.2) & (np.r_[g, 9.0] > 0.2)
        tu = t[keep]
        zu = z[keep]
        du = dive_id[keep]
        if len(tu) < 31:
            continue

        # Consecutive retained usual clicks in same dive
        same_dive = du[1:] == du[:-1]
        ici = np.diff(tu)
        z0 = zu[:-1]
        z1 = zu[1:]
        z_mid = 0.5 * (z0 + z1)
        d_int = du[:-1]
        d_max = dive_max_z[d_int]
        valid = (
            same_dive
            & (z0 >= 0.0)
            & (z1 >= 0.0)
            & (ici > 0.20)
            & (ici <= 2.50)
            & (d_max >= 200.0)
            & (z_mid >= z_frac * d_max)
        )
        if not np.any(valid):
            continue

        v_d = d_int[valid]
        v_z = z_mid[valid]
        v_l = np.log(ici[valid])

        dives = []
        # Group by dive ID
        uniq_d, start_idx = np.unique(v_d, return_index=True)
        end_idx = np.r_[start_idx[1:], len(v_d)]
        for s, e in zip(start_idx, end_idx):
            if e - s < 30:
                continue
            zm = v_z[s:e]
            if float(zm.max() - zm.min()) < min_span_m:
                continue
            dives.append((zm / 1000.0, v_l[s:e]))
        if dives:
            by_tag[tag] = dives
    return by_tag


def ols_slope(x: np.ndarray, y: np.ndarray) -> float:
    dx = x - x.mean()
    dy = y - y.mean()
    denom = float(np.dot(dx, dx))
    if denom == 0.0:
        return 0.0
    return float(np.dot(dx, dy) / denom)


def rankdata_avg(x: np.ndarray) -> np.ndarray:
    xr = np.round(x, 12)
    order = np.argsort(xr, kind="mergesort")
    ranks = np.empty(len(xr), dtype=np.float64)
    sx = xr[order]
    n = len(xr)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and sx[j + 1] == sx[i]:
            j += 1
        ranks[order[i : j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks


def spearman_r(x: np.ndarray, y: np.ndarray) -> float:
    rx = rankdata_avg(x)
    ry = rankdata_avg(y)
    dx = rx - rx.mean()
    dy = ry - ry.mean()
    den = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    if den == 0.0:
        return 0.0
    return float(np.dot(dx, dy) / den)


def evaluate_cohort(
    by_tag: dict[str, list[tuple[np.ndarray, np.ndarray]]],
    meta: dict[str, dict] | None = None,
    use_spearman: bool = False,
    n_shifts: int = 500,
    seed: int = 20261224,
) -> dict:
    tags = sorted(by_tag.keys())
    n_tags = len(tags)
    n_dives = sum(len(by_tag[t]) for t in tags)
    n_ints = sum(len(x) for t in tags for x, _ in by_tag[t])

    tag_means = np.empty(n_tags, dtype=np.float64)
    tag_map: dict[str, float] = {}
    for ti, tag in enumerate(tags):
        dives = by_tag[tag]
        vals = [spearman_r(x, y) if use_spearman else ols_slope(x, y) for x, y in dives]
        m = float(np.mean(vals))
        tag_means[ti] = m
        tag_map[tag] = m

    b_tag = float(tag_means.mean())
    pos_tags = int(np.sum(tag_means > 0.0))
    neg_tags = int(np.sum(tag_means < 0.0))

    # Sign-flip p_tag (10,000 flips)
    rng = np.random.default_rng(seed)
    obs_abs = abs(b_tag)
    signs = rng.choice([-1.0, 1.0], size=(10000, n_tags))
    flip_means = np.abs(signs @ tag_means) / n_tags
    p_tag = float((1 + np.sum(flip_means >= obs_abs - 1e-15)) / 10001)

    # 95% tag-bootstrap CI (2,000 resamples)
    b_idx = rng.integers(0, n_tags, size=(2000, n_tags))
    boot_means = tag_means[b_idx].mean(axis=1)
    ci_lo, ci_hi = np.quantile(boot_means, [0.025, 0.975], method="linear")

    # 500-shift circular-shift null inside each dive
    rng_sh = np.random.default_rng(seed)
    null_means = np.zeros(n_shifts, dtype=np.float64)
    for ti, tag in enumerate(tags):
        dives = by_tag[tag]
        w = 1.0 / (n_tags * len(dives))
        for x, y in dives:
            m = len(x)
            if use_spearman:
                rx = rankdata_avg(x)
                ry = rankdata_avg(y)
                dx = rx - rx.mean()
                dy = ry - ry.mean()
                den = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
                if den == 0.0:
                    continue
                ux = dx / math.sqrt(float(np.dot(dx, dx)))
                uy = dy / math.sqrt(float(np.dot(dy, dy)))
                offs = rng_sh.integers(1, m, size=n_shifts)
                vals = np.array([float(np.dot(ux, np.roll(uy, int(o)))) for o in offs], dtype=np.float64)
            else:
                dx = x - x.mean()
                dy = y - y.mean()
                den = float(np.dot(dx, dx))
                if den == 0.0:
                    continue
                ux = dx / den
                offs = rng_sh.integers(1, m, size=n_shifts)
                vals = np.array([float(np.dot(ux, np.roll(dy, int(o)))) for o in offs], dtype=np.float64)
            null_means += w * vals

    null_mean = float(null_means.mean())
    null_sd = float(null_means.std(ddof=1)) if n_shifts > 1 else 0.0
    p_shift = float((1 + np.sum(np.abs(null_means - null_mean) >= abs(b_tag - null_mean) - 1e-15)) / (n_shifts + 1))

    res = {
        "n_tags": n_tags,
        "n_dives": n_dives,
        "n_intervals": n_ints,
        "b_tag": b_tag,
        "pos_tags": pos_tags,
        "neg_tags": neg_tags,
        "p_tag": p_tag,
        "ci_lo": float(ci_lo),
        "ci_hi": float(ci_hi),
        "null_mean": null_mean,
        "null_sd": null_sd,
        "p_shift": p_shift,
    }

    if meta is not None:
        reg_vals: dict[str, list[float]] = defaultdict(list)
        sex_vals: dict[str, list[float]] = defaultdict(list)
        for tag in tags:
            if tag in meta:
                reg_vals[meta[tag]["region"]].append(tag_map[tag])
                sex_vals[meta[tag]["sex"]].append(tag_map[tag])
        regions = {}
        for r in sorted(reg_vals.keys()):
            arr = np.asarray(reg_vals[r], dtype=np.float64)
            regions[r] = {
                "n_tags": len(arr),
                "mean": float(arr.mean()),
                "pos": int(np.sum(arr > 0.0)),
                "neg": int(np.sum(arr < 0.0)),
            }
        b_region = float(np.mean([v["mean"] for v in regions.values()])) if regions else math.nan
        same_sign_regions = sum(1 for v in regions.values() if v["mean"] * b_tag > 0.0)
        res["regions"] = regions
        res["b_region"] = b_region
        res["same_sign_regions"] = same_sign_regions
        res["n_regions"] = len(regions)

        # Sex contrast M vs F
        m_arr = np.asarray(sex_vals.get("M", []), dtype=np.float64)
        f_arr = np.asarray(sex_vals.get("F", []), dtype=np.float64)
        if len(m_arr) > 0 and len(f_arr) > 0:
            diff_mf = float(m_arr.mean() - f_arr.mean())
            pooled = np.concatenate([m_arr, f_arr])
            nm = len(m_arr)
            rng_s = np.random.default_rng(seed + 7)
            cnt = 0
            for _ in range(5000):
                perm = rng_s.permutation(pooled)
                d = float(perm[:nm].mean() - perm[nm:].mean())
                if abs(d) >= abs(diff_mf) - 1e-15:
                    cnt += 1
            p_sex = (1 + cnt) / 5001
            res["sex_contrast"] = {
                "n_M": len(m_arr),
                "mean_M": float(m_arr.mean()),
                "n_F": len(f_arr),
                "mean_F": float(f_arr.mean()),
                "diff_M_minus_F": diff_mf,
                "p_sex": p_sex,
                "excluded_counts": {k: len(sex_vals.get(k, [])) for k in sorted(sex_vals) if k not in ("M", "F")},
            }
            # Post hoc: pool M + PM (Kaikoura coded PM in ListOfTagsUsed.txt) vs F (confounded with region)
            mpm_arr = np.concatenate([m_arr, np.asarray(sex_vals.get("PM", []), dtype=np.float64)])
            diff_mpm = float(mpm_arr.mean() - f_arr.mean())
            pooled_mpm = np.concatenate([mpm_arr, f_arr])
            nmpm = len(mpm_arr)
            rng_s2 = np.random.default_rng(seed + 8)
            cnt2 = 0
            for _ in range(5000):
                perm = rng_s2.permutation(pooled_mpm)
                d = float(perm[:nmpm].mean() - perm[nmpm:].mean())
                if abs(d) >= abs(diff_mpm) - 1e-15:
                    cnt2 += 1
            res["sex_contrast_posthoc_mpm"] = {
                "n_MPM": len(mpm_arr),
                "mean_MPM": float(mpm_arr.mean()),
                "n_F": len(f_arr),
                "mean_F": float(f_arr.mean()),
                "diff_MPM_minus_F": diff_mpm,
                "p_sex": (1 + cnt2) / 5001,
            }
    return res


def decide_verdict(primary: dict, g1: dict) -> str:
    same_sign_g1 = (primary["b_tag"] * g1["b_tag"]) > 0.0
    if (
        abs(primary["b_tag"]) >= 0.05
        and primary["p_tag"] <= 0.01
        and primary["p_shift"] <= 0.01
        and primary["same_sign_regions"] >= 5
        and same_sign_g1
        and g1["p_tag"] <= 0.025
        and g1["p_shift"] <= 0.025
    ):
        return "DEPTH_COUPLED_BOTTOM"
    if primary["p_tag"] > 0.05 or primary["p_shift"] > 0.05 or abs(primary["b_tag"]) < 0.02:
        return "NULL_OR_NO_COUPLING"
    return "MIXED_OR_INCONCLUSIVE"


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(20261224)
    # 1. Independent autocorrelated AR(1) depth & ln_ici
    by_null: dict[str, list[tuple[np.ndarray, np.ndarray]]] = {}
    by_pos: dict[str, list[tuple[np.ndarray, np.ndarray]]] = {}
    for t in range(30):
        tag = f"tag_{t:02d}"
        dives_n = []
        dives_p = []
        for _ in range(5):
            n = 120
            z = np.zeros(n)
            y = np.zeros(n)
            for i in range(1, n):
                z[i] = 0.90 * z[i - 1] + rng.normal(0.0, 0.03)
                y[i] = 0.85 * y[i - 1] + rng.normal(0.0, 0.05)
            z_km = 0.8 + z
            dives_n.append((z_km, y))
            dives_p.append((z_km, y + 0.50 * z_km))
        by_null[tag] = dives_n
        by_pos[tag] = dives_p

    rn = evaluate_cohort(by_null, n_shifts=200, seed=101)
    rp = evaluate_cohort(by_pos, n_shifts=200, seed=102)
    print(f"  [AR(1) null]   b_tag={rn['b_tag']:+.4f}, p_tag={rn['p_tag']:.4f}, p_shift={rn['p_shift']:.4f}")
    print(f"  [Planted +0.5] b_tag={rp['b_tag']:+.4f}, p_tag={rp['p_tag']:.4f}, p_shift={rp['p_shift']:.4f}")
    assert rn["p_shift"] > 0.10, f"Null AR(1) falsely fired: p_shift={rn['p_shift']}"
    assert rp["p_shift"] < 0.01 and abs(rp["b_tag"] - 0.50) < 0.10, f"Planted slope failed: {rp}"
    print("Self-test PASSED.")


def fmt(label: str, r: dict) -> str:
    return (
        f"{label:26s} | tags={r['n_tags']:3d} dives={r['n_dives']:4d} ints={r['n_intervals']:7d} | "
        f"b_tag={r['b_tag']:+.4f} (pos={r['pos_tags']}/{r['n_tags']}) | "
        f"p_tag={r['p_tag']:.4f} p_shift={r['p_shift']:.4f} CI=[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]"
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json-out", type=str, default="")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    data_dir = Path(args.data_dir)
    meta = load_tag_meta(data_dir / "ListOfTagsUsed.txt")
    clall = load_clall(data_dir / "clall.txt")
    listed_set = set(meta.keys())

    dives_primary = extract_bottom_dives(clall, listed_set, z_frac=0.75, min_span_m=50.0)
    dives_g1 = extract_bottom_dives(clall, listed_set, z_frac=0.85, min_span_m=30.0)
    dives_g2 = extract_bottom_dives(clall, None, z_frac=0.75, min_span_m=50.0)

    primary = evaluate_cohort(dives_primary, meta=meta, use_spearman=False)
    g1 = evaluate_cohort(dives_g1, meta=meta, use_spearman=False)
    g2 = evaluate_cohort(dives_g2, meta=None, use_spearman=False)
    g3 = evaluate_cohort(dives_primary, meta=meta, use_spearman=True)

    verdict = decide_verdict(primary, g1)

    print("=== PRIMARY & GUARDS (S429C Bottom-Phase Depth-Click-Pace) ===")
    print(fmt("Primary (listed, >=0.75)", primary))
    print(f"  Equal-region mean (7 regions): b_region={primary['b_region']:+.4f}, same_sign={primary['same_sign_regions']}/{primary['n_regions']}")
    for reg, rv in primary["regions"].items():
        print(f"    {reg:15s}: n={rv['n_tags']:2d}, mean={rv['mean']:+.4f} (pos={rv['pos']}, neg={rv['neg']})")
    if "sex_contrast" in primary:
        sc = primary["sex_contrast"]
        print(f"  Sex contrast (S1, planned M vs F): M(n={sc['n_M']})={sc['mean_M']:+.4f} vs F(n={sc['n_F']})={sc['mean_F']:+.4f}, diff={sc['diff_M_minus_F']:+.4f}, p_sex={sc['p_sex']:.4f} (excluded={sc['excluded_counts']})")
        sp = primary["sex_contrast_posthoc_mpm"]
        print(f"  Sex contrast (post hoc M+PM vs F): M+PM(n={sp['n_MPM']})={sp['mean_MPM']:+.4f} vs F(n={sp['n_F']})={sp['mean_F']:+.4f}, diff={sp['diff_MPM_minus_F']:+.4f}, p_sex={sp['p_sex']:.4f}")
    print(fmt("Guard G1 (core >=0.85)", g1))
    print(fmt("Guard G2 (all tags)", g2))
    print(fmt("Guard G3 (Spearman rho)", g3))
    print(f"\nVERDICT: {verdict}")

    out = {
        "primary": primary,
        "g1_core": g1,
        "g2_all_tags": g2,
        "g3_spearman": g3,
        "verdict": verdict,
    }
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
