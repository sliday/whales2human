#!/usr/bin/env python3
"""Independent zero-import verifier for norway-s243c-terminal-mechanism.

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


def seg(t: np.ndarray, pp: np.ndarray, s9: np.ndarray) -> dict | None:
    if t.size < 11:
        return None
    dt = np.diff(t)
    vi = np.flatnonzero(dt > 1e-6)
    if vi.size < 10:
        return None
    tl, tr = t[vi], t[vi + 1]
    r = 1.0 / dt[vi]
    sm = rmed5(r)
    p90 = float(np.percentile(sm, 90.0))
    mr = float(np.median(r))
    if p90 <= 0 or mr <= 0:
        return None
    hi = np.flatnonzero(sm >= 0.70 * p90)
    if hi.size == 0:
        return None
    a, b = int(hi[0]), int(hi[-1])
    ps, pe = int(vi[a]), int(vi[b]) + 1
    ppp = float(np.median(pp[ps : pe + 1]))
    ps9 = float(np.median(s9[ps : pe + 1]))
    dpp_t = float(np.median(pp[pe + 1 :])) - ppp if pp.size - (pe + 1) >= 2 else None
    return {
        "ramp": float(tl[a] - tl[0]), "plat": float(tr[b] - tl[a]), "term": float(tr[-1] - tr[b]),
        "mr": mr, "p90": p90, "plat_pp": ppp, "plat_s90": ps9,
        "last5_dpp": float(np.median(pp[-5:])) - ppp,
        "last5_ds90": float(np.median(s9[-5:])) - ps9,
        "dpp_term": dpp_t,
    }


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
                pp = np.asarray(m["ppeak"], dtype=np.float64).ravel()
                s9 = np.asarray(m["sel90"], dtype=np.float64).ravel()
                ok = np.isfinite(t) & np.isfinite(pp) & np.isfinite(s9)
                t, pp, s9 = t[ok], pp[ok], s9[ok]
                ord_i = np.argsort(t, kind="mergesort")
                clicks[ind] = (t[ord_i], pp[ord_i], s9[ord_i])

    bmap = collections.defaultdict(list)
    for r in brows:
        bmap[r["ind"]].append(r)

    recs = []
    for ind, rs in sorted(bmap.items()):
        rs.sort(key=lambda r: float(r["sfromtot"]))
        ta, pa, sa = clicks[ind]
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
            i0 = int(np.searchsorted(ta, sk - 1e-3, side="left"))
            i1 = int(np.searchsorted(ta, sk + dur + 1e-3, side="right"))
            sp = seg(ta[i0:i1], pa[i0:i1], sa[i0:i1])
            if sp is None:
                continue
            recs.append({
                "ind": ind, "dive_id": dids[k],
                "bt": (a.get("buzztype") or "NA").strip() or "NA",
                "log_next_ibi": math.log(ibi_n),
                "log_pause_pos": math.log(pause) if pause > 0 else None,
                "log1p_ramp": math.log1p(sp["ramp"]), "log1p_plat": math.log1p(sp["plat"]), "log1p_term": math.log1p(sp["term"]),
                "depth_m": dep, "log_mrate": math.log(sp["mr"]), "log_xrate": math.log(sp["p90"]),
                "log_odba": math.log(odba), "abs_vs": abs(vs),
                "log_pv": math.log(pv + 1e-4), "log_hv": math.log(hv + 1e-4),
                "plat_pp": sp["plat_pp"], "plat_s90": sp["plat_s90"],
                "last5_dpp": sp["last5_dpp"], "last5_ds90": sp["last5_ds90"],
                "dpp_term": sp["dpp_term"],
            })

    base = ["log1p_ramp", "log1p_plat", "log1p_term", "depth_m", "log_mrate", "log_xrate", "log_odba", "abs_vs", "log_pv", "log_hv"]
    m1pp = base + ["plat_pp", "last5_dpp"]
    m1s9 = base + ["plat_s90", "last5_ds90"]
    tg2 = [r for r in recs if r["dpp_term"] is not None]
    ref = json.load(open(args.results_json, encoding="utf-8"))

    r_pp = fe_lstsq(recs, m1pp, "log_next_ibi", "ind")
    r_pp_d = fe_lstsq(recs, m1pp, "log_next_ibi", "dive_id")
    r_s9 = fe_lstsq(recs, m1s9, "log_next_ibi", "ind")
    r_ppos = fe_lstsq([r for r in recs if r["log_pause_pos"] is not None], m1pp, "log_pause_pos", "ind")
    r_m2 = fe_lstsq(tg2, base, "dpp_term", "ind")
    r_m2_d = fe_lstsq(tg2, base, "dpp_term", "dive_id")
    r_deep = fe_lstsq([r for r in recs if r["bt"] == "deep"], m1pp, "log_next_ibi", "ind")

    checks = [
        ("n_eligible_pairs", float(len(recs)), float(ref["counts"]["eligible_pairs"])),
        ("n_term_ge2", float(len(tg2)), float(ref["counts"]["n_term_ge2"])),
        ("m1_pp_term", r_pp["log1p_term"], ref["primary"]["m1_pp"]["beta"]["log1p_term"]),
        ("m1_pp_last5_dpp", r_pp["last5_dpp"], ref["primary"]["m1_pp"]["beta"]["last5_dpp"]),
        ("m1_pp_dive_term", r_pp_d["log1p_term"], ref["primary"]["m1_pp_dive"]["beta"]["log1p_term"]),
        ("m1_s90_term", r_s9["log1p_term"], ref["primary"]["m1_s90"]["beta"]["log1p_term"]),
        ("ppos_pp_last5_dpp", r_ppos["last5_dpp"], ref["primary"]["ppos_pp_ind"]["beta"]["last5_dpp"]),
        ("m2_dpp_ind_term", r_m2["log1p_term"], ref["primary"]["m2_dpp_ind"]["beta"]["log1p_term"]),
        ("m2_dpp_dive_term", r_m2_d["log1p_term"], ref["primary"]["m2_dpp_dive"]["beta"]["log1p_term"]),
        ("m3_deep_term", r_deep["log1p_term"], ref["m3_strata"]["deep"]["ibi_pp"]["beta"]["log1p_term"]),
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
