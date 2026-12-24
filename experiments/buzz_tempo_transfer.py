"""T-1400 · Cross-ocean transfer and strictly real-time online causal test of T-590.

Implements experiments/buzz-tempo-transfer-plan.md.
Usage:
    python3 -I experiments/buzz_tempo_transfer.py --test
    python3 -I experiments/buzz_tempo_transfer.py DATA_DIR [--all | --norway | --online | --azores]

DATA_DIR must hold the 8 SHA-256-pinned external inputs listed in
experiments/buzz-tempo-transfer.sha256 (outside the repository).
Requires numpy and scipy (scipy only for Azores .mat files).
"""

import argparse
import csv
import hashlib
import io
import math
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import numpy as np

SEED = 20261222
RIDGE_LAMBDA = 0.01
N_BOOT = 10000
N_ROT = 1999

BASE_T590 = ("log_duration", "depth_m", "velocity", "log_order")
BASE_HARM = ("log_duration", "depth_m", "log_order")
BASE_NO_FULL = (
    "log_duration",
    "depth_m",
    "vspeed_mean",
    "log_odba",
    "sqrt_pitch_var",
    "log_order",
    "prior_log_pause",
)
PAIRED_NO_TAGS = frozenset(
    {"sw05_199a", "sw05_199b", "sw05_199c", "sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b"}
)


# ---------------------------------------------------------------------------
# Manifest verification
# ---------------------------------------------------------------------------

def load_manifest() -> dict[str, str]:
    manifest_path = Path(__file__).with_name("buzz-tempo-transfer.sha256")
    pins = {}
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, rel = line.split(None, 1)
        pins[rel] = digest
    return pins


def verify_file(data_dir: Path, rel: str, pins: dict[str, str]) -> Path:
    path = data_dir / rel
    if not path.exists():
        raise FileNotFoundError(f"Missing pinned input: {path}")
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    exp = pins[rel]
    if got != exp:
        raise ValueError(f"SHA-256 mismatch for {rel}: got {got}, expected {exp}")
    return path


def verify_all_inputs(data_dir: Path, required: list[str] | None = None) -> dict[str, Path]:
    pins = load_manifest()
    keys = required if required is not None else list(pins)
    return {k: verify_file(data_dir, k, pins) for k in keys}


# ---------------------------------------------------------------------------
# Exact T-590 weighted ridge regression & evaluation helpers
# ---------------------------------------------------------------------------

def group_weights(rows: list[dict], group_key: str) -> np.ndarray:
    counts = Counter(r[group_key] for r in rows)
    g = len(counts)
    return np.array([1.0 / (g * counts[r[group_key]]) for r in rows], dtype=float)


@dataclass
class RidgeFit:
    features: tuple[str, ...]
    center: np.ndarray
    scale: np.ndarray
    coef_z: np.ndarray      # shape (p, 2) for [log1p(pause), pause > 6]
    slope: np.ndarray       # coef_z / scale[:, None]
    intercept: np.ndarray   # shape (2,)

    def predict(self, rows: list[dict]) -> np.ndarray:
        x = np.array([[r[k] for k in self.features] for r in rows], dtype=float)
        pred = (x - self.center) @ self.slope + self.intercept
        pred[:, 0] = np.maximum(0.0, pred[:, 0])
        pred[:, 1] = np.clip(pred[:, 1], 0.0, 1.0)
        return pred


def fit_ridge(
    rows: list[dict],
    features: tuple[str, ...],
    group_key: str,
    target_key: str = "pause",
    ridge: float = RIDGE_LAMBDA,
) -> RidgeFit:
    w = group_weights(rows, group_key)
    x = np.array([[r[k] for k in features] for r in rows], dtype=float)
    y_raw = np.array([r[target_key] for r in rows], dtype=float)
    targets = np.column_stack([np.log1p(y_raw), (y_raw > 6.0).astype(float)])
    center = w @ x
    intercept = w @ targets
    sd = np.sqrt(w @ ((x - center) ** 2))
    if np.any(sd <= 0.0) or not np.all(np.isfinite(sd)):
        raise ValueError(f"Zero or non-finite feature SD in {features}")
    z = (x - center) / sd
    a = z.T * w
    coef_z = np.linalg.solve(a @ z + ridge * np.eye(len(features)), a @ (targets - intercept))
    return RidgeFit(features, center, sd, coef_z, coef_z / sd[:, None], intercept)


def point_losses(y_raw: np.ndarray, pred: np.ndarray) -> np.ndarray:
    y_log = np.log1p(y_raw)
    return np.column_stack(
        [
            (y_log - pred[:, 0]) ** 2,
            np.abs(y_raw - np.expm1(pred[:, 0])),
            ((y_raw > 6.0).astype(float) - pred[:, 1]) ** 2,
        ]
    )


def summarize_losses(
    rows: list[dict],
    base_pred: np.ndarray,
    full_pred: np.ndarray,
    group_key: str,
    target_key: str = "pause",
    seed: int = SEED,
) -> dict:
    y_raw = np.array([r[target_key] for r in rows], dtype=float)
    lb = point_losses(y_raw, base_pred)
    lf = point_losses(y_raw, full_pred)
    gain_ev = lb[:, 0] - lf[:, 0]

    by_group: dict = defaultdict(list)
    for i, r in enumerate(rows):
        by_group[r[group_key]].append(i)
    groups = sorted(by_group)
    g_base = np.array([lb[by_group[g], 0].mean() for g in groups], dtype=float)
    g_full = np.array([lf[by_group[g], 0].mean() for g in groups], dtype=float)
    g_gain = g_base - g_full
    g_mae_b = np.array([lb[by_group[g], 1].mean() for g in groups], dtype=float)
    g_mae_f = np.array([lf[by_group[g], 1].mean() for g in groups], dtype=float)
    g_brier_b = np.array([lb[by_group[g], 2].mean() for g in groups], dtype=float)
    g_brier_f = np.array([lf[by_group[g], 2].mean() for g in groups], dtype=float)

    eq_base = float(g_base.mean())
    eq_full = float(g_full.mean())
    eq_gain = float(g_gain.mean())
    rel_pct = 100.0 * eq_gain / eq_base if eq_base > 0 else math.nan

    rng = np.random.default_rng(seed)
    idx_boot = rng.integers(0, len(groups), size=(N_BOOT, len(groups)))
    boot_gains = g_gain[idx_boot].mean(axis=1)
    boot_rel = 100.0 * boot_gains / g_base[idx_boot].mean(axis=1)
    ci_lo, ci_hi = float(np.quantile(boot_gains, 0.025)), float(np.quantile(boot_gains, 0.975))
    rel_lo, rel_hi = float(np.quantile(boot_rel, 0.025)), float(np.quantile(boot_rel, 0.975))

    if len(groups) > 1:
        l1o_gains = (g_gain.sum() - g_gain) / (len(groups) - 1)
        l1o_min = float(l1o_gains.min())
        l1o_max = float(l1o_gains.max())
        worst_group = groups[int(np.argmin(l1o_gains))]
        dom_group = groups[int(np.argmax([len(by_group[g]) for g in groups]))]
        dom_idx = groups.index(dom_group)
        without_dom = float(l1o_gains[dom_idx])
    else:
        l1o_min = l1o_max = without_dom = math.nan
        worst_group = dom_group = groups[0] if groups else ""

    return dict(
        n_events=len(rows),
        n_groups=len(groups),
        eq_base=eq_base,
        eq_full=eq_full,
        eq_gain=eq_gain,
        rel_pct=rel_pct,
        ev_base=float(lb[:, 0].mean()),
        ev_full=float(lf[:, 0].mean()),
        ev_gain=float(gain_ev.mean()),
        mae_base=float(g_mae_b.mean()),
        mae_full=float(g_mae_f.mean()),
        brier_base=float(g_brier_b.mean()),
        brier_full=float(g_brier_f.mean()),
        wins=int(np.sum(g_gain > 0.0)),
        boot_ci=(ci_lo, ci_hi),
        boot_rel_ci=(rel_lo, rel_hi),
        l1o_range=(l1o_min, l1o_max),
        worst_drop_group=worst_group,
        dom_group=dom_group,
        dom_n=len(by_group[dom_group]) if dom_group else 0,
        without_dom_gain=without_dom,
        per_group={
            g: (len(by_group[g]), float(g_base[i]), float(g_full[i]), float(g_gain[i]))
            for i, g in enumerate(groups)
        },
    )


