#!/usr/bin/env python3
"""Test whether T-2960 transit click pauses (>2.50 s) coincide with passive
buoyancy-driven gliding (lower compass-free ODBA and dpitch_rms) on unexposed
Dominica tags (S06 + S429C) and out-of-archive Azores sw17_196a (S744A +
S-AZORES-ECHO).

Implements experiments/transit-silent-glides-imu/plan.md verbatim.
Strictly compass-free (Aw, pitch, and p only).
"""
from __future__ import annotations

import argparse
import hashlib
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy.io as sio

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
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
    """Centered odd-length boxcar moving average with edge-clamped padding."""
    assert width % 2 == 1 and width >= 1
    if x.ndim == 1:
        half = width // 2
        pad = np.pad(x.astype(np.float64, copy=False), (half, half), mode="edge")
        cs = np.concatenate(([0.0], np.cumsum(pad, dtype=np.float64)))
        return (cs[width:] - cs[:-width]) / float(width)
    return np.column_stack([ma_edge(x[:, j], width) for j in range(x.shape[1])])


def compute_v_abs(p: np.ndarray, fs: float) -> np.ndarray:
    k1 = max(1, int(round(fs)))
    pad = np.pad(p.astype(np.float64, copy=False), (k1, k1), mode="edge")
    return np.abs(pad[2 * k1 :] - pad[:-2 * k1]) / (2.0 * k1 / fs)


def intervals_to_mask(n: int, intervals: list[tuple[float, float]], fs: float, offset: float = 0.0) -> np.ndarray:
    mask = np.zeros(n, dtype=bool)
    for a, b in intervals:
        if b <= a:
            continue
        i0 = max(0, int(math.ceil((a - offset) * fs)))
        i1 = min(n - 1, int(math.floor((b - offset) * fs)))
        if i1 >= i0:
            mask[i0 : i1 + 1] = True
    return mask


def leg_contrast(
    pmask: np.ndarray,
    amask: np.ndarray,
    p_arr: np.ndarray,
    dpitch: np.ndarray,
    v_abs: np.ndarray,
    fs: float,
    odba: np.ndarray | None = None,
    depth_match: bool = False,
) -> tuple[float, float, float] | None:
    """Return (delta_odba_or_nan, delta_dpitch, delta_v) for one leg."""
    fin = np.isfinite(p_arr) & np.isfinite(dpitch) & np.isfinite(v_abs)
    if odba is not None:
        fin &= np.isfinite(odba)
    pm = pmask & fin
    am = amask & fin & ~pm
    min_p = int(round(5.0 * fs))
    min_a = int(round(20.0 * fs))
    if not depth_match:
        if int(np.sum(pm)) < min_p or int(np.sum(am)) < min_a:
            return None
        d_dp = 0.5 * math.log(float(np.mean(dpitch[pm] ** 2)) / float(np.mean(dpitch[am] ** 2)))
        d_v = float(np.mean(v_abs[pm]) - np.mean(v_abs[am]))
        d_od = math.log(float(np.mean(odba[pm])) / float(np.mean(odba[am]))) if odba is not None else math.nan
        return d_od, d_dp, d_v

    # G1: depth-matched 50 m strata with >= 2.0 s of both pause and active
    min_s = int(round(2.0 * fs))
    bins = np.floor(p_arr / 50.0).astype(np.int64)
    uniq = np.unique(bins[pm])
    w_tot = 0.0
    s_od = s_dp = s_v = 0.0
    for b in uniq:
        bm = bins == b
        mp = pm & bm
        ma = am & bm
        np_b = int(np.sum(mp))
        na_b = int(np.sum(ma))
        if np_b < min_s or na_b < min_s:
            continue
        dp_p = float(np.mean(dpitch[mp] ** 2))
        dp_a = float(np.mean(dpitch[ma] ** 2))
        if dp_p <= 0.0 or dp_a <= 0.0:
            continue
        w = float(np_b)
        s_dp += w * 0.5 * math.log(dp_p / dp_a)
        s_v += w * float(np.mean(v_abs[mp]) - np.mean(v_abs[ma]))
        if odba is not None:
            o_p = float(np.mean(odba[mp]))
            o_a = float(np.mean(odba[ma]))
            if o_p <= 0.0 or o_a <= 0.0:
                continue
            s_od += w * math.log(o_p / o_a)
        w_tot += w
    if w_tot <= 0.0:
        return None
    return (s_od / w_tot if odba is not None else math.nan), s_dp / w_tot, s_v / w_tot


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


