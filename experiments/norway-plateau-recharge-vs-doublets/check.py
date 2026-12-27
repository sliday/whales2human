#!/usr/bin/env python3
"""Independent verification for experiments/norway-plateau-recharge-vs-doublets.

Zero imports from score.py. Independently recomputes equal-tag means via
np.linalg.lstsq for g_prev, g_next, g_sum, tw_est, low-alt g_sum, g_lag2,
and Part 3 g_sum_p / g_sum_s, asserting agreement to < 1e-9.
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


def _ols(Y: np.ndarray, X: np.ndarray) -> np.ndarray | None:
    Xc = X - X.mean(axis=0)
    Yc = Y - Y.mean(axis=0)
    xtx = Xc.T @ Xc
    if not math.isfinite(float(np.linalg.cond(xtx))) or float(np.linalg.cond(xtx)) >= 1e8:
        return None
    B, *_ = np.linalg.lstsq(Xc, Yc, rcond=None)
    return B if np.all(np.isfinite(B)) else None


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

    keys = ("g_prev", "g_next", "g_sum", "tw_est", "low_alt_g_sum", "g_lag2", "g_sum_p", "g_sum_s")
    acc: dict[str, dict[str, list[float]]] = {k: defaultdict(list) for k in keys}

    for tg in sorted(bt):
        mp = unpacked / f"C_table_{tg}.mat"
        if not mp.exists():
            continue
        m = scipy.io.loadmat(str(mp), simplify_cells=True)
        st = np.asarray(m["sfromtot"], dtype=float).ravel()
        pp = np.asarray(m["ppeak"], dtype=float).ravel()
        s90 = np.asarray(m["sel90"], dtype=float).ravel()
        ck = np.asarray(m["clipped"], dtype=np.int64).ravel()
        ok = np.isfinite(st)
        st, pp, s90, ck = st[ok], pp[ok], s90[ok], ck[ok]
        o = np.argsort(st, kind="stable")
        st, pp, s90, ck = st[o], pp[o], s90[o], ck[o]

        for r in bt[tg]:
            t0, du = _pf(r.get("sfromtot")), _pf(r.get("duration"))
            if t0 is None or du is None or du <= 0.0:
                continue
            i0, i1 = np.searchsorted(st, [t0, t0 + du + 0.01])
            ct, cp, cs, cc = st[i0:i1], pp[i0:i1], s90[i0:i1], ck[i0:i1]
            if len(ct) < 10:
                continue
            kp = np.r_[True, np.diff(ct) > 0.0]
            ct, cp, cs, cc = ct[kp], cp[kp], cs[kp], cc[kp]
            if len(ct) < 10:
                continue
            ici = np.diff(ct)
            n = len(ici)
            med = np.empty(n, dtype=float)
            med[0] = float(np.median(ici[:3]))
            med[1] = float(np.median(ici[:4]))
            med[2 : n - 2] = np.sort(np.lib.stride_tricks.sliding_window_view(ici, 5), axis=1)[:, 2]
            med[n - 2] = float(np.median(ici[n - 4 :]))
            med[n - 1] = float(np.median(ici[n - 3 :]))
            rt = 1.0 / med
            tm = 0.5 * (ct[:-1] + ct[1:])
            hi = np.flatnonzero(rt >= 0.75 * float(np.percentile(rt, 90)))
            if len(hi) == 0:
                continue
            ps, pe = float(tm[hi[0]]), float(tm[hi[-1]])
            mm = len(ct)
            ti = ct[2 : mm - 2]
            im2 = ct[1 : mm - 3] - ct[0 : mm - 4]
            ipr = ct[2 : mm - 2] - ct[1 : mm - 3]
            inx = ct[3 : mm - 1] - ct[2 : mm - 2]
            ip2 = ct[4:mm] - ct[3 : mm - 1]
            pm1, pi, pp1, pp2 = cp[1 : mm - 3], cp[2 : mm - 2], cp[3 : mm - 1], cp[4:mm]
            km1, ki, kp1, kp2 = cc[1 : mm - 3], cc[2 : mm - 2], cc[3 : mm - 1], cc[4:mm]
            sm1, si, sp1 = cs[1 : mm - 3], cs[2 : mm - 2], cs[3 : mm - 1]
            mk = (
                (ti >= ps) & (ti <= pe)
                & (im2 >= 0.005) & (im2 <= 0.15)
                & (ipr >= 0.005) & (ipr <= 0.15)
                & (inx >= 0.005) & (inx <= 0.15)
                & (ip2 >= 0.005) & (ip2 <= 0.15)
                & (km1 == 0) & (ki == 0) & (kp1 == 0)
                & np.isfinite(pm1) & np.isfinite(pi) & np.isfinite(pp1)
                & (np.abs(np.log10(ipr / im2)) <= 0.25)
                & (np.abs(np.log10(inx / ipr)) <= 0.25)
                & (np.abs(np.log10(ip2 / inx)) <= 0.25)
            )
            if int(mk.sum()) < 30:
                continue
            X = np.column_stack([pi[mk], pm1[mk], pp1[mk], 1000.0 * im2[mk], 1000.0 * ip2[mk]])
            Y = 10000.0 * np.column_stack([ipr[mk], inx[mk], ipr[mk] + inx[mk]])
            B = _ols(Y, X)
            if B is None:
                continue
            acc["g_prev"][tg].append(float(B[0, 0]))
            acc["g_next"][tg].append(float(B[0, 1]))
            acc["g_sum"][tg].append(float(B[0, 2]))
            acc["tw_est"][tg].append(0.5 * (float(B[0, 1]) - float(B[0, 0])))
            a, b = ipr[mk], inx[mk]
            if float(np.std(a)) > 1e-12 and float(np.std(b)) > 1e-12:
                ac, bc = a - a.mean(), b - b.mean()
                if float((ac @ bc) / math.sqrt(float(ac @ ac) * float(bc @ bc))) > -0.20:
                    acc["low_alt_g_sum"][tg].append(float(B[0, 2]))
            m2 = mk & (kp2 == 0) & np.isfinite(pp2)
            if int(m2.sum()) >= 30:
                B2 = _ols(10000.0 * ip2[m2][:, None], np.column_stack([pi[m2], pm1[m2], pp1[m2], pp2[m2], 1000.0 * im2[m2]]))
                if B2 is not None:
                    acc["g_lag2"][tg].append(float(B2[0, 0]))
            ms = mk & np.isfinite(sm1) & np.isfinite(si) & np.isfinite(sp1)
            if int(ms.sum()) >= 30:
                Xs = np.column_stack([pi[ms], si[ms], pm1[ms], sm1[ms], pp1[ms], sp1[ms], 1000.0 * im2[ms], 1000.0 * ip2[ms]])
                Bs = _ols(10000.0 * (ipr[ms] + inx[ms])[:, None], Xs)
                if Bs is not None:
                    acc["g_sum_p"][tg].append(float(Bs[0, 0]))
                    acc["g_sum_s"][tg].append(float(Bs[1, 0]))

    targets = {
        "g_prev": res["part1_primary"]["g_prev"]["mean"],
        "g_next": res["part1_primary"]["g_next"]["mean"],
        "g_sum": res["part1_primary"]["g_sum"]["mean"],
        "tw_est": res["part1_primary"]["tw_est"]["mean"],
        "low_alt_g_sum": res["part2_alternation_and_lag2"]["low_alt"]["g_sum"]["mean"],
        "g_lag2": res["part2_alternation_and_lag2"]["g_lag2"]["mean"],
        "g_sum_p": res["part3_ppeak_vs_sel90"]["g_sum_p"]["mean"],
        "g_sum_s": res["part3_ppeak_vs_sel90"]["g_sum_s"]["mean"],
    }
    diffs = {k: abs(float(np.mean([float(np.mean(acc[k][tg])) for tg in sorted(acc[k])])) - exp) for k, exp in targets.items()}
    mx = max(diffs.values())
    print("DIFFS:", {k: f"{v:.3e}" for k, v in diffs.items()})
    print(f"MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-9, f"Check failed: {mx}"


if __name__ == "__main__":
    main()