def within_dive_rotation(
    rows: list[dict],
    rate_key: str,
    raw_linear_pred: np.ndarray,
    rate_slopes: np.ndarray,
    group_key: str,
    dive_key: str,
    order_key: str,
    target_key: str = "pause",
    n_rot: int = N_ROT,
    seed: int = SEED,
) -> tuple[float, float, int]:
    """Exact T-590 cyclic shift of rate within each dive, holding model fixed."""
    w = group_weights(rows, group_key)
    y_log = np.log1p(np.array([r[target_key] for r in rows], dtype=float))
    rate = np.array([r[rate_key] for r in rows], dtype=float)
    obs_loss = float(w @ (np.maximum(0.0, raw_linear_pred) - y_log) ** 2)

    by_dive: dict = defaultdict(list)
    for i, r in enumerate(rows):
        by_dive[r[dive_key]].append(i)

    rng = np.random.default_rng(seed)
    null_losses = np.zeros(n_rot, dtype=float)
    n_multi_dives = 0
    for dive in sorted(by_dive):
        ix = sorted(by_dive[dive], key=lambda i: (rows[i][order_key], i))
        m = len(ix)
        if m > 1:
            n_multi_dives += 1
        v = rate[ix]
        sl = rate_slopes[ix]
        lin = raw_linear_pred[ix]
        wi = w[ix]
        yi = y_log[ix]
        costs = np.empty(m, dtype=float)
        for shift in range(m):
            z = lin + (np.roll(v, shift) - v) * sl
            costs[shift] = float(wi @ (np.maximum(0.0, z) - yi) ** 2)
        null_losses += costs[rng.integers(0, m, size=n_rot)]

    p_val = (1 + int(np.sum(null_losses <= obs_loss + 1e-12))) / (n_rot + 1)
    return p_val, float(null_losses.mean()), n_multi_dives


def evaluate_transfer(
    train_rows: list[dict],
    test_rows: list[dict],
    base_feats: tuple[str, ...],
    rate_feat: str,
    train_group_key: str,
    test_group_key: str,
    test_dive_key: str,
    test_order_key: str = "k",
    target_key: str = "pause",
    train_target_key: str | None = None,
    seed: int = SEED,
) -> dict:
    tr_y = target_key if train_target_key is None else train_target_key
    fit_b = fit_ridge(train_rows, base_feats, train_group_key, target_key=tr_y)
    fit_f = fit_ridge(train_rows, base_feats + (rate_feat,), train_group_key, target_key=tr_y)
    pb = fit_b.predict(test_rows)
    pf = fit_f.predict(test_rows)
    res = summarize_losses(test_rows, pb, pf, test_group_key, target_key=target_key, seed=seed)

    x_test = np.array([[r[k] for k in fit_f.features] for r in test_rows], dtype=float)
    raw_lin = (x_test - fit_f.center) @ fit_f.slope[:, 0] + fit_f.intercept[0]
    slopes = np.full(len(test_rows), float(fit_f.slope[-1, 0]), dtype=float)
    rot_p, rot_null_mean, n_multi = within_dive_rotation(
        test_rows,
        rate_feat,
        raw_lin,
        slopes,
        test_group_key,
        test_dive_key,
        test_order_key,
        target_key=target_key,
        seed=seed,
    )
    res["rot_p"] = rot_p
    res["rot_null_mean"] = rot_null_mean
    res["n_multi_dives"] = n_multi
    res["rate_slope_raw"] = float(fit_f.slope[-1, 0])
    res["rate_slope_z"] = float(fit_f.coef_z[-1, 0])
    res["fit_base"] = fit_b
    res["fit_full"] = fit_f
    return res


def evaluate_loo(
    rows: list[dict],
    base_feats: tuple[str, ...],
    rate_feat: str,
    group_key: str,
    dive_key: str,
    order_key: str = "k",
    target_key: str = "pause",
    seed: int = SEED,
) -> dict:
    groups = sorted({r[group_key] for r in rows})
    pb = np.zeros((len(rows), 2), dtype=float)
    pf = np.zeros((len(rows), 2), dtype=float)
    raw_lin = np.zeros(len(rows), dtype=float)
    slopes = np.zeros(len(rows), dtype=float)
    fold_slopes_z = []

    for g in groups:
        tr = [r for r in rows if r[group_key] != g]
        te_idx = [i for i, r in enumerate(rows) if r[group_key] == g]
        te = [rows[i] for i in te_idx]
        fb = fit_ridge(tr, base_feats, group_key, target_key=target_key)
        ff = fit_ridge(tr, base_feats + (rate_feat,), group_key, target_key=target_key)
        pb[te_idx] = fb.predict(te)
        pf[te_idx] = ff.predict(te)
        x_te = np.array([[r[k] for k in ff.features] for r in te], dtype=float)
        raw_lin[te_idx] = (x_te - ff.center) @ ff.slope[:, 0] + ff.intercept[0]
        slopes[te_idx] = float(ff.slope[-1, 0])
        fold_slopes_z.append(float(ff.coef_z[-1, 0]))

    res = summarize_losses(rows, pb, pf, group_key, target_key=target_key, seed=seed)
    rot_p, rot_null_mean, n_multi = within_dive_rotation(
        rows,
        rate_feat,
        raw_lin,
        slopes,
        group_key,
        dive_key,
        order_key,
        target_key=target_key,
        seed=seed,
    )
    ff_all = fit_ridge(rows, base_feats + (rate_feat,), group_key, target_key=target_key)
    res["rot_p"] = rot_p
    res["rot_null_mean"] = rot_null_mean
    res["n_multi_dives"] = n_multi
    res["rate_slope_raw"] = float(ff_all.slope[-1, 0])
    res["rate_slope_z"] = float(ff_all.coef_z[-1, 0])
    res["fold_slopes_z_range"] = (min(fold_slopes_z), max(fold_slopes_z))
    return res


def evaluate_time_reversed_placebo(
    train_rows: list[dict] | None,
    test_rows: list[dict],
    base_feats: tuple[str, ...],
    rate_feat: str,
    train_group_key: str,
    test_group_key: str,
    fwd_key: str = "pause",
    bwd_key: str = "prior_pause",
    seed: int = SEED,
) -> dict:
    """Compare forward gain (predicting P_k) vs backward placebo gain (predicting P_{k-1})."""
    te_pair = [
        r
        for r in test_rows
        if math.isfinite(r.get(fwd_key, math.nan))
        and math.isfinite(r.get(bwd_key, math.nan))
        and r[fwd_key] >= 0.0
        and r[bwd_key] >= 0.0
    ]
    if train_rows is not None:
        tr_pair = [
            r
            for r in train_rows
            if math.isfinite(r.get(fwd_key, math.nan))
            and math.isfinite(r.get(bwd_key, math.nan))
            and r[fwd_key] >= 0.0
            and r[bwd_key] >= 0.0
        ]
        fb_fwd = fit_ridge(tr_pair, base_feats, train_group_key, target_key=fwd_key)
        ff_fwd = fit_ridge(tr_pair, base_feats + (rate_feat,), train_group_key, target_key=fwd_key)
        fb_bwd = fit_ridge(tr_pair, base_feats, train_group_key, target_key=bwd_key)
        ff_bwd = fit_ridge(tr_pair, base_feats + (rate_feat,), train_group_key, target_key=bwd_key)
        pb_f, pf_f = fb_fwd.predict(te_pair), ff_fwd.predict(te_pair)
        pb_b, pf_b = fb_bwd.predict(te_pair), ff_bwd.predict(te_pair)
        slope_fwd = float(ff_fwd.slope[-1, 0])
        slope_bwd = float(ff_bwd.slope[-1, 0])
    else:
        groups = sorted({r[test_group_key] for r in te_pair})
        pb_f = np.zeros((len(te_pair), 2), dtype=float)
        pf_f = np.zeros((len(te_pair), 2), dtype=float)
        pb_b = np.zeros((len(te_pair), 2), dtype=float)
        pf_b = np.zeros((len(te_pair), 2), dtype=float)
        for g in groups:
            tr = [r for r in te_pair if r[test_group_key] != g]
            ix = [i for i, r in enumerate(te_pair) if r[test_group_key] == g]
            te = [te_pair[i] for i in ix]
            pb_f[ix] = fit_ridge(tr, base_feats, test_group_key, target_key=fwd_key).predict(te)
            pf_f[ix] = fit_ridge(tr, base_feats + (rate_feat,), test_group_key, target_key=fwd_key).predict(te)
            pb_b[ix] = fit_ridge(tr, base_feats, test_group_key, target_key=bwd_key).predict(te)
            pf_b[ix] = fit_ridge(tr, base_feats + (rate_feat,), test_group_key, target_key=bwd_key).predict(te)
        slope_fwd = float(fit_ridge(te_pair, base_feats + (rate_feat,), test_group_key, target_key=fwd_key).slope[-1, 0])
        slope_bwd = float(fit_ridge(te_pair, base_feats + (rate_feat,), test_group_key, target_key=bwd_key).slope[-1, 0])

    yf = np.array([r[fwd_key] for r in te_pair], dtype=float)
    yb = np.array([r[bwd_key] for r in te_pair], dtype=float)
    gf_ev = point_losses(yf, pb_f)[:, 0] - point_losses(yf, pf_f)[:, 0]
    gb_ev = point_losses(yb, pb_b)[:, 0] - point_losses(yb, pf_b)[:, 0]

    by_g: dict = defaultdict(list)
    for i, r in enumerate(te_pair):
        by_g[r[test_group_key]].append(i)
    groups = sorted(by_g)
    gf_g = np.array([gf_ev[by_g[g]].mean() for g in groups], dtype=float)
    gb_g = np.array([gb_ev[by_g[g]].mean() for g in groups], dtype=float)
    delta_g = gf_g - gb_g

    rng = np.random.default_rng(seed)
    ix_b = rng.integers(0, len(groups), size=(N_BOOT, len(groups)))
    boot_delta = delta_g[ix_b].mean(axis=1)
    return dict(
        n_pairs=len(te_pair),
        n_groups=len(groups),
        gain_fwd=float(gf_g.mean()),
        gain_bwd=float(gb_g.mean()),
        delta_fwd_bwd=float(delta_g.mean()),
        delta_ci=(float(np.quantile(boot_delta, 0.025)), float(np.quantile(boot_delta, 0.975))),
        slope_fwd=slope_fwd,
        slope_bwd=slope_bwd,
    )


