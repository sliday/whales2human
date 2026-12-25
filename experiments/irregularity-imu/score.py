"""Test whether symmetric pre-pause rhythm irregularity (|log r|) tracks
compass-free body tilting/jerk on S06 Dominica tags, and whether |log r|
still predicts shorter next series after controlling for pre-pause IMU motion.

Usage:
  python3 -IB experiments/irregularity-imu/score.py /path/to/clall.txt /path/to/S06_dir --azores /path/to/sw17_196a_dir
"""
import argparse
import hashlib
import math
import pathlib
import random
from collections import Counter, defaultdict

import numpy as np
import scipy.io as sio

CLALL_SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
AZORES_SHA = {
    "sw17_196a_data.mat": "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004",
    "sw17_196a_dive.mat": "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6",
}

TAGS = (
    "14_106a 14_106b 14_114a 14_114b 14_119a 14_119b 15_061b 15_078a 15_078b 15_078c "
    "15_085a 15_090a 15_090b 15_090c 15_091a 15_091b 15_097a 15_100a 15_100b 16_103a 16_133a"
).split()

USUAL_MIN, USUAL_MAX = 0.2, 2.5
PAUSE_MIN = 3.0
MIN_RUN = 21
DIVE_GAP = 300.0
SHALLOW_Z = 50.0
BOTTOM_MIN = 300.0
BOTTOM_FRAC = 0.8
MAX_VSPEED = 0.5
TRIM = math.log(2.0)
LOG_EPS = 1e-4
BEFORE = (-2.0, 0.0)
DURING = (0.0, 3.0)
REST = (-12.0, -6.0)
MIN_OLS_N = 15
N_BOOT = 10_000
SEED = 1767
CI_LO = 0.025 / 3.0
CI_HI = 1.0 - 0.025 / 3.0


def verify_sha(path: pathlib.Path, want: str) -> None:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    if h.hexdigest() != want:
        raise ValueError(f"SHA-256 mismatch for {path.name}")


def load_s06_pins() -> dict[str, str]:
    manifest = pathlib.Path(__file__).resolve().parents[1] / "inputs.sha256"
    pins = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].startswith("S06/"):
            pins[pathlib.Path(parts[1]).name] = parts[0]
    return pins


def consecutive_runs(gaps: np.ndarray) -> np.ndarray:
    ok = (gaps >= USUAL_MIN) & (gaps <= USUAL_MAX)
    idx = np.arange(len(gaps))
    last_bad = np.maximum.accumulate(np.where(ok, -1, idx))
    return idx - last_bad


def forward_usual_run(gaps: np.ndarray, start_idx: int) -> int:
    n = len(gaps)
    k = start_idx
    while k < n and USUAL_MIN <= gaps[k] <= USUAL_MAX:
        k += 1
    return k - start_idx


def quantile_sorted(vals: list[float], p: float) -> float:
    pos = p * (len(vals) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(vals) - 1)
    return vals[lo] + (pos - lo) * (vals[hi] - vals[lo])


def fit_ols(X: np.ndarray, y: np.ndarray) -> np.ndarray | None:
    if X.shape[0] < X.shape[1] + 2 or np.linalg.matrix_rank(X) < X.shape[1]:
        return None
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    return beta if np.all(np.isfinite(beta)) else None


