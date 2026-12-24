#!/usr/bin/env python3
"""T-2630: Global intra-train search acceleration and ensuing pause duration (S429C).

Frozen plan: experiments/global-train-acceleration-pause/plan.md
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

CLALL_SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TAGS_SHA256 = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"

ALPHA_RIDGE = 10.0
LAMBDA_LOGIT = 10.0
MIN_CLICKS = 10
PAUSE_THR_S = 5.0
N_SHIFTS = 500
N_BOOT = 2000
N_FLIPS_LARGE = 10000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_tag_regions(path: Path) -> dict[str, str]:
    got = sha256_file(path)
    if got != TAGS_SHA256:
        raise ValueError(f"SHA-256 mismatch for ListOfTagsUsed.txt: {got} != {TAGS_SHA256}")
    tag_reg: dict[str, str] = {}
    with path.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            parts = line.split()
            if len(parts) >= 3:
                tag = parts[1].strip('"')
                loc = parts[2].strip('"')
                tag_reg[tag] = loc
    return tag_reg


def load_clicks(clall_path: Path, valid_tags: set[str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    got = sha256_file(clall_path)
    if got != CLALL_SHA256:
        raise ValueError(f"SHA-256 mismatch for clall.txt: {got} != {CLALL_SHA256}")
    raw: dict[str, list[tuple[float, float]]] = {t: [] for t in valid_tags}
    with clall_path.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) >= 4:
                tag = p[2].strip('"')
                if tag in raw:
                    z = float(p[3]) if p[3] != "NA" else math.nan
                    raw[tag].append((float(p[1]), z))
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for tag, rows in raw.items():
        if not rows:
            continue
        rows.sort(key=lambda r: r[0])
        arr = np.asarray(rows, dtype=np.float64)
        _, idx = np.unique(arr[:, 0], return_index=True)
        out[tag] = (arr[idx, 0], arr[idx, 1])
    return out


def usual_mask(t: np.ndarray) -> np.ndarray:
    """Drop buzz clicks (adjacent gap <= 0.2 s) as in experiments/next_click.py::usual()."""
    if len(t) <= 1:
        return np.ones(len(t), dtype=bool)
    g = np.diff(t)
    return (np.r_[9.0, g] > 0.2) & (np.r_[g, 9.0] > 0.2)


def extract_trains(
    clicks: dict[str, tuple[np.ndarray, np.ndarray]],
    tag_reg: dict[str, str],
    max_gap_after: float = 600.0,
    shuffle_interior: bool = False,
    seed: int = 20261225,
) -> list[dict]:
    rng = np.random.default_rng(seed)
    rows: list[dict] = []
    for tag in sorted(clicks.keys()):
        t_raw, z_raw = clicks[tag]
        u = usual_mask(t_raw)
        t = t_raw[u]
        z = z_raw[u]
        if len(t) < MIN_CLICKS + 1:
            continue
        gaps = np.diff(t)
        breaks = np.where(gaps >= PAUSE_THR_S)[0]
        starts = np.r_[0, breaks + 1]
        ends = np.r_[breaks, len(t) - 1]
        reg = tag_reg[tag]
        for s_idx, e_idx in zip(starts, ends):
            k = int(e_idx - s_idx + 1)
            if k < MIN_CLICKS:
                continue
            if e_idx >= len(t) - 1:
                continue  # no following click
            gap_after = float(gaps[e_idx])
            if not (PAUSE_THR_S <= gap_after <= max_gap_after):
                continue
            z0 = float(z[s_idx])
            z1 = float(z[e_idx])
            if not (math.isfinite(z0) and math.isfinite(z1)):
                continue
            g = gaps[s_idx:e_idx]  # length k - 1
            if not np.all((g > 0.20) & (g < PAUSE_THR_S)):
                continue
            dur = float(t[e_idx] - t[s_idx])
            if dur <= 0.0:
                continue
            lg = np.log(g)
            lg_int = lg[:-1].copy()
            if shuffle_interior:
                rng.shuffle(lg_int)
            med_lg = float(np.median(lg_int))
            ln_last_ratio = float(lg[-1] - med_lg)
            ln_accel_int = float(np.mean(lg_int[:3]) - np.mean(lg_int[-3:]))
            ln_accel_2472 = float(lg_int[0] - med_lg)
            dz_train = (z1 - z0) / dur
            rows.append({
                "tag": tag,
                "region": reg,
                "y1": math.log(gap_after),
                "gap_after": gap_after,
                "x0": [math.log(k), math.log(dur), med_lg, z1, dz_train, ln_last_ratio],
                "x_add": [ln_accel_int, ln_accel_2472],
            })
    return rows


def fit_predict_ridge(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, alpha: float = ALPHA_RIDGE) -> tuple[np.ndarray, np.ndarray]:
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0, ddof=0)
    sd = np.where(sd < 1e-12, 1.0, sd)
    Z_tr = (X_tr - mu) / sd
    Z_te = (X_te - mu) / sd
    ym = float(y_tr.mean())
    A = Z_tr.T @ Z_tr + alpha * np.eye(Z_tr.shape[1])
    w = np.linalg.solve(A, Z_tr.T @ (y_tr - ym))
    return ym + Z_te @ w, w


def fit_predict_logit(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = LAMBDA_LOGIT) -> np.ndarray:
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0, ddof=0)
    sd = np.where(sd < 1e-12, 1.0, sd)
    Z_tr = (X_tr - mu) / sd
    Z_te = (X_te - mu) / sd
    p = Z_tr.shape[1]

    def loss_grad(params: np.ndarray) -> tuple[float, np.ndarray]:
        b = params[0]
        w = params[1:]
        logits = b + Z_tr @ w
        # stable log(1 + exp(logits)) - y * logits
        ll = np.sum(np.logaddexp(0.0, logits) - y_tr * logits) + 0.5 * lam * float(np.dot(w, w))
        probs = 1.0 / (1.0 + np.exp(-np.clip(logits, -35.0, 35.0)))
        diff = probs - y_tr
        gb = float(np.sum(diff))
        gw = Z_tr.T @ diff + lam * w
        return float(ll), np.concatenate([[gb], gw])

    p0 = float(np.clip(y_tr.mean(), 1e-4, 1.0 - 1e-4))
    init = np.zeros(p + 1, dtype=np.float64)
    init[0] = math.log(p0 / (1.0 - p0))
    res = minimize(loss_grad, init, jac=True, method="L-BFGS-B")
    b, w = res.x[0], res.x[1:]
    logits_te = b + Z_te @ w
    return 1.0 / (1.0 + np.exp(-np.clip(logits_te, -35.0, 35.0)))


def sign_flip_p(diffs: np.ndarray, seed: int = 20261224) -> float:
    d = np.asarray(diffs, dtype=np.float64)
    n = len(d)
    if n == 0:
        return 1.0
    obs = float(d.mean())
    if n <= 16:
        cnt = 0
        for signs in itertools.product((-1.0, 1.0), repeat=n):
            if float(np.dot(d, signs)) / n >= obs - 1e-15:
                cnt += 1
        return cnt / (1 << n)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_FLIPS_LARGE, n))
    means = (signs * d[None, :]).mean(axis=1)
    return float((1 + np.sum(means >= obs - 1e-15)) / (N_FLIPS_LARGE + 1))


def boot_ci_rel(m0_arr: np.ndarray, m1_arr: np.ndarray, seed: int = 20261224) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    n = len(m0_arr)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    m0 = m0_arr[idx].mean(axis=1)
    m1 = m1_arr[idx].mean(axis=1)
    rel = (m0 - m1) / np.where(m0 > 0, m0, 1.0)
    return float(np.quantile(rel, 0.025)), float(np.quantile(rel, 0.975))


def eval_group_ridge(rows: list[dict], group_key: str, min_per_group: int = 1) -> dict:
    groups_map: dict[str, list[dict]] = {}
    for r in rows:
        groups_map.setdefault(r[group_key], []).append(r)
    valid_groups = sorted(g for g, rs in groups_map.items() if len(rs) >= min_per_group)
    X0_by = {g: np.asarray([r["x0"] for r in groups_map[g]], dtype=np.float64) for g in valid_groups}
    X1_by = {g: np.asarray([r["x0"] + r["x_add"] for r in groups_map[g]], dtype=np.float64) for g in valid_groups}
    y_by = {g: np.asarray([r["y1"] for r in groups_map[g]], dtype=np.float64) for g in valid_groups}

    m0s, m1s, dms, ws = [], [], [], []
    by_g = {}
    for hold in valid_groups:
        X0_tr = np.vstack([X0_by[g] for g in valid_groups if g != hold])
        X1_tr = np.vstack([X1_by[g] for g in valid_groups if g != hold])
        y_tr = np.concatenate([y_by[g] for g in valid_groups if g != hold])
        p0, _ = fit_predict_ridge(X0_tr, y_tr, X0_by[hold])
        p1, w1 = fit_predict_ridge(X1_tr, y_tr, X1_by[hold])
        m0 = float(np.mean((y_by[hold] - p0) ** 2))
        m1 = float(np.mean((y_by[hold] - p1) ** 2))
        dm = m0 - m1
        m0s.append(m0)
        m1s.append(m1)
        dms.append(dm)
        ws.append(w1[-2:])
        by_g[hold] = {"n": int(len(y_by[hold])), "mse0": m0, "mse1": m1, "dmse": dm, "rel": dm / m0 if m0 > 0 else 0.0, "w_add": [float(w1[-2]), float(w1[-1])]}

    m0_arr = np.array(m0s)
    m1_arr = np.array(m1s)
    dm_arr = np.array(dms)
    mm0 = float(m0_arr.mean())
    mm1 = float(m1_arr.mean())
    mdm = float(dm_arr.mean())
    ci_lo, ci_hi = boot_ci_rel(m0_arr, m1_arr)
    return {
        "n_groups": len(valid_groups),
        "n_trains": int(sum(len(y_by[g]) for g in valid_groups)),
        "mse0": mm0,
        "mse1": mm1,
        "dmse": mdm,
        "rel_gain": mdm / mm0 if mm0 > 0 else 0.0,
        "rel_ci_lo": ci_lo,
        "rel_ci_hi": ci_hi,
        "p_sign_flip": sign_flip_p(dm_arr),
        "n_groups_improved": int(np.sum(dm_arr > 0)),
        "mean_w_add": [float(v) for v in np.mean(ws, axis=0)],
        "by_group": by_g,
    }


def eval_group_logit_p2(rows: list[dict], group_key: str) -> dict:
    sub = [r for r in rows if r["gap_after"] <= 30.0 or r["gap_after"] > 60.0]
    groups_map: dict[str, list[dict]] = {}
    for r in sub:
        groups_map.setdefault(r[group_key], []).append(r)
    valid_groups = sorted(groups_map.keys())
    X0_by = {g: np.asarray([r["x0"] for r in groups_map[g]], dtype=np.float64) for g in valid_groups}
    X1_by = {g: np.asarray([r["x0"] + r["x_add"] for r in groups_map[g]], dtype=np.float64) for g in valid_groups}
    y_by = {g: np.asarray([1.0 if r["gap_after"] <= 30.0 else 0.0 for r in groups_map[g]], dtype=np.float64) for g in valid_groups}

    ll0s, ll1s, dlls = [], [], []
    by_g = {}
    for hold in valid_groups:
        X0_tr = np.vstack([X0_by[g] for g in valid_groups if g != hold])
        X1_tr = np.vstack([X1_by[g] for g in valid_groups if g != hold])
        y_tr = np.concatenate([y_by[g] for g in valid_groups if g != hold])
        p0 = np.clip(fit_predict_logit(X0_tr, y_tr, X0_by[hold]), 1e-12, 1.0 - 1e-12)
        p1 = np.clip(fit_predict_logit(X1_tr, y_tr, X1_by[hold]), 1e-12, 1.0 - 1e-12)
        yt = y_by[hold]
        l0 = float(-np.mean(yt * np.log(p0) + (1.0 - yt) * np.log(1.0 - p0)))
        l1 = float(-np.mean(yt * np.log(p1) + (1.0 - yt) * np.log(1.0 - p1)))
        dl = l0 - l1
        ll0s.append(l0)
        ll1s.append(l1)
        dlls.append(dl)
        by_g[hold] = {"n": int(len(yt)), "n_short": int(yt.sum()), "ll0": l0, "ll1": l1, "dll": dl}

    ll0_arr = np.array(ll0s)
    ll1_arr = np.array(ll1s)
    dll_arr = np.array(dlls)
    return {
        "n_groups": len(valid_groups),
        "n_trains": int(sum(len(y_by[g]) for g in valid_groups)),
        "n_short_pauses": int(sum(int(y_by[g].sum()) for g in valid_groups)),
        "ll0": float(ll0_arr.mean()),
        "ll1": float(ll1_arr.mean()),
        "dll": float(dll_arr.mean()),
        "p_sign_flip": sign_flip_p(dll_arr),
        "n_groups_improved": int(np.sum(dll_arr > 0)),
        "by_group": by_g,
    }


def run_circular_shift_null(rows: list[dict], obs_dmse: float, n_shifts: int = N_SHIFTS) -> dict:
    rng = np.random.default_rng(20261224)
    regions = sorted({r["region"] for r in rows})
    reg_arr = np.array([r["region"] for r in rows])
    X0 = np.asarray([r["x0"] for r in rows], dtype=np.float64)
    Xadd = np.asarray([r["x_add"] for r in rows], dtype=np.float64)
    y = np.asarray([r["y1"] for r in rows], dtype=np.float64)
    reg_idx = {g: np.where(reg_arr == g)[0] for g in regions}

    # Precompute baseline MSE0 per region
    mse0_by = {}
    for g in regions:
        te = reg_idx[g]
        tr = np.setdiff1d(np.arange(len(rows)), te)
        p0, _ = fit_predict_ridge(X0[tr], y[tr], X0[te])
        mse0_by[g] = float(np.mean((y[te] - p0) ** 2))
    mean_m0 = float(np.mean(list(mse0_by.values())))

    tag_indices: dict[str, list[int]] = {}
    for i, r in enumerate(rows):
        tag_indices.setdefault(r["tag"], []).append(i)
    tag_idx_list = [np.array(v, dtype=np.int64) for v in tag_indices.values() if len(v) >= 12]

    null_dmses = np.empty(n_shifts, dtype=np.float64)
    for k in range(n_shifts):
        Xs = Xadd.copy()
        for tidx in tag_idx_list:
            m = len(tidx)
            sh = int(rng.integers(5, m - 4))
            Xs[tidx] = np.roll(Xadd[tidx], sh, axis=0)
        X1 = np.hstack([X0, Xs])
        m1s = []
        for g in regions:
            te = reg_idx[g]
            tr = np.setdiff1d(np.arange(len(rows)), te)
            p1, _ = fit_predict_ridge(X1[tr], y[tr], X1[te])
            m1s.append(float(np.mean((y[te] - p1) ** 2)))
        null_dmses[k] = mean_m0 - float(np.mean(m1s))
    p_shift = float((1 + np.sum(null_dmses >= obs_dmse - 1e-12)) / (n_shifts + 1))
    return {
        "n_shifts": n_shifts,
        "median_null_dmse": float(np.median(null_dmses)),
        "p95_null_dmse": float(np.quantile(null_dmses, 0.95)),
        "p_shift": p_shift,
    }


def self_test() -> None:
    rng = np.random.default_rng(77)
    rows = []
    for r in range(7):
        for _ in range(150):
            x0 = rng.normal(0.0, 1.0, size=6).tolist()
            a1 = float(rng.normal(0.0, 0.3))
            a2 = float(rng.normal(0.0, 0.3))
            y1 = 3.0 - 0.8 * a1 - 0.5 * a2 + float(rng.normal(0.0, 0.25))
            rows.append({"tag": f"t{r}", "region": f"R{r}", "y1": y1, "gap_after": math.exp(y1), "x0": x0, "x_add": [a1, a2]})
    res = eval_group_ridge(rows, "region")
    assert res["rel_gain"] > 0.40 and res["p_sign_flip"] < 0.01 and res["n_groups_improved"] == 7, f"Self-test failed: {res}"
    print(f"SELF-TEST PASS: planted accel->pause dMSE={res['dmse']:+.5f} (rel={res['rel_gain']*100:+.1f}%, p={res['p_sign_flip']:.5f}, regions={res['n_groups_improved']}/7)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.data_dir:
        ap.error("--data-dir required")

    tag_reg = load_tag_regions(args.data_dir / "ListOfTagsUsed.txt")
    clicks = load_clicks(args.data_dir / "clall.txt", set(tag_reg.keys()))
    rows = extract_trains(clicks, tag_reg, max_gap_after=600.0, shuffle_interior=False)
    rows_shuf_int = extract_trains(clicks, tag_reg, max_gap_after=600.0, shuffle_interior=True, seed=20261225)
    rows_3600 = extract_trains(clicks, tag_reg, max_gap_after=3600.0, shuffle_interior=False)
    rows_no_norway = [r for r in rows if r["region"] != "Norway"]

    p1_loro = eval_group_ridge(rows, "region")
    p1_loto = eval_group_ridge(rows, "tag", min_per_group=10)
    p2_loro = eval_group_logit_p2(rows, "region")
    shift_null = run_circular_shift_null(rows, p1_loro["dmse"])
    shuf_int_loro = eval_group_ridge(rows_shuf_int, "region")
    no_norway_loro = eval_group_ridge(rows_no_norway, "region")
    guard_3600_loro = eval_group_ridge(rows_3600, "region")

    # Frozen verdict criteria (plan.md Section 4)
    if (
        p1_loro["rel_gain"] >= 0.005
        and p1_loro["n_groups_improved"] >= 6
        and p1_loro["p_sign_flip"] <= 0.01563
        and p1_loto["p_sign_flip"] < 0.005
        and shift_null["p_shift"] < 0.01
        and p1_loro["dmse"] > shuf_int_loro["dmse"]
        and no_norway_loro["dmse"] > 0
        and no_norway_loro["n_groups_improved"] >= 5
    ):
        verdict = "SUPPORTED_GLOBAL_EXPLORATORY"
    elif (
        p1_loro["dmse"] <= 0
        or p1_loto["rel_ci_hi"] < 0.005
        or shift_null["p_shift"] >= 0.05
        or p1_loro["dmse"] <= shuf_int_loro["dmse"]
    ):
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    res = {
        "verdict": verdict,
        "n_listed_tags_loaded": len(clicks),
        "P1_LORO_7regions": p1_loro,
        "P1_LOTO_tags": {k: v for k, v in p1_loto.items() if k != "by_group"},
        "P2_LORO_short_vs_long": p2_loro,
        "shift_null_P1_LORO": shift_null,
        "placebo_shuffled_interior": shuf_int_loro,
        "guard_non_Norway_6regions": no_norway_loro,
        "guard_max_gap_3600s": guard_3600_loro,
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, indent=2), encoding="utf-8")

    print(f"VERDICT: {verdict}")
    print(f"P1 LORO (n={p1_loro['n_trains']} trains, {p1_loro['n_groups']} regions): MSE0={p1_loro['mse0']:.6f} -> MSE1={p1_loro['mse1']:.6f}, dMSE={p1_loro['dmse']:+.6f} ({p1_loro['rel_gain']*100:+.2f}%, p={p1_loro['p_sign_flip']:.5f}, improved={p1_loro['n_groups_improved']}/7, w_add={p1_loro['mean_w_add']})")
    print(f"P1 LOTO (n={p1_loto['n_trains']} trains, {p1_loto['n_groups']} tags): dMSE={p1_loto['dmse']:+.6f} ({p1_loto['rel_gain']*100:+.2f}%, 95% CI [{p1_loto['rel_ci_lo']*100:+.2f}%, {p1_loto['rel_ci_hi']*100:+.2f}%], p={p1_loto['p_sign_flip']:.5f}, improved={p1_loto['n_groups_improved']}/{p1_loto['n_groups']})")
    print(f"P2 LORO short(<=30s) vs long(>60s) (n={p2_loro['n_trains']}, short={p2_loro['n_short_pauses']}): LL0={p2_loro['ll0']:.6f} -> LL1={p2_loro['ll1']:.6f}, dLL={p2_loro['dll']:+.6f} nats (p={p2_loro['p_sign_flip']:.5f}, improved={p2_loro['n_groups_improved']}/7)")
    print(f"Shift null (500): median={shift_null['median_null_dmse']:+.6f}, p95={shift_null['p95_null_dmse']:+.6f}, p_shift={shift_null['p_shift']:.4f}")
    print(f"Shuffled-interior placebo: dMSE={shuf_int_loro['dmse']:+.6f} ({shuf_int_loro['rel_gain']*100:+.2f}%, p={shuf_int_loro['p_sign_flip']:.5f})")
    print(f"Non-Norway 6 regions (n={no_norway_loro['n_trains']}): dMSE={no_norway_loro['dmse']:+.6f} ({no_norway_loro['rel_gain']*100:+.2f}%, p={no_norway_loro['p_sign_flip']:.5f}, improved={no_norway_loro['n_groups_improved']}/6)")
    print(f"Guard gap<=3600s (n={guard_3600_loro['n_trains']}): dMSE={guard_3600_loro['dmse']:+.6f} ({guard_3600_loro['rel_gain']*100:+.2f}%, p={guard_3600_loro['p_sign_flip']:.5f}, improved={guard_3600_loro['n_groups_improved']}/7)")
    for reg, v in sorted(p1_loro["by_group"].items()):
        print(f"  {reg:14s} (n={v['n']:4d}): MSE0={v['mse0']:.6f} -> MSE1={v['mse1']:.6f}, dMSE={v['dmse']:+.6f} ({v['rel']*100:+.2f}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
