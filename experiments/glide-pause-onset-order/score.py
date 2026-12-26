#!/usr/bin/env python3
"""Test whether fluke-stroke slowing (compass-free ODBA, dpitch_rms, raw
|diff(pitch)|) leads or follows transit click-pause onset (>5.00 s) and
recovers before or after click resumption, using strictly zero-filter-leakage
windows across t = 0.

Implements experiments/glide-pause-onset-order/plan.md verbatim.
Strictly compass-free (Aw, pitch, and p only).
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
import scipy.io as sio

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SHA_SW17_DATA = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
SHA_SW17_DIVE = "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"
EXCLUDED = {"sw16_134a", "sw15_078b"}
SEED = 20261226


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ma_edge(x: np.ndarray, width: int) -> np.ndarray:
    """Centered odd-length boxcar moving average with edge-clamped padding.

    Uses direct window summation (np.convolve) rather than cumsum so large
    steps elsewhere in the record never introduce floating-point cancellation.
    """
    if width < 1 or width % 2 == 0:
        raise ValueError(f"width must be positive odd integer, got {width}")
    kernel = np.full(width, 1.0 / float(width), dtype=np.float64)
    if x.ndim == 1:
        half = width // 2
        pad = np.pad(x.astype(np.float64, copy=False), (half, half), mode="edge")
        return np.convolve(pad, kernel, mode="valid")
    return np.column_stack([ma_edge(x[:, j], width) for j in range(x.shape[1])])


def ma2_width(fs: float) -> int:
    """Odd window width with strictly 1.0 s half-width (21 at 10 Hz, 51 at 25 Hz)."""
    half = int(round(1.0 * fs))
    return 2 * half + 1


def compute_signals(
    pitch: np.ndarray,
    fs: float,
    aw: np.ndarray | None = None,
) -> dict[str, np.ndarray]:
    """Compute strictly zero-leakage (half_W = 1.0 s) compass-free stroking signals."""
    w = ma2_width(fs)
    p64 = np.asarray(pitch, dtype=np.float64).ravel()
    dpitch = p64 - ma_edge(p64, w)
    dpitch_raw = np.abs(np.diff(p64, prepend=p64[0])) * float(fs)
    out = {"dpitch": dpitch, "dpitch_raw": dpitch_raw}
    if aw is not None:
        a64 = np.asarray(aw, dtype=np.float64)
        out["odba"] = np.sum(np.abs(a64 - ma_edge(a64, w)), axis=1)
    return out


def window_stat(
    sig: np.ndarray,
    a: float,
    b: float,
    fs: float,
    offset: float = 0.0,
    mode: str = "mean",
) -> float | None:
    """Return positive finite mean or RMS of sig on [a, b] mapped to sample indices."""
    i0 = max(0, int(math.ceil((a - offset) * fs)))
    i1 = min(len(sig) - 1, int(math.floor((b - offset) * fs)))
    if i1 < i0:
        return None
    seg = sig[i0 : i1 + 1]
    if seg.size == 0 or not np.all(np.isfinite(seg)):
        return None
    val = math.sqrt(float(np.mean(seg * seg))) if mode == "rms" else float(np.mean(seg))
    if not math.isfinite(val) or val <= 0.0:
        return None
    return val


def event_ratios(
    sig: np.ndarray,
    t0: float,
    kind: str,
    fs: float,
    offset: float = 0.0,
    mode: str = "mean",
) -> tuple[float, float, float] | None:
    """Compute zero-leakage log ratios for one onset or resume event.

    For kind == 'onset' (t0 = last click t_k):
      B = [t0 - 15.0, t0 - 6.0], P = [t0 - 5.0, t0 - 1.2], I = [t0 + 1.2, t0 + 5.0]
      returns (pre_drop, in_drop, onset_step)

    For kind == 'resume' (t0 = first resumed click t_{k+1}):
      PR = [t0 - 5.0, t0 - 1.2], PO = [t0 + 1.2, t0 + 5.0], RB = [t0 + 6.0, t0 + 15.0]
      returns (pre_resume, post_resume, resume_step)
    """
    if kind == "onset":
        s_b = window_stat(sig, t0 - 15.0, t0 - 6.0, fs, offset=offset, mode=mode)
        s_p = window_stat(sig, t0 - 5.0, t0 - 1.2, fs, offset=offset, mode=mode)
        s_i = window_stat(sig, t0 + 1.2, t0 + 5.0, fs, offset=offset, mode=mode)
        if s_b is None or s_p is None or s_i is None:
            return None
        pre = math.log(s_p / s_b)
        inn = math.log(s_i / s_b)
        return pre, inn, inn - pre
    if kind == "resume":
        s_pr = window_stat(sig, t0 - 5.0, t0 - 1.2, fs, offset=offset, mode=mode)
        s_po = window_stat(sig, t0 + 1.2, t0 + 5.0, fs, offset=offset, mode=mode)
        s_rb = window_stat(sig, t0 + 6.0, t0 + 15.0, fs, offset=offset, mode=mode)
        if s_pr is None or s_po is None or s_rb is None:
            return None
        pre = math.log(s_pr / s_rb)
        post = math.log(s_po / s_rb)
        return pre, post, post - pre
    raise ValueError(f"Unknown event kind: {kind}")


def event_profile_1s(
    sig: np.ndarray,
    t0: float,
    kind: str,
    fs: float,
    offset: float = 0.0,
    mode: str = "mean",
) -> list[float] | None:
    """Compute descriptive 20 x 1 s log-ratio bins relative to active baseline."""
    if kind == "onset":
        s_ref = window_stat(sig, t0 - 15.0, t0 - 6.0, fs, offset=offset, mode=mode)
        edges = list(range(-15, 5))
    else:
        s_ref = window_stat(sig, t0 + 6.0, t0 + 15.0, fs, offset=offset, mode=mode)
        edges = list(range(-5, 15))
    if s_ref is None:
        return None
    out: list[float] = []
    for k in edges:
        sv = window_stat(sig, t0 + k, t0 + k + 1.0, fs, offset=offset, mode=mode)
        if sv is None:
            return None
        out.append(math.log(sv / s_ref))
    return out


def find_leg_events(
    tl: np.ndarray,
    zl: np.ndarray,
    hi_z: float,
    gap_thr: float = 5.00,
    pre_win: float = 15.0,
    active_thr: float = 2.50,
    exclude_intervals: list[tuple[float, float]] | None = None,
    t_min_bound: float | None = None,
    t_max_bound: float | None = None,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """Return (onset_pauses, resume_pauses) as lists of (t_k, t_{k+1}) on one leg."""
    ml = np.isfinite(zl) & (zl <= hi_z)
    if int(np.sum(ml)) < 20:
        return [], []
    dt = np.diff(tl)
    v = ml[:-1] & ml[1:]
    if float(np.sum(dt[v])) < 60.0:
        return [], []
    t0_leg, t1_leg = float(tl[0]), float(tl[-1])
    onsets: list[tuple[float, float]] = []
    resumes: list[tuple[float, float]] = []
    for k in np.flatnonzero(v & (dt > gap_thr)):
        tk, tk1 = float(tl[k]), float(tl[k + 1])
        if exclude_intervals and any(b + 1.0 >= tk and a - 1.0 <= tk1 for a, b in exclude_intervals):
            continue
        # Onset: pre_win s before tk contiguous active clicking inside transit leg
        if tk - pre_win >= t0_leg:
            if (t_min_bound is None or tk - pre_win >= t_min_bound) and (
                t_max_bound is None or tk + 5.0 <= t_max_bound
            ):
                j0 = int(np.searchsorted(tl, tk - pre_win, side="right")) - 1
                if j0 >= 0 and all(dt[j] <= active_thr and ml[j] and ml[j + 1] for j in range(j0, k)):
                    onsets.append((tk, tk1))
        # Resume: pre_win s after tk1 contiguous active clicking inside transit leg
        if tk1 + pre_win <= t1_leg:
            if (t_min_bound is None or tk1 - 5.0 >= t_min_bound) and (
                t_max_bound is None or tk1 + pre_win <= t_max_bound
            ):
                j1 = int(np.searchsorted(tl, tk1 + pre_win, side="left"))
                if j1 < len(tl) and all(
                    dt[j] <= active_thr and ml[j] and ml[j + 1] for j in range(k + 1, j1)
                ):
                    resumes.append((tk, tk1))
    return onsets, resumes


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


def summarize_vec(vals: list[float], rng: np.random.Generator) -> dict:
    a = np.asarray([x for x in vals if math.isfinite(x)], dtype=np.float64)
    return {
        "n": int(len(a)),
        "mean": float(np.mean(a)) if len(a) else math.nan,
        "neg": int(np.sum(a < 0.0)),
        "pos": int(np.sum(a > 0.0)),
        "p": sign_flip_p(a, rng),
        "ci95": boot_ci(a, rng),
    }


def load_clall_subset(path: Path, tag_set: set[str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw_t: dict[str, list[float]] = defaultdict(list)
    raw_z: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            ps = line.split()
            if len(ps) < 4:
                continue
            tg = ps[2].strip('"')
            if tg not in tag_set or ps[1] == "NA" or ps[3] == "NA":
                continue
            try:
                tv, zv = float(ps[1]), float(ps[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw_t[tg].append(tv)
                raw_z[tg].append(zv)
    out = {}
    for tg in sorted(raw_t):
        t = np.asarray(raw_t[tg], dtype=np.float64)
        z = np.asarray(raw_z[tg], dtype=np.float64)
        order = np.argsort(t, kind="mergesort")
        out[tg] = (t[order], z[order])
    return out


def load_s19a_codas(path: Path) -> dict[str, list[tuple[float, float]]]:
    if sha256_file(path) != SHA_S19A:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    out: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            tn = (row.get("Tag") or "").strip().lower()
            dt_str = (row.get("Date") or "").strip()
            ts = row.get("TsTo") or ""
            dur = row.get("Duration") or "0"
            if not (tn and dt_str and ts):
                continue
            try:
                yr = dt_str.split("-")[-1][-2:]
                key = f"{tn[:2]}{yr}_{tn[2:]}"
                t0 = float(ts)
                d = float(dur) if dur else 0.0
                if math.isfinite(t0) and math.isfinite(d):
                    out[key].append((t0, t0 + d))
            except ValueError:
                continue
    return dict(out)


def load_s06(s06_dir: Path, keep_tags: set[str]) -> dict[str, dict]:
    out = {}
    for p in sorted(s06_dir.glob("*.mat")):
        tg = p.name.split("prh")[0]
        if tg in EXCLUDED or tg not in keep_tags:
            continue
        m = sio.loadmat(p, simplify_cells=True)
        fs = float(np.asarray(m["fs"]).flat[0])
        aw = np.asarray(m["Aw"], dtype=np.float64)
        pitch = np.asarray(m["pitch"], dtype=np.float64).ravel()
        sigs = compute_signals(pitch=pitch, fs=fs, aw=aw)
        out[tg] = {"fs": fs, **sigs}
    return out


def eval_s06(
    clall: dict[str, tuple[np.ndarray, np.ndarray]],
    s06_data: dict[str, dict],
    codas_by_tag: dict[str, list[tuple[float, float]]] | None = None,
    kind: str = "onset",
    leg_mode: str = "pooled",
    gap_thr: float = 5.00,
    coda_free: bool = False,
    seed: int = SEED,
    include_profiles: bool = False,
) -> dict:
    per_tag: dict[str, dict] = {}
    n_events = 0
    n_coda_excl = 0

    for tg in sorted(s06_data):
        if tg in EXCLUDED or tg not in clall:
            continue
        t, z = clall[tg]
        d = s06_data[tg]
        fs = d["fs"]
        codas = (codas_by_tag or {}).get(tg, []) if coda_free else []
        splits = np.where(np.diff(t) > 600.0)[0] + 1
        starts = np.r_[0, splits]
        ends = np.r_[splits, len(t)]

        vals = []
        profs_od = []
        profs_dp = []
        profs_dr = []
        for s, e in zip(starts, ends):
            td, zd = t[int(s) : int(e)], z[int(s) : int(e)]
            mz = float(np.max(zd))
            if mz < 200.0:
                continue
            im = int(np.argmax(zd))
            hi_z = 0.75 * mz
            for li, (tl, zl) in enumerate([(td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])]):
                if (leg_mode == "asc" and li == 0) or (leg_mode == "desc" and li == 1):
                    continue
                on_ev, re_ev = find_leg_events(tl, zl, hi_z, gap_thr=gap_thr)
                ev_list = on_ev if kind == "onset" else re_ev
                for tk, tk1 in ev_list:
                    if coda_free and any(c1 + 1.0 >= tk and c0 - 1.0 <= tk1 for c0, c1 in codas):
                        n_coda_excl += 1
                        continue
                    t0 = tk if kind == "onset" else tk1
                    r_od = event_ratios(d["odba"], t0, kind, fs, mode="mean")
                    r_dp = event_ratios(d["dpitch"], t0, kind, fs, mode="rms")
                    r_dr = event_ratios(d["dpitch_raw"], t0, kind, fs, mode="mean")
                    if r_od is None or r_dp is None or r_dr is None:
                        continue
                    vals.append((*r_od, *r_dp, *r_dr))
                    n_events += 1
                    if include_profiles:
                        po = event_profile_1s(d["odba"], t0, kind, fs, mode="mean")
                        pd_ = event_profile_1s(d["dpitch"], t0, kind, fs, mode="rms")
                        pr = event_profile_1s(d["dpitch_raw"], t0, kind, fs, mode="mean")
                        if po is not None and pd_ is not None and pr is not None:
                            profs_od.append(po)
                            profs_dp.append(pd_)
                            profs_dr.append(pr)

        if vals:
            arr = np.asarray(vals, dtype=np.float64)
            entry = {
                "n_events": len(vals),
                "odba_pre": float(np.mean(arr[:, 0])),
                "odba_post": float(np.mean(arr[:, 1])),
                "odba_step": float(np.mean(arr[:, 2])),
                "dpitch_pre": float(np.mean(arr[:, 3])),
                "dpitch_post": float(np.mean(arr[:, 4])),
                "dpitch_step": float(np.mean(arr[:, 5])),
                "raw_pre": float(np.mean(arr[:, 6])),
                "raw_post": float(np.mean(arr[:, 7])),
                "raw_step": float(np.mean(arr[:, 8])),
            }
            if include_profiles and profs_od:
                entry["prof_odba"] = np.mean(np.asarray(profs_od, dtype=np.float64), axis=0).tolist()
                entry["prof_dpitch"] = np.mean(np.asarray(profs_dp, dtype=np.float64), axis=0).tolist()
                entry["prof_raw"] = np.mean(np.asarray(profs_dr, dtype=np.float64), axis=0).tolist()
            per_tag[tg] = entry

    tags = sorted(per_tag)
    rng = np.random.default_rng(seed)
    by_date: dict[str, list[dict]] = defaultdict(list)
    for tg in tags:
        by_date[tg[:8]].append(per_tag[tg])
    dates = sorted(by_date)

    res: dict = {
        "kind": kind,
        "leg_mode": leg_mode,
        "gap_thr": gap_thr,
        "coda_free": coda_free,
        "n_tags": len(tags),
        "n_dates": len(dates),
        "n_events": n_events,
        "n_coda_excl": n_coda_excl,
    }
    for key in [
        "odba_pre",
        "odba_post",
        "odba_step",
        "dpitch_pre",
        "dpitch_post",
        "dpitch_step",
        "raw_pre",
        "raw_post",
        "raw_step",
    ]:
        res[key] = summarize_vec([per_tag[t][key] for t in tags], rng)
        res[f"date_{key}"] = summarize_vec(
            [float(np.mean([x[key] for x in by_date[dt]])) for dt in dates], rng
        )
    if kind == "onset":
        for sig_name in ("odba", "dpitch", "raw"):
            denom = res[f"{sig_name}_post"]["mean"]
            num = res[f"{sig_name}_pre"]["mean"]
            res[f"{sig_name}_pre_frac"] = float(num / denom) if denom != 0.0 and math.isfinite(denom) else math.nan
    if include_profiles:
        for pk in ("prof_odba", "prof_dpitch", "prof_raw"):
            rows = [per_tag[t][pk] for t in tags if pk in per_tag[t]]
            res[pk] = np.mean(np.asarray(rows, dtype=np.float64), axis=0).tolist() if rows else []
    res["per_tag"] = {
        t: {k: v for k, v in per_tag[t].items() if not k.startswith("prof_")} for t in tags
    }
    return res


def eval_sw17(
    sw17_dir: Path,
    kind: str = "onset",
    leg_mode: str = "pooled",
    gap_thr: float = 5.00,
    seed: int = SEED,
) -> dict:
    p_data = sw17_dir / "sw17_196a_data.mat"
    p_dive = sw17_dir / "sw17_196a_dive.mat"
    if sha256_file(p_data) != SHA_SW17_DATA:
        raise ValueError("SHA-256 mismatch for sw17_196a_data.mat")
    if sha256_file(p_dive) != SHA_SW17_DIVE:
        raise ValueError("SHA-256 mismatch for sw17_196a_dive.mat")
    wh = sio.loadmat(p_data, simplify_cells=True)["whale"]
    dv = sio.loadmat(p_dive, simplify_cells=True)["diving"]
    all_vals = []
    by_dive: dict[int, list[tuple[float, ...]]] = defaultdict(list)

    for di, (w, d) in enumerate(zip(wh, dv)):
        t = np.asarray(w["CLreg"], dtype=np.float64).ravel()
        z = np.asarray(w["CLreg_depth"], dtype=np.float64).ravel()
        bs = np.asarray(w["buzz_start"], dtype=np.float64).ravel()
        be = np.asarray(w["buzz_end"], dtype=np.float64).ravel()
        bz = [(float(a), float(b)) for a, b in zip(bs, be) if math.isfinite(a) and math.isfinite(b)]
        pitch = np.asarray(d["pitch_data"], dtype=np.float64).ravel()
        fs = float(np.asarray(d["depth_fs"]).flat[0])
        ds = float(np.asarray(d["dive_start"]).flat[0])
        de = ds + (len(pitch) - 1) / fs
        if len(t) < 2 or not np.any(np.isfinite(z)) or float(np.nanmax(z)) < 200.0:
            continue
        if not np.all(np.isfinite(pitch)):
            continue
        sigs = compute_signals(pitch=pitch, fs=fs, aw=None)
        im = int(np.nanargmax(z))
        hi_z = 0.75 * float(np.nanmax(z))
        for li, (tl, zl) in enumerate([(t[: im + 1], z[: im + 1]), (t[im:], z[im:])]):
            if (leg_mode == "asc" and li == 0) or (leg_mode == "desc" and li == 1):
                continue
            on_ev, re_ev = find_leg_events(
                tl, zl, hi_z, gap_thr=gap_thr, exclude_intervals=bz, t_min_bound=ds, t_max_bound=de
            )
            ev_list = on_ev if kind == "onset" else re_ev
            for tk, tk1 in ev_list:
                t0 = tk if kind == "onset" else tk1
                r_dp = event_ratios(sigs["dpitch"], t0, kind, fs, offset=ds, mode="rms")
                r_dr = event_ratios(sigs["dpitch_raw"], t0, kind, fs, offset=ds, mode="mean")
                if r_dp is None or r_dr is None:
                    continue
                row = (*r_dp, *r_dr)
                all_vals.append(row)
                by_dive[di].append(row)

    rng = np.random.default_rng(seed)
    arr_ev = np.asarray(all_vals, dtype=np.float64) if all_vals else np.empty((0, 6))
    dive_keys = sorted(by_dive)
    arr_dv = (
        np.asarray([np.mean(by_dive[k], axis=0) for k in dive_keys], dtype=np.float64)
        if dive_keys
        else np.empty((0, 6))
    )
    cols = ["dpitch_pre", "dpitch_post", "dpitch_step", "raw_pre", "raw_post", "raw_step"]
    res: dict = {
        "kind": kind,
        "leg_mode": leg_mode,
        "n_events": len(all_vals),
        "n_dives": len(dive_keys),
    }
    for ci, cname in enumerate(cols):
        res[f"ev_{cname}"] = summarize_vec(arr_ev[:, ci].tolist() if len(arr_ev) else [], rng)
        res[f"dive_{cname}"] = summarize_vec(arr_dv[:, ci].tolist() if len(arr_dv) else [], rng)
    if kind == "onset":
        for sig_name in ("dpitch", "raw"):
            denom = res[f"dive_{sig_name}_post"]["mean"]
            num = res[f"dive_{sig_name}_pre"]["mean"]
            res[f"dive_{sig_name}_pre_frac"] = (
                float(num / denom) if denom != 0.0 and math.isfinite(denom) else math.nan
            )
    return res


def classify(primary: dict, g2: dict, g3: dict) -> str:
    """Apply exact frozen decision rules from plan.md."""
    op = primary["odba_pre"]
    oi = primary["odba_post"]
    os_ = primary["odba_step"]
    dp = primary["dpitch_pre"]
    di = primary["dpitch_post"]
    ds_ = primary["dpitch_step"]

    stroke_leads = (
        op["mean"] <= -0.10
        and op["p"] <= 0.01
        and dp["mean"] <= -0.10
        and dp["p"] <= 0.01
        and primary["odba_pre_frac"] >= 0.50
        and primary["dpitch_pre_frac"] >= 0.50
        and oi["mean"] <= -0.15
        and di["mean"] <= -0.15
        and g2["odba_pre"]["mean"] < 0.0
        and g2["odba_pre"]["p"] <= 0.05
        and g2["dpitch_pre"]["mean"] < 0.0
        and g2["dpitch_pre"]["p"] <= 0.05
        and g3["odba_pre"]["mean"] < 0.0
        and g3["odba_pre"]["p"] <= 0.05
        and g3["dpitch_pre"]["mean"] < 0.0
        and g3["dpitch_pre"]["p"] <= 0.05
        and primary["raw_pre"]["mean"] < 0.0
        and primary["raw_pre"]["p"] <= 0.05
    )
    if stroke_leads:
        return "STROKE_LEADS_PAUSE"

    pause_leads = (
        oi["mean"] <= -0.15
        and oi["p"] <= 0.01
        and di["mean"] <= -0.15
        and di["p"] <= 0.01
        and (abs(op["mean"]) < 0.05 or op["p"] > 0.05)
        and (abs(dp["mean"]) < 0.05 or dp["p"] > 0.05)
        and os_["mean"] <= -0.10
        and os_["p"] <= 0.01
        and ds_["mean"] <= -0.10
        and ds_["p"] <= 0.01
    )
    if pause_leads:
        return "PAUSE_LEADS_STROKE"

    if oi["mean"] <= -0.15 and oi["p"] <= 0.01 and di["mean"] <= -0.15 and di["p"] <= 0.01:
        return "GRADUAL_OR_MIXED"

    return "INCONCLUSIVE"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", type=Path, required=True)
    ap.add_argument("--s06-dir", type=Path, required=True)
    ap.add_argument("--s19a", type=Path, required=True)
    ap.add_argument("--sw17-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    s06_tags = {p.name.split("prh")[0] for p in args.s06_dir.glob("*.mat")} - EXCLUDED
    clall = load_clall_subset(args.clall, s06_tags)
    s06_data = load_s06(args.s06_dir, set(clall))
    codas = load_s19a_codas(args.s19a)

    onset_primary = eval_s06(clall, s06_data, kind="onset", leg_mode="pooled", gap_thr=5.00, include_profiles=True)
    resume_mirror = eval_s06(clall, s06_data, kind="resume", leg_mode="pooled", gap_thr=5.00, include_profiles=True)
    g1_onset_asc = eval_s06(clall, s06_data, kind="onset", leg_mode="asc", gap_thr=5.00)
    g1_onset_desc = eval_s06(clall, s06_data, kind="onset", leg_mode="desc", gap_thr=5.00)
    g1_resume_asc = eval_s06(clall, s06_data, kind="resume", leg_mode="asc", gap_thr=5.00)
    g1_resume_desc = eval_s06(clall, s06_data, kind="resume", leg_mode="desc", gap_thr=5.00)
    g2_coda_free_on = eval_s06(clall, s06_data, codas_by_tag=codas, kind="onset", leg_mode="pooled", gap_thr=5.00, coda_free=True)
    g2_coda_free_re = eval_s06(clall, s06_data, codas_by_tag=codas, kind="resume", leg_mode="pooled", gap_thr=5.00, coda_free=True)
    g3_long_on = eval_s06(clall, s06_data, kind="onset", leg_mode="pooled", gap_thr=8.00)
    g3_long_re = eval_s06(clall, s06_data, kind="resume", leg_mode="pooled", gap_thr=8.00)

    g5_on_pool = eval_sw17(args.sw17_dir, kind="onset", leg_mode="pooled")
    g5_on_asc = eval_sw17(args.sw17_dir, kind="onset", leg_mode="asc")
    g5_on_desc = eval_sw17(args.sw17_dir, kind="onset", leg_mode="desc")
    g5_re_pool = eval_sw17(args.sw17_dir, kind="resume", leg_mode="pooled")
    g5_re_asc = eval_sw17(args.sw17_dir, kind="resume", leg_mode="asc")
    g5_re_desc = eval_sw17(args.sw17_dir, kind="resume", leg_mode="desc")

    verdict = classify(onset_primary, g2_coda_free_on, g3_long_on)

    payload = {
        "verdict": verdict,
        "onset_primary": onset_primary,
        "resume_mirror": resume_mirror,
        "g1_onset_asc": g1_onset_asc,
        "g1_onset_desc": g1_onset_desc,
        "g1_resume_asc": g1_resume_asc,
        "g1_resume_desc": g1_resume_desc,
        "g2_coda_free_on": g2_coda_free_on,
        "g2_coda_free_re": g2_coda_free_re,
        "g3_long_on": g3_long_on,
        "g3_long_re": g3_long_re,
        "g5_sw17_on_pooled": g5_on_pool,
        "g5_sw17_on_asc": g5_on_asc,
        "g5_sw17_on_desc": g5_on_desc,
        "g5_sw17_re_pooled": g5_re_pool,
        "g5_sw17_re_asc": g5_re_asc,
        "g5_sw17_re_desc": g5_re_desc,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    for label, d in [
        ("ONSET  PRIMARY", onset_primary),
        ("ONSET  G1 ASC ", g1_onset_asc),
        ("ONSET  G1 DESC", g1_onset_desc),
        ("ONSET  G2 NOCD", g2_coda_free_on),
        ("ONSET  G3 >8s ", g3_long_on),
    ]:
        print(
            f"{label}: n={d['n_events']:3d} ({d['n_tags']}t/{d['n_dates']}d) | "
            f"odba pre={d['odba_pre']['mean']:+.4f} (p={d['odba_pre']['p']:.4f}) "
            f"in={d['odba_post']['mean']:+.4f} step={d['odba_step']['mean']:+.4f} "
            f"frac={d['odba_pre_frac']:.3f} | "
            f"dp pre={d['dpitch_pre']['mean']:+.4f} (p={d['dpitch_pre']['p']:.4f}) "
            f"in={d['dpitch_post']['mean']:+.4f} step={d['dpitch_step']['mean']:+.4f} "
            f"frac={d['dpitch_pre_frac']:.3f} | "
            f"raw pre={d['raw_pre']['mean']:+.4f} (p={d['raw_pre']['p']:.4f}) "
            f"in={d['raw_post']['mean']:+.4f} step={d['raw_step']['mean']:+.4f} "
            f"frac={d['raw_pre_frac']:.3f}"
        )
    for label, d in [
        ("RESUME MIRROR ", resume_mirror),
        ("RESUME G1 ASC ", g1_resume_asc),
        ("RESUME G1 DESC", g1_resume_desc),
        ("RESUME G2 NOCD", g2_coda_free_re),
        ("RESUME G3 >8s ", g3_long_re),
    ]:
        print(
            f"{label}: n={d['n_events']:3d} ({d['n_tags']}t/{d['n_dates']}d) | "
            f"odba pre={d['odba_pre']['mean']:+.4f} (p={d['odba_pre']['p']:.4f}) "
            f"post={d['odba_post']['mean']:+.4f} step={d['odba_step']['mean']:+.4f} | "
            f"dp pre={d['dpitch_pre']['mean']:+.4f} (p={d['dpitch_pre']['p']:.4f}) "
            f"post={d['dpitch_post']['mean']:+.4f} step={d['dpitch_step']['mean']:+.4f} | "
            f"raw pre={d['raw_pre']['mean']:+.4f} (p={d['raw_pre']['p']:.4f}) "
            f"post={d['raw_post']['mean']:+.4f} step={d['raw_step']['mean']:+.4f}"
        )
    for label, d in [
        ("AZ ON  POOLED ", g5_on_pool),
        ("AZ ON  ASC    ", g5_on_asc),
        ("AZ ON  DESC   ", g5_on_desc),
        ("AZ RE  POOLED ", g5_re_pool),
    ]:
        print(
            f"{label}: n={d['n_events']:3d} ({d['n_dives']}d) | "
            f"dp pre={d['dive_dpitch_pre']['mean']:+.4f} (p={d['dive_dpitch_pre']['p']:.4f}) "
            f"post={d['dive_dpitch_post']['mean']:+.4f} step={d['dive_dpitch_step']['mean']:+.4f} | "
            f"raw pre={d['dive_raw_pre']['mean']:+.4f} (p={d['dive_raw_pre']['p']:.4f}) "
            f"post={d['dive_raw_post']['mean']:+.4f} step={d['dive_raw_step']['mean']:+.4f}"
        )


if __name__ == "__main__":
    main()
