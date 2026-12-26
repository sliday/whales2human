#!/usr/bin/env python3
"""Independent verification for experiments/azores-within-buzz-and-handoff.

Zero imports from score.py. Independently verifies SHA-256 digests and
recomputes Part 1A vz_pr, Part 1B dp_pr, Part 2A beta_ramp & beta_diff,
and Part 2B mediated vertical_speed diff & log_pause diff to < 1e-9.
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


def _sha(p: Path) -> str:
    return hashlib.file_digest(p.open("rb"), "sha256").hexdigest()


def _z(rows: list[dict], cols: list[str]) -> None:
    for c in cols:
        a = np.array([r[c] for r in rows], dtype=float)
        mu, sd = float(a.mean()), float(a.std(ddof=0))
        for r in rows:
            r[f"z_{c}"] = (r[c] - mu) / sd


def _fe(rows: list[dict], yk: str, xks: list[str]) -> np.ndarray:
    g = defaultdict(list)
    for r in rows:
        g[r["d"]].append(r)
    ys, xs = [], []
    for k in sorted(g):
        ds = g[k]
        if len(ds) < 2:
            continue
        y = np.array([d[yk] for d in ds], dtype=float)
        x = np.column_stack([np.array([d[c] for d in ds], dtype=float) for c in xks])
        ys.append(y - y.mean())
        xs.append(x - x.mean(axis=0))
    b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
    return b


def _multi(rows: list[dict]) -> list[dict]:
    cnt = defaultdict(int)
    for r in rows:
        cnt[r["d"]] += 1
    return [r for r in rows if cnt[r["d"]] >= 2]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sw-dir", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    for fn, exp in res["checksums"].items():
        assert _sha(args.sw_dir / fn) == exp, f"Checksum mismatch: {fn}"

    bz = scipy.io.loadmat(str(args.sw_dir / "sw17_196a_buzz.mat"), simplify_cells=True)["buzz"]
    wh = scipy.io.loadmat(str(args.sw_dir / "sw17_196a_data.mat"), simplify_cells=True)["whale"]
    dv = scipy.io.loadmat(str(args.sw_dir / "sw17_196a_dive.mat"), simplify_cells=True)["diving"]
    ec = scipy.io.loadmat(str(args.sw_dir / "sw17_196a_echo.mat"), simplify_cells=True)["echo"]

    rows = []
    vz_d = defaultdict(list)
    dp_d = defaultdict(list)
    for b in bz:
        cl = np.sort(np.asarray(b["CLbz"], dtype=float).ravel())
        cl = cl[np.isfinite(cl)]
        if len(cl) < 6:
            continue
        ici = np.diff(cl)
        cl = np.r_[cl[0], cl[1:][ici > 0]]
        ici = np.diff(cl)
        n = len(ici)
        if n < 5:
            continue
        med = np.empty(n, dtype=float)
        med[0] = float(np.median(ici[:3]))
        med[1] = float(np.median(ici[:4]))
        med[2 : n - 2] = np.median(np.lib.stride_tricks.sliding_window_view(ici, 5), axis=1)
        med[n - 2] = float(np.median(ici[n - 4 :]))
        med[n - 1] = float(np.median(ici[n - 3 :]))
        rt = 1.0 / med
        tm = 0.5 * (cl[:-1] + cl[1:])
        hi = np.flatnonzero(rt >= 0.75 * float(np.percentile(rt, 90)))
        if len(hi) == 0:
            continue
        t0, t1 = float(cl[0]), float(cl[-1])
        ps, pe = float(tm[hi[0]]), float(tm[hi[-1]])
        rm, pl, te, pr = ps - t0, pe - ps, t1 - pe, t1 - ps

        dn = int(b["dive_no"]) - 1
        d, w, e = dv[dn], wh[dn], ec[dn]
        bs, be = float(b["start"]), float(b["end"])
        clreg = np.sort(np.asarray(w["CLreg"], dtype=float).ravel())
        clreg = clreg[np.isfinite(clreg)]
        aft = clreg[clreg > be]
        if len(aft) == 0:
            continue
        pau = float(aft[0] - be)
        fs, ds0 = float(d["depth_fs"]), float(d["dive_start"])
        dep = np.asarray(d["depth_data"], dtype=float).ravel()
        pit = np.asarray(d["pitch_data"], dtype=float).ravel()
        i0 = max(0, int(round((bs - ds0) * fs)))
        i1 = min(len(dep), int(round((be - ds0) * fs)))
        if i1 - i0 < 2:
            continue
        dz = np.abs(np.diff(dep[i0:i1])) * fs
        dz = dz[np.isfinite(dz)]
        if len(dz) < 2:
            continue
        p0 = max(0, int(round((bs - 10.0 - ds0) * fs)))
        p1 = min(len(dep), int(round((bs - 2.0 - ds0) * fs)))
        pv = None
        if p1 - p0 >= 2:
            pz = np.abs(np.diff(dep[p0:p1])) * fs
            pz = pz[np.isfinite(pz)]
            if len(pz) >= 2:
                pv = float(pz.mean())
        dep_v = float(b["depth"])
        if not math.isfinite(dep_v) or rm <= 0.0 or pr <= 0.0 or pau < 0.0:
            continue

        # Within-buzz step=10
        j0 = max(0, int(round((t0 - ds0) * fs)))
        j1 = min(len(dep), int(round((t1 - ds0) * fs)))
        idx = np.arange(j0, j1, 10)
        if len(idx) >= 3:
            vzb = np.abs(np.diff(dep[idx])) / (10.0 / fs)
            dpb = np.abs(np.diff(pit[idx])) / (10.0 / fs)
            tiv = ds0 + 0.5 * (idx[:-1] + idx[1:]) / fs
            ok = np.isfinite(vzb) & np.isfinite(dpb)
            if int(ok.sum()) >= 2:
                vzb, dpb, tiv = vzb[ok], dpb[ok], tiv[ok]
                mr, mp = tiv < ps, (tiv >= ps) & (tiv <= pe)
                if np.any(mr) and np.any(mp):
                    vz_d[str(int(b["dive_no"]))].append(float(vzb[mp].mean() - vzb[mr].mean()))
                    dp_d[str(int(b["dive_no"]))].append(float(dpb[mp].mean() - dpb[mr].mean()))

        # Raw pre-buzz prey trace
        tw = None
        po = e["prey"]
        if isinstance(po, (list, np.ndarray)) and np.ndim(po) >= 1:
            trs = [po] if (isinstance(po, np.ndarray) and po.dtype != object and po.ndim == 2) else po
            bl = None
            for tr in trs:
                a = np.asarray(tr, dtype=float)
                if a.ndim == 2 and a.shape[0] >= 1 and a.shape[1] >= 2:
                    t_e, t_w = float(a[-1, 0]), float(a[-1, 1])
                    if math.isfinite(t_e) and math.isfinite(t_w) and t_w > 0.0 and 0.0 <= bs - t_e <= 30.0:
                        if bl is None or (bs - t_e) < bl:
                            bl, tw = bs - t_e, t_w

        rows.append(
            {
                "d": str(int(b["dive_no"])),
                "lr": math.log(rm),
                "lpr": math.log(pr),
                "ld": math.log(rm) - math.log(pr),
                "lpl": math.log(pl) if pl > 0.0 else None,
                "lte": math.log(te) if te > 0.0 else None,
                "dep": dep_v,
                "lpa": math.log1p(pau),
                "vs": float(dz.mean()),
                "pv": pv,
                "lt": math.log(tw) if tw is not None else None,
            }
        )

    vz_m = float(np.mean([float(np.mean(vz_d[k])) for k in sorted(vz_d)]))
    dp_m = float(np.mean([float(np.mean(dp_d[k])) for k in sorted(dp_d)]))

    s2a = [dict(r) for r in _multi([r for r in rows if r["lt"] is not None and r["pv"] is not None])]
    _z(s2a, ["lt", "dep", "pv"])
    b_r = _fe(s2a, "lr", ["z_lt", "z_dep", "z_pv"])
    b_d = _fe(s2a, "ld", ["z_lt", "z_dep", "z_pv"])

    ss = [dict(r) for r in _multi([r for r in rows if r["lt"] is not None])]
    _z(ss, ["lr", "lpr", "dep", "lpa", "lt"])
    b_vs = _fe(ss, "vs", ["z_lr", "z_lpr", "z_dep", "z_lpa", "z_lt"])

    sp = [dict(r) for r in _multi([r for r in rows if r["lt"] is not None and r["lpl"] is not None and r["lte"] is not None])]
    _z(sp, ["lr", "lpl", "lte", "dep", "lt"])
    b_pa = _fe(sp, "lpa", ["z_lr", "z_lpl", "z_lte", "z_dep", "z_lt"])

    diffs = {
        "vz_pr": abs(vz_m - res["part1_within_buzz"]["vz_pr"]["mean"]),
        "dp_pr": abs(dp_m - res["part1_within_buzz"]["dp_pr"]["mean"]),
        "beta_ramp": abs(float(b_r[0]) - res["part2_handoff"]["test2a_ramp"]["coefs"]["z_log_twtt"]["est"]),
        "beta_diff": abs(float(b_d[0]) - res["part2_handoff"]["test2a_diff"]["coefs"]["z_log_twtt"]["est"]),
        "spd_med_diff": abs(float(b_vs[1] - b_vs[0]) - res["part2_handoff"]["test2b_speed_med"]["diff"]["est"]),
        "pau_med_diff": abs(float(b_pa[2] - b_pa[1]) - res["part2_handoff"]["test2b_pause_med"]["diff"]["est"]),
    }
    mx = max(diffs.values())
    print("DIFFS:", {k: f"{v:.3e}" for k, v in diffs.items()})
    print(f"MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-9, f"Check failed: {mx}"


if __name__ == "__main__":
    main()
