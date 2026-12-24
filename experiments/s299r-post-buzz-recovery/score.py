#!/usr/bin/env python3
"""Post-buzz recovery in regular search-click pace on S299R Norway baseline tags.

Implements experiments/s299r-post-buzz-recovery/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA256 = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = raw.strip()
    if not s or s.upper() in {"NA", "NAN", "NULL"}:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


SONAR_TYPES = {"CAS", "HPS", "MPS"}


def load_s299r(data_dir: Path, strict_pre_exposure: bool = True) -> list[dict]:
    p = data_dir / "s299r_supplement.csv"
    if not p.exists():
        p = data_dir / "Supplement_data.csv"
    if not p.exists():
        raise FileNotFoundError(f"Missing S299R file in {data_dir}")
    got = sha256_file(p)
    if got != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch: got {got}, expected {EXPECTED_SHA256}")

    by_tag: dict[str, list[dict]] = defaultdict(list)
    first_sonar: dict[str, float] = {}
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ind = (row.get("ind", "") or "").strip()
            sfromtot = parse_float(row.get("sfromtot"))
            exp_type = (row.get("ExposureType", "") or "").strip()
            if not ind or sfromtot is None:
                continue
            if exp_type in SONAR_TYPES:
                if ind not in first_sonar or sfromtot < first_sonar[ind]:
                    first_sonar[ind] = sfromtot
                continue
            if exp_type != "BP":
                continue
            duration = parse_float(row.get("duration"))
            if duration is None:
                continue
            by_tag[ind].append({
                "ind": ind,
                "cluster": ind[:8],
                "sfromtot": sfromtot,
                "duration": duration,
                "label": (row.get("label", "") or "").strip(),
                "nextLabel": (row.get("nextLabel", "") or "").strip(),
                "depth_first": parse_float(row.get("depth_first")),
                "pitch_first": parse_float(row.get("pitch_first")),
                "vspeed_mean": parse_float(row.get("vspeed_mean")),
                "odba_rms": parse_float(row.get("odba_rms")),
                "fluken": parse_float(row.get("fluken")),
                "ICI_first": parse_float(row.get("ICI_first")),
                "ICI_med": parse_float(row.get("ICI_med")),
            })

    eligible = []
    for ind in sorted(by_tag.keys()):
        cut = first_sonar.get(ind, math.inf) if strict_pre_exposure else math.inf
        rows = sorted([r for r in by_tag[ind] if r["sfromtot"] < cut], key=lambda r: r["sfromtot"])
        for i in range(1, len(rows)):
            cur = rows[i]
            prev = rows[i - 1]
            if cur["label"] != "RC":
                continue
            if prev["label"] not in ("BUZZ", "RC"):
                continue
            prev_gap = cur["sfromtot"] - (prev["sfromtot"] + prev["duration"])
            if not (0.0 <= prev_gap <= 300.0):
                continue
            if cur["duration"] <= 0.0:
                continue
            req = (
                cur["depth_first"],
                cur["pitch_first"],
                cur["vspeed_mean"],
                cur["odba_rms"],
                cur["fluken"],
                cur["ICI_first"],
                cur["ICI_med"],
            )
            if any(v is None for v in req):
                continue
            if not (0.20 <= cur["ICI_first"] <= 2.50 and 0.20 <= cur["ICI_med"] <= 2.50):
                continue
            eligible.append({
                "ind": ind,
                "cluster": cur["cluster"],
                "sfromtot": cur["sfromtot"],
                "prev_label": prev["label"],
                "next_label": cur["nextLabel"],
                "is_post_buzz": 1.0 if prev["label"] == "BUZZ" else 0.0,
                "prev_gap": prev_gap,
                "depth_first": cur["depth_first"],
                "x0": [
                    cur["depth_first"],
                    cur["pitch_first"],
                    cur["vspeed_mean"],
                    cur["odba_rms"],
                    cur["fluken"],
                    math.log(cur["duration"]),
                    math.log(prev_gap + 1.0),
                ],
                "y_first": math.log(cur["ICI_first"]),
                "y_med": math.log(cur["ICI_med"]),
                "y_accel": math.log(cur["ICI_first"]) - math.log(cur["ICI_med"]),
            })

    # Keep clusters with >= 10 eligible trains
    counts: dict[str, int] = defaultdict(int)
    for r in eligible:
        counts[r["cluster"]] += 1
    return [r for r in eligible if counts[r["cluster"]] >= 10]


def fit_ridge_predict(
    X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = 1.0
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0, ddof=1)
    sd_safe = np.where(sd > 0.0, sd, 1.0)
    Z_tr = (X_tr - mu) / sd_safe
    Z_te = (X_te - mu) / sd_safe

    y_mean = float(y_tr.mean())
    yc = y_tr - y_mean
    p = Z_tr.shape[1]
    A = Z_tr.T @ Z_tr + lam * np.eye(p, dtype=np.float64)
    b = Z_tr.T @ yc
    beta = np.linalg.solve(A, b)
    pred = y_mean + Z_te @ beta
    return pred, beta, sd_safe


def lodco_evaluate(
    rows: list[dict],
    target_key: str,
    cue_vals: np.ndarray,
    lam: float = 1.0,
) -> dict:
    clusters = sorted({r["cluster"] for r in rows})
    X0 = np.asarray([r["x0"] for r in rows], dtype=np.float64)
    X1 = np.column_stack([X0, cue_vals])
    y = np.asarray([r[target_key] for r in rows], dtype=np.float64)
    cl_arr = np.asarray([r["cluster"] for r in rows])

    mse0_list = []
    mse1_list = []
    dmse_list = []
    rel_list = []
    beta_std_list = []
    beta_raw_list = []
    se0_all = []
    se1_all = []

    for cl in clusters:
        te = cl_arr == cl
        tr = ~te
        p0, _, _ = fit_ridge_predict(X0[tr], y[tr], X0[te], lam=lam)
        p1, beta1, sd1 = fit_ridge_predict(X1[tr], y[tr], X1[te], lam=lam)
        se0 = (y[te] - p0) ** 2
        se1 = (y[te] - p1) ** 2
        m0 = float(se0.mean())
        m1 = float(se1.mean())
        dm = m0 - m1
        rg = 100.0 * dm / m0 if m0 > 0.0 else 0.0
        mse0_list.append(m0)
        mse1_list.append(m1)
        dmse_list.append(dm)
        rel_list.append(rg)
        beta_std_list.append(float(beta1[-1]))
        beta_raw_list.append(float(beta1[-1] / sd1[-1]))
        se0_all.append(se0)
        se1_all.append(se1)

    se0_cat = np.concatenate(se0_all)
    se1_cat = np.concatenate(se1_all)
    pooled_m0 = float(se0_cat.mean())
    pooled_m1 = float(se1_cat.mean())
    pooled_rel = 100.0 * (pooled_m0 - pooled_m1) / pooled_m0 if pooled_m0 > 0.0 else 0.0

    return {
        "n_trains": len(rows),
        "n_clusters": len(clusters),
        "clusters": clusters,
        "eq_mse0": float(np.mean(mse0_list)),
        "eq_mse1": float(np.mean(mse1_list)),
        "eq_dmse": float(np.mean(dmse_list)),
        "eq_rel_gain": float(np.mean(rel_list)),
        "pooled_mse0": pooled_m0,
        "pooled_mse1": pooled_m1,
        "pooled_rel_gain": pooled_rel,
        "pos_clusters": int(sum(1 for d in dmse_list if d > 0.0)),
        "mean_beta_std": float(np.mean(beta_std_list)),
        "mean_beta_raw": float(np.mean(beta_raw_list)),
        "cluster_dmse": dmse_list,
        "cluster_rel": rel_list,
    }


def sign_flip_p(vals: list[float], rng: np.random.Generator, n_flips: int = 10000) -> float:
    arr = np.asarray(vals, dtype=np.float64)
    c = len(arr)
    if c == 0:
        return 1.0
    obs = abs(float(arr.mean()))
    if c <= 16:
        tot = 1 << c
        cnt = 0
        for mask in range(tot):
            s = 0.0
            for i in range(c):
                s += arr[i] if ((mask >> i) & 1) else -arr[i]
            if abs(s / c) >= obs - 1e-15:
                cnt += 1
        return cnt / tot
    signs = rng.choice([-1.0, 1.0], size=(n_flips, c))
    means = np.abs(signs @ arr) / c
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_flips + 1))


def bootstrap_ci(vals: list[float], rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975], method="linear")
    return float(lo), float(hi)


def circular_shift_p(
    rows: list[dict],
    target_key: str,
    cue_vals: np.ndarray,
    obs_rel_gain: float,
    n_shifts: int = 500,
    seed: int = 20261224,
) -> tuple[float, float, float]:
    # Group row indices by tag (preserving chronological order within tag)
    tag_idxs: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        tag_idxs[r["ind"]].append(i)
    tag_lists = [np.asarray(tag_idxs[t], dtype=np.int64) for t in sorted(tag_idxs.keys())]

    rng = np.random.default_rng(seed)
    null_gains = np.empty(n_shifts, dtype=np.float64)
    for k in range(n_shifts):
        shifted = cue_vals.copy()
        for idxs in tag_lists:
            m = len(idxs)
            if m > 1:
                off = int(rng.integers(1, m))
                shifted[idxs] = np.roll(cue_vals[idxs], off)
        res = lodco_evaluate(rows, target_key, shifted, lam=1.0)
        null_gains[k] = res["eq_rel_gain"]

    p_shift = float((1 + np.sum(null_gains >= obs_rel_gain - 1e-15)) / (n_shifts + 1))
    return p_shift, float(null_gains.mean()), float(null_gains.std(ddof=1))


def full_analysis(
    rows: list[dict],
    target_key: str,
    cue_vals: np.ndarray,
    n_shifts: int = 500,
    seed: int = 20261224,
) -> dict:
    res = lodco_evaluate(rows, target_key, cue_vals, lam=1.0)
    rng = np.random.default_rng(seed)
    p_cl = sign_flip_p(res["cluster_dmse"], rng)
    ci_lo, ci_hi = bootstrap_ci(res["cluster_rel"], rng)
    p_sh, sh_mean, sh_sd = circular_shift_p(rows, target_key, cue_vals, res["eq_rel_gain"], n_shifts=n_shifts, seed=seed)
    res.update({
        "p_cluster": p_cl,
        "ci_rel_lo": ci_lo,
        "ci_rel_hi": ci_hi,
        "p_shift": p_sh,
        "shift_mean": sh_mean,
        "shift_sd": sh_sd,
    })
    return res


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(20261224)
    rows_noise = []
    rows_sig = []
    for c in range(12):
        cl = f"sw20_{100+c:03d}"
        ind = f"{cl}a"
        for i in range(60):
            x0 = rng.normal(0.0, 1.0, size=7).tolist()
            cue = float(rng.integers(0, 2))
            y_base = 0.2 * x0[0] - 0.1 * x0[1] + 0.15 * x0[6] + float(rng.normal(0.0, 0.20))
            rows_noise.append({"ind": ind, "cluster": cl, "x0": x0, "y_first": y_base, "is_post_buzz": cue})
            rows_sig.append({"ind": ind, "cluster": cl, "x0": x0, "y_first": y_base - 0.18 * cue, "is_post_buzz": cue})

    r_n = full_analysis(rows_noise, "y_first", np.asarray([r["is_post_buzz"] for r in rows_noise]), n_shifts=100, seed=101)
    r_s = full_analysis(rows_sig, "y_first", np.asarray([r["is_post_buzz"] for r in rows_sig]), n_shifts=100, seed=102)
    print(f"  [Noise cue]   rel_gain={r_n['eq_rel_gain']:+.3f}%, p_cl={r_n['p_cluster']:.4f}, p_sh={r_n['p_shift']:.4f}")
    print(f"  [Planted cue] rel_gain={r_s['eq_rel_gain']:+.3f}%, p_cl={r_s['p_cluster']:.4f}, p_sh={r_s['p_shift']:.4f}")
    assert r_n["eq_rel_gain"] <= 0.5, f"Noise cue gained too much: {r_n['eq_rel_gain']}"
    assert r_s["eq_rel_gain"] > 5.0 and r_s["p_shift"] < 0.02, f"Planted cue failed: {r_s}"
    print("Self-test PASSED.")


def decide_verdict(p1: dict, g_gap: dict, g_deep: dict) -> str:
    pos_frac = p1["pos_clusters"] / p1["n_clusters"]
    if (
        p1["eq_rel_gain"] >= 1.0
        and p1["p_cluster"] <= 0.01
        and p1["p_shift"] <= 0.01
        and pos_frac >= 0.75
        and g_gap["eq_rel_gain"] > 0.0
        and g_deep["eq_rel_gain"] > 0.0
    ):
        return "SUPPORTED_POST_BUZZ"
    if p1["eq_rel_gain"] <= 0.0 or p1["p_cluster"] > 0.05 or p1["p_shift"] > 0.05:
        return "NOT_SUPPORTED"
    return "INCONCLUSIVE"


def fmt(label: str, r: dict) -> str:
    return (
        f"{label:26s} | n={r['n_trains']:4d} cl={r['n_clusters']:2d} | "
        f"M0={r['eq_mse0']:.6f} M1={r['eq_mse1']:.6f} | "
        f"rel={r['eq_rel_gain']:+.3f}% (pool {r['pooled_rel_gain']:+.3f}%) "
        f"pos={r['pos_clusters']}/{r['n_clusters']} | "
        f"beta_raw={r['mean_beta_raw']:+.4f} | "
        f"p_cl={r['p_cluster']:.4f} p_sh={r['p_shift']:.4f} "
        f"CI=[{r['ci_rel_lo']:+.3f}%, {r['ci_rel_hi']:+.3f}%]"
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

    rows = load_s299r(Path(args.data_dir), strict_pre_exposure=True)
    n_post_buzz = sum(1 for r in rows if r["is_post_buzz"] == 1.0)
    n_post_rc = len(rows) - n_post_buzz
    print(f"Loaded S299R strictly pre-exposure trains: {len(rows)} (post-BUZZ={n_post_buzz}, post-RC={n_post_rc})")

    cue = np.asarray([r["is_post_buzz"] for r in rows], dtype=np.float64)
    p1 = full_analysis(rows, "y_first", cue)
    s1 = full_analysis(rows, "y_med", cue)
    s2 = full_analysis(rows, "y_accel", cue)

    # Sensitivity: all BP rows (including BP rows after first sonar exposure)
    rows_all_bp = load_s299r(Path(args.data_dir), strict_pre_exposure=False)
    p1_all_bp = full_analysis(
        rows_all_bp, "y_first", np.asarray([r["is_post_buzz"] for r in rows_all_bp], dtype=np.float64)
    )

    # Strictly-future placebo: nextLabel == 'BUZZ' vs 'RC'
    rows_fut = [r for r in rows if r["next_label"] in ("BUZZ", "RC")]
    # Keep clusters with >= 10
    fc = defaultdict(int)
    for r in rows_fut:
        fc[r["cluster"]] += 1
    rows_fut = [r for r in rows_fut if fc[r["cluster"]] >= 10]
    cue_fut = np.asarray([1.0 if r["next_label"] == "BUZZ" else 0.0 for r in rows_fut], dtype=np.float64)
    fut_placebo = full_analysis(rows_fut, "y_first", cue_fut)

    # Guards
    rows_gap = [r for r in rows if r["prev_gap"] <= 60.0]
    gc = defaultdict(int)
    for r in rows_gap:
        gc[r["cluster"]] += 1
    rows_gap = [r for r in rows_gap if gc[r["cluster"]] >= 10]
    g_gap = full_analysis(rows_gap, "y_first", np.asarray([r["is_post_buzz"] for r in rows_gap], dtype=np.float64))

    rows_deep = [r for r in rows if r["depth_first"] >= 200.0]
    dc = defaultdict(int)
    for r in rows_deep:
        dc[r["cluster"]] += 1
    rows_deep = [r for r in rows_deep if dc[r["cluster"]] >= 10]
    g_deep = full_analysis(rows_deep, "y_first", np.asarray([r["is_post_buzz"] for r in rows_deep], dtype=np.float64))

    verdict = decide_verdict(p1, g_gap, g_deep)

    print("\n=== PRIMARY & SECONDARY (LODCO Ridge, lambda=1.0) ===")
    print(fmt("P1: ln(ICI_first)", p1))
    print(fmt("S1: ln(ICI_med)", s1))
    print(fmt("S2: ln_accel", s2))
    print("\n=== PLACEBO & GUARDS (on ln ICI_first) ===")
    print(fmt("Placebo: nextLabel==BUZZ", fut_placebo))
    print(fmt("Guard: prev_gap <= 60s", g_gap))
    print(fmt("Guard: depth >= 200m", g_deep))
    print(fmt("Sensitivity: all BP rows", p1_all_bp))
    print(f"\nVERDICT: {verdict}")

    out = {
        "n_post_buzz": n_post_buzz,
        "n_post_rc": n_post_rc,
        "p1": p1,
        "s1": s1,
        "s2": s2,
        "fut_placebo": fut_placebo,
        "g_gap": g_gap,
        "g_deep": g_deep,
        "p1_all_bp": p1_all_bp,
        "verdict": verdict,
    }
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