def boot_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float]:
    if len(vals) == 0:
        return (math.nan, math.nan)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(lo), float(hi)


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


def eval_s06(
    clall: dict[str, tuple[np.ndarray, np.ndarray]],
    s06_data: dict[str, dict],
    leg_mode: str = "pooled",
    pause_thr: float = 2.50,
    trim_s: float = 0.0,
    z_min_band: float | None = None,
    min_dive_z: float = 200.0,
    depth_match: bool = False,
    seed: int = SEED,
) -> dict:
    per_tag: dict[str, dict] = {}
    n_legs = 0
    g4_rs = []

    for tg in sorted(s06_data):
        if tg in EXCLUDED or tg not in clall:
            continue
        t, z = clall[tg]
        d = s06_data[tg]
        fs, p, odba, dpitch, v_abs = d["fs"], d["p"], d["odba"], d["dpitch"], d["v_abs"]
        splits = np.where(np.diff(t) > 600.0)[0] + 1
        starts = np.r_[0, splits]
        ends = np.r_[splits, len(t)]

        tag_vals = []
        g4_dp_list, g4_do_list = [], []
        for s, e in zip(starts, ends):
            td, zd = t[int(s) : int(e)], z[int(s) : int(e)]
            mz = float(np.max(zd))
            if mz < min_dive_z:
                continue
            im = int(np.argmax(zd))
            hi_z = 0.75 * mz
            leg_defs = [(0, td[: im + 1], zd[: im + 1]), (1, td[im:], zd[im:])]
            leg_ok_both = [None, None]
            for li, tl, zl in leg_defs:
                ml = (zl <= hi_z) if z_min_band is None else ((zl >= z_min_band) & (zl <= hi_z))
                if int(np.sum(ml)) < 20:
                    continue
                dt = np.diff(tl)
                v = ml[:-1] & ml[1:]
                span = float(np.sum(dt[v]))
                if span < 60.0:
                    continue
                # Store leg pf and mean ODBA for G4 cross-dive check
                pf = float(np.sum(dt[v & (dt > 2.50)]) / span)
                all_iv = [(float(tl[k]), float(tl[k + 1])) for k in np.flatnonzero(v)]
                all_m = intervals_to_mask(len(p), all_iv, fs)
                fin_o = all_m & np.isfinite(odba)
                if np.any(fin_o):
                    leg_ok_both[li] = (pf, float(np.mean(odba[fin_o])))

                if (leg_mode == "asc" and li == 0) or (leg_mode == "desc" and li == 1):
                    continue
                p_iv = [
                    (float(tl[k]) + trim_s, float(tl[k + 1]) - trim_s)
                    for k in np.flatnonzero(v & (dt > pause_thr))
                    if (float(tl[k + 1]) - float(tl[k])) > 2.0 * trim_s
                ]
                a_iv = [(float(tl[k]), float(tl[k + 1])) for k in np.flatnonzero(v & (dt <= 2.50))]
                pm = intervals_to_mask(len(p), p_iv, fs)
                am = intervals_to_mask(len(p), a_iv, fs)
                got = leg_contrast(pm, am, p, dpitch, v_abs, fs, odba=odba, depth_match=depth_match)
                if got is not None:
                    tag_vals.append(got)
                    n_legs += 1
            if leg_ok_both[0] is not None and leg_ok_both[1] is not None:
                o0, o1 = leg_ok_both[0][1], leg_ok_both[1][1]
                if o0 > 0.0 and o1 > 0.0:
                    g4_dp_list.append(leg_ok_both[1][0] - leg_ok_both[0][0])
                    g4_do_list.append(math.log(o1 / o0))

        if tag_vals:
            arr = np.asarray(tag_vals, dtype=np.float64)
            per_tag[tg] = {
                "n_legs": len(tag_vals),
                "odba": float(np.mean(arr[:, 0])),
                "dpitch": float(np.mean(arr[:, 1])),
                "v_abs": float(np.mean(arr[:, 2])),
            }
        if len(g4_dp_list) >= 4 and np.std(g4_dp_list) > 0 and np.std(g4_do_list) > 0:
            g4_rs.append((tg, len(g4_dp_list), float(np.corrcoef(g4_dp_list, g4_do_list)[0, 1])))

    tags = sorted(per_tag)
    rng = np.random.default_rng(seed)

    def summarize(vals: list[float]) -> dict:
        a = np.asarray([x for x in vals if math.isfinite(x)], dtype=np.float64)
        return {
            "n": len(a),
            "mean": float(np.mean(a)) if len(a) else math.nan,
            "neg": int(np.sum(a < 0.0)),
            "p": sign_flip_p(a, rng),
            "ci95": boot_ci(a, rng),
        }

    by_date: dict[str, list[dict]] = defaultdict(list)
    for tg in tags:
        by_date[tg[:8]].append(per_tag[tg])
    dates = sorted(by_date)
    return {
        "n_tags": len(tags),
        "n_dates": len(dates),
        "n_legs": n_legs,
        "odba": summarize([per_tag[t]["odba"] for t in tags]),
        "dpitch": summarize([per_tag[t]["dpitch"] for t in tags]),
        "v_abs": summarize([per_tag[t]["v_abs"] for t in tags]),
        "date_odba": summarize([float(np.mean([x["odba"] for x in by_date[d]])) for d in dates]),
        "date_dpitch": summarize([float(np.mean([x["dpitch"] for x in by_date[d]])) for d in dates]),
        "per_tag": per_tag,
        "g4_rs": g4_rs,
    }