# ---------------------------------------------------------------------------
# Strictly real-time online causal end-of-buzz finite-state detector
# ---------------------------------------------------------------------------

def online_detect_stream(
    t: np.ndarray,
    g_buzz: float = 0.25,
    k_min: int = 10,
    tau: float = 0.50,
) -> list[dict]:
    """Strictly causal online buzz-end detector on sorted clicks t[0] < ... < t[N-1].

    Never inspects any click beyond t_fire = t[j-1] + tau when constructing features.
    """
    n = len(t)
    triggers = []
    if n < 2:
        return triggers

    state = 0  # 0 = IDLE, 1 = ACTIVE
    streak = 0
    buzz_start_idx = -1

    for j in range(1, n):
        gap = float(t[j] - t[j - 1])
        if state == 0:
            if gap < g_buzz:
                if streak == 0:
                    buzz_start_idx = j - 1
                streak += 1
                if streak >= k_min:
                    state = 1
            else:
                streak = 0
                buzz_start_idx = -1
        else:
            if gap >= tau:
                t_last = float(t[j - 1])
                t_start = float(t[buzz_start_idx])
                t_fire = t_last + tau
                clicks_obs = t[buzz_start_idx:j]
                gaps_obs = np.diff(clicks_obs)
                duration_on = t_last - t_start
                if duration_on > 0.0 and len(gaps_obs) > 0 and np.all(gaps_obs > 0.0):
                    rate_on = float(np.median(1.0 / gaps_obs))
                    triggers.append(
                        dict(
                            start_idx=buzz_start_idx,
                            last_idx=j - 1,
                            next_idx=j,
                            t_start=t_start,
                            t_last=t_last,
                            t_fire=t_fire,
                            duration_on=duration_on,
                            log_duration=math.log(duration_on),
                            rate_on=rate_on,
                            log_rate_on=math.log(rate_on),
                            n_clicks_on=j - buzz_start_idx,
                            rem_any=float(t[j] - t_fire),
                        )
                    )
                state = 0
                streak = 0
                buzz_start_idx = -1
    return triggers


# ---------------------------------------------------------------------------
# Collection loaders (DSWP, CETI 2024, Norway S101B + S299R, Azores S744A)
# ---------------------------------------------------------------------------

def _num(val: str) -> float:
    if val is None or val == "" or val == "NA":
        return math.nan
    return float(val)


def compute_dswp_bin05_rates(clicks: np.ndarray, duration: float) -> tuple[float, float]:
    """Compute 0.5-s full-bin median click rate (all full bins and non-empty bins)."""
    m = int(math.floor(duration / 0.5))
    if m < 2:
        return math.nan, math.nan
    # Map clicks strictly in [0, 0.5*m) into bins 0..m-1
    idx = np.floor(clicks / 0.5).astype(int)
    valid = (idx >= 0) & (idx < m)
    counts = np.bincount(idx[valid], minlength=m).astype(float)
    rates_all = counts / 0.5
    med_all = float(np.median(rates_all))
    log_all = math.log(med_all) if med_all > 0.0 else math.nan
    pos = rates_all[rates_all > 0.0]
    log_pos = math.log(float(np.median(pos))) if len(pos) >= 2 else math.nan
    return log_all, log_pos


def load_s590z(paths: dict[str, Path]) -> tuple[list[dict], list[dict], dict[str, np.ndarray]]:
    # Load raw DSWP clicks first
    clicks_map: dict[str, list[float]] = defaultdict(list)
    with paths["S590Z/data/dswp/buzz_clicks.csv"].open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            seq = clicks_map[r["event_id"]]
            assert int(r["click_index"]) == len(seq) + 1
            seq.append(float(r["click_time_from_buzz_start_s"]))
    clicks_arr = {eid: np.array(v, dtype=float) for eid, v in clicks_map.items()}

    def _read_events(path: Path, is_dswp: bool) -> list[dict]:
        rows = []
        pauses_by_dk = {}
        with path.open(encoding="utf-8-sig", newline="") as f:
            for idx, r in enumerate(csv.DictReader(f), 2):
                unit = r["deployment_id" if is_dswp else "unit_id"]
                dive = (unit, r["dive_id"])
                k = int(r["buzz_order_in_dive"])
                pause = _num(r["post_buzz_pause_s"])
                pauses_by_dk[(dive, k)] = pause
                dur = _num(r["buzz_duration_s"])
                med_rate = _num(r["median_click_rate_hz"])
                max_rate = _num(r.get("max_click_rate_hz", ""))
                depth = _num(r["avg_depth_m" if is_dswp else "depth_mean_m"])
                vel = _num(
                    r["pre_buzz_vertical_velocity_m_s" if is_dswp else "pre_buzz_vertical_speed_mps"]
                )
                eid = r.get("event_id", f"{unit}:{idx}")
                log_b05 = math.nan
                log_b05_pos = math.nan
                if is_dswp and eid in clicks_arr:
                    t = clicks_arr[eid]
                    if math.isfinite(med_rate) and len(t) >= 2:
                        diffs = np.diff(t)
                        if np.all(diffs > 0.0):
                            rec = float(np.median(1.0 / diffs))
                            assert abs(rec - med_rate) < 1e-6, (eid, rec, med_rate)
                    if math.isfinite(dur) and dur > 0.0:
                        log_b05, log_b05_pos = compute_dswp_bin05_rates(t, dur)

                rows.append(
                    dict(
                        row=idx,
                        event_id=eid,
                        unit=unit,
                        group=r["individual_id"] if is_dswp else unit,
                        dive=dive,
                        k=k,
                        pause=pause,
                        duration=dur,
                        log_duration=math.log(dur) if math.isfinite(dur) and dur > 0 else math.nan,
                        depth_m=depth,
                        velocity=vel,
                        log_order=math.log1p(k),
                        log_rate_med=math.log(med_rate) if math.isfinite(med_rate) and med_rate > 0 else math.nan,
                        log_rate_max=math.log(max_rate) if math.isfinite(max_rate) and max_rate > 0 else math.nan,
                        log_rate_bin05=log_b05,
                        log_rate_bin05_pos=log_b05_pos,
                    )
                )
        for r in rows:
            pp = pauses_by_dk.get((r["dive"], r["k"] - 1), math.nan)
            r["prior_pause"] = pp
            r["prior_log_pause"] = math.log1p(pp) if math.isfinite(pp) and pp >= 0 else math.nan
        return rows

    dswp = _read_events(paths["S590Z/data/dswp/buzz_events.csv"], True)
    ceti = _read_events(paths["S590Z/data/ceti2024/buzz_features.csv"], False)
    return dswp, ceti, clicks_arr


def _ms(s: str) -> int:
    return round(Decimal(s) * 1000)


