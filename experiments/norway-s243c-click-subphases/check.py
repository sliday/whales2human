#!/usr/bin/env python3
"""Independent zero-import verifier for norway-s243c-click-subphases.

Does NOT import score.py. Reads Data_Sheet_1.ZIP (btab.csv only),
data_sheet_2.zip, and data_sheet_3.zip directly and checks 10 headline
quantities via numpy.linalg.lstsq.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import os
import zipfile

import numpy as np
import scipy.io

SHA1 = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
SHA2 = "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476"
SHA3 = "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4"
BAD = {"", "NA", "NaN", "nan", "Inf", "-Inf", "inf", "-inf"}


def pf(s: str | None) -> float | None:
    if s is None or s in BAD:
        return None
    v = float(s)
    return v if math.isfinite(v) else None


def rmed5(x: np.ndarray) -> np.ndarray:
    m = x.size
    out = np.empty(m, dtype=np.float64)
    for i in range(m):
        out[i] = float(np.median(x[max(0, i - 2) : min(m, i + 3)]))
    return out


def seg(t: np.ndarray) -> tuple[float, float, float, float, float] | None:
    if t.size < 11:
        return None
    dt = np.diff(t)
    ok = dt > 1e-6
    if int(ok.sum()) < 10:
        return None
    tl = t[:-1][ok]
    tr = t[1:][ok]
    r = 1.0 / dt[ok]
    sm = rmed5(r)
    p90 = float(np.percentile(sm, 90.0))
    mr = float(np.median(r))
    if p90 <= 0 or mr <= 0:
        return None
    hi = np.flatnonzero(sm >= 0.70 * p90)
    if hi.size == 0:
        return None
    a, b = int(hi[0]), int(hi[-1])
    return (float(tl[a] - tl[0]), float(tr[b] - tl[a]), float(tr[-1] - tr[b]), mr, p90)


def fe_lstsq(recs: list[dict], cols: list[str], yk: str, fe: str = "ind") -> dict[str, float]:
    dc = collections.Counter(r["ind"] for r in recs)
    grps = collections.defaultdict(list)
    for r in recs:
        grps[r[fe]].append(r)
    xs, ys = [], []
    for _, rs in sorted(grps.items()):
        if len(rs) < 2:
            continue
        w = np.array([1.0 / dc[r["ind"]] for r in rs], dtype=np.float64)
        sw = np.sqrt(w)
        Xm = np.array([[r[c] for c in cols] for r in rs], dtype=np.float64)
        ym = np.array([r[yk] for r in rs], dtype=np.float64)
        Xm = Xm - (w @ Xm) / w.sum()
        ym = ym - (w @ ym) / w.sum()
        xs.append(Xm * sw[:, None])
        ys.append(ym * sw)
    b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
    return {c: float(b[i]) for i, c in enumerate(cols)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ds1", default=os.environ.get("S101B_ZIP", ""))
    ap.add_argument("--ds2", default=os.environ.get("S243C_DS2", ""))
    ap.add_argument("--ds3", default=os.environ.get("S243C_DS3", ""))
    ap.add_argument("--results-json", required=True)
    args = ap.parse_args()
    assert hashlib.sha256(open(args.ds1, "rb").read()).hexdigest() == SHA1
    assert hashlib.sha256(open(args.ds2, "rb").read()).hexdigest() == SHA2
    assert hashlib.sha256(open(args.ds3, "rb").read()).hexdigest() == SHA3

    with zipfile.ZipFile(args.ds1) as z:
        brows = [r for r in csv.DictReader(io.StringIO(z.read("IsojunnoMiller_2018_btab.csv").decode("utf-8-sig"))) if pf(r.get("sfromtot")) is not None]
    clicks = {}
    for zp in (args.ds2, args.ds3):
        with zipfile.ZipFile(zp) as z:
            for fn in z.namelist():
                if not fn.endswith(".mat"):
                    continue
                ind = fn.replace("C_table_", "").replace(".mat", "")
                m = scipy.io.loadmat(io.BytesIO(z.read(fn)), struct_as_record=False, squeeze_me=True)
                t = np.asarray(m["sfromtot"], dtype=np.float64).ravel()
                t = t[np.isfinite(t)]
                t.sort()
                clicks[ind] = t

    bmap = collections.defaultdict(list)
    for r in brows:
        bmap[r["ind"]].append(r)

    recs = []
    for ind, rs in sorted(bmap.items()):
        rs.sort(key=lambda r: float(r["sfromtot"]))
        tall = clicks[ind]
        dids = []
        di = 0
        pe = None
        for r in rs:
            s, d = float(r["sfromtot"]), float(r["duration"])
            if pe is None or s - pe > 600.0:
                di += 1
            dids.append(f"{ind}_d{di}")
            pe = s + d
        for k in range(len(rs) - 1):
            a, b = rs[k], rs[k + 1]
            vals = [pf(a.get("duration")), pf(a.get("pausedurl")), pf(b.get("IBI")),
                    pf(a.get("depth_mean")), pf(a.get("odba_rms")), pf(a.get("vspeed_mean")),
                    pf(a.get("pitch_var")), pf(a.get("head_var"))]
            if any(v is None for v in vals):
                continue
            dur, pause, ibi_n, dep, odba, vs, pv, hv = vals
            if dur <= 0 or pause < 0 or odba <= 0 or pv < 0 or hv < 0 or ibi_n <= 0:
                continue
            ttnb = pause + ibi_n
            if ttnb <= 0 or ttnb > 600.0:
                continue
            sk = float(a["sfromtot"])
            i0 = int(np.searchsorted(tall, sk - 1e-3, side="left"))
            i1 = int(np.searchsorted(tall, sk + dur + 1e-3, side="right"))
            sp = seg(tall[i0:i1])
            if sp is None:
                continue
            dn = pf(b.get("duration"))
            recs.append({
                "ind": ind, "dive_id": dids[k], "same_dive": dids[k] == dids[k + 1],
                "ramp_s": sp[0], "plat_s": sp[1], "term_s": sp[2],
                "log1p_ramp": math.log1p(sp[0]), "log1p_plat": math.log1p(sp[1]), "log1p_term": math.log1p(sp[2]),
                "log_dur": math.log1p(dur), "pausedurl": pause,
                "log_pause_pos": math.log(pause) if pause > 0 else None,
                "log_next_ibi": math.log(ibi_n), "depth_m": dep,
                "log_mrate": math.log(sp[3]), "log_xrate": math.log(sp[4]),
                "log_odba": math.log(odba), "abs_vs": abs(vs),
                "log_pv": math.log(pv + 1e-4), "log_hv": math.log(hv + 1e-4),
                "ldn": math.log1p(dn) if (dn is not None and dn > 0) else None,
            })

    cand = [r for r in recs if r["same_dive"] and r["ldn"] is not None]
    dc = collections.Counter(r["dive_id"] for r in cand)
    c4 = [dict(r) for r in cand if dc[r["dive_id"]] >= 2]
    for src, dst in [("log_dur", "zd_k"), ("ldn", "zd_n")]:
        arr = np.array([r[src] for r in c4], dtype=np.float64)
        mu, sd = float(arr.mean()), float(arr.std(ddof=0))
        for r, v in zip(c4, arr):
            r[dst] = (v - mu) / sd

    ctrl = ["depth_m", "log_mrate", "log_xrate", "log_odba", "abs_vs", "log_pv", "log_hv"]
    xc = ["log1p_ramp", "log1p_plat", "log1p_term"] + ctrl
    c3c = ["ramp_s", "plat_s", "term_s"] + ctrl
    c4c = ["zd_k"] + ctrl
    ref = json.load(open(args.results_json, encoding="utf-8"))

    ii = fe_lstsq(recs, xc, "log_next_ibi", "ind")
    idv = fe_lstsq(recs, xc, "log_next_ibi", "dive_id")
    ppos = [r for r in recs if r["log_pause_pos"] is not None]
    pi = fe_lstsq(ppos, xc, "log_pause_pos", "ind")
    pdv = fe_lstsq(ppos, xc, "log_pause_pos", "dive_id")
    c3 = fe_lstsq([r for r in recs if r["pausedurl"] <= 60.0], c3c, "pausedurl", "ind")
    c4d = fe_lstsq(c4, c4c, "zd_n", "dive_id")

    checks = [
        ("n_eligible_pairs", float(len(recs)), float(ref["counts"]["eligible_pairs"])),
        ("ibi_ind_term", ii["log1p_term"], ref["primary"]["ibi_ind"]["beta"]["log1p_term"]),
        ("ibi_ind_depth", ii["depth_m"], ref["primary"]["ibi_ind"]["beta"]["depth_m"]),
        ("ibi_dive_term", idv["log1p_term"], ref["primary"]["ibi_dive"]["beta"]["log1p_term"]),
        ("ppos_ind_term", pi["log1p_term"], ref["primary"]["ppos_ind"]["beta"]["log1p_term"]),
        ("ppos_ind_ramp", pi["log1p_ramp"], ref["primary"]["ppos_ind"]["beta"]["log1p_ramp"]),
        ("ppos_dive_term", pdv["log1p_term"], ref["primary"]["ppos_dive"]["beta"]["log1p_term"]),
        ("c3_pause_term_s", c3["term_s"], ref["primary"]["c3_pause"]["beta"]["term_s"]),
        ("c3_pause_ramp_s", c3["ramp_s"], ref["primary"]["c3_pause"]["beta"]["ramp_s"]),
        ("c4_dur_dive", c4d["zd_k"], ref["primary"]["c4_dur_dive"]["beta"]["z_log_dur_k"]),
    ]
    md = 0.0
    for name, got, exp in checks:
        df = abs(got - exp)
        md = max(md, df)
        print(f"  {name}: check={got:.15g} ref={exp:.15g} diff={df:.3e}")
    print(f"CHECKED {len(checks)} quantities | MAX ABS DIFF: {md:.3e}")
    assert md < 1e-12, f"Diff exceeded 1e-12: {md}"


if __name__ == "__main__":
    main()