def eval_sw17(sw17_dir: Path, depth_match: bool = False, leg_mode: str = "pooled") -> dict:
    p_data = sw17_dir / "sw17_196a_data.mat"
    p_dive = sw17_dir / "sw17_196a_dive.mat"
    if sha256_file(p_data) != SHA_SW17_DATA:
        raise ValueError("SHA-256 mismatch for sw17_196a_data.mat")
    if sha256_file(p_dive) != SHA_SW17_DIVE:
        raise ValueError("SHA-256 mismatch for sw17_196a_dive.mat")
    wh = sio.loadmat(p_data, simplify_cells=True)["whale"]
    dv = sio.loadmat(p_dive, simplify_cells=True)["diving"]
    vals = []
    for w, d in zip(wh, dv):
        t = np.asarray(w["CLreg"], dtype=np.float64).ravel()
        z = np.asarray(w["CLreg_depth"], dtype=np.float64).ravel()
        bs = np.asarray(w["buzz_start"], dtype=np.float64).ravel()
        be = np.asarray(w["buzz_end"], dtype=np.float64).ravel()
        bz = [(float(a), float(b)) for a, b in zip(bs, be) if math.isfinite(a) and math.isfinite(b)]
        p = np.asarray(d["depth_data"], dtype=np.float64).ravel()
        pitch = np.asarray(d["pitch_data"], dtype=np.float64).ravel()
        fs = float(np.asarray(d["depth_fs"]).flat[0])
        ds = float(np.asarray(d["dive_start"]).flat[0])
        if len(t) < 2 or not np.any(np.isfinite(z)) or float(np.nanmax(z)) < 200.0:
            continue
        if not np.all(np.isfinite(pitch)):
            continue
        width = int(round(5.0 * fs))
        if width % 2 == 0:
            width += 1
        dpitch = pitch - ma_edge(pitch, width)
        v_abs = compute_v_abs(p, fs)
        im = int(np.nanargmax(z))
        hi_z = 0.75 * float(np.nanmax(z))
        for li, (tl, zl) in enumerate([(t[: im + 1], z[: im + 1]), (t[im:], z[im:])]):
            if (leg_mode == "asc" and li == 0) or (leg_mode == "desc" and li == 1):
                continue
            ml = np.isfinite(zl) & (zl <= hi_z)
            if int(np.sum(ml)) < 20:
                continue
            dt = np.diff(tl)
            v = ml[:-1] & ml[1:]
            if float(np.sum(dt[v])) < 60.0:
                continue
            p_iv = []
            for k in np.flatnonzero(v & (dt > 2.50)):
                a, b = float(tl[k]), float(tl[k + 1])
                if not any(be_ + 1.0 >= a and bs_ - 1.0 <= b for bs_, be_ in bz):
                    p_iv.append((a, b))
            a_iv = [(float(tl[k]), float(tl[k + 1])) for k in np.flatnonzero(v & (dt <= 2.50))]
            pm = intervals_to_mask(len(p), p_iv, fs, offset=ds)
            am = intervals_to_mask(len(p), a_iv, fs, offset=ds)
            got = leg_contrast(pm, am, p, dpitch, v_abs, fs, odba=None, depth_match=depth_match)
            if got is not None:
                vals.append((got[1], got[2]))
    arr = np.asarray(vals, dtype=np.float64) if vals else np.empty((0, 2))
    return {
        "n_legs": len(vals),
        "dpitch": float(np.mean(arr[:, 0])) if len(arr) else math.nan,
        "dpitch_neg": int(np.sum(arr[:, 0] < 0.0)) if len(arr) else 0,
        "v_abs": float(np.mean(arr[:, 1])) if len(arr) else math.nan,
    }