def load_norway(paths: dict[str, Path]) -> tuple[list[dict], Counter]:
    """Load all 28 Norway tags from S101B (btab + ltab) and attach S299R true-RC pause audit."""
    recon = Counter()
    # Read S299R regular search trains for Sensitivity S2
    s299r_by_tag: dict[str, list[tuple[int, int, str, int]]] = defaultdict(list)
    with paths["S299R/Supplement_data.csv"].open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            st = _ms(r["sfromtot"])
            en = st + _ms(r["duration"])
            s299r_by_tag[r["ind"]].append((st, en, r["label"], int(r["ClickN"])))
    for seq in s299r_by_tag.values():
        seq.sort(key=lambda x: x[0])

    # Read S101B ltab full 0.5-s bins
    ltab_bins: dict[str, list[tuple[int, float]]] = defaultdict(list)
    with zipfile.ZipFile(paths["S101B/Data_Sheet_1.ZIP"]) as zf:
        with zf.open("IsojunnoMiller_2018_ltab.csv") as f:
            for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", newline="")):
                tag = r["ind"]
                if not tag or tag == "NA":
                    continue
                d = _num(r["duration"])
                rate = _num(r["clickrate"])
                st = _num(r["sfromtot"])
                if math.isfinite(d) and abs(d - 0.5) < 1e-6 and math.isfinite(rate) and rate > 0.0 and math.isfinite(st):
                    ltab_bins[tag].append((_ms(r["sfromtot"]), rate))
        for seq in ltab_bins.values():
            seq.sort(key=lambda x: x[0])

        # Read S101B btab
        raw_by_tag: dict[str, list[dict]] = defaultdict(list)
        with zf.open("IsojunnoMiller_2018_btab.csv") as f:
            for row_idx, r in enumerate(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", newline="")), 2):
                recon["btab_total_rows"] += 1
                tag = r["ind"]
                if not tag or tag == "NA":
                    recon["drop_empty_ind"] += 1
                    continue
                sfrom = _num(r["sfromtot"])
                dur = _num(r["duration"])
                if not (math.isfinite(sfrom) and math.isfinite(dur) and dur > 0.0):
                    recon["drop_bad_time_or_dur"] += 1
                    continue
                st_ms = _ms(r["sfromtot"])
                en_ms = st_ms + _ms(r["duration"])
                raw_by_tag[tag].append(
                    dict(
                        row=row_idx,
                        key=r[""],
                        ind=tag,
                        sfromtot=sfrom,
                        duration=dur,
                        start_ms=st_ms,
                        end_ms=en_ms,
                        pause=_num(r["pausedurl"]),
                        depth_m=_num(r["depth_mean"]),
                        vspeed_mean=_num(r["vspeed_mean"]),
                        odba_rms=_num(r["odba_rms"]),
                        pitch_var=_num(r["pitch_var"]),
                        rmax=_num(r["rMax"]),
                        fine=(r["filtBool1"] == "TRUE"),
                        classified=(r["buzztype"] not in ("", "NA")),
                    )
                )

    def _s299r_rc_pause(tag: str, st_ms: int, en_ms: int) -> float:
        if tag not in s299r_by_tag:
            return math.nan
        seq = s299r_by_tag[tag]
        # Verify unique matching BUZZ row and no crossing event (matching buzz_regular.py)
        n_match = sum(1 for a, b, lab, _ in seq if lab == "BUZZ" and a == st_ms and b == en_ms)
        if n_match != 1:
            return math.nan
        if any(a < en_ms < b for a, b, _, _ in seq):
            return math.nan
        after = [e for e in seq if e[0] >= en_ms and e[1] > e[0]]
        if not after:
            return math.nan
        first = after[0]
        if len(after) > 1 and after[1][0] == first[0]:
            return math.nan
        if first[2] != "RC":
            return math.nan
        rc_dur = first[1] - first[0]
        if first[3] < 5 or 200 * first[3] > rc_dur:
            return math.nan
        return (first[0] - en_ms) / 1000.0

    rows: list[dict] = []
    for tag in sorted(raw_by_tag):
        seq = sorted(raw_by_tag[tag], key=lambda x: (x["sfromtot"], x["row"]))
        # Deterministic dive segmentation: inter-buzz gap > 600 s starts a new dive
        dive_idx = 1
        k_in_dive = 0
        prev_end = None
        prev_pause = math.nan
        bins_t = [b[0] for b in ltab_bins[tag]]
        bins_r = [b[1] for b in ltab_bins[tag]]
        import bisect

        for b in seq:
            if prev_end is None or (b["sfromtot"] - prev_end) > 600.0:
                if prev_end is not None:
                    dive_idx += 1
                k_in_dive = 1
                prev_pause = math.nan
            else:
                k_in_dive += 1
            dive_id = (tag, dive_idx)
            this_prior_pause = prev_pause
            prev_end = b["sfromtot"] + b["duration"]
            prev_pause = b["pause"] if (math.isfinite(b["pause"]) and b["pause"] >= 0.0) else math.nan

            # Match complete 0.5-s ltab bins inside [start_ms, end_ms]
            lo = bisect.bisect_left(bins_t, b["start_ms"])
            matched = []
            pos = lo
            while pos < len(bins_t) and bins_t[pos] + 500 <= b["end_ms"]:
                matched.append(bins_r[pos])
                pos += 1

            # Track exclusion reasons sequentially on primary eligibility
            if not (math.isfinite(b["pause"]) and b["pause"] >= 0.0):
                recon["drop_missing_pause"] += 1
                continue
            if not math.isfinite(b["depth_m"]):
                recon["drop_missing_depth"] += 1
                continue

            log_bin05 = math.log(float(np.median(matched))) if len(matched) >= 2 else math.nan
            if not math.isfinite(log_bin05):
                recon["drop_lt2_ltab_bins"] += 1
            else:
                recon["retained_primary"] += 1

            rc_pause = _s299r_rc_pause(tag, b["start_ms"], b["end_ms"])
            rows.append(
                dict(
                    row=b["row"],
                    key=b["key"],
                    ind=tag,
                    dive=dive_id,
                    k=k_in_dive,
                    pause=b["pause"],
                    rc_pause=rc_pause,
                    prior_pause=this_prior_pause,
                    prior_log_pause=math.log1p(this_prior_pause) if math.isfinite(this_prior_pause) else math.nan,
                    duration=b["duration"],
                    log_duration=math.log(b["duration"]),
                    depth_m=b["depth_m"],
                    vspeed_mean=b["vspeed_mean"],
                    log_odba=math.log1p(b["odba_rms"]) if math.isfinite(b["odba_rms"]) and b["odba_rms"] >= 0 else math.nan,
                    sqrt_pitch_var=math.sqrt(b["pitch_var"]) if math.isfinite(b["pitch_var"]) and b["pitch_var"] >= 0 else math.nan,
                    log_order=math.log1p(k_in_dive),
                    log_rate_bin05=log_bin05,
                    log_rate_rmax=math.log(b["rmax"]) if math.isfinite(b["rmax"]) and b["rmax"] > 0 else math.nan,
                    n_ltab_bins=len(matched),
                    fine=b["fine"],
                    classified=b["classified"],
                    solitary=(tag not in PAIRED_NO_TAGS),
                )
            )
    return rows, recon


def _mat_pieces(x) -> list[np.ndarray]:
    if isinstance(x, list):
        return [np.atleast_2d(np.asarray(v, dtype=float)) for v in x if np.asarray(v).size > 0]
    arr = np.asarray(x)
    if arr.dtype == object:
        return [np.atleast_2d(np.asarray(v, dtype=float)) for v in arr.ravel() if np.asarray(v).size > 0]
    if arr.ndim == 2:
        return [arr.astype(float)]
    if arr.size == 1 and not np.isfinite(arr).all():
        return []
    if arr.size == 0:
        return []
    return [np.atleast_2d(arr.astype(float))]


def load_azores(paths: dict[str, Path]) -> tuple[list[dict], list[dict], Counter]:
    """Load Azores sw17_196a annotated buzzes + per-dive raw click streams."""
    from scipy.io import loadmat

    w_dives = loadmat(paths["S744A/sw17_196a_data.mat"], simplify_cells=True)["whale"]
    e_dives = loadmat(paths["S744A/sw17_196a_echo.mat"], simplify_cells=True)["echo"]

    recon = Counter()
    ann_rows = []
    dive_streams = []

    for w, e in zip(w_dives, e_dives, strict=True):
        dive_no = int(w["dive_no"])
        assert dive_no == int(e["dive_no"])
        cl_clean = np.asarray(w["CLclean"], dtype=float).ravel()
        cl_clean = cl_clean[np.isfinite(cl_clean)]
        cl_reg = np.asarray(w["CLreg"], dtype=float).ravel()
        cl_reg_depth = np.asarray(w["CLreg_depth"], dtype=float).ravel()
        if cl_reg.size == 0 or (cl_reg.size == 1 and not np.isfinite(cl_reg[0])):
            cl_reg = np.array([], dtype=float)
            cl_reg_depth = np.array([], dtype=float)
        else:
            ok_r = np.isfinite(cl_reg) & np.isfinite(cl_reg_depth)
            cl_reg = cl_reg[ok_r]
            cl_reg_depth = cl_reg_depth[ok_r]

        echo_pc = np.asarray(w["echo_per_click"], dtype=float).ravel()
        has_echo_vec = (len(echo_pc) == len(cl_clean)) and np.all(np.isfinite(echo_pc))
        prey_traces = _mat_pieces(e["prey_interpol"])
        prey_times = np.concatenate([tr[:, 0] for tr in prey_traces]) if prey_traces else np.array([], dtype=float)
        prey_delays = (
            np.concatenate([tr[:, 1] for tr in prey_traces if tr.shape[1] >= 2])
            if prey_traces
            else np.array([], dtype=float)
        )

        dive_streams.append(
            dict(
                dive_no=dive_no,
                cl_clean=cl_clean,
                cl_reg=cl_reg,
                cl_reg_depth=cl_reg_depth,
            )
        )

        if not np.isfinite(w["buzz_no"]):
            recon["dives_no_buzz"] += 1
            continue
        recon["dives_with_buzz"] += 1
        trains = [w["CLbuzz"]] if int(w["buzz_no"]) == 1 else list(w["CLbuzz"])
        prev_pause = math.nan
        for idx, train in enumerate(trains, 1):
            recon["total_buzzes"] += 1
            marks = np.asarray(train, dtype=float).ravel()
            if len(marks) < 2 or not np.all(np.isfinite(marks)):
                recon["drop_bad_marks"] += 1
                prev_pause = math.nan
                continue
            gaps = np.diff(marks)
            if not np.all(gaps > 0.0):
                recon["drop_nonincreasing"] += 1
                prev_pause = math.nan
                continue
            dur = float(marks[-1] - marks[0])
            rate_med = float(np.median(1.0 / gaps))

            # Pause = first CLreg strictly after buzz end
            after_reg = cl_reg[cl_reg > marks[-1]]
            if len(after_reg) == 0:
                recon["drop_no_following_reg"] += 1
                prev_pause = math.nan
                continue
            pause = float(after_reg[0] - marks[-1])

            # Depth = latest CLreg_depth at or before buzz_start
            before_mask = cl_reg <= marks[0]
            if not np.any(before_mask):
                recon["drop_no_prior_depth"] += 1
                prev_pause = pause
                continue
            b_idx = int(np.flatnonzero(before_mask)[-1])
            depth_m = float(cl_reg_depth[b_idx])

            # Pre-buzz vertical velocity over [t_last - 10 s, t_last - 0.5 s]
            t_last_r = float(cl_reg[b_idx])
            win = (cl_reg >= t_last_r - 10.0) & (cl_reg <= t_last_r - 0.5)
            if np.any(win):
                p_idx = int(np.flatnonzero(win)[0])
                pre_vel = float((cl_reg_depth[b_idx] - cl_reg_depth[p_idx]) / (t_last_r - cl_reg[p_idx]))
            else:
                pre_vel = math.nan

            # Prey echo presence in [marks[0] - 5 s, marks[-1]] or echo_per_click > 0 during buzz
            in_buzz_echo = False
            if has_echo_vec:
                ib = (cl_clean >= marks[0] - 1e-6) & (cl_clean <= marks[-1] + 1e-6)
                in_buzz_echo = bool(np.any(echo_pc[ib] > 0))
            tr_mask = (prey_times >= marks[0] - 5.0) & (prey_times <= marks[-1])
            in_trace = bool(np.any(tr_mask))
            has_prey = 1.0 if (in_buzz_echo or in_trace) else 0.0
            log_min_range = math.nan
            if in_trace and len(prey_delays) == len(prey_times):
                d_vals = prey_delays[tr_mask]
                d_vals = d_vals[np.isfinite(d_vals) & (d_vals > 0.0)]
                if len(d_vals) > 0:
                    log_min_range = math.log(750.0 * float(np.min(d_vals)))

            this_prior = prev_pause
            prev_pause = pause
            recon["retained"] += 1
            ann_rows.append(
                dict(
                    dive=dive_no,
                    k=idx,
                    t_start=float(marks[0]),
                    t_end=float(marks[-1]),
                    pause=pause,
                    prior_pause=this_prior,
                    prior_log_pause=math.log1p(this_prior) if math.isfinite(this_prior) else math.nan,
                    duration=dur,
                    log_duration=math.log(dur),
                    depth_m=depth_m,
                    velocity=pre_vel,
                    log_order=math.log1p(idx),
                    log_rate_med=math.log(rate_med),
                    has_prey_echo=has_prey,
                    log_min_prey_range=log_min_range,
                    n_clicks=len(marks),
                )
            )
    return ann_rows, dive_streams, recon


# ---------------------------------------------------------------------------
# Online causal dataset builders (DSWP + blind Azores CLclean)
# ---------------------------------------------------------------------------

def build_dswp_online(
    dswp_rows: list[dict],
    clicks_arr: dict[str, np.ndarray],
    g_buzz: float = 0.25,
    k_min: int = 10,
    tau: float = 0.50,
) -> tuple[list[dict], Counter]:
    """Run strictly online end-of-buzz detector across all DSWP buzzes."""
    recon = Counter()
    # Sort chronologically within dive by buzz_order_in_dive
    by_dive: dict = defaultdict(list)
    for r in dswp_rows:
        by_dive[r["dive"]].append(r)

    online_rows = []
    for dive in sorted(by_dive):
        seq = sorted(by_dive[dive], key=lambda x: x["k"])
        k_on = 0
        prev_rem_reg = math.nan
        for r in seq:
            recon["dswp_buzzes_seen"] += 1
            if not (math.isfinite(r["pause"]) and r["pause"] >= 0.0 and math.isfinite(r["depth_m"]) and math.isfinite(r["velocity"])):
                recon["drop_missing_fields"] += 1
                prev_rem_reg = math.nan
                continue
            t_clicks = clicks_arr.get(r["event_id"])
            if t_clicks is None or len(t_clicks) < 2 or not np.all(np.diff(t_clicks) > 0.0):
                recon["drop_bad_clicks"] += 1
                prev_rem_reg = math.nan
                continue
            t_reg = float(t_clicks[-1] + r["pause"])
            stream = np.append(t_clicks, t_reg)
            n_buzz_clicks = len(t_clicks)
            trigs = online_detect_stream(stream, g_buzz=g_buzz, k_min=k_min, tau=tau)
            if not trigs:
                if r["pause"] < tau:
                    recon["not_triggered_pause_lt_tau"] += 1
                else:
                    recon["not_triggered_no_kmin_streak"] += 1
                prev_rem_reg = math.nan
                continue
            for tr in trigs:
                k_on += 1
                is_premature = tr["next_idx"] < n_buzz_clicks
                rem_reg = float(t_reg - tr["t_fire"])
                rem_any = tr["rem_any"]
                assert rem_reg >= -1e-9 and rem_any >= -1e-9
                rem_reg = max(0.0, rem_reg)
                rem_any = max(0.0, rem_any)
                if is_premature:
                    recon["triggers_premature_internal_gap"] += 1
                else:
                    recon["triggers_clean_closure"] += 1
                this_prior = prev_rem_reg
                prev_rem_reg = rem_reg
                online_rows.append(
                    dict(
                        event_id=r["event_id"],
                        group=r["group"],
                        unit=r["unit"],
                        dive=dive,
                        k=k_on,
                        orig_k=r["k"],
                        is_premature=is_premature,
                        pause=rem_reg,
                        rem_any=rem_any,
                        orig_pause=r["pause"],
                        prior_pause=this_prior,
                        duration=tr["duration_on"],
                        log_duration=tr["log_duration"],
                        depth_m=r["depth_m"],
                        velocity=r["velocity"],
                        log_order=math.log1p(k_on),
                        log_rate_on=tr["log_rate_on"],
                        orig_log_rate=r["log_rate_med"],
                        orig_log_duration=r["log_duration"],
                        orig_log_order=r["log_order"],
                    )
                )
    return online_rows, recon


def build_azores_blind_online(
    dive_streams: list[dict],
    g_buzz: float = 0.25,
    k_min: int = 10,
    tau: float = 0.50,
) -> tuple[list[dict], Counter]:
    """Run 100% blind online detector on Azores CLclean (zero buzz annotations used)."""
    recon = Counter()
    rows = []
    for d in dive_streams:
        dive_no = d["dive_no"]
        t = d["cl_clean"]
        cl_reg = d["cl_reg"]
        cl_reg_depth = d["cl_reg_depth"]
        trigs = online_detect_stream(t, g_buzz=g_buzz, k_min=k_min, tau=tau)
        k_on = 0
        prev_rem_reg = math.nan
        for tr in trigs:
            recon["azores_blind_triggers"] += 1
            j = tr["next_idx"]
            # Blind next regular click: first click t[m] (m >= j, m < len(t)-1) with t[m+1]-t[m] >= g_buzz
            rem_reg_blind = math.nan
            for m in range(j, len(t) - 1):
                if float(t[m + 1] - t[m]) >= g_buzz:
                    rem_reg_blind = max(0.0, float(t[m] - tr["t_fire"]))
                    break
            if not math.isfinite(rem_reg_blind):
                recon["drop_no_following_reg_blind"] += 1
                prev_rem_reg = math.nan
                continue

            # Strictly past-only depth at or before online buzz onset
            before_mask = cl_reg <= tr["t_start"]
            if not np.any(before_mask):
                recon["drop_no_prior_depth"] += 1
                prev_rem_reg = rem_reg_blind
                continue
            depth_m = float(cl_reg_depth[int(np.flatnonzero(before_mask)[-1])])

            # Audit against annotated CLreg > t_fire
            after_ann = cl_reg[cl_reg > tr["t_fire"]]
            rem_reg_ann = float(after_ann[0] - tr["t_fire"]) if len(after_ann) > 0 else math.nan

            k_on += 1
            this_prior = prev_rem_reg
            prev_rem_reg = rem_reg_blind
            recon["retained_blind"] += 1
            rows.append(
                dict(
                    dive=dive_no,
                    k=k_on,
                    t_start=tr["t_start"],
                    t_fire=tr["t_fire"],
                    pause=rem_reg_blind,
                    rem_any=max(0.0, tr["rem_any"]),
                    rem_reg_ann=rem_reg_ann,
                    prior_pause=this_prior,
                    log_duration=tr["log_duration"],
                    depth_m=depth_m,
                    log_order=math.log1p(k_on),
                    log_rate_on=tr["log_rate_on"],
                    n_clicks_on=tr["n_clicks_on"],
                )
            )
    return rows, recon


# ---------------------------------------------------------------------------
# Frozen verdict evaluators (Section 5 of buzz-tempo-transfer-plan.md)
# ---------------------------------------------------------------------------

def verdict_norway_transfer(res: dict, placebo: dict) -> str:
    if res["n_groups"] < 15 or res["n_events"] < 500:
        return "Insufficient support"
    if (
        res["eq_gain"] > 0.0
        and res["rel_pct"] >= 1.0
        and res["boot_ci"][0] > 0.0
        and res["rot_p"] <= 0.01
        and res["l1o_range"][0] > 0.0
        and placebo["delta_fwd_bwd"] > 0.0
    ):
        return "Transfer holds"
    if (res["eq_gain"] <= 0.0 and res["boot_rel_ci"][1] < 1.0) or (
        placebo["gain_bwd"] >= placebo["gain_fwd"] and placebo["gain_fwd"] <= 0.0
    ):
        return "Fails transfer"
    return "Inconclusive"


def verdict_dswp_online(res: dict, placebo: dict) -> str:
    if res["n_groups"] < 15 or res["n_events"] < 1000:
        return "Insufficient support"
    if (
        res["eq_gain"] > 0.0
        and res["rel_pct"] >= 1.0
        and res["boot_ci"][0] > 0.0
        and res["rot_p"] <= 0.01
        and placebo["delta_fwd_bwd"] > 0.0
    ):
        return "Online forecast holds"
    if (res["eq_gain"] <= 0.0 and res["boot_rel_ci"][1] < 1.0) or (
        placebo["gain_bwd"] >= placebo["gain_fwd"] and placebo["delta_ci"][1] <= 0.0
    ):
        return "Fails online causal gate"
    return "Inconclusive"


# ---------------------------------------------------------------------------
# Synthetic self-tests (Section 6 — must pass before reading any real data)
# ---------------------------------------------------------------------------

def _simulate_world(kind: str, seed: int = 100) -> tuple[list[dict], dict[str, np.ndarray]]:
    rng = np.random.default_rng(seed)
    rows = []
    clicks = {}
    for w_i in range(20):
        whale = f"W{w_i:02d}"
        for d_i in range(8):
            dive = (whale, f"D{d_i:02d}")
            dive_latent = rng.normal(0.0, 0.45) if kind == "shared_dive" else 0.0
            dive_depth = rng.uniform(350.0, 850.0)
            prev_p = math.nan
            for k in range(1, 13):
                eid = f"{whale}_{d_i}_{k}"
                dur = float(np.exp(rng.normal(math.log(6.0), 0.35)))
                vel = float(rng.normal(0.0, 0.8))
                if kind == "shared_dive":
                    # Dive-level latent shifts BOTH click rate up and pause down; zero within-dive link
                    log_rate = math.log(40.0) + 0.65 * dive_latent + rng.normal(0.0, 0.25)
                else:
                    log_rate = math.log(40.0) + rng.normal(0.0, 0.35)
                rate = math.exp(log_rate)
                n_cl = max(15, int(round(dur * rate)))
                gaps = rng.lognormal(mean=-log_rate, sigma=0.08, size=n_cl - 1)
                gaps = np.clip(gaps, 0.004, 0.18)
                t = np.concatenate([[0.0], np.cumsum(gaps)])
                actual_dur = float(t[-1])
                actual_rate = float(np.median(1.0 / np.diff(t)))
                actual_log_rate = math.log(actual_rate)

                mu_log_p = 1.40 + 0.15 * math.log(actual_dur) - 0.0004 * dive_depth
                if kind == "causal":
                    mu_log_p += -0.60 * (actual_log_rate - math.log(40.0))
                elif kind == "shared_dive":
                    mu_log_p += -0.55 * dive_latent
                y_log = max(0.0, mu_log_p + rng.normal(0.0, 0.35))
                pause = float(math.expm1(y_log))
                clicks[eid] = t
                rows.append(
                    dict(
                        event_id=eid,
                        group=whale,
                        unit=whale,
                        dive=dive,
                        k=k,
                        pause=pause,
                        prior_pause=prev_p,
                        duration=actual_dur,
                        log_duration=math.log(actual_dur),
                        depth_m=dive_depth + rng.normal(0.0, 15.0),
                        velocity=vel,
                        log_order=math.log1p(k),
                        log_rate_med=actual_log_rate,
                    )
                )
                prev_p = pause
    return rows, clicks


def run_self_tests() -> None:
    print("Running pre-scoring synthetic self-tests...")
    # Test 1: Strict online causality invariance
    t_base = np.concatenate(
        [
            np.arange(0.0, 2.0, 0.5),             # regular clicks
            2.0 + np.arange(0.0, 1.5, 0.05),      # 30 fast clicks (streak >= 10)
            np.array([5.0, 5.6, 6.2, 6.9]),       # regular clicks after 1.55 s pause
        ]
    )
    t_mod = t_base.copy()
    # Perturb everything strictly after t_fire = 3.45 + 0.50 = 3.95 s
    t_mod[t_mod > 3.95] += np.array([1.23, 2.11, 4.55, 8.99])
    tr_base = online_detect_stream(t_base, g_buzz=0.25, k_min=10, tau=0.50)
    tr_mod = online_detect_stream(t_mod, g_buzz=0.25, k_min=10, tau=0.50)
    assert len(tr_base) == 1 and len(tr_mod) == 1
    for field in ("t_start", "t_last", "t_fire", "duration_on", "rate_on", "log_rate_on", "n_clicks_on"):
        assert tr_base[0][field] == tr_mod[0][field], f"Causality leak in {field}"
    assert abs(tr_base[0]["t_fire"] - (t_base[4 + 29] + 0.50)) < 1e-12
    print("  [PASS] Test 1: Online state-machine strict causality invariance")

    # Test 2: Premature closure on internal gap >= tau + short-pause non-trigger
    # Buzz with 15 fast clicks, then 0.70 s internal gap, then 15 more fast clicks, then 2.0 s pause
    part1 = np.arange(0.0, 0.75, 0.05)  # 15 clicks, 14 gaps = 0.05 < 0.25
    part2 = part1[-1] + 0.70 + np.arange(0.0, 0.75, 0.05)
    t_reg = part2[-1] + 2.00
    stream_int = np.concatenate([part1, part2, [t_reg]])
    tr_int = online_detect_stream(stream_int, g_buzz=0.25, k_min=10, tau=0.50)
    assert len(tr_int) == 2, f"Expected 2 triggers (1 premature + 1 clean), got {len(tr_int)}"
    assert tr_int[0]["next_idx"] == len(part1)  # premature internal gap
    assert abs(tr_int[0]["rem_any"] - 0.20) < 1e-12
    assert abs((t_reg - tr_int[0]["t_fire"]) - (t_reg - (part1[-1] + 0.50))) < 1e-12
    assert tr_int[1]["next_idx"] == len(part1) + len(part2)  # clean closure
    assert abs(tr_int[1]["rem_any"] - 1.50) < 1e-12
    # Short pause (< tau) must not trigger
    stream_short = np.concatenate([part1, [part1[-1] + 0.20]])
    assert len(online_detect_stream(stream_short, g_buzz=0.25, k_min=10, tau=0.50)) == 0
    print("  [PASS] Test 2: Premature internal-gap closure and short-pause non-trigger")

    # Tests 3, 4, 5: Synthetic Worlds A (causal), B (shared dive confound), C (null)
    for label, kind in [
        ("World A (causal)", "causal"),
        ("World B (shared dive confound)", "shared_dive"),
        ("World C (pure null)", "null"),
    ]:
        rows, clicks = _simulate_world(kind, seed=100 + len(kind))
        on_rows, _ = build_dswp_online(rows, clicks, g_buzz=0.25, k_min=10, tau=0.50)
        res = evaluate_loo(on_rows, BASE_T590, "log_rate_on", "group", "dive", seed=SEED)
        pl = evaluate_time_reversed_placebo(None, on_rows, BASE_T590, "log_rate_on", "group", "group", seed=SEED)
        v = verdict_dswp_online(res, pl)
        print(
            f"  [{label}] n={res['n_events']}, slope_z={res['rate_slope_z']:+.4f}, "
            f"rel_gain={res['rel_pct']:+.2f}%, rot_p={res['rot_p']:.4f}, "
            f"fwd={pl['gain_fwd']:+.5f}, bwd={pl['gain_bwd']:+.5f}, Delta={pl['delta_fwd_bwd']:+.5f} -> {v}"
        )
        if kind == "causal":
            assert v == "Online forecast holds", f"World A failed: {v}"
            assert res["rate_slope_z"] < -0.10
        elif kind == "shared_dive":
            assert v != "Online forecast holds", f"World B falsely passed: {v}"
            assert res["rot_p"] > 0.05, f"World B within-dive rotation should be null, got {res['rot_p']}"
        elif kind == "null":
            assert v != "Online forecast holds", f"World C falsely passed: {v}"
            assert res["rot_p"] > 0.05, f"World C rotation should be null, got {res['rot_p']}"
    print("  [PASS] Tests 3, 4, 5: Synthetic Worlds A, B, C behaved as specified")
    print("All self-tests passed.")


# ---------------------------------------------------------------------------
# Pretty printers & main runner
# ---------------------------------------------------------------------------

def print_block(title: str, res: dict, placebo: dict | None = None) -> None:
    print(f"\n--- {title} ---")
    print(f"  Events / groups        : {res['n_events']} / {res['n_groups']}")
    print(
        f"  Equal-group MSE        : base={res['eq_base']:.6f} -> full={res['eq_full']:.6f} | "
        f"gain={res['eq_gain']:+.6f} ({res['rel_pct']:+.2f}%)"
    )
    print(
        f"  Equal-event MSE        : base={res['ev_base']:.6f} -> full={res['ev_full']:.6f} | "
        f"gain={res['ev_gain']:+.6f}"
    )
    print(
        f"  MAE (s) / Brier (>6s)  : MAE {res['mae_base']:.4f}->{res['mae_full']:.4f} | "
        f"Brier {res['brier_base']:.6f}->{res['brier_full']:.6f}"
    )
    print(
        f"  Rate slope (raw / z)   : {res['rate_slope_raw']:+.6f} / {res['rate_slope_z']:+.6f} | "
        f"group wins={res['wins']}/{res['n_groups']}"
    )
    print(
        f"  95% group bootstrap CI : gain [{res['boot_ci'][0]:+.6f}, {res['boot_ci'][1]:+.6f}] | "
        f"rel [{res['boot_rel_ci'][0]:+.2f}%, {res['boot_rel_ci'][1]:+.2f}%]"
    )
    print(
        f"  Leave-one-group-out    : [{res['l1o_range'][0]:+.6f}, {res['l1o_range'][1]:+.6f}] "
        f"(worst drop: {res['worst_drop_group']}; dom {res['dom_group']} n={res['dom_n']} -> without={res['without_dom_gain']:+.6f})"
    )
    print(
        f"  Within-dive rotation   : p={res['rot_p']:.5f} (null mean={res['rot_null_mean']:.6f}, "
        f"multi-event dives={res['n_multi_dives']})"
    )
    if placebo is not None:
        print(
            f"  Time-reversed placebo  : n_pairs={placebo['n_pairs']} ({placebo['n_groups']} groups) | "
            f"fwd={placebo['gain_fwd']:+.6f} (slope {placebo['slope_fwd']:+.4f}) vs "
            f"bwd={placebo['gain_bwd']:+.6f} (slope {placebo['slope_bwd']:+.4f}) | "
            f"Delta={placebo['delta_fwd_bwd']:+.6f} 95% CI [{placebo['delta_ci'][0]:+.6f}, {placebo['delta_ci'][1]:+.6f}]"
        )


def _eligible(rows: list[dict], feats: tuple[str, ...], target_key: str = "pause") -> list[dict]:
    return [
        r
        for r in rows
        if math.isfinite(r.get(target_key, math.nan))
        and r[target_key] >= 0.0
        and all(math.isfinite(r.get(k, math.nan)) for k in feats)
    ]


def run_all(data_dir: Path, run_norway: bool, run_online: bool, run_azores: bool) -> None:
    paths = verify_all_inputs(data_dir)
    print("SHA-256 verification passed for all 8 pinned inputs.")

    dswp_all, ceti_all, clicks_arr = load_s590z(paths)

    # 0. Exact T-590 Reproduction Guard
    print("\n================ 0. T-590 REPRODUCTION GUARD (DSWP -> CETI 2024) ================")
    tr_590 = _eligible(dswp_all, BASE_T590 + ("log_rate_med",))
    te_590 = _eligible(ceti_all, BASE_T590 + ("log_rate_med",))
    res_590 = evaluate_transfer(tr_590, te_590, BASE_T590, "log_rate_med", "group", "group", "dive")
    print_block("T-590 Exact Guard (DSWP -> CETI 2024)", res_590)
    assert len(tr_590) == 3649 and len(te_590) == 227 and res_590["n_groups"] == 10
    assert abs(res_590["eq_base"] - 0.330244) < 1e-5 and abs(res_590["eq_full"] - 0.319247) < 1e-5
    print("  [GUARD PASS] Exact T-590 DSWP->CETI 2024 reproduction verified.")

    # Also check harmonized BASE_HARM on DSWP -> CETI 2024 as reference
    tr_harm_med = _eligible(dswp_all, BASE_HARM + ("log_rate_med",))
    te_harm_med = _eligible(ceti_all, BASE_HARM + ("log_rate_med",))
    res_harm_ceti = evaluate_transfer(tr_harm_med, te_harm_med, BASE_HARM, "log_rate_med", "group", "group", "dive")
    print_block("Reference: Harmonized BASE_HARM (DSWP -> CETI 2024)", res_harm_ceti)

    # Check DSWP bin05 model on DSWP LOO
    tr_dswp_b05 = _eligible(dswp_all, BASE_HARM + ("log_rate_bin05",))
    print(f"\nDSWP training rows for 0.5-s bin rate model: {len(tr_dswp_b05)} (of {len(tr_harm_med)})")
    res_dswp_b05_loo = evaluate_loo(tr_dswp_b05, BASE_HARM, "log_rate_bin05", "group", "dive")
    pl_dswp_b05 = evaluate_time_reversed_placebo(None, tr_dswp_b05, BASE_HARM, "log_rate_bin05", "group", "group")
    print_block("Reference: DSWP LOO (BASE_HARM + log_rate_bin05)", res_dswp_b05_loo, pl_dswp_b05)

    # 1. PRIMARY TEST 1: Cross-Ocean Transfer Dominica DSWP -> Norway S101B
    if run_norway:
        print("\n================ 1. PRIMARY TEST 1: DOMINICA DSWP -> NORWAY S101B ================")
        no_all, no_recon = load_norway(paths)
        print("Norway S101B reconciliation:", dict(no_recon))

        no_prim = _eligible(no_all, BASE_HARM + ("log_rate_bin05",))
        res_no = evaluate_transfer(tr_dswp_b05, no_prim, BASE_HARM, "log_rate_bin05", "group", "ind", "dive")
        pl_no = evaluate_time_reversed_placebo(tr_dswp_b05, no_prim, BASE_HARM, "log_rate_bin05", "group", "ind")
        print_block("PRIMARY TEST 1: Zero-shot DSWP -> Norway S101B (all eligible tags)", res_no, pl_no)
        v_no = verdict_norway_transfer(res_no, pl_no)
        print(f"\n>>> FROZEN VERDICT (PRIMARY TEST 1 — Norway S101B Transfer): {v_no}")

        print("\n  Per-tag Norway breakdown (sorted by gain):")
        for tag, (cnt, mb, mf, mg) in sorted(res_no["per_group"].items(), key=lambda kv: kv[1][3]):
            print(f"    {tag:12s} n={cnt:4d}  base={mb:.5f}  full={mf:.5f}  gain={mg:+.5f}")

        # Within-Norway LOO (harmonized + full movement/history rival)
        res_no_loo_harm = evaluate_loo(no_prim, BASE_HARM, "log_rate_bin05", "ind", "dive")
        pl_no_loo_harm = evaluate_time_reversed_placebo(None, no_prim, BASE_HARM, "log_rate_bin05", "ind", "ind")
        print_block("Within-Norway LOO-tag CV (BASE_HARM + log_rate_bin05)", res_no_loo_harm, pl_no_loo_harm)

        no_full_mov = _eligible(no_all, BASE_NO_FULL + ("log_rate_bin05",))
        res_no_loo_mov = evaluate_loo(no_full_mov, BASE_NO_FULL, "log_rate_bin05", "ind", "dive")
        print_block("Within-Norway LOO-tag CV (FULL MOVEMENT + PRIOR PAUSE + log_rate_bin05)", res_no_loo_mov)

        # Pre-registered Norway Sensitivities S1..S5 + non-empty bin sensitivity
        print("\n  --- Pre-registered Norway Sensitivities ---")
        no_s1 = [r for r in no_prim if r["pause"] > 0.0]
        res_s1 = evaluate_transfer(tr_dswp_b05, no_s1, BASE_HARM, "log_rate_bin05", "group", "ind", "dive")
        print_block("S1: Norway excluding pausedurl == 0", res_s1)

        no_s2 = _eligible(no_all, BASE_HARM + ("log_rate_bin05",), target_key="rc_pause")
        res_s2 = evaluate_transfer(
            tr_dswp_b05,
            no_s2,
            BASE_HARM,
            "log_rate_bin05",
            "group",
            "ind",
            "dive",
            target_key="rc_pause",
            train_target_key="pause",
        )
        print_block("S2: Norway true next valid RC delay from S299R (15 tags)", res_s2)

        no_s3 = [r for r in no_prim if r["fine"] and r["classified"]]
        res_s3 = evaluate_transfer(tr_dswp_b05, no_s3, BASE_HARM, "log_rate_bin05", "group", "ind", "dive")
        print_block("S3: Norway quality-filtered (filtBool1 & classified)", res_s3)

        no_s4 = [r for r in no_prim if r["solitary"]]
        res_s4 = evaluate_transfer(tr_dswp_b05, no_s4, BASE_HARM, "log_rate_bin05", "group", "ind", "dive")
        print_block("S4: Norway 21 untouched solitary tags only", res_s4)

        tr_dswp_max = _eligible(dswp_all, BASE_HARM + ("log_rate_max",))
        # Temporarily alias log_rate_max / log_rate_rmax to common key
        tr_max_c = [dict(r, log_rate_peak=r["log_rate_max"]) for r in tr_dswp_max]
        no_max_c = [dict(r, log_rate_peak=r["log_rate_rmax"]) for r in _eligible(no_all, BASE_HARM + ("log_rate_rmax",))]
        res_s5 = evaluate_transfer(tr_max_c, no_max_c, BASE_HARM, "log_rate_peak", "group", "ind", "dive")
        print_block("S5: Peak rate transfer (DSWP max_click_rate_hz -> Norway rMax)", res_s5)

        tr_dswp_b05_pos = _eligible(dswp_all, BASE_HARM + ("log_rate_bin05_pos",))
        tr_pos_c = [dict(r, lr_p=r["log_rate_bin05_pos"]) for r in tr_dswp_b05_pos]
        no_pos_c = [dict(r, lr_p=r["log_rate_bin05"]) for r in no_prim]
        res_bpos = evaluate_transfer(tr_pos_c, no_pos_c, BASE_HARM, "lr_p", "group", "ind", "dive")
        print_block("S6: Non-empty 0.5-s bin DSWP training -> Norway", res_bpos)

    # 2. PRIMARY TEST 2: Strictly Real-Time Online Causal Detector (DSWP LOO + Azores Blind)
    if run_online:
        print("\n================ 2. PRIMARY TEST 2: ONLINE CAUSAL DETECTOR (DSWP LOO) ================")
        on_dswp, on_recon = build_dswp_online(dswp_all, clicks_arr, g_buzz=0.25, k_min=10, tau=0.50)
        print("DSWP Online (tau=0.50 s, g=0.25 s, K=10) reconciliation:", dict(on_recon))

        res_on_reg = evaluate_loo(on_dswp, BASE_T590, "log_rate_on", "group", "dive")
        pl_on_reg = evaluate_time_reversed_placebo(None, on_dswp, BASE_T590, "log_rate_on", "group", "group")
        print_block("PRIMARY TEST 2: DSWP Online LOO (tau=0.50s, target=P_rem_reg)", res_on_reg, pl_on_reg)
        v_on = verdict_dswp_online(res_on_reg, pl_on_reg)
        print(f"\n>>> FROZEN VERDICT (PRIMARY TEST 2 — DSWP Online Causal tau=0.50s): {v_on}")

        res_on_any = evaluate_loo(on_dswp, BASE_T590, "log_rate_on", "group", "dive", target_key="rem_any")
        print_block("Secondary Online Target: DSWP Online LOO (target=P_rem_any next click)", res_on_any)

        # Clean-closure-only vs matched retrospective on P >= 0.50 s
        clean_on = [r for r in on_dswp if not r["is_premature"]]
        res_clean = evaluate_loo(clean_on, BASE_T590, "log_rate_on", "group", "dive")
        print_block("O3a: DSWP Online clean closures only (tau=0.50s)", res_clean)

        dswp_ge_tau = [r for r in tr_590 if r["pause"] >= 0.50]
        res_retro_ge = evaluate_loo(dswp_ge_tau, BASE_T590, "log_rate_med", "group", "dive")
        print_block("O3b: Matched DSWP Retrospective LOO on pause >= 0.50 s", res_retro_ge)

        # Online sensitivities O1 (tau = 0.30, 1.00) and O2 (g_buzz = 0.2785, K_min = 5)
        for label, gb, km, tau_v in [
            ("O1a: tau=0.30 s, g=0.25 s, K=10", 0.25, 10, 0.30),
            ("O1b: tau=1.00 s, g=0.25 s, K=10", 0.25, 10, 1.00),
            ("O2a: tau=0.50 s, g=0.2785 s (Zaffina), K=10", 0.2785, 10, 0.50),
            ("O2b: tau=0.50 s, g=0.25 s, K=5", 0.25, 5, 0.50),
        ]:
            on_s, rec_s = build_dswp_online(dswp_all, clicks_arr, g_buzz=gb, k_min=km, tau=tau_v)
            res_s = evaluate_loo(on_s, BASE_T590, "log_rate_on", "group", "dive")
            pl_s = evaluate_time_reversed_placebo(None, on_s, BASE_T590, "log_rate_on", "group", "group")
            print(
                f"  [{label}] triggers={len(on_s)} (premature={rec_s['triggers_premature_internal_gap']}), "
                f"gain={res_s['eq_gain']:+.6f} ({res_s['rel_pct']:+.2f}%), "
                f"CI=[{res_s['boot_ci'][0]:+.5f},{res_s['boot_ci'][1]:+.5f}], "
                f"rot_p={res_s['rot_p']:.4f}, fwd={pl_s['gain_fwd']:+.5f}, bwd={pl_s['gain_bwd']:+.5f}"
            )

    # 3. SECONDARY INDEPENDENT OCEAN CHECK: Azores S744A (Retrospective + Blind Online + Prey Echo)
    if run_azores:
        print("\n================ 3. SECONDARY OCEAN CHECK: AZORES S744A (1 whale, 27 dives) ================")
        az_ann, az_streams, az_recon = load_azores(paths)
        print("Azores annotated reconciliation:", dict(az_recon))

        # 3a. Zero-shot retrospective transfer DSWP -> Azores
        res_az_zs = evaluate_transfer(tr_harm_med, az_ann, BASE_HARM, "log_rate_med", "group", "dive", "dive")
        pl_az_zs = evaluate_time_reversed_placebo(tr_harm_med, az_ann, BASE_HARM, "log_rate_med", "group", "dive")
        print_block("Azores 3a: Zero-shot Retrospective DSWP -> Azores (BASE_HARM + log_rate_med)", res_az_zs, pl_az_zs)

        # 3b. Within-Azores LOO-dive CV + Prey-Echo Rival
        res_az_loo = evaluate_loo(az_ann, BASE_HARM, "log_rate_med", "dive", "dive")
        print_block("Azores 3b: Within-Azores LOO-dive CV (BASE_HARM + log_rate_med)", res_az_loo)

        az_prey_counts = Counter(int(r["has_prey_echo"]) for r in az_ann)
        print("  Azores prey-echo presence across annotated buzzes:", dict(az_prey_counts))
        if len(az_prey_counts) == 2 and min(az_prey_counts.values()) >= 5:
            res_az_echo = evaluate_loo(az_ann, BASE_HARM + ("has_prey_echo",), "log_rate_med", "dive", "dive")
            print_block("Azores 3c: Within-Azores LOO-dive CV controlling for has_prey_echo", res_az_echo)
        else:
            print("  Azores 3c: has_prey_echo near-constant across buzzes; echo-adjusted fit skipped.")

        az_rng = _eligible(az_ann, BASE_HARM + ("log_min_prey_range", "log_rate_med"))
        if len(az_rng) >= 15 and len({r["dive"] for r in az_rng}) >= 5:
            res_az_rng = evaluate_loo(az_rng, BASE_HARM + ("log_min_prey_range",), "log_rate_med", "dive", "dive")
            print_block("Azores 3c2: Within-Azores LOO-dive CV controlling for log(min_prey_range_m)", res_az_rng)
        else:
            print(f"  Azores 3c2: only {len(az_rng)} buzzes with finite prey range trace; range-adjusted fit skipped.")

        # 3d. 100% Blind Online Click-Stream Transfer (DSWP Online Harmonized -> Azores CLclean)
        on_dswp_h, _ = build_dswp_online(dswp_all, clicks_arr, g_buzz=0.25, k_min=10, tau=0.50)
        az_on, az_on_recon = build_azores_blind_online(az_streams, g_buzz=0.25, k_min=10, tau=0.50)
        print("Azores blind online (CLclean, zero labels) reconciliation:", dict(az_on_recon))

        res_az_on = evaluate_transfer(on_dswp_h, az_on, BASE_HARM, "log_rate_on", "group", "dive", "dive")
        pl_az_on = evaluate_time_reversed_placebo(on_dswp_h, az_on, BASE_HARM, "log_rate_on", "group", "dive")
        print_block("Azores 3d: Zero-shot Blind Online DSWP -> Azores CLclean (tau=0.50s, P_rem_reg_blind)", res_az_on, pl_az_on)

        res_az_on_any = evaluate_transfer(
            on_dswp_h, az_on, BASE_HARM, "log_rate_on", "group", "dive", "dive", target_key="rem_any"
        )
        print_block("Azores 3e: Zero-shot Blind Online DSWP -> Azores CLclean (target=P_rem_any)", res_az_on_any)

        az_on_ann = _eligible(az_on, BASE_HARM + ("log_rate_on",), target_key="rem_reg_ann")
        res_az_on_ann = evaluate_transfer(
            on_dswp_h,
            az_on_ann,
            BASE_HARM,
            "log_rate_on",
            "group",
            "dive",
            "dive",
            target_key="rem_reg_ann",
            train_target_key="pause",
        )
        print_block("Azores 3f: Zero-shot Blind Online DSWP -> Azores (audit target=annotated CLreg)", res_az_on_ann)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data_dir", nargs="?", type=Path, help="External directory holding pinned inputs")
    ap.add_argument("--test", action="store_true", help="Run synthetic self-tests (no external data)")
    ap.add_argument("--all", action="store_true", help="Run all tests (Norway, Online DSWP, Azores)")
    ap.add_argument("--norway", action="store_true", help="Run Primary Test 1 (Norway S101B)")
    ap.add_argument("--online", action="store_true", help="Run Primary Test 2 (DSWP Online LOO)")
    ap.add_argument("--azores", action="store_true", help="Run Secondary Ocean Check (Azores S744A)")
    args = ap.parse_args()

    if args.test:
        run_self_tests()
        return
    if args.data_dir is None:
        ap.error("Provide DATA_DIR or --test")
    run_n = args.all or args.norway or not (args.norway or args.online or args.azores)
    run_o = args.all or args.online or not (args.norway or args.online or args.azores)
    run_a = args.all or args.azores or not (args.norway or args.online or args.azores)
    run_all(args.data_dir, run_n, run_o, run_a)


if __name__ == "__main__":
    main()
