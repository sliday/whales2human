#!/usr/bin/env python3
"""Independent checker for experiments/glide-pause-onset-order/score.py.

Zero imports from score.py. Uses explicit loop moving average and independent
interval/window recomputation against results.json.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import scipy.io as sio

EXCLUDED = {"sw16_134a", "sw15_078b"}


def moving_avg_explicit(arr: np.ndarray, half: int) -> np.ndarray:
    """Explicit numpy slice-free padded boxcar via direct shifted accumulation."""
    n = len(arr)
    w = 2 * half + 1
    out = np.zeros(n, dtype=np.float64)
    for k in range(-half, half + 1):
        idx = np.clip(np.arange(n) + k, 0, n - 1)
        out += arr[idx]
    return out / float(w)


def w_stat(x: np.ndarray, a: float, b: float, fs: float, off: float, rms: bool) -> float | None:
    lo = max(0, int(math.ceil((a - off) * fs)))
    hi = min(len(x) - 1, int(math.floor((b - off) * fs)))
    if hi < lo:
        return None
    s = x[lo : hi + 1]
    if not np.all(np.isfinite(s)):
        return None
    v = math.sqrt(float(np.mean(s * s))) if rms else float(np.mean(s))
    return v if (math.isfinite(v) and v > 0.0) else None


def ratio3(x: np.ndarray, t0: float, kind: str, fs: float, off: float, rms: bool) -> tuple[float, float, float] | None:
    if kind == "onset":
        b = w_stat(x, t0 - 15.0, t0 - 6.0, fs, off, rms)
        p = w_stat(x, t0 - 5.0, t0 - 1.2, fs, off, rms)
        i = w_stat(x, t0 + 1.2, t0 + 5.0, fs, off, rms)
        if b is None or p is None or i is None:
            return None
        return math.log(p / b), math.log(i / b), math.log(i / p)
    pr = w_stat(x, t0 - 5.0, t0 - 1.2, fs, off, rms)
    po = w_stat(x, t0 + 1.2, t0 + 5.0, fs, off, rms)
    rb = w_stat(x, t0 + 6.0, t0 + 15.0, fs, off, rms)
    if pr is None or po is None or rb is None:
        return None
    return math.log(pr / rb), math.log(po / rb), math.log(po / pr)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", type=Path, required=True)
    ap.add_argument("--s06-dir", type=Path, required=True)
    ap.add_argument("--sw17-dir", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    s06_files = {p.name.split("prh")[0]: p for p in sorted(args.s06_dir.glob("*.mat"))}
    s06_tags = set(s06_files) - EXCLUDED

    raw: dict[str, list[tuple[float, float]]] = {}
    with args.clall.open("r", encoding="utf-8-sig") as f:
        next(f)
        for ln in f:
            tok = ln.split()
            if len(tok) < 4:
                continue
            tg = tok[2].strip('"')
            if tg not in s06_tags or tok[1] == "NA" or tok[3] == "NA":
                continue
            tv, zv = float(tok[1]), float(tok[3])
            if math.isfinite(tv) and math.isfinite(zv):
                raw.setdefault(tg, []).append((tv, zv))

    max_diff = 0.0
    for kind in ("onset", "resume"):
        tag_means = []
        n_ev = 0
        for tg in sorted(raw):
            pts = sorted(raw[tg], key=lambda q: q[0])
            t = np.array([q[0] for q in pts], dtype=np.float64)
            z = np.array([q[1] for q in pts], dtype=np.float64)
            m = sio.loadmat(s06_files[tg], simplify_cells=True)
            fs = float(np.asarray(m["fs"]).flat[0])
            half = int(round(fs))
            aw = np.asarray(m["Aw"], dtype=np.float64)
            pitch = np.asarray(m["pitch"], dtype=np.float64).ravel()
            aw_ma = np.column_stack([moving_avg_explicit(aw[:, j], half) for j in range(aw.shape[1])])
            odba = np.sum(np.abs(aw - aw_ma), axis=1)
            dpitch = pitch - moving_avg_explicit(pitch, half)
            draw = np.empty_like(pitch)
            draw[0] = 0.0
            draw[1:] = np.abs(pitch[1:] - pitch[:-1]) * fs

            # Split dives
            dives = []
            st = 0
            for i in range(1, len(t)):
                if t[i] - t[i - 1] > 600.0:
                    dives.append((t[st:i], z[st:i]))
                    st = i
            dives.append((t[st:], z[st:]))

            evs = []
            for td, zd in dives:
                mz = float(np.max(zd))
                if mz < 200.0:
                    continue
                im = int(np.argmax(zd))
                hi = 0.75 * mz
                for tl, zl in [(td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])]:
                    ok_z = zl <= hi
                    if int(np.sum(ok_z)) < 20:
                        continue
                    dt = np.diff(tl)
                    val = ok_z[:-1] & ok_z[1:]
                    if float(np.sum(dt[val])) < 60.0:
                        continue
                    for k in range(len(dt)):
                        if not (val[k] and dt[k] > 5.00):
                            continue
                        tk, tk1 = float(tl[k]), float(tl[k + 1])
                        if kind == "onset":
                            if tk - 15.0 < float(tl[0]):
                                continue
                            good = True
                            for j in range(k - 1, -1, -1):
                                if float(tl[j + 1]) <= tk - 15.0:
                                    break
                                if dt[j] > 2.50 or not (ok_z[j] and ok_z[j + 1]):
                                    good = False
                                    break
                            if not good:
                                continue
                            t0 = tk
                        else:
                            if tk1 + 15.0 > float(tl[-1]):
                                continue
                            good = True
                            for j in range(k + 1, len(dt)):
                                if float(tl[j]) >= tk1 + 15.0:
                                    break
                                if dt[j] > 2.50 or not (ok_z[j] and ok_z[j + 1]):
                                    good = False
                                    break
                            if not good:
                                continue
                            t0 = tk1
                        ro = ratio3(odba, t0, kind, fs, 0.0, False)
                        rd = ratio3(dpitch, t0, kind, fs, 0.0, True)
                        rr = ratio3(draw, t0, kind, fs, 0.0, False)
                        if ro is None or rd is None or rr is None:
                            continue
                        evs.append((*ro, *rd, *rr))
            if evs:
                n_ev += len(evs)
                tag_means.append(np.mean(np.array(evs, dtype=np.float64), axis=0))
        means = np.mean(np.array(tag_means, dtype=np.float64), axis=0)
        key_ref = "onset_primary" if kind == "onset" else "resume_mirror"
        assert n_ev == ref[key_ref]["n_events"], f"{kind} n_events mismatch: {n_ev} vs {ref[key_ref]['n_events']}"
        cols = [
            "odba_pre",
            "odba_post",
            "odba_step",
            "dpitch_pre",
            "dpitch_post",
            "dpitch_step",
            "raw_pre",
            "raw_post",
            "raw_step",
        ]
        for ci, c in enumerate(cols):
            diff = abs(float(means[ci]) - float(ref[key_ref][c]["mean"]))
            max_diff = max(max_diff, diff)
            print(f"CHECK S06 {kind:6s} {c:11s}: {means[ci]:+.12f} vs {ref[key_ref][c]['mean']:+.12f} (diff={diff:.3e})")

    # Independent Azores sw17_196a onset check (dive-clustered)
    wh = sio.loadmat(args.sw17_dir / "sw17_196a_data.mat", simplify_cells=True)["whale"]
    dv = sio.loadmat(args.sw17_dir / "sw17_196a_dive.mat", simplify_cells=True)["diving"]
    dive_means = []
    n_az = 0
    for w, d in zip(wh, dv):
        t = np.asarray(w["CLreg"], dtype=np.float64).ravel()
        z = np.asarray(w["CLreg_depth"], dtype=np.float64).ravel()
        bs = np.asarray(w["buzz_start"], dtype=np.float64).ravel()
        be = np.asarray(w["buzz_end"], dtype=np.float64).ravel()
        bz = [(float(a), float(b)) for a, b in zip(bs, be) if math.isfinite(a) and math.isfinite(b)]
        pitch = np.asarray(d["pitch_data"], dtype=np.float64).ravel()
        fs = float(np.asarray(d["depth_fs"]).flat[0])
        ds = float(np.asarray(d["dive_start"]).flat[0])
        de = ds + (len(pitch) - 1) / fs
        if len(t) < 2 or not np.any(np.isfinite(z)) or float(np.nanmax(z)) < 200.0 or not np.all(np.isfinite(pitch)):
            continue
        dp = pitch - moving_avg_explicit(pitch, int(round(fs)))
        dr = np.empty_like(pitch)
        dr[0] = 0.0
        dr[1:] = np.abs(pitch[1:] - pitch[:-1]) * fs
        im = int(np.nanargmax(z))
        hi = 0.75 * float(np.nanmax(z))
        evs = []
        for tl, zl in [(t[: im + 1], z[: im + 1]), (t[im:], z[im:])]:
            ok_z = np.isfinite(zl) & (zl <= hi)
            if int(np.sum(ok_z)) < 20:
                continue
            dt = np.diff(tl)
            val = ok_z[:-1] & ok_z[1:]
            if float(np.sum(dt[val])) < 60.0:
                continue
            for k in range(len(dt)):
                if not (val[k] and dt[k] > 5.00):
                    continue
                tk, tk1 = float(tl[k]), float(tl[k + 1])
                if any(b + 1.0 >= tk and a - 1.0 <= tk1 for a, b in bz):
                    continue
                if tk - 15.0 < max(float(tl[0]), ds) or tk + 5.0 > de:
                    continue
                good = True
                for j in range(k - 1, -1, -1):
                    if float(tl[j + 1]) <= tk - 15.0:
                        break
                    if dt[j] > 2.50 or not (ok_z[j] and ok_z[j + 1]):
                        good = False
                        break
                if not good:
                    continue
                rd = ratio3(dp, tk, "onset", fs, ds, True)
                rr = ratio3(dr, tk, "onset", fs, ds, False)
                if rd is not None and rr is not None:
                    evs.append((*rd, *rr))
        if evs:
            n_az += len(evs)
            dive_means.append(np.mean(np.array(evs, dtype=np.float64), axis=0))
    az_m = np.mean(np.array(dive_means, dtype=np.float64), axis=0)
    assert n_az == ref["g5_sw17_on_pooled"]["n_events"]
    for ci, c in enumerate(["dpitch_pre", "dpitch_post", "dpitch_step", "raw_pre", "raw_post", "raw_step"]):
        diff = abs(float(az_m[ci]) - float(ref["g5_sw17_on_pooled"][f"dive_{c}"]["mean"]))
        max_diff = max(max_diff, diff)
        print(f"CHECK AZ  onset  {c:11s}: {az_m[ci]:+.12f} vs {ref['g5_sw17_on_pooled'][f'dive_{c}']['mean']:+.12f} (diff={diff:.3e})")

    print(f"MAX ABS DIFF: {max_diff:.3e}")
    assert max_diff < 1e-9, f"Diff exceeded 1e-9: {max_diff}"


if __name__ == "__main__":
    main()