def load_s06(s06_dir: Path, keep_tags: set[str]) -> dict[str, dict]:
    out = {}
    for p in sorted(s06_dir.glob("*.mat")):
        tg = p.name.split("prh")[0]
        if tg in EXCLUDED or tg not in keep_tags:
            continue
        m = sio.loadmat(p, simplify_cells=True)
        fs = float(np.asarray(m["fs"]).flat[0])
        width = int(round(5.0 * fs))
        if width % 2 == 0:
            width += 1
        aw = np.asarray(m["Aw"], dtype=np.float64)
        pitch = np.asarray(m["pitch"], dtype=np.float64).ravel()
        pp = np.asarray(m["p"], dtype=np.float64).ravel()
        odba = np.sum(np.abs(aw - ma_edge(aw, width)), axis=1)
        dpitch = pitch - ma_edge(pitch, width)
        v_abs = compute_v_abs(pp, fs)
        out[tg] = {"fs": fs, "p": pp, "odba": odba, "dpitch": dpitch, "v_abs": v_abs}
    return out


def decide(prim: dict, g1: dict, g2: dict, g3: dict) -> str:
    od, dp = prim["odba"], prim["dpitch"]
    if (
        od["mean"] <= -0.15 and od["p"] <= 0.01
        and dp["mean"] <= -0.15 and dp["p"] <= 0.01
        and g1["odba"]["mean"] < 0 and g1["odba"]["p"] <= 0.05
        and g1["dpitch"]["mean"] < 0 and g1["dpitch"]["p"] <= 0.05
        and g2["odba"]["mean"] < 0 and g2["odba"]["p"] <= 0.05
        and g2["dpitch"]["mean"] < 0 and g2["dpitch"]["p"] <= 0.05
        and g3["odba"]["mean"] < 0 and g3["odba"]["p"] <= 0.05
        and g3["dpitch"]["mean"] < 0 and g3["dpitch"]["p"] <= 0.05
    ):
        return "PASSIVE_SILENT_GLIDES"
    if (
        (od["mean"] > -0.05 or od["p"] > 0.05)
        and (dp["mean"] > -0.05 or dp["p"] > 0.05)
        and od["ci95"][0] > -0.15 and dp["ci95"][0] > -0.15
    ):
        return "ACTIVE_SWIM_SILENCING"
    if (od["mean"] <= -0.05 and od["p"] <= 0.01) or (dp["mean"] <= -0.05 and dp["p"] <= 0.01):
        return "MIXED_OR_PARTIAL"
    return "INCONCLUSIVE"


