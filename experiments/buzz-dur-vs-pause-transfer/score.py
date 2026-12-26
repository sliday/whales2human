#!/usr/bin/env python3
"""Out-of-time (Project CETI 2024, S590Z) and out-of-ocean (Azores sw17_196a,
S744A + S-AZORES-ECHO) transfer test of the opposing buzz-duration (>5.0 s:
faster) vs. post-buzz-pause (>3.0 s: slower) swimming-speed effects discovered
in S590Z DSWP 2014-2018 (G3 of 5c73f5760).

Also checks Azores sw17_196a ascent vs. descent causal stroke phase at
non-buzz pause onset (exploratory G3 follow-up to 833997fd2).

Implements experiments/buzz-dur-vs-pause-transfer/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import cmath
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy.io as sio

SHA_CETI = "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"
SHA_SW17_DATA = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
SHA_SW17_DIVE = "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"
SEED = 20261226
RAD2DEG = 180.0 / math.pi


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pfloat(s: str | None) -> float | None:
    if s is None or s == "":
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def ma_edge(x: np.ndarray, width: int) -> np.ndarray:
    kernel = np.full(width, 1.0 / float(width), dtype=np.float64)
    half = width // 2
    pad = np.pad(x.astype(np.float64, copy=False), (half, half), mode="edge")
    return np.convolve(pad, kernel, mode="valid")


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


def load_ceti(path: Path) -> list[dict]:
    if sha256_file(path) != SHA_CETI:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    rows = []
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            bd = pfloat(r.get("buzz_duration_s"))
            pb = pfloat(r.get("post_buzz_pause_s"))
            sp = pfloat(r.get("speed_3d_mps"))
            if None in (bd, pb, sp):
                continue
            rr = pfloat(r.get("roll_speed_radps"))
            rows.append(
                {
                    "unit": r["unit_id"],
                    "buzz_dur": bd,
                    "post_pause": pb,
                    "speed3d": sp,
                    "vspeed": pfloat(r.get("vertical_speed_mps")),
                    "roll_deg": (rr * RAD2DEG) if rr is not None else None,
                    "depth": pfloat(r.get("depth_mean_m")),
                }
            )
    return rows


def unit_split(rows: list[dict], field: str, cutoff: float, metrics: tuple[str, ...], seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)
    lo_b: dict[str, list[dict]] = defaultdict(list)
    hi_b: dict[str, list[dict]] = defaultdict(list)
    n_lo = n_hi = 0
    for r in rows:
        if r[field] <= cutoff:
            lo_b[r["unit"]].append(r); n_lo += 1
        else:
            hi_b[r["unit"]].append(r); n_hi += 1
    units = sorted(set(lo_b) & set(hi_b))
    out: dict = {"field": field, "cutoff": cutoff, "n_units": len(units), "n_lo": n_lo, "n_hi": n_hi}
    for m in metrics:
        lv, hv, dv = [], [], []
        for u in units:
            xs = [r[m] for r in lo_b[u] if r[m] is not None]
            ys = [r[m] for r in hi_b[u] if r[m] is not None]
            if xs and ys:
                mx, my = float(np.mean(xs)), float(np.mean(ys))
                lv.append(mx); hv.append(my); dv.append(my - mx)
        out[f"lo_{m}"] = summarize(lv, rng)
        out[f"hi_{m}"] = summarize(hv, rng)
        out[f"d_{m}"] = summarize(dv, rng)
    return out


def unit_fe_ols(rows: list[dict]) -> dict:
    """Fit speed3d = alpha_unit + beta_b * I(buzz_dur > 5.0) + beta_p * I(post_pause > 3.0)."""
    units = sorted({r["unit"] for r in rows})
    umap = {u: i for i, u in enumerate(units)}
    n = len(rows)
    k_u = len(units)
    x_mat = np.zeros((n, k_u + 2), dtype=np.float64)
    y = np.zeros(n, dtype=np.float64)
    l_bd = np.zeros(n, dtype=np.float64)
    l_pb = np.zeros(n, dtype=np.float64)
    for i, r in enumerate(rows):
        x_mat[i, umap[r["unit"]]] = 1.0
        x_mat[i, k_u] = 1.0 if r["buzz_dur"] > 5.0 else 0.0
        x_mat[i, k_u + 1] = 1.0 if r["post_pause"] > 3.0 else 0.0
        y[i] = r["speed3d"]
        l_bd[i] = math.log(max(r["buzz_dur"], 1e-6))
        l_pb[i] = math.log(max(r["post_pause"] + 1.0, 1e-6))
    beta, *_ = np.linalg.lstsq(x_mat, y, rcond=None)
    # Also compute within-unit OLS (leave-one-unit-out not needed; per-unit if rank 3)
    per_u_b, per_u_p = [], []
    for u in units:
        ur = [r for r in rows if r["unit"] == u]
        if len(ur) < 4:
            continue
        xu = np.column_stack([
            np.ones(len(ur)),
            [1.0 if r["buzz_dur"] > 5.0 else 0.0 for r in ur],
            [1.0 if r["post_pause"] > 3.0 else 0.0 for r in ur],
        ])
        if np.linalg.matrix_rank(xu) < 3:
            continue
        yu = np.array([r["speed3d"] for r in ur], dtype=np.float64)
        bu, *_ = np.linalg.lstsq(xu, yu, rcond=None)
        per_u_b.append(float(bu[1]))
        per_u_p.append(float(bu[2]))
    rng = np.random.default_rng(SEED)
    return {
        "n_rows": n,
        "n_units": k_u,
        "beta_buzz_dur": float(beta[k_u]),
        "beta_post_pause": float(beta[k_u + 1]),
        "corr_log_dur_log1p_pause": float(np.corrcoef(l_bd, l_pb)[0, 1]),
        "per_unit_beta_buzz_dur": summarize(per_u_b, rng),
        "per_unit_beta_post_pause": summarize(per_u_p, rng),
    }


def eval_azores_buzzes(sw17_dir: Path) -> dict:
    p_data = sw17_dir / "sw17_196a_data.mat"
    p_dive = sw17_dir / "sw17_196a_dive.mat"
    if sha256_file(p_data) != SHA_SW17_DATA or sha256_file(p_dive) != SHA_SW17_DIVE:
        raise ValueError("SHA-256 mismatch for sw17_196a inputs")
    wh = sio.loadmat(p_data, simplify_cells=True)["whale"]
    dv = sio.loadmat(p_dive, simplify_cells=True)["diving"]
    events = []
    for di, (w, d) in enumerate(zip(wh, dv)):
        t = np.asarray(w["CLreg"], dtype=np.float64).ravel()
        bs = np.asarray(w["buzz_start"], dtype=np.float64).ravel()
        be = np.asarray(w["buzz_end"], dtype=np.float64).ravel()
        p = np.asarray(d["depth_data"], dtype=np.float64).ravel()
        pitch = np.asarray(d["pitch_data"], dtype=np.float64).ravel()
        fs = float(np.asarray(d["depth_fs"]).flat[0])
        ds = float(np.asarray(d["dive_start"]).flat[0])
        de = ds + (len(pitch) - 1) / fs
        if not np.all(np.isfinite(pitch)) or len(t) == 0:
            continue
        k1 = max(1, int(round(fs)))
        pad_p = np.pad(p, (k1, k1), mode="edge")
        v_abs = np.abs(pad_p[2 * k1 :] - pad_p[:-2 * k1]) / (2.0 * k1 / fs)
        dpitch = pitch - ma_edge(pitch, 2 * k1 + 1)
        for a, b in zip(bs, be):
            a, b = float(a), float(b)
            if not (math.isfinite(a) and math.isfinite(b) and b > a and a >= ds and b <= de):
                continue
            idx = int(np.searchsorted(t, b, side="right"))
            if idx >= len(t):
                continue
            pb = float(t[idx] - b)
            if not (0.0 <= pb <= 60.0):
                continue
            i0 = max(0, int(math.ceil((a - ds) * fs)))
            i1 = min(len(p) - 1, int(math.floor((b - ds) * fs)))
            if i1 < i0:
                continue
            va = float(np.mean(v_abs[i0 : i1 + 1]))
            dp = math.sqrt(float(np.mean(dpitch[i0 : i1 + 1] ** 2)))
            zm = float(np.mean(p[i0 : i1 + 1]))
            if all(math.isfinite(x) for x in (va, dp, zm)):
                events.append({"dive": di, "buzz_dur": b - a, "post_pause": pb, "v_abs": va, "dpitch": dp, "depth": zm})

    rng = np.random.default_rng(SEED)

    def summarize_split(field: str, cutoff: float) -> dict:
        lo = [e for e in events if e[field] <= cutoff]
        hi = [e for e in events if e[field] > cutoff]
        res: dict = {"field": field, "cutoff": cutoff, "n_lo": len(lo), "n_hi": len(hi)}
        dv_lo: dict[int, list[dict]] = defaultdict(list)
        dv_hi: dict[int, list[dict]] = defaultdict(list)
        for e in lo:
            dv_lo[e["dive"]].append(e)
        for e in hi:
            dv_hi[e["dive"]].append(e)
        p_dives = sorted(set(dv_lo) & set(dv_hi))
        res["n_paired_dives"] = len(p_dives)
        for m in ("v_abs", "dpitch", "depth"):
            res[f"ev_lo_{m}"] = float(np.mean([e[m] for e in lo])) if lo else math.nan
            res[f"ev_hi_{m}"] = float(np.mean([e[m] for e in hi])) if hi else math.nan
            res[f"ev_d_{m}"] = res[f"ev_hi_{m}"] - res[f"ev_lo_{m}"]
            diffs = [float(np.mean([x[m] for x in dv_hi[k]]) - np.mean([x[m] for x in dv_lo[k]])) for k in p_dives]
            res[f"dive_d_{m}"] = summarize(diffs, rng)
        return res

    return {
        "n_events": len(events),
        "buzz_dur": summarize_split("buzz_dur", 5.0),
        "post_pause": summarize_split("post_pause", 3.0),
    }


def eval_azores_leg_phase(sw17_dir: Path) -> dict:
    """Exploratory G3: Azores sw17_196a ascent vs descent causal stroke phase at non-buzz pause onset."""
    wh = sio.loadmat(sw17_dir / "sw17_196a_data.mat", simplify_cells=True)["whale"]
    dv = sio.loadmat(sw17_dir / "sw17_196a_dive.mat", simplify_cells=True)["diving"]
    out = {}
    for leg_name, want_li in (("desc", 0), ("asc", 1)):
        ph_on, ph_ct = [], []
        for w, d in zip(wh, dv):
            tt = np.asarray(w["CLreg"], dtype=np.float64).ravel()
            zz = np.asarray(w["CLreg_depth"], dtype=np.float64).ravel()
            bs = np.asarray(w["buzz_start"], dtype=np.float64).ravel()
            be = np.asarray(w["buzz_end"], dtype=np.float64).ravel()
            bz = [(float(a), float(b)) for a, b in zip(bs, be) if math.isfinite(a) and math.isfinite(b)]
            pitch = np.asarray(d["pitch_data"], dtype=np.float64).ravel()
            fs = float(np.asarray(d["depth_fs"]).flat[0])
            ds = float(np.asarray(d["dive_start"]).flat[0])
            de = ds + (len(pitch) - 1) / fs
            if len(tt) < 2 or not np.any(np.isfinite(zz)) or float(np.nanmax(zz)) < 200.0 or not np.all(np.isfinite(pitch)):
                continue
            # Convert degrees to radians so min_amp=0.005 rad matches S06 convention
            pitch_rad = pitch * (math.pi / 180.0)
            im = int(np.nanargmax(zz))
            hi_z = 0.75 * float(np.nanmax(zz))
            tl, zl = (tt[: im + 1], zz[: im + 1]) if want_li == 0 else (tt[im:], zz[im:])
            ml = np.isfinite(zl) & (zl <= hi_z)
            if int(np.sum(ml)) < 20:
                continue
            dt = np.diff(tl); v = ml[:-1] & ml[1:]
            if float(np.sum(dt[v])) < 60.0:
                continue
            # Active stroke frequency on this leg (fallback 0.16 Hz)
            nfft = 16384
            freqs = np.fft.rfftfreq(nfft, d=1.0 / fs)
            band = (freqs >= 0.08) & (freqs <= 0.30)
            psd = np.zeros(int(np.sum(band)), dtype=np.float64)
            wt = 0.0
            cs = None
            segs = []
            for j in range(len(dt)):
                if v[j] and dt[j] <= 2.50:
                    if cs is None: cs = float(tl[j])
                elif cs is not None:
                    if float(tl[j]) - cs >= 30.0: segs.append((cs, float(tl[j])))
                    cs = None
            if cs is not None and float(tl[-1]) - cs >= 30.0:
                segs.append((cs, float(tl[-1])))
            for a, b in segs:
                i0 = max(0, int(math.ceil((a - ds) * fs)))
                i1 = min(len(pitch_rad) - 1, int(math.floor((b - ds) * fs)))
                sg = pitch_rad[i0 : i1 + 1]
                if sg.size < int(round(25.0 * fs)): continue
                tx = np.arange(sg.size, dtype=np.float64)
                sl, ic = np.polyfit(tx, sg, 1)
                wn = np.hanning(sg.size)
                sp = np.fft.rfft((sg - sl * tx - ic) * wn, n=nfft)
                psd += (np.abs(sp[band]) ** 2) * (sg.size / float(np.sum(wn * wn)))
                wt += sg.size
            f_s = float(freqs[band][int(np.argmax(psd))]) if wt > 0 else 0.16
            om = 2.0 * math.pi * f_s

            def phase_at(t0: float) -> float | None:
                i0 = max(0, int(math.ceil((t0 - 15.0 - ds) * fs)))
                i1 = min(len(pitch_rad) - 1, int(math.floor((t0 - ds) * fs)))
                if i1 - i0 < int(round(12.0 * fs)): return None
                tau = (np.arange(i0, i1 + 1, dtype=np.float64) / fs + ds) - t0
                xm = np.column_stack([np.ones_like(tau), tau, np.cos(om * tau), np.sin(om * tau)])
                bt, *_ = np.linalg.lstsq(xm, pitch_rad[i0 : i1 + 1], rcond=None)
                if math.hypot(bt[2], bt[3]) <= 0.005: return None
                return math.atan2(-bt[3], bt[2]) % (2.0 * math.pi)

            t0_leg = float(tl[0])
            for k in np.flatnonzero(v & (dt > 5.0)):
                tk, tk1 = float(tl[k]), float(tl[k + 1])
                if any(b_ + 1.0 >= tk and a_ - 1.0 <= tk1 for a_, b_ in bz): continue
                if tk - 15.0 < max(t0_leg, ds) or tk + 5.0 > de: continue
                j0 = int(np.searchsorted(tl, tk - 15.0, side="right")) - 1
                if j0 >= 0 and all(dt[j] <= 2.50 and ml[j] and ml[j + 1] for j in range(j0, k)):
                    ph = phase_at(tk)
                    if ph is not None: ph_on.append(ph)
            last_c = -1e18
            for k in np.flatnonzero(v & (dt <= 2.50)):
                tc = float(tl[k])
                if tc - last_c < 2.0 or tc - 15.0 < max(t0_leg, ds) or tc > de: continue
                j0 = int(np.searchsorted(tl, tc - 15.0, side="right")) - 1
                if j0 >= 0 and all(dt[j] <= 2.50 and ml[j] and ml[j + 1] for j in range(j0, k)):
                    ph = phase_at(tc)
                    if ph is not None: ph_ct.append(ph); last_c = tc
        zo = sum(cmath.exp(1j * p) for p in ph_on) / len(ph_on) if ph_on else 0j
        zc = sum(cmath.exp(1j * p) for p in ph_ct) / len(ph_ct) if ph_ct else 0j
        dz = zo - zc
        out[leg_name] = {
            "n_on": len(ph_on),
            "n_ct": len(ph_ct),
            "R_on": abs(zo),
            "R_ct": abs(zc),
            "dz_mag": abs(dz),
            "dz_angle_deg": (math.degrees(cmath.phase(dz))) % 360.0 if dz != 0 else math.nan,
        }
    return out


def classify(c_bdur: dict, c_pp: dict) -> str:
    b = c_bdur["d_speed3d"]
    p = c_pp["d_speed3d"]
    if b["mean"] > 0.0 and b["p"] <= 0.05 and p["mean"] < 0.0 and p["p"] <= 0.05:
        return "OPPOSING_EFFECTS_CONFIRMED"
    if b["mean"] > 0.0 and p["mean"] < 0.0 and (
        b["p"] <= 0.05 or p["p"] <= 0.05 or (b["pos"] / b["n"] >= 0.70 and p["neg"] / p["n"] >= 0.70)
    ):
        return "PARTIAL_TRANSFER"
    return "NOT_CONFIRMED"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ceti", type=Path, required=True)
    ap.add_argument("--sw17-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    c_rows = load_ceti(args.ceti)
    metrics = ("speed3d", "vspeed", "roll_deg", "depth")
    c_bdur = unit_split(c_rows, "buzz_dur", 5.0, metrics)
    c_pp = unit_split(c_rows, "post_pause", 3.0, metrics)
    c_ols = unit_fe_ols(c_rows)
    az_bz = eval_azores_buzzes(args.sw17_dir)
    az_ph = eval_azores_leg_phase(args.sw17_dir)
    verdict = classify(c_bdur, c_pp)

    payload = {
        "verdict": verdict,
        "ceti_buzz_dur": c_bdur,
        "ceti_post_pause": c_pp,
        "ceti_g1_unit_fe_ols": c_ols,
        "azores_g2_buzzes": az_bz,
        "azores_g3_leg_phase": az_ph,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    for nm, blk in (("CETI BUZZ_DUR >5 vs <=5", c_bdur), ("CETI POST_PAUSE >3 vs <=3", c_pp)):
        print(f"{nm} ({blk['n_units']}u, lo={blk['n_lo']}, hi={blk['n_hi']}):")
        for m in metrics:
            d = blk[f"d_{m}"]
            print(f"  {m:8s}: lo={blk['lo_'+m]['mean']:+.4f} hi={blk['hi_'+m]['mean']:+.4f} diff={d['mean']:+.4f} [{d['ci95'][0]:+.4f},{d['ci95'][1]:+.4f}] p={d['p']:.4f} (pos={d['pos']}/{d['n']})")
    print(f"CETI UNIT-FE OLS: beta_buzz_dur={c_ols['beta_buzz_dur']:+.4f}, beta_post_pause={c_ols['beta_post_pause']:+.4f}, corr={c_ols['corr_log_dur_log1p_pause']:+.4f}")
    print(f"  per-unit OLS b_dur={c_ols['per_unit_beta_buzz_dur']['mean']:+.4f} (p={c_ols['per_unit_beta_buzz_dur']['p']:.4f}, n={c_ols['per_unit_beta_buzz_dur']['n']}), b_pause={c_ols['per_unit_beta_post_pause']['mean']:+.4f} (p={c_ols['per_unit_beta_post_pause']['p']:.4f}, n={c_ols['per_unit_beta_post_pause']['n']})")
    for nm in ("buzz_dur", "post_pause"):
        b = az_bz[nm]
        print(f"AZORES {nm:10s} (lo={b['n_lo']}, hi={b['n_hi']}, paired_dives={b['n_paired_dives']}): ev_d_v_abs={b['ev_d_v_abs']:+.4f} dive_d_v_abs={b['dive_d_v_abs']['mean']:+.4f}(p={b['dive_d_v_abs']['p']:.4f}) | ev_d_dpitch={b['ev_d_dpitch']:+.4f} dive_d_dpitch={b['dive_d_dpitch']['mean']:+.4f}(p={b['dive_d_dpitch']['p']:.4f}) | ev_d_depth={b['ev_d_depth']:+.2f}m")
    print(f"AZORES LEG PHASE: desc n={az_ph['desc']['n_on']} |dz|={az_ph['desc']['dz_mag']:.4f} ang={az_ph['desc']['dz_angle_deg']:.1f}deg | asc n={az_ph['asc']['n_on']} |dz|={az_ph['asc']['dz_mag']:.4f} ang={az_ph['asc']['dz_angle_deg']:.1f}deg")


if __name__ == "__main__":
    main()
