#!/usr/bin/env python3
"""Independent verification for experiments/norway-buzz-agc-vs-depletion.

Zero imports from score.py. Uses np.linalg.lstsq (independent solver) to
recompute equal-tag means of b_ici, b_time, d_plat, d_plat_adj, b_ici_plat,
b_time_plat, and b_fd and asserts agreement with results.json to < 1e-9.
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
import scipy.io


def _sha(p: Path) -> str:
    return hashlib.file_digest(p.open("rb"), "sha256").hexdigest()


def _pf(v: str | None) -> float | None:
    if v is None or v in ("", "NA", "NaN"):
        return None
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def _ols(y: np.ndarray, X: np.ndarray) -> np.ndarray | None:
    yc = y - y.mean()
    Xc = X - X.mean(axis=0)
    if float(yc @ yc) <= 0.0:
        return None
    xtx = Xc.T @ Xc
    if not math.isfinite(float(np.linalg.cond(xtx))) or float(np.linalg.cond(xtx)) >= 1e8:
        return None
    b, *_ = np.linalg.lstsq(Xc, yc, rcond=None)
    return b if np.all(np.isfinite(b)) else None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s243c-dir", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    for fn in ("Data_Sheet_1.ZIP", "data_sheet_2.zip", "data_sheet_3.zip"):
        assert _sha(args.s243c_dir / fn) == res["checksums"][fn], f"SHA mismatch: {fn}"

    unpacked = args.s243c_dir / "unpacked"
    bt = defaultdict(list)
    with (unpacked / "IsojunnoMiller_2018_btab.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("ind") and r["ind"] != "NA":
                bt[r["ind"]].append(r)

    keys = ("b_ici", "b_time", "d_plat", "d_plat_adj", "b_ici_plat", "b_time_plat", "b_fd")
    acc: dict[str, dict[str, list[float]]] = {k: defaultdict(list) for k in keys}

    for tg in sorted(bt):
        mp = unpacked / f"C_table_{tg}.mat"
        if not mp.exists():
            continue
        m = scipy.io.loadmat(str(mp), simplify_cells=True)
        st = np.asarray(m["sfromtot"], dtype=float).ravel()
        pp = np.asarray(m["ppeak"], dtype=float).ravel()
        cl = np.asarray(m["clipped"], dtype=np.int64).ravel()
        ok = np.isfinite(st)
        st, pp, cl = st[ok], pp[ok], cl[ok]
        o = np.argsort(st, kind="stable")
        st, pp, cl = st[o], pp[o], cl[o]

        for r in bt[tg]:
            t0, du = _pf(r.get("sfromtot")), _pf(r.get("duration"))
            if t0 is None or du is None or du <= 0.0:
                continue
            i0, i1 = np.searchsorted(st, [t0, t0 + du + 0.01])
            ct, cp, ck = st[i0:i1], pp[i0:i1], cl[i0:i1]
            if len(ct) < 6:
                continue
            kp = np.r_[True, np.diff(ct) > 0.0]
            ct, cp, ck = ct[kp], cp[kp], ck[kp]
            ici = np.diff(ct)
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
            tm = 0.5 * (ct[:-1] + ct[1:])
            hi = np.flatnonzero(rt >= 0.75 * float(np.percentile(rt, 90)))
            if len(hi) == 0:
                continue
            ps, pe = float(tm[hi[0]]), float(tm[hi[-1]])
            dur = float(ct[-1] - ct[0])
            if dur <= 0.0:
                continue
            tv, yv, cv = ct[1:], cp[1:], ck[1:]
            u = (tv - ct[0]) / dur
            li = np.log10(ici)
            val = (ici > 0.0) & (ici <= 0.5) & (cv == 0) & np.isfinite(yv)
            if int(val.sum()) < 10:
                continue
            vr = val & (tv < ps)
            vp = val & (tv >= ps) & (tv <= pe)
            vt = val & (tv > pe)
            if int(val.sum()) >= 30 and int(vr.sum()) >= 5 and int(vp.sum()) >= 10 and int(vt.sum()) >= 5 and float(np.std(li[val])) >= 0.05:
                ip = ((tv >= ps) & (tv <= pe))[val].astype(float)
                it = (tv > pe)[val].astype(float)
                b0 = _ols(yv[val], np.column_stack([ip, it]))
                b1 = _ols(yv[val], np.column_stack([li[val], u[val], ip, it]))
                if b0 is not None and b1 is not None:
                    acc["d_plat"][tg].append(float(b0[0]))
                    acc["b_ici"][tg].append(float(b1[0]))
                    acc["b_time"][tg].append(float(b1[1]))
                    acc["d_plat_adj"][tg].append(float(b1[2]))
            if int(vp.sum()) >= 10 and float(np.std(li[vp])) >= 0.02:
                tp = tv[vp]
                sp = float(tp[-1] - tp[0])
                if sp > 0.0:
                    bp = _ols(yv[vp], np.column_stack([li[vp], (tp - tp[0]) / sp]))
                    if bp is not None:
                        acc["b_ici_plat"][tg].append(float(bp[0]))
                        acc["b_time_plat"][tg].append(float(bp[1]))
            if len(yv) - 1 >= 20:
                pok = val[:-1] & val[1:]
                if int(pok.sum()) >= 20:
                    dp = np.diff(yv)[pok]
                    dL = np.diff(li)[pok]
                    dLc = dL - dL.mean()
                    if float(dLc @ dLc) / len(dLc) > 1e-8:
                        acc["b_fd"][tg].append(float((dLc @ (dp - dp.mean())) / (dLc @ dLc)))

    targets = {
        "b_ici": res["part1_joint"]["b_ici"]["mean"],
        "b_time": res["part1_joint"]["b_time"]["mean"],
        "d_plat": res["part1_joint"]["d_plat"]["mean"],
        "d_plat_adj": res["part1_joint"]["d_plat_adj"]["mean"],
        "b_ici_plat": res["part2_within_phase"]["b_ici_plat"]["mean"],
        "b_time_plat": res["part2_within_phase"]["b_time_plat"]["mean"],
        "b_fd": res["part3_fd_and_lag"]["b_fd"]["mean"],
    }
    diffs = {}
    for k, exp in targets.items():
        got = float(np.mean([float(np.mean(acc[k][tg])) for tg in sorted(acc[k])]))
        diffs[k] = abs(got - exp)
    mx = max(diffs.values())
    print("DIFFS:", {k: f"{v:.3e}" for k, v in diffs.items()})
    print(f"MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-9, f"Check failed: {mx}"


if __name__ == "__main__":
    main()