def fmt(s: dict) -> str:
    return f"{s['mean']:+.4f} (neg {s['neg']}/{s['n']}, p={s['p']:.4f}, 95% CI [{s['ci95'][0]:+.4f}, {s['ci95'][1]:+.4f}])"


def pblock(title: str, r: dict) -> None:
    print(f"\n=== {title} (tags={r['n_tags']}, dates={r['n_dates']}, legs={r['n_legs']}) ===")
    print(f"  delta_odba   : {fmt(r['odba'])}")
    print(f"  delta_dpitch : {fmt(r['dpitch'])}")
    print(f"  delta_v (m/s): {fmt(r['v_abs'])}")
    print(f"  DATE odba    : {fmt(r['date_odba'])}")
    print(f"  DATE dpitch  : {fmt(r['date_dpitch'])}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("clall", type=Path)
    ap.add_argument("s06_dir", type=Path)
    ap.add_argument("sw17_dir", type=Path, nargs="?")
    args = ap.parse_args()

    s06_tags = {p.name.split("prh")[0] for p in args.s06_dir.glob("*.mat")} - EXCLUDED
    clall = load_clall_subset(args.clall, s06_tags)
    s06 = load_s06(args.s06_dir, set(clall))

    prim = eval_s06(clall, s06, leg_mode="pooled")
    asc = eval_s06(clall, s06, leg_mode="asc")
    desc = eval_s06(clall, s06, leg_mode="desc")
    g1 = eval_s06(clall, s06, leg_mode="pooled", depth_match=True)
    g2 = eval_s06(clall, s06, leg_mode="pooled", pause_thr=5.00, trim_s=1.0)
    g3 = eval_s06(clall, s06, leg_mode="pooled", z_min_band=200.0, min_dive_z=350.0)

    print(f"VERDICT: {decide(prim, g1, g2, g3)}")
    pblock("PRIMARY S06 (pooled asc+desc, >2.50s)", prim)
    pblock("S06 ASCENT ONLY", asc)
    pblock("S06 DESCENT ONLY", desc)
    pblock("G1 DEPTH-MATCHED (50 m strata)", g1)
    pblock("G2 LONGER PAUSES (>5.00s, 1.0s trim)", g2)
    pblock("G3 MID-WATER (200..0.75 z_max, z_max>=350m)", g3)

    rs = [x[2] for x in prim["g4_rs"]]
    if rs:
        print(f"\n=== G4 CROSS-DIVE CORR(d_pause, d_odba_leg) (tags>=4 dives: {len(rs)}) ===")
        print(f"  mean r={np.mean(rs):+.4f}, median r={np.median(rs):+.4f}, pos={sum(v>0 for v in rs)}/{len(rs)}")

    print("\n=== PER-TAG PRIMARY S06 BREAKDOWN ===")
    print(f"{'tag':11s} {'legs':>4s} {'d_odba':>8s} {'d_dpitch':>9s} {'d_v':>8s}")
    for tg, v in sorted(prim["per_tag"].items()):
        print(f"{tg:11s} {v['n_legs']:4d} {v['odba']:+8.4f} {v['dpitch']:+9.4f} {v['v_abs']:+8.4f}")

    if args.sw17_dir is not None:
        print("\n=== G5 AZORES sw17_196a (S744A + S-AZORES-ECHO, non-buzz pauses, no vote) ===")
        for lm in ("pooled", "asc", "desc"):
            s = eval_sw17(args.sw17_dir, depth_match=False, leg_mode=lm)
            print(f"  {lm:6s}: legs={s['n_legs']:2d} d_dpitch={s['dpitch']:+.4f} (neg {s['dpitch_neg']}/{s['n_legs']}) d_v={s['v_abs']:+.4f} m/s")
        sg = eval_sw17(args.sw17_dir, depth_match=True, leg_mode="pooled")
        print(f"  G1_50m: legs={sg['n_legs']:2d} d_dpitch={sg['dpitch']:+.4f} (neg {sg['dpitch_neg']}/{sg['n_legs']}) d_v={sg['v_abs']:+.4f} m/s")


if __name__ == "__main__":
    main()
