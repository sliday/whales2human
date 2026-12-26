#!/usr/bin/env python3
"""Within-buzz 25 Hz braking and prey-echo handoff range in Azores male
sw17_196a (S-AZORES-ECHO / S744A, N = 1 whale, 27 dives).

Implements experiments/azores-within-buzz-and-handoff/plan.md verbatim.
Stage 3 single-whale mechanistic test; zero population generalization;
zero listener claim.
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
SHA_DATA = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
SHA_DIVE = "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"
SHA_ECHO = "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"
SEED = 20261226
N_BOOT = 2000
N_FLIPS = 10000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def scalar_pos(val: object) -> float | None:
    if val is None or np.ndim(val) != 0:
        return None
    try:
        x = float(val)
    except (TypeError, ValueError):
        return None
    return x if (math.isfinite(x) and x > 0.0) else None


def segment_buzz(clbz: np.ndarray, frac: float = 0.75) -> dict | None:
    cl = np.sort(np.asarray(clbz, dtype=float).ravel())
    cl = cl[np.isfinite(cl)]
    if len(cl) < 6:
        return None
    ici = np.diff(cl)
    valid = ici > 0.0
    cl = np.r_[cl[0], cl[1:][valid]]
    ici = np.diff(cl)
    n = len(ici)
    if n < 5:
        return None
    med = np.empty(n, dtype=float)
    med[0] = float(np.median(ici[:3]))
    med[1] = float(np.median(ici[:4]))
    med[2 : n - 2] = np.median(np.lib.stride_tricks.sliding_window_view(ici, 5), axis=1)
    med[n - 2] = float(np.median(ici[n - 4 :]))
    med[n - 1] = float(np.median(ici[n - 3 :]))
    rate = 1.0 / med
    t_mid = 0.5 * (cl[:-1] + cl[1:])
    thr = frac * float(np.percentile(rate, 90))
    hi = np.flatnonzero(rate >= thr)
    if len(hi) == 0:
        return None
    t0, t1 = float(cl[0]), float(cl[-1])
    ps, pe = float(t_mid[hi[0]]), float(t_mid[hi[-1]])
    return {
        "t0": t0,
        "t1": t1,
        "ps": ps,
        "pe": pe,
        "ramp": ps - t0,
        "plat": pe - ps,
        "term": t1 - pe,
        "post_ramp": t1 - ps,
        "dur": t1 - t0,
    }


def within_buzz_diffs(
    dep: np.ndarray,
    pit_deg: np.ndarray,
    ds0: float,
    fs: float,
    t0: float,
    t1: float,
    ps: float,
    pe: float,
    step: int = 10,
) -> dict | None:
    n = len(dep)
    i0 = max(0, int(round((t0 - ds0) * fs)))
    i1 = min(n, int(round((t1 - ds0) * fs)))
    idx = np.arange(i0, i1, step)
    if len(idx) < 3:
        return None
    dt = step / fs
    vz = np.abs(np.diff(dep[idx])) / dt
    dp = np.abs(np.diff(pit_deg[idx])) / dt
    t_iv = ds0 + 0.5 * (idx[:-1] + idx[1:]) / fs
    ok = np.isfinite(vz) & np.isfinite(dp)
    if int(ok.sum()) < 2:
        return None
    vz, dp, t_iv = vz[ok], dp[ok], t_iv[ok]
    m_r = t_iv < ps
    m_p = (t_iv >= ps) & (t_iv <= pe)
    m_t = t_iv > pe

    def _pair_diff(arr: np.ndarray, ma: np.ndarray, mb: np.ndarray) -> float | None:
        if not (np.any(ma) and np.any(mb)):
            return None
        return float(arr[ma].mean() - arr[mb].mean())

    return {
        "vz_pr": _pair_diff(vz, m_p, m_r),
        "vz_tp": _pair_diff(vz, m_t, m_p),
        "dp_pr": _pair_diff(dp, m_p, m_r),
        "dp_tp": _pair_diff(dp, m_t, m_p),
    }


def find_pre_buzz_prey_twtt(prey_obj: object, buzz_start: float, window_s: float = 30.0) -> tuple[bool, float | None]:
    """Return (dive_has_echo_array, twtt_last_or_None) for raw pre-buzz prey trace."""
    if not (isinstance(prey_obj, (list, np.ndarray)) and np.ndim(prey_obj) >= 1):
        return False, None
    if isinstance(prey_obj, np.ndarray) and prey_obj.dtype != object and prey_obj.ndim == 2:
        traces = [prey_obj]
    else:
        traces = prey_obj
    best_lag: float | None = None
    best_twtt: float | None = None
    for tr in traces:
        arr = np.asarray(tr, dtype=float)
        if arr.ndim != 2 or arr.shape[0] < 1 or arr.shape[1] < 2:
            continue
        t_end = float(arr[-1, 0])
        twtt = float(arr[-1, 1])
        if not (math.isfinite(t_end) and math.isfinite(twtt) and twtt > 0.0):
            continue
        lag = buzz_start - t_end
        if 0.0 <= lag <= window_s:
            if best_lag is None or lag < best_lag:
                best_lag = lag
                best_twtt = twtt
    return True, best_twtt


def extract_rows(
    bz: list[dict],
    dv: list[dict],
    wh: list[dict],
    ec: list[dict],
    frac: float = 0.75,
    step: int = 10,
) -> tuple[list[dict], dict]:
    rows = []
    dropped_seg = dropped_pause = dropped_kin = dropped_nonpos = 0
    for b in bz:
        seg = segment_buzz(b["CLbz"], frac=frac)
        if seg is None:
            dropped_seg += 1
            continue
        dn = int(b["dive_no"]) - 1
        d = dv[dn]
        w = wh[dn]
        e = ec[dn]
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
        ok = np.isfinite(dz_dt)
        if int(ok.sum()) < 2:
            dropped_kin += 1
            continue
        vspeed = float(dz_dt[ok].mean())

        p0 = max(0, int(round((bs - 10.0 - ds0) * fs)))
        p1 = min(n, int(round((bs - 2.0 - ds0) * fs)))
        pre_v = None
        if p1 - p0 >= 2:
            pdz = np.abs(np.diff(dep[p0:p1])) * fs
            pdz = pdz[np.isfinite(pdz)]
            if len(pdz) >= 2:
                pre_v = float(pdz.mean())

        depth_v = float(b["depth"])
        if not math.isfinite(depth_v):
            dropped_kin += 1
            continue
        if seg["ramp"] <= 0.0 or seg["post_ramp"] <= 0.0 or pause < 0.0:
            dropped_nonpos += 1
            continue

        wb = within_buzz_diffs(dep, pit_deg, ds0, fs, seg["t0"], seg["t1"], seg["ps"], seg["pe"], step=step)
        echo_ok, twtt = find_pre_buzz_prey_twtt(e["prey"], bs, window_s=30.0)
        h30 = scalar_pos(b.get("handoff_near_30s_dist"))
        bot = scalar_pos(b.get("bottom_dist"))

        rows.append(
            {
                "dive": str(int(b["dive_no"])),
                "depth": depth_v,
                "pause": pause,
                "log_pause": math.log1p(pause),
                "log_ramp": math.log(seg["ramp"]),
                "log_post_ramp": math.log(seg["post_ramp"]),
                "log_ramp_minus_post": math.log(seg["ramp"]) - math.log(seg["post_ramp"]),
                "log_plat": math.log(seg["plat"]) if seg["plat"] > 0.0 else None,
                "log_term": math.log(seg["term"]) if seg["term"] > 0.0 else None,
                "vertical_speed": vspeed,
                "pre_v": pre_v,
                "echo_scored_dive": echo_ok,
                "has_pre30": 1.0 if (echo_ok and twtt is not None) else 0.0,
                "twtt_last": twtt,
                "log_twtt": math.log(twtt) if twtt is not None else None,
                "h30": h30,
                "log_h30": math.log(h30) if h30 is not None else None,
                "bot_dist": bot,
                "log_bot_dist": math.log(bot) if bot is not None else None,
                "vz_pr": wb["vz_pr"] if wb else None,
                "vz_tp": wb["vz_tp"] if wb else None,
                "dp_pr": wb["dp_pr"] if wb else None,
                "dp_tp": wb["dp_tp"] if wb else None,
            }
        )
    stats = {
        "total_buzzes": int(len(bz)),
        "kept_2phase": int(len(rows)),
        "kept_3phase": int(sum(1 for r in rows if r["log_plat"] is not None and r["log_term"] is not None)),
        "echo_scored_2phase": int(sum(1 for r in rows if r["echo_scored_dive"])),
        "has_pre30_2phase": int(sum(1 for r in rows if r["has_pre30"] == 1.0)),
        "has_pre30_3phase": int(
            sum(1 for r in rows if r["has_pre30"] == 1.0 and r["log_plat"] is not None and r["log_term"] is not None)
        ),
        "has_h30_pos": int(sum(1 for r in rows if r["log_h30"] is not None)),
        "has_bot_pos": int(sum(1 for r in rows if r["log_bot_dist"] is not None)),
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


def summarize_paired_by_dive(rows: list[dict], col: str, rng: np.random.Generator) -> dict:
    by_d: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        v = r.get(col)
        if v is not None and math.isfinite(float(v)):
            by_d[r["dive"]].append(float(v))
    if not by_d:
        return {"n_dives": 0, "n_buzzes": 0}
    keys = sorted(by_d.keys())
    vals = np.array([float(np.mean(by_d[k])) for k in keys], dtype=float)
    boot = rng.choice(vals, size=(N_BOOT, len(vals)), replace=True).mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    lodo = [float(np.delete(vals, i).mean()) for i in range(len(vals))] if len(vals) > 1 else [float(vals[0])]
    return {
        "n_dives": int(len(vals)),
        "n_buzzes": int(sum(len(by_d[k]) for k in keys)),
        "mean": float(vals.mean()),
        "median": float(np.median(vals)),
        "pos": int(np.sum(vals > 0.0)),
        "neg": int(np.sum(vals < 0.0)),
        "ci95": [float(lo), float(hi)],
        "p_dive": sign_flip_p(vals, rng),
        "lodo_range": [min(lodo), max(lodo)],
    }


def fe_ols_cluster_boot(
    rows: list[dict],
    y_col: str,
    x_cols: list[str],
    rng: np.random.Generator,
    diff_pair: tuple[str, str] | None = None,
) -> dict:
    valid = [r for r in rows if r.get(y_col) is not None and all(r.get(c) is not None for c in x_cols)]
    by_d: dict[str, list[dict]] = defaultdict(list)
    for r in valid:
        by_d[r["dive"]].append(r)

    dkeys = sorted(k for k, ds in by_d.items() if len(ds) >= 2)
    n_cl = len(dkeys)
    p = len(x_cols)
    y_parts, x_parts = [], []
    xtx_all = np.empty((n_cl, p, p), dtype=float)
    xty_all = np.empty((n_cl, p), dtype=float)
    n_obs = 0
    for i, dk in enumerate(dkeys):
        ds = by_d[dk]
        yv = np.array([r[y_col] for r in ds], dtype=float)
        xv = np.column_stack([np.array([r[c] for r in ds], dtype=float) for c in x_cols])
        yc = yv - yv.mean()
        xc = xv - xv.mean(axis=0)
        y_parts.append(yc)
        x_parts.append(xc)
        xtx_all[i] = xc.T @ xc
        xty_all[i] = xc.T @ yc
        n_obs += len(ds)

    beta, *_ = np.linalg.lstsq(np.vstack(x_parts), np.concatenate(y_parts), rcond=None)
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


def lodo_fe(
    rows: list[dict],
    y_col: str,
    x_cols: list[str],
    target: str | tuple[str, str],
) -> list[float]:
    valid = [r for r in rows if r.get(y_col) is not None and all(r.get(c) is not None for c in x_cols)]
    by_d: dict[str, list[dict]] = defaultdict(list)
    for r in valid:
        by_d[r["dive"]].append(r)
    dkeys = sorted(k for k, ds in by_d.items() if len(ds) >= 2)
    vals = []
    for drop_k in dkeys:
        ys, xs = [], []
        for dk in dkeys:
            if dk == drop_k:
                continue
            ds = by_d[dk]
            yv = np.array([r[y_col] for r in ds], dtype=float)
            xv = np.column_stack([np.array([r[c] for r in ds], dtype=float) for c in x_cols])
            ys.append(yv - yv.mean())
            xs.append(xv - xv.mean(axis=0))
        b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
        if isinstance(target, tuple):
            vals.append(float(b[x_cols.index(target[0])] - b[x_cols.index(target[1])]))
        else:
            vals.append(float(b[x_cols.index(target)]))
    return [min(vals), max(vals)]


def filter_multi_dive(rows: list[dict]) -> list[dict]:
    cnt: dict[str, int] = defaultdict(int)
    for r in rows:
        cnt[r["dive"]] += 1
    return [r for r in rows if cnt[r["dive"]] >= 2]


def run_test2_block(rows: list[dict], range_col: str, rng: np.random.Generator) -> dict:
    sub_2a = filter_multi_dive([r for r in rows if r.get(range_col) is not None and r.get("pre_v") is not None])
    z2a = zscore_copy(sub_2a, [range_col, "depth", "pre_v"])
    x2a = [f"z_{range_col}", "z_depth", "z_pre_v"]
    t2a_ramp = fe_ols_cluster_boot(z2a, "log_ramp", x2a, rng)
    t2a_post = fe_ols_cluster_boot(z2a, "log_post_ramp", x2a, rng)
    t2a_diff = fe_ols_cluster_boot(z2a, "log_ramp_minus_post", x2a, rng)

    sub_spd = filter_multi_dive([r for r in rows if r.get(range_col) is not None])
    zspd = zscore_copy(sub_spd, ["log_ramp", "log_post_ramp", "depth", "log_pause", range_col])
    x_spd_b = ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause"]
    x_spd_m = x_spd_b + [f"z_{range_col}"]
    d_spd = ("z_log_post_ramp", "z_log_ramp")
    spd_base = fe_ols_cluster_boot(zspd, "vertical_speed", x_spd_b, rng, d_spd)
    spd_med = fe_ols_cluster_boot(zspd, "vertical_speed", x_spd_m, rng, d_spd)
    att_spd = (
        float(100.0 * (1.0 - spd_med["diff"]["est"] / spd_base["diff"]["est"]))
        if spd_base["diff"]["est"] != 0.0
        else None
    )

    sub_pau = filter_multi_dive(
        [r for r in rows if r.get(range_col) is not None and r["log_plat"] is not None and r["log_term"] is not None]
    )
    zpau = zscore_copy(sub_pau, ["log_ramp", "log_plat", "log_term", "depth", range_col])
    x_pau_b = ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth"]
    x_pau_m = x_pau_b + [f"z_{range_col}"]
    d_pau = ("z_log_term", "z_log_plat")
    pau_base = fe_ols_cluster_boot(zpau, "log_pause", x_pau_b, rng, d_pau)
    pau_med = fe_ols_cluster_boot(zpau, "log_pause", x_pau_m, rng, d_pau)
    att_pau = (
        float(100.0 * (1.0 - pau_med["diff"]["est"] / pau_base["diff"]["est"]))
        if pau_base["diff"]["est"] != 0.0
        else None
    )
    return {
        "test2a_ramp": t2a_ramp,
        "test2a_post": t2a_post,
        "test2a_diff": t2a_diff,
        "test2b_speed_base": spd_base,
        "test2b_speed_med": spd_med,
        "test2b_speed_attenuation_pct": att_spd,
        "test2b_pause_base": pau_base,
        "test2b_pause_med": pau_med,
        "test2b_pause_attenuation_pct": att_pau,
        "_lodo_2a_diff": lodo_fe(z2a, "log_ramp_minus_post", x2a, f"z_{range_col}"),
        "_lodo_2b_spd_med": lodo_fe(zspd, "vertical_speed", x_spd_m, d_spd),
    }


def compute_verdicts(vz_pr: dict, t2: dict, range_col: str = "log_twtt") -> tuple[str, str, str]:
    if vz_pr["p_dive"] <= 0.05 and vz_pr["ci95"][1] < 0.0 and vz_pr["mean"] < 0.0:
        vw = "WITHIN_BUZZ_BRAKING_TRANSFERRED"
    elif vz_pr["p_dive"] <= 0.05 and vz_pr["ci95"][0] > 0.0 and vz_pr["mean"] > 0.0:
        vw = "WITHIN_BUZZ_ACCEL"
    else:
        vw = "WITHIN_BUZZ_FLAT_OR_UNDERPOWERED"

    zkey = f"z_{range_col}"
    br = t2["test2a_ramp"]["coefs"][zkey]
    bp = t2["test2a_post"]["coefs"][zkey]
    bd = t2["test2a_diff"]["coefs"][zkey]
    if br["est"] > 0.0 and br["boot_p"] < 0.05 and bd["est"] > 0.0 and bd["boot_p"] < 0.05:
        vr = "RANGE_EXTENDS_RAMP"
    elif bp["est"] > 0.0 and bp["boot_p"] < 0.05:
        vr = "RANGE_EXTENDS_BOTH_OR_POST"
    else:
        vr = "NO_HANDOFF_RANGE_EFFECT"

    sb = t2["test2b_speed_base"]["diff"]
    sm = t2["test2b_speed_med"]["diff"]
    att = t2["test2b_speed_attenuation_pct"]
    if sb["est"] >= 0.0 or sb["boot_p"] >= 0.05:
        vm = "SUBSET_UNDERPOWERED_FOR_MEDIATION"
    elif sm["boot_p"] >= 0.05 or (att is not None and att >= 25.0):
        vm = "HANDOFF_EXPLAINS_SPEED"
    else:
        vm = "SPEED_INDEPENDENT_OF_HANDOFF"
    return vw, vr, vm


def run_all(sw_dir: Path) -> dict:
    files = {
        "sw17_196a_buzz.mat": SHA_BUZZ,
        "sw17_196a_data.mat": SHA_DATA,
        "sw17_196a_dive.mat": SHA_DIVE,
        "sw17_196a_echo.mat": SHA_ECHO,
    }
    for fn, expected in files.items():
        if sha256_file(sw_dir / fn) != expected:
            raise ValueError(f"SHA-256 mismatch for {fn}")

    bz = scipy.io.loadmat(str(sw_dir / "sw17_196a_buzz.mat"), simplify_cells=True)["buzz"]
    wh = scipy.io.loadmat(str(sw_dir / "sw17_196a_data.mat"), simplify_cells=True)["whale"]
    dv = scipy.io.loadmat(str(sw_dir / "sw17_196a_dive.mat"), simplify_cells=True)["diving"]
    ec = scipy.io.loadmat(str(sw_dir / "sw17_196a_echo.mat"), simplify_cells=True)["echo"]

    rng = np.random.default_rng(SEED)
    rows, stats = extract_rows(bz, dv, wh, ec, frac=0.75, step=10)

    part1 = {c: summarize_paired_by_dive(rows, c, rng) for c in ("vz_pr", "vz_tp", "dp_pr", "dp_tp")}
    t2 = run_test2_block(rows, "log_twtt", rng)
    lodo_2a = t2.pop("_lodo_2a_diff")
    lodo_2b = t2.pop("_lodo_2b_spd_med")
    vw, vr, vm = compute_verdicts(part1["vz_pr"], t2, "log_twtt")

    # G1: buzz.handoff_near_30s_dist > 0
    g1 = run_test2_block(rows, "log_h30", rng)
    g1.pop("_lodo_2a_diff")
    g1.pop("_lodo_2b_spd_med")

    # G2: has_pre30 (binary on 24 echo-scored dives) & bottom_dist > 0 mediation
    sub_ec_spd = filter_multi_dive([r for r in rows if r["echo_scored_dive"]])
    zec_spd = zscore_copy(sub_ec_spd, ["log_ramp", "log_post_ramp", "depth", "log_pause"])
    d_spd = ("z_log_post_ramp", "z_log_ramp")
    g2_has_pre30_spd = fe_ols_cluster_boot(
        zec_spd, "vertical_speed", ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause", "has_pre30"], rng, d_spd
    )
    sub_ec_pau = filter_multi_dive([r for r in rows if r["echo_scored_dive"] and r["log_plat"] is not None and r["log_term"] is not None])
    zec_pau = zscore_copy(sub_ec_pau, ["log_ramp", "log_plat", "log_term", "depth"])
    g2_has_pre30_pau = fe_ols_cluster_boot(
        zec_pau, "log_pause", ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth", "has_pre30"], rng, ("z_log_term", "z_log_plat")
    )
    sub_bot_spd = filter_multi_dive([r for r in rows if r["log_bot_dist"] is not None])
    zbot_spd = zscore_copy(sub_bot_spd, ["log_ramp", "log_post_ramp", "depth", "log_pause", "log_bot_dist"])
    g2_bot_spd_base = fe_ols_cluster_boot(
        zbot_spd, "vertical_speed", ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause"], rng, d_spd
    )
    g2_bot_spd_med = fe_ols_cluster_boot(
        zbot_spd, "vertical_speed", ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause", "z_log_bot_dist"], rng, d_spd
    )
    sub_bot_pau = filter_multi_dive([r for r in rows if r["log_bot_dist"] is not None and r["log_plat"] is not None and r["log_term"] is not None])
    zbot_pau = zscore_copy(sub_bot_pau, ["log_ramp", "log_plat", "log_term", "depth", "log_bot_dist"])
    g2_bot_pau_base = fe_ols_cluster_boot(
        zbot_pau, "log_pause", ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth"], rng, ("z_log_term", "z_log_plat")
    )
    g2_bot_pau_med = fe_ols_cluster_boot(
        zbot_pau, "log_pause", ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth", "z_log_bot_dist"], rng, ("z_log_term", "z_log_plat")
    )
    g2 = {
        "has_pre30_speed": g2_has_pre30_spd,
        "has_pre30_pause": g2_has_pre30_pau,
        "bot_speed_base": g2_bot_spd_base,
        "bot_speed_med": g2_bot_spd_med,
        "bot_pause_base": g2_bot_pau_base,
        "bot_pause_med": g2_bot_pau_med,
    }

    # G3: pre_v check (pre-buzz vertical speed)
    sub_pre = filter_multi_dive([r for r in rows if r["log_twtt"] is not None and r["pre_v"] is not None])
    zpre = zscore_copy(sub_pre, ["log_twtt", "depth", "log_ramp", "log_post_ramp"])
    g3 = {
        "pre_v_on_twtt": fe_ols_cluster_boot(zpre, "pre_v", ["z_log_twtt", "z_depth"], rng),
        "pre_v_phases_base": fe_ols_cluster_boot(zpre, "pre_v", ["z_log_ramp", "z_log_post_ramp", "z_depth"], rng, d_spd),
        "pre_v_phases_med": fe_ols_cluster_boot(zpre, "pre_v", ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_twtt"], rng, d_spd),
    }

    # G4: step, cutoff, and LODO sensitivity
    rows_s1, _ = extract_rows(bz, dv, wh, ec, frac=0.75, step=1)
    rows_s25, _ = extract_rows(bz, dv, wh, ec, frac=0.75, step=25)
    rows_065, _ = extract_rows(bz, dv, wh, ec, frac=0.65, step=10)
    rows_085, _ = extract_rows(bz, dv, wh, ec, frac=0.85, step=10)
    g4 = {
        "step_1_vz_pr": summarize_paired_by_dive(rows_s1, "vz_pr", rng),
        "step_25_vz_pr": summarize_paired_by_dive(rows_s25, "vz_pr", rng),
        "frac_065_vz_pr": summarize_paired_by_dive(rows_065, "vz_pr", rng),
        "frac_085_vz_pr": summarize_paired_by_dive(rows_085, "vz_pr", rng),
        "lodo_part1_vz_pr": part1["vz_pr"]["lodo_range"],
        "lodo_test2a_diff": lodo_2a,
        "lodo_test2b_speed_med_diff": lodo_2b,
    }

    return {
        "verdict_within_buzz": vw,
        "verdict_handoff_range": vr,
        "verdict_mediation": vm,
        "checksums": files,
        "stats": stats,
        "part1_within_buzz": part1,
        "part2_handoff": t2,
        "g1_h30_pos": g1,
        "g2_context": g2,
        "g3_pre_v": g3,
        "g4_sensitivity": g4,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sw-dir", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    res = run_all(args.sw_dir)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    p1 = res["part1_within_buzz"]
    t2 = res["part2_handoff"]
    print(f"VERDICTS: {res['verdict_within_buzz']} | {res['verdict_handoff_range']} | {res['verdict_mediation']}")
    for k in ("vz_pr", "vz_tp", "dp_pr", "dp_tp"):
        v = p1[k]
        print(f"Part1 {k} ({v['n_buzzes']}b/{v['n_dives']}d): mean={v['mean']:+.4f} [{v['ci95'][0]:+.4f}, {v['ci95'][1]:+.4f}] pos={v['pos']}/{v['n_dives']} p_dive={v['p_dive']:.4f}")
    for nm, key in (("2A ramp", "test2a_ramp"), ("2A post", "test2a_post"), ("2A diff", "test2a_diff")):
        c = t2[key]["coefs"]["z_log_twtt"]
        print(f"{nm} ({t2[key]['n_obs']}b/{t2[key]['n_dives']}d): z_log_twtt={c['est']:+.4f} [{c['ci95'][0]:+.4f}, {c['ci95'][1]:+.4f}] p={c['boot_p']:.4f}")
    sb, sm = t2["test2b_speed_base"]["diff"], t2["test2b_speed_med"]["diff"]
    print(f"2B speed base={sb['est']:+.4f} (p={sb['boot_p']:.4f}) -> med={sm['est']:+.4f} (p={sm['boot_p']:.4f}) att={t2['test2b_speed_attenuation_pct']:.1f}%")
    pb, pm = t2["test2b_pause_base"]["diff"], t2["test2b_pause_med"]["diff"]
    print(f"2B pause base={pb['est']:+.4f} (p={pb['boot_p']:.4f}) -> med={pm['est']:+.4f} (p={pm['boot_p']:.4f}) att={t2['test2b_pause_attenuation_pct']:.1f}%")


if __name__ == "__main__":
    main()