def compute_tilt_jerk_turn(
    pitch: np.ndarray, roll: np.ndarray, head: np.ndarray, aw: np.ndarray, fs: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return (tilt_rate_deg_s, jerk_g_s, turn_deg_s, valid_sample_mask)."""
    n = len(pitch)
    valid = (
        np.isfinite(pitch)
        & np.isfinite(roll)
        & np.all(np.isfinite(aw), axis=1)
    )
    p = np.nan_to_num(pitch, nan=0.0)
    r = np.nan_to_num(roll, nan=0.0)
    h = np.nan_to_num(head, nan=0.0)
    aw_c = np.nan_to_num(aw, nan=0.0)

    # Compass-free unit tilt vector u = (sin p, -sin r cos p, -cos r cos p)
    cp, sp = np.cos(p), np.sin(p)
    cr, sr = np.cos(r), np.sin(r)
    u = np.stack([sp, -sr * cp, -cr * cp], axis=-1)
    k = int(round(fs))
    dot = np.clip(np.einsum("ni,ni->n", u[k:], u[:-k]), -1.0, 1.0)
    tr = np.degrees(np.arccos(dot))
    tilt_rate = np.r_[np.full(k // 2, tr[0]), tr, np.full(k - k // 2, tr[-1])]

    # Full 3D rotation rate (with compass, sensitivity only, matching move.py)
    ch, sh = np.cos(h), np.sin(h)
    R = np.stack([
        np.stack([cp * ch, cp * sh, sp], -1),
        np.stack([sr * sp * ch - cr * sh, sr * sp * sh + cr * ch, -sr * cp], -1),
        np.stack([cr * sp * ch + sr * sh, cr * sp * sh - sr * ch, -cr * cp], -1),
    ], -2)
    trace = np.einsum("nij,nij->n", R[k:], R[:-k])
    tn = np.degrees(np.arccos(np.clip((trace - 1.0) / 2.0, -1.0, 1.0)))
    turn_rate = np.r_[np.full(k // 2, tn[0]), tn, np.full(k - k // 2, tn[-1])]

    jerk = np.r_[0.0, np.linalg.norm(np.diff(aw_c, axis=0), axis=1)] * fs
    assert len(tilt_rate) == len(turn_rate) == len(jerk) == n
    return tilt_rate, jerk, turn_rate, valid


def window_delta(arr: np.ndarray, valid: np.ndarray, fs: float, t_val: float, win: tuple[float, float]) -> float | None:
    s0 = int(round((t_val + REST[0]) * fs))
    s1 = int(round((t_val + DURING[1]) * fs))
    if s0 < 0 or s1 > len(arr) or not bool(np.all(valid[s0:s1])):
        return None
    a0, b0 = int(round((t_val + win[0]) * fs)), int(round((t_val + win[1]) * fs))
    a1, b1 = int(round((t_val + REST[0]) * fs)), int(round((t_val + REST[1]) * fs))
    if b0 <= a0 or b1 <= a1:
        return None
    return math.log(float(np.mean(arr[a0:b0])) + LOG_EPS) - math.log(float(np.mean(arr[a1:b1])) + LOG_EPS)


def load_clall_subset(path: pathlib.Path, want_tags: set[str]) -> dict[str, tuple[list[float], list[float]]]:
    data: dict[str, tuple[list[float], list[float]]] = {tg: ([], []) for tg in want_tags}
    with path.open("r", encoding="utf-8") as f:
        hdr = f.readline()
        if '"sss"' not in hdr or '"tag"' not in hdr or '"z"' not in hdr:
            raise ValueError(f"Unexpected header: {hdr.strip()}")
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tg = parts[2].strip('"')
            if tg not in want_tags:
                continue
            sv = math.nan if parts[1].strip('"') == "NA" else float(parts[1].strip('"'))
            zv = math.nan if parts[3].strip('"') == "NA" else float(parts[3].strip('"'))
            data[tg][0].append(sv)
            data[tg][1].append(zv)
    return data


def boot_date(tag_vals: list[tuple[str, str, float]], n_ev: int) -> dict:
    if not tag_vals:
        return {"tags": 0, "dates": 0, "n_ev": 0, "defined": 0}
    dmap: dict[str, list[float]] = defaultdict(list)
    for _, dt, v in tag_vals:
        dmap[dt].append(v)
    keys = sorted(dmap)
    est = sum(v for _, _, v in tag_vals) / len(tag_vals)
    ds = [sum(dmap[k]) for k in keys]
    dc = [len(dmap[k]) for k in keys]
    m = len(keys)
    rng = random.Random(SEED)
    draws = []
    for _ in range(N_BOOT):
        s = c = 0.0
        for _ in range(m):
            j = rng.randrange(m)
            s += ds[j]; c += dc[j]
        if c > 0:
            draws.append(s / c)
    draws.sort()
    lodo = [
        sum(v for _, dt, v in tag_vals if dt != dk)
        / sum(1 for _, dt, _ in tag_vals if dt != dk)
        for dk in keys
        if any(dt != dk for _, dt, _ in tag_vals)
    ]
    return {
        "tags": len(tag_vals),
        "dates": len(keys),
        "n_ev": n_ev,
        "est": est,
        "lo": quantile_sorted(draws, CI_LO),
        "hi": quantile_sorted(draws, CI_HI),
        "lodo_lo": min(lodo) if lodo else est,
        "lodo_hi": max(lodo) if lodo else est,
        "neg": sum(1 for _, _, v in tag_vals if v < 0),
        "pos": sum(1 for _, _, v in tag_vals if v > 0),
        "defined": len(draws),
        "by_date": {k: (len(dmap[k]), sum(dmap[k]) / len(dmap[k])) for k in keys},
    }


def agg_ols(events: list[dict], y_col: str, x_cols: list[str], coef_idx: int, filter_fn=None) -> dict:
    by_tag: dict[str, tuple[str, list[dict]]] = {}
    for ev in events:
        if filter_fn is not None and not filter_fn(ev):
            continue
        by_tag.setdefault(ev["tag"], (ev["date"], []))[1].append(ev)
    tv, n_ev = [], 0
    for tg, (dt, rows) in sorted(by_tag.items()):
        if len(rows) < MIN_OLS_N:
            continue
        X = np.column_stack([np.ones(len(rows))] + [[float(r[c]) for r in rows] for c in x_cols])
        y = np.asarray([float(r[y_col]) for r in rows], dtype=float)
        b = fit_ols(X, y)
        if b is not None:
            tv.append((tg, dt, float(b[coef_idx])))
            n_ev += len(rows)
    return boot_date(tv, n_ev)


def fmt(label: str, r: dict) -> str:
    if r["tags"] == 0:
        return f"{label}: no qualifying tags"
    return (
        f"{label}: {r['est']:+.4f} (98.33% CI {r['lo']:+.4f} to {r['hi']:+.4f}, "
        f"LODO {r['lodo_lo']:+.4f} to {r['lodo_hi']:+.4f}, "
        f"{r['neg']}-/{r['pos']}+ of {r['tags']} tags, {r['dates']} dates, n={r['n_ev']}, draws={r['defined']})"
    )


def run_azores(root: pathlib.Path) -> None:
    for name, want in AZORES_SHA.items():
        verify_sha(root / name, want)
    whale = sio.loadmat(root / "sw17_196a_data.mat", simplify_cells=True)["whale"]
    diving = sio.loadmat(root / "sw17_196a_dive.mat", simplify_cells=True)["diving"]
    rows = []
    for idx, wrow in enumerate(whale):
        drow = diving[idx]
        fs = float(drow["depth_fs"])
        dive_start = float(drow["dive_start"])
        max_depth = float(drow["max_depth"])
        depth_arr = np.asarray(drow["depth_data"], dtype=float)
        pitch_arr = np.asarray(drow["pitch_data"], dtype=float)
        pr = np.r_[0.0, np.abs(np.diff(np.degrees(np.nan_to_num(pitch_arr))))] * fs
        val_p = np.isfinite(pitch_arr)
        cl = np.sort(np.atleast_1d(np.asarray(wrow["CLclean"], dtype=float)))
        cl = cl[np.isfinite(cl)]
        if cl.size < 2 or max_depth < BOTTOM_MIN:
            continue
        uniq = np.ones(cl.size, dtype=bool)
        uniq[1:] = cl[1:] != cl[:-1]
        t = cl[uniq]
        g = np.diff(t)
        runs = consecutive_runs(g)
        for e in range(len(g)):
            if g[e] < PAUSE_MIN or e <= 7 or runs[e - 1] < MIN_RUN or e + 1 >= len(t):
                continue
            pos_e = (float(t[e]) - dive_start) * fs
            pos_b = (float(t[e]) - 20.0 - dive_start) * fs
            if pos_e < 0 or pos_e >= len(depth_arr) - 1 or pos_b < 0:
                continue
            ze = float(depth_arr[int(round(pos_e))])
            zb = float(depth_arr[int(round(pos_b))])
            if not (math.isfinite(ze) and math.isfinite(zb)) or ze < BOTTOM_FRAC * max_depth or abs(ze - zb) / 20.0 >= MAX_VSPEED:
                continue
            ll = math.log(float(g[e - 1]) / float(np.median(g[e - 6 : e - 1])))
            if abs(ll) > TRIM:
                continue
            t_rel = float(t[e]) - dive_start
            dp_pre = window_delta(pr, val_p, fs, t_rel, BEFORE)
            dp_dur = window_delta(pr, val_p, fs, t_rel, DURING)
            if dp_pre is None or dp_dur is None:
                continue
            rows.append((abs(ll), ll, dp_pre, dp_dur))
    X = np.column_stack([np.ones(len(rows)), [r[0] for r in rows], [r[1] for r in rows]])
    b_pre = fit_ols(X, np.asarray([r[2] for r in rows]))
    b_dur = fit_ols(X, np.asarray([r[3] for r in rows]))
    print(f"\nAZORES sw17_196a (pitch_rate only, OUT-OF-ARCHIVE, 1 whale, NO VOTE): n={len(rows)}")
    if b_pre is not None:
        print(f"  dpitch_pre: coef(|ll|)={b_pre[1]:+.4f}, coef(ll)={b_pre[2]:+.4f}")
    if b_dur is not None:
        print(f"  dpitch_dur: coef(|ll|)={b_dur[1]:+.4f}, coef(ll)={b_dur[2]:+.4f}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("clall", type=pathlib.Path)
    ap.add_argument("s06_dir", type=pathlib.Path)
    ap.add_argument("--azores", type=pathlib.Path, default=None)
    args = ap.parse_args()

    verify_sha(args.clall, CLALL_SHA)
    pins = load_s06_pins()
    want_tags = {"sw" + name for name in TAGS}
    raw = load_clall_subset(args.clall, want_tags)

    events = []
    counts = Counter()
    for name in TAGS:
        tg = "sw" + name
        sss, z = raw[tg]
        pts = sorted((s, zv) for s, zv in zip(sss, z) if math.isfinite(s))
        tl, zl = [], []
        for s, zv in pts:
            if not tl or s != tl[-1]:
                tl.append(s); zl.append(zv)
            else:
                counts["duplicate_sss"] += 1
        if len(tl) < 2:
            continue
        mat_path = next(args.s06_dir.glob(f"sw??_{name.split('_')[1]}prh*.mat"))
        verify_sha(mat_path, pins[mat_path.name])
        m = sio.loadmat(mat_path, variable_names=["pitch", "roll", "head", "Aw", "fs"])
        fs = float(m["fs"].squeeze())
        tilt, jerk, turn, valid = compute_tilt_jerk_turn(
            m["pitch"].squeeze().astype(float),
            m["roll"].squeeze().astype(float),
            m["head"].squeeze().astype(float),
            m["Aw"].astype(float),
            fs,
        )

        t = np.asarray(tl, dtype=float)
        z_arr = np.asarray(zl, dtype=float)
        g = np.diff(t)
        runs = consecutive_runs(g)
        new_dive = (g > DIVE_GAP) | (z_arr[1:] < SHALLOW_Z)
        did = np.concatenate(([0], np.cumsum(new_dive)))
        dmax: dict[int, float] = {}
        for d_raw, zv in zip(did, z_arr):
            if math.isfinite(zv):
                d = int(d_raw)
                if d not in dmax or zv > dmax[d]:
                    dmax[d] = float(zv)

        for e in range(len(g)):
            if g[e] < PAUSE_MIN or e <= 7 or runs[e - 1] < MIN_RUN or e + 1 >= len(t):
                continue
            top = dmax.get(int(did[e]), math.nan)
            ze, zn = float(z_arr[e]), float(z_arr[e + 1])
            if not (math.isfinite(ze) and math.isfinite(zn) and math.isfinite(top)):
                continue
            if top < BOTTOM_MIN or ze < BOTTOM_FRAC * top:
                continue
            back = int(np.searchsorted(t, t[e] - 20.0))
            zb = float(z_arr[back])
            if not math.isfinite(zb) or abs(ze - zb) / max(float(t[e] - t[back]), 1.0) >= MAX_VSPEED:
                continue
            nr = forward_usual_run(g, e + 1)
            if nr < 1:
                continue
            r_last = float(g[e - 1]) / float(np.median(g[e - 6 : e - 1]))
            ll = math.log(r_last)
            if abs(ll) > TRIM:
                continue
            dt_pre = window_delta(tilt, valid, fs, float(t[e]), BEFORE)
            dt_dur = window_delta(tilt, valid, fs, float(t[e]), DURING)
            dj_pre = window_delta(jerk, valid, fs, float(t[e]), BEFORE)
            dj_dur = window_delta(jerk, valid, fs, float(t[e]), DURING)
            du_pre = window_delta(turn, valid, fs, float(t[e]), BEFORE)
            if dt_pre is None or dt_dur is None or dj_pre is None or dj_dur is None or du_pre is None:
                counts["imu_missing"] += 1
                continue
            end_idx = e + 1 + nr
            ek = "record_end" if end_idx >= len(g) else ("buzz" if float(g[end_idx]) < USUAL_MIN else "pause")
            bname = "early" if r_last < 0.98 else ("even" if r_last <= 1.02 else ("announced" if 1.05 < r_last < 1.40 else "other"))
            events.append({
                "tag": name, "date": name[:6], "end_kind": ek, "bin": bname,
                "ll": ll, "abs_ll": abs(ll),
                "log_run": math.log(float(runs[e - 1])), "log_gp": math.log(float(g[e])),
                "next_len": math.log(nr),
                "dt_pre": dt_pre, "dt_dur": dt_dur,
                "dj_pre": dj_pre, "dj_dur": dj_dur, "du_pre": du_pre,
            })

    n_pause_end = sum(e["end_kind"] == "pause" for e in events)
    print(f"S06/S429C: tags_checked={len(TAGS)}, dup_sss={counts['duplicate_sss']}, imu_missing={counts['imu_missing']}, events={len(events)}, pause_end={n_pause_end}")

    f_pe = lambda e: e["end_kind"] == "pause"
    p1 = agg_ols(events, "dt_pre", ["abs_ll", "ll"], 1)
    p2 = agg_ols(events, "dj_pre", ["abs_ll", "ll"], 1)
    p3 = agg_ols(events, "next_len", ["abs_ll", "ll", "log_run", "log_gp", "dt_pre", "dj_pre"], 1, f_pe)

    print("\nPRIMARY TESTS (Bonferroni 98.33% date-clustered CIs):")
    print(" ", fmt("P1 slope_tilt_pre on |ll_last|", p1))
    print(" ", fmt("P2 slope_jerk_pre on |ll_last|", p2))
    print(" ", fmt("P3 next_len |ll_last| after IMU ctrl", p3))

    print("\nDIAGNOSTICS (no vote):")
    print(" ", fmt("dt_pre on signed ll_last (in P1)", agg_ols(events, "dt_pre", ["abs_ll", "ll"], 2)))
    print(" ", fmt("dj_pre on signed ll_last (in P2)", agg_ols(events, "dj_pre", ["abs_ll", "ll"], 2)))
    print(" ", fmt("dt_dur (pause) on |ll_last|", agg_ols(events, "dt_dur", ["abs_ll", "ll"], 1)))
    print(" ", fmt("dj_dur (pause) on |ll_last|", agg_ols(events, "dj_dur", ["abs_ll", "ll"], 1)))
    print(" ", fmt("dturn_pre (compass) on |ll_last|", agg_ols(events, "du_pre", ["abs_ll", "ll"], 1)))
    print(" ", fmt("dturn_pre (compass) on signed ll_last", agg_ols(events, "du_pre", ["abs_ll", "ll"], 2)))
    print(" ", fmt("next_len |ll_last| BEFORE IMU ctrl (same S06)", agg_ols(events, "next_len", ["abs_ll", "ll", "log_run", "log_gp"], 1, f_pe)))
    print(" ", fmt("next_len dt_pre (in P3)", agg_ols(events, "next_len", ["abs_ll", "ll", "log_run", "log_gp", "dt_pre", "dj_pre"], 5, f_pe)))
    print(" ", fmt("next_len dj_pre (in P3)", agg_ols(events, "next_len", ["abs_ll", "ll", "log_run", "log_gp", "dt_pre", "dj_pre"], 6, f_pe)))

    print("\nDISCRETE BIN MEANS (pooled, descriptive):")
    for bname in ("early", "even", "announced"):
        sub = [e for e in events if e["bin"] == bname]
        if sub:
            print(
                f"  {bname:10s} (n={len(sub):4d}): dt_pre={np.mean([e['dt_pre'] for e in sub]):+.4f}, "
                f"dj_pre={np.mean([e['dj_pre'] for e in sub]):+.4f}, "
                f"dt_dur={np.mean([e['dt_dur'] for e in sub]):+.4f}, "
                f"dj_dur={np.mean([e['dj_dur'] for e in sub]):+.4f}"
            )

    sup1 = p1["tags"] >= 10 and p1["dates"] >= 6 and p1["defined"] >= 9500
    sup2 = p2["tags"] >= 10 and p2["dates"] >= 6 and p2["defined"] >= 9500
    sup3 = p3["tags"] >= 10 and p3["dates"] >= 6 and p3["defined"] >= 9500
    v1 = "undecided (sparse)" if not sup1 else ("more tilting" if (p1["lo"] > 0 and p1["est"] >= 0.20) else ("less tilting" if (p1["hi"] < 0 and p1["est"] <= -0.20) else "undecided"))
    v2 = "undecided (sparse)" if not sup2 else ("more jerk" if (p2["lo"] > 0 and p2["est"] >= 0.20) else ("less jerk" if (p2["hi"] < 0 and p2["est"] <= -0.20) else "undecided"))
    v3 = "undecided (sparse)" if not sup3 else ("survives IMU control" if (p3["hi"] < 0 and p3["est"] <= -0.20) else ("no -0.20 effect" if p3["lo"] > -0.20 else "undecided"))
    print(f"\nVERDICTS: P1={v1} | P2={v2} | P3={v3}")

    print("\nDATE BREAKDOWN (P1 tilt / P2 jerk):")
    for dt in sorted(set(p1["by_date"]) | set(p2["by_date"])):
        n1, m1 = p1["by_date"].get(dt, (0, math.nan))
        n2, m2 = p2["by_date"].get(dt, (0, math.nan))
        print(f"  {dt}: p1={m1:+.4f}({n1}) | p2={m2:+.4f}({n2})")

    if args.azores is not None:
        run_azores(args.azores)


if __name__ == "__main__":
    main()