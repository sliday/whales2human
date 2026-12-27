#!/usr/bin/env python3
"""Independent zero-import verifier for norway-s101b-ltab-subphases.

Does NOT import score.py. Independently aligns ltab.csv to btab.csv and checks
10 headline quantities via numpy lstsq.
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

ZIP_SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
BAD = {"", "NA", "NaN", "nan", "Inf", "-Inf", "inf", "-inf"}


def pf(s: str | None) -> float | None:
    if s is None or s in BAD:
        return None
    v = float(s)
    return v if math.isfinite(v) else None


def fe_lstsq(recs: list[dict], cols: list[str], ykey: str, fe: str = "ind") -> dict[str, float]:
    dep_cnt = collections.Counter(r["ind"] for r in recs)
    groups = collections.defaultdict(list)
    for r in recs:
        groups[r[fe]].append(r)
    xs, ys = [], []
    for _, rs in sorted(groups.items()):
        if len(rs) < 2:
            continue
        w = np.array([1.0 / dep_cnt[r["ind"]] for r in rs], dtype=np.float64)
        sw = np.sqrt(w)
        Xm = np.array([[r[c] for c in cols] for r in rs], dtype=np.float64)
        ym = np.array([r[ykey] for r in rs], dtype=np.float64)
        Xm = Xm - (w @ Xm) / w.sum()
        ym = ym - (w @ ym) / w.sum()
        xs.append(Xm * sw[:, None])
        ys.append(ym * sw)
    b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
    return {c: float(b[i]) for i, c in enumerate(cols)}


def split(segs: list[tuple[float, float, float]]) -> tuple[float, float, float] | None:
    if len(segs) < 4:
        return None
    rates = np.array([x[2] for x in segs], dtype=np.float64)
    ref = float(np.percentile(rates, 90.0))
    if ref <= 0.0:
        return None
    th = 0.70 * ref
    hi = [i for i, r in enumerate(rates) if r >= th]
    if not hi:
        return None
    a, b = hi[0], hi[-1]
    return (
        float(sum(segs[i][1] for i in range(a))),
        float(sum(segs[i][1] for i in range(a, b + 1))),
        float(sum(segs[i][1] for i in range(b + 1, len(segs)))),
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--zip-path", default=os.environ.get("S101B_ZIP", ""))
    ap.add_argument("--results-json", required=True)
    args = ap.parse_args()
    assert hashlib.sha256(open(args.zip_path, "rb").read()).hexdigest() == ZIP_SHA

    with zipfile.ZipFile(args.zip_path) as zf:
        brows = [r for r in csv.DictReader(io.StringIO(zf.read("IsojunnoMiller_2018_btab.csv").decode("utf-8-sig"))) if pf(r.get("sfromtot")) is not None]
        lraw = list(csv.DictReader(io.StringIO(zf.read("IsojunnoMiller_2018_ltab.csv").decode("utf-8-sig"))))

    lmap = collections.defaultdict(list)
    for r in lraw:
        st, du, cr = pf(r.get("sfromtot")), pf(r.get("duration")), pf(r.get("clickrate"))
        if st is not None and du is not None and cr is not None and du > 0 and cr >= 0:
            lmap[r["ind"]].append((st, du, cr))
    for k in lmap:
        lmap[k].sort()

    bmap = collections.defaultdict(list)
    for r in brows:
        bmap[r["ind"]].append(r)

    recs = []
    for ind, rs in sorted(bmap.items()):
        rs.sort(key=lambda r: float(r["sfromtot"]))
        ls = lmap.get(ind, [])
        dids = []
        di = 0
        pe = None
        for r in rs:
            s, d = float(r["sfromtot"]), float(r["duration"])
            if pe is None or s - pe > 600.0:
                di += 1
            dids.append(f"{ind}_d{di}")
            pe = s + d
        subs = []
        j = 0
        for r in rs:
            s = float(r["sfromtot"]); e = s + float(r["duration"])
            while j < len(ls) and ls[j][0] < s - 1e-3:
                j += 1
            k = j
            while k < len(ls) and ls[k][0] < e + 1e-3:
                k += 1
            subs.append(split(ls[j:k]))
            j = k
        for k in range(len(rs) - 1):
            sk = subs[k]
            if sk is None:
                continue
            a, b = rs[k], rs[k + 1]
            vals = [pf(a.get("duration")), pf(a.get("pausedurl")), pf(b.get("IBI")),
                    pf(a.get("depth_mean")), pf(b.get("depth_mean")),
                    pf(a.get("odba_rms")), pf(a.get("vspeed_mean")),
                    pf(a.get("pitch_var")), pf(a.get("head_var")),
                    pf(a.get("rMax")), pf(a.get("repChange"))]
            if any(v is None for v in vals):
                continue
            dur, pause, ibi_n, da, db, odba, vs, pv, hv, rmax, repc = vals
            if dur <= 0 or pause < 0 or odba <= 0 or pv < 0 or hv < 0 or rmax < 0 or repc < 0 or ibi_n <= 0:
                continue
            ttnb = pause + ibi_n
            if ttnb <= 0 or ttnb > 600.0:
                continue
            sn = subs[k + 1]
            dn = pf(b.get("duration"))
            recs.append({
                "ind": ind, "dive_id": dids[k], "same_dive": dids[k] == dids[k + 1],
                "filt": a.get("filtBool1", "").strip().upper() == "TRUE",
                "ramp_s": sk[0], "plat_s": sk[1], "term_s": sk[2],
                "log1p_ramp": math.log1p(sk[0]), "log1p_plat": math.log1p(sk[1]), "log1p_term": math.log1p(sk[2]),
                "log_dur": math.log1p(dur), "pausedurl": pause,
                "has_pause": 1.0 if pause > 0 else 0.0,
                "log_pause01": math.log(pause + 0.1),
                "log_pause_pos": math.log(pause) if pause > 0 else None,
                "log_ttnb": math.log(ttnb),
                "depth_m": da, "log_rmax": math.log1p(rmax), "log_repc": math.log1p(repc),
                "log_odba": math.log(odba), "abs_vs": abs(vs),
                "log_pv": math.log(pv + 1e-4), "log_hv": math.log(hv + 1e-4),
                "log_djump": math.log1p(abs(db - da)),
                "ldn": math.log1p(dn) if (sn is not None and dn is not None and dn > 0) else None,
            })

    cand = [r for r in recs if r["same_dive"] and r["ldn"] is not None]
    dcnt = collections.Counter(r["dive_id"] for r in cand)
    q3 = [dict(r) for r in cand if dcnt[r["dive_id"]] >= 2]
    for src, dst in [("log_dur", "zd_k"), ("ldn", "zd_n")]:
        arr = np.array([r[src] for r in q3], dtype=np.float64)
        mu, sd = float(arr.mean()), float(arr.std(ddof=0))
        for r, v in zip(q3, arr):
            r[dst] = (v - mu) / sd

    ctrl = ["depth_m", "log_rmax", "log_repc", "log_odba", "abs_vs", "log_pv", "log_hv"]
    q1c = ["ramp_s", "plat_s", "term_s"] + ctrl
    q2c = ["log1p_ramp", "log1p_plat", "log1p_term"] + ctrl
    q3c = ["zd_k"] + ctrl
    q4c = ["log_ttnb", "log1p_ramp", "log1p_plat", "log1p_term"] + ctrl
    ref = json.load(open(args.results_json, encoding="utf-8"))

    q1p = fe_lstsq([r for r in recs if r["pausedurl"] <= 60.0], q1c, "pausedurl", "ind")
    q2h = fe_lstsq(recs, q2c, "has_pause", "ind")
    q2p = fe_lstsq([r for r in recs if r["log_pause_pos"] is not None], q2c, "log_pause_pos", "ind")
    q3i = fe_lstsq(q3, q3c, "zd_n", "ind")
    q3d = fe_lstsq(q3, q3c, "zd_n", "dive_id")
    q4f = fe_lstsq([r for r in recs if r["filt"]], q4c, "log_djump", "ind")

    checks = [
        ("n_eligible_pairs", float(len(recs)), float(ref["counts"]["eligible_pairs"])),
        ("Q1_pause_term_s", q1p["term_s"], ref["primary"]["Q1_pause"]["beta"]["term_s"]),
        ("Q1_pause_plat_s", q1p["plat_s"], ref["primary"]["Q1_pause"]["beta"]["plat_s"]),
        ("Q2_has_log1p_plat", q2h["log1p_plat"], ref["primary"]["Q2_has_pause"]["beta"]["log1p_plat"]),
        ("Q2_pos_log1p_plat", q2p["log1p_plat"], ref["primary"]["Q2_log_pause_pos"]["beta"]["log1p_plat"]),
        ("Q2_pos_log1p_term", q2p["log1p_term"], ref["primary"]["Q2_log_pause_pos"]["beta"]["log1p_term"]),
        ("Q3_dur_ind", q3i["zd_k"], ref["primary"]["Q3_dur_ind"]["beta"]["z_log_dur_k"]),
        ("Q3_dur_dive", q3d["zd_k"], ref["primary"]["Q3_dur_dive"]["beta"]["z_log_dur_k"]),
        ("Q4_filt_log1p_plat", q4f["log1p_plat"], ref["primary"]["Q4_djump_filt"]["beta"]["log1p_plat"]),
        ("Q4_filt_log1p_term", q4f["log1p_term"], ref["primary"]["Q4_djump_filt"]["beta"]["log1p_term"]),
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
