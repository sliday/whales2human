"""Exploratory measurement audit, S01/S06 data-integrity checks, two-tag NTP
rangefinder (2d/c) geometry audit, receiver-bias check, Boyle depth/pressure
sensitivity analysis, cross-tag IPI drift audit, and buoyancy glide-vs-stroke check.

Implements experiments/ntp-rangefinder-boyle-plan.md with full 1-tag-per-date
deduplication, selection-preserving shift nulls, and physical consistency checks.
"""
import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, hilbert, sosfiltfilt
from scipy.stats import pearsonr, spearmanr, wilcoxon

SHANE_SHA256 = "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"
S01_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
C_SOUND = 1525.0  # m/s in Caribbean seawater off Dominica (~1510-1535 m/s over 0-276 m)

PAIRED_TAGS = [
    ("2014-04-29", "sw119a", "sw119b", -1870.161),
    ("2015-03-19", "sw078a", "sw078c", -2466.838),
    ("2015-03-31", "sw090a", "sw090b", -1449.714),
    ("2015-04-01", "sw091a", "sw091b", -2000.201),
    ("2016-05-12", "sw133a", "sw133b",  -109.238),
]


def verify_sha256(path: Path, expected: str, label: str):
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {label} ({path.name}): got {got}, expected {expected}")


def load_shane_xlsx(path: Path):
    verify_sha256(path, SHANE_SHA256, "Shane_Annotations.xlsx")
    with zipfile.ZipFile(path) as z:
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        ss = [
            "".join(t.text or "" for t in si.findall(".//s:t", ns))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", ns)
        ]
        raw = []
        for row in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).findall(
            ".//s:sheetData/s:row", ns
        ):
            vals = {}
            for c in row.findall("s:c", ns):
                ref = "".join(ch for ch in c.attrib["r"] if ch.isalpha())
                t = c.attrib.get("t")
                v = c.find("s:v", ns)
                if v is not None:
                    vals[ref] = ss[int(v.text)] if t == "s" else v.text
            raw.append(vals)
    hdr = raw[0]
    codas = []
    n_pos_ipi_total = 0
    n_pos_ipi_inf = 0
    for row_idx, r in enumerate(raw[1:], start=2):
        d = {hdr[k]: v for k, v in r.items() if k in hdr}
        tag = d.get("Tag", ""); bt = d.get("Bout", ""); wh = d.get("Whale", "")
        ts = d.get("TsTo", ""); dur = d.get("Duration", ""); nc_s = d.get("nClicks", "")
        dv = d.get("Date", "")
        if not (tag and bt and wh and ts and dur and nc_s and dv):
            continue
        if "-" in dv:
            dd, mm, yy = dv.split("-")
            dt = f"{yy}-{mm}-{dd}"
        else:
            dt = (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(dv)))).isoformat()
        nc = int(float(nc_s))
        icis = []
        for k in range(1, max(1, nc)):
            v = d.get(f"ICI{k}", "")
            if v:
                fv = float(v)
                if math.isfinite(fv) and fv > 0:
                    icis.append(fv)
        ipis_ms = []
        has_inf_ipi = False
        for k in range(1, nc + 1):
            v = d.get(f"IPI{k}", "")
            if v:
                try:
                    fv = float(v)
                except ValueError:
                    continue
                if fv > 0:
                    n_pos_ipi_total += 1
                    if not math.isfinite(fv):
                        n_pos_ipi_inf += 1
                        has_inf_ipi = True
                    else:
                        ipis_ms.append(fv * 1000.0 if fv < 0.1 else fv)
        codas.append({
            "row_idx": row_idx, "date": dt, "tag": tag, "bout": bt,
            "name": d.get("Name", ""), "whale": wh, "t0": float(ts),
            "dur": max(float(dur), 0.01), "nClicks": nc,
            "icis": icis, "ipis_ms": ipis_ms, "has_inf_ipi": has_inf_ipi,
            "med_ipi": median(ipis_ms) if ipis_ms else None,
        })
    return codas, {"n_rows_raw": len(raw) - 1, "n_codas": len(codas),
                   "n_pos_ipi_total": n_pos_ipi_total, "n_pos_ipi_inf": n_pos_ipi_inf,
                   "n_pos_ipi_finite": n_pos_ipi_total - n_pos_ipi_inf}


def extract_runs_from_bout(w1, wo, dt, tag, bt, max_e=1.0):
    if len(w1) < 2 or len(wo) < 2:
        return []
    cands = sorted(
        (abs(c1["t0"] - co["t0"]), i, j)
        for i, c1 in enumerate(w1) for j, co in enumerate(wo)
        if abs(c1["t0"] - co["t0"]) <= max_e
    )
    u1, uo, pairs = set(), set(), []
    for _, i, j in cands:
        if i not in u1 and j not in uo:
            u1.add(i); uo.add(j)
            pairs.append({
                "c_w1": w1[i], "c_wo": wo[j],
                "t_w1": w1[i]["t0"], "t_wo": wo[j]["t0"],
                "t_mid": 0.5 * (w1[i]["t0"] + wo[j]["t0"]),
                "e": w1[i]["t0"] - wo[j]["t0"],
            })
    pairs.sort(key=lambda x: x["t_mid"])
    if not pairs:
        return []
    runs, cur = [], [pairs[0]]
    for p in pairs[1:]:
        d1 = p["t_w1"] - cur[-1]["t_w1"]
        do = p["t_wo"] - cur[-1]["t_wo"]
        if 1.5 <= d1 <= 8.0 and 1.5 <= do <= 8.0:
            cur.append(p)
        else:
            if len(cur) >= 3:
                runs.append({"date": dt, "tag": tag, "bout": bt, "name": w1[0]["name"], "beats": cur})
            cur = [p]
    if len(cur) >= 3:
        runs.append({"date": dt, "tag": tag, "bout": bt, "name": w1[0]["name"], "beats": cur})
    return runs


def extract_chorus_runs(codas, one_tag_per_date=False, max_e=1.0, partner_mode="pooled"):
    """Extract multi-beat chorus runs (>=3 beats, |e|<=max_e, 1.5<=dt<=8.0 s).

    partner_mode:
      - 'pooled': combines all Whale != 1 rows inside each bout (original behavior).
      - 'pure_only': pooled extraction followed by dropping runs that mix >1 partner Whale label.
      - 'per_partner': extracts runs separately for each distinct Whale != 1 label in each bout
        so every run contains strictly one partner label.
    """
    grouped = defaultdict(list)
    for c in codas:
        grouped[(c["date"], c["tag"], c["bout"])].append(c)
    all_runs = []
    for (dt, tag, bt), lst in sorted(grouped.items()):
        lst.sort(key=lambda x: (x["t0"], x["row_idx"]))
        w1 = [x for x in lst if x["whale"] == "1"]
        if partner_mode == "per_partner":
            by_partner = defaultdict(list)
            for x in lst:
                if x["whale"] != "1":
                    by_partner[x["whale"]].append(x)
            for pw, wo in sorted(by_partner.items()):
                for r in extract_runs_from_bout(w1, wo, dt, tag, bt, max_e=max_e):
                    r["partner_whale"] = pw
                    all_runs.append(r)
        else:
            wo = [x for x in lst if x["whale"] != "1"]
            for r in extract_runs_from_bout(w1, wo, dt, tag, bt, max_e=max_e):
                pws = sorted({b["c_wo"]["whale"] for b in r["beats"]})
                r["partner_whales"] = pws
                r["mixed_partner"] = len(pws) > 1
                all_runs.append(r)
    if one_tag_per_date:
        # Strict 1-tag-per-date deduplication: pick alphabetically first tag with qualifying runs on each date
        first_tag_by_date = {}
        for r in all_runs:
            if r["date"] not in first_tag_by_date:
                first_tag_by_date[r["date"]] = r["tag"]
        all_runs = [r for r in all_runs if r["tag"] == first_tag_by_date[r["date"]]]
    if partner_mode == "pure_only":
        return [r for r in all_runs if not r.get("mixed_partner", False)]
    return all_runs


def selection_preserving_shift_null(codas, one_tag_per_date=False, n_reps=300, seed=20261221, partner_mode="pooled"):
    """Evaluate mechanical correlation induced purely by the run-selection filter (|e|<=1s,
    1.5<=dt<=8s) by cyclically shifting partner timestamps inside each bout and re-running
    the full greedy pairing and run extraction."""
    grouped = defaultdict(list)
    for c in codas:
        grouped[(c["date"], c["tag"], c["bout"])].append(c)
    if one_tag_per_date:
        orig_runs = extract_chorus_runs(codas, one_tag_per_date=True, partner_mode=partner_mode)
        keep_tags = {(r["date"], r["tag"]) for r in orig_runs}
        grouped = {k: v for k, v in grouped.items() if (k[0], k[1]) in keep_tags}

    bouts = []
    for (dt, tag, bt), lst in sorted(grouped.items()):
        lst.sort(key=lambda x: (x["t0"], x["row_idx"]))
        w1 = [x for x in lst if x["whale"] == "1"]
        wo = [x for x in lst if x["whale"] != "1"]
        if len(w1) >= 2 and len(wo) >= 2:
            t_min = min(x["t0"] for x in lst)
            t_max = max(x["t0"] for x in lst) + 1.0
            if t_max > t_min + 2.0:
                by_partner = defaultdict(list)
                for x in wo:
                    by_partner[x["whale"]].append(x)
                bouts.append((dt, tag, bt, w1, wo, dict(sorted(by_partner.items())), t_min, t_max - t_min))

    rng = random.Random(seed)
    null_rs, null_ns = [], []
    for _ in range(n_reps):
        dt1, dto = [], []
        for dt, tag, bt, w1, wo, by_partner, t0, span in bouts:
            if partner_mode == "per_partner":
                for pw, pwo in by_partner.items():
                    if len(pwo) < 2:
                        continue
                    sh = rng.uniform(0.0, span)
                    pwo_sh = sorted(
                        [{**c, "t0": t0 + ((c["t0"] - t0 + sh) % span)} for c in pwo],
                        key=lambda x: x["t0"],
                    )
                    for r in extract_runs_from_bout(w1, pwo_sh, dt, tag, bt):
                        bs = r["beats"]
                        for m in range(len(bs) - 1):
                            dt1.append(bs[m + 1]["t_w1"] - bs[m]["t_w1"])
                            dto.append(bs[m + 1]["t_wo"] - bs[m]["t_wo"])
            else:
                sh = rng.uniform(0.0, span)
                wo_sh = sorted(
                    [{**c, "t0": t0 + ((c["t0"] - t0 + sh) % span)} for c in wo],
                    key=lambda x: x["t0"],
                )
                for r in extract_runs_from_bout(w1, wo_sh, dt, tag, bt):
                    if partner_mode == "pure_only" and len({b["c_wo"]["whale"] for b in r["beats"]}) > 1:
                        continue
                    bs = r["beats"]
                    for m in range(len(bs) - 1):
                        dt1.append(bs[m + 1]["t_w1"] - bs[m]["t_w1"])
                        dto.append(bs[m + 1]["t_wo"] - bs[m]["t_wo"])
        if len(dt1) > 10:
            null_rs.append(float(pearsonr(dt1, dto)[0]))
            null_ns.append(len(dt1))
    return null_rs, null_ns


def load_s06_kinematics(s06_dir: Path):
    tag_to_mat = {"sw" + fp.name[5:9]: fp for fp in sorted(s06_dir.glob("*.mat"))}
    orig_fs, kin = {}, {}
    for t, fp in sorted(tag_to_mat.items()):
        m = loadmat(fp, squeeze_me=True, variable_names=["p", "pitch", "fs"])
        fs0 = float(m["fs"])
        orig_fs[fp.name] = fs0
        p = np.asarray(m["p"], dtype=np.float64)
        pitch = np.asarray(m["pitch"], dtype=np.float64)
        fs = fs0
        if abs(fs - 10.0) > 1e-3:
            dur = len(p) / fs
            t_old = np.arange(len(p)) / fs
            t_new = np.arange(0.0, dur, 0.1)
            p = np.interp(t_new, t_old, p)
            pitch = np.interp(t_new, t_old, pitch)
            fs = 10.0
        for arr in (p, pitch):
            if not np.isfinite(arr).all():
                g = np.isfinite(arr); idx = np.arange(len(arr))
                arr[~g] = np.interp(idx[~g], idx[g], arr[g])
        dpdt = np.gradient(p, 1.0 / fs)
        sos_fl = butter(4, [0.10, 0.45], btype="bandpass", fs=fs, output="sos")
        pitch_amp_deg = np.degrees(np.abs(hilbert(sosfiltfilt(sos_fl, pitch))))
        kin[t] = {
            "file": fp.name, "orig_fs": fs0, "fs": fs, "dur": len(p) / fs,
            "p": p, "dpdt": dpdt, "pitch_amp_deg": pitch_amp_deg,
        }
    return kin, orig_fs


def audit_sw133a_s01_shift(s01_path: Path, shane_codas, kin):
    verify_sha256(s01_path, S01_SHA256, "sperm-whale-dialogues.csv")
    s01_133a = []
    with open(s01_path, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row.get("REC", "").strip().startswith("sw133a"):
                nc = int(float(row["nClicks"]))
                icis = [float(row[f"ICI{k}"]) for k in range(1, nc)
                        if row.get(f"ICI{k}", "").strip() and float(row[f"ICI{k}"]) > 0]
                s01_133a.append({"t0": float(row["TsTo"]), "nClicks": nc, "icis": icis})
    sh_133a = [c for c in shane_codas if c["tag"] == "sw133a"]
    shifts, used = [], set()
    for a in s01_133a:
        for j, b in enumerate(sh_133a):
            if j in used or a["nClicks"] != b["nClicks"] or len(a["icis"]) != len(b["icis"]):
                continue
            if all(abs(x - y) < 1e-3 for x, y in zip(a["icis"], b["icis"])):
                used.add(j)
                shifts.append(a["t0"] - b["t0"])
                break
    k133 = kin["sw133a"]
    dive_end_s = float(np.where(k133["p"] > 20.0)[0][-1] / k133["fs"])
    tail_med_p = float(np.median(k133["p"][int(23800 * k133["fs"]):]))
    s01_min, s01_max = min(x["t0"] for x in s01_133a), max(x["t0"] for x in s01_133a)
    sh_min, sh_max = min(x["t0"] for x in sh_133a), max(x["t0"] for x in sh_133a)
    return {
        "n_s01": len(s01_133a), "n_shane": len(sh_133a), "n_exact_ici_match": len(shifts),
        "med_shift_s": round(median(shifts), 4), "shift_min_s": round(min(shifts), 4),
        "shift_max_s": round(max(shifts), 4),
        "s01_range_s": [round(s01_min, 1), round(s01_max, 1)],
        "shane_range_s": [round(sh_min, 1), round(sh_max, 1)],
        "s06_dur_s": round(k133["dur"], 1), "s06_last_dive_20m_s": round(dive_end_s, 1),
        "s06_post_23800_med_p_m": round(tail_med_p, 2),
        "s01_past_last_dive_count": sum(1 for x in s01_133a if x["t0"] > dive_end_s),
        "s01_past_last_dive_max_s": round(s01_max - dive_end_s, 1),
    }


def match_shared_codas(codas_a, codas_b, coarse_off, max_dt_res=0.6, max_ici_err=0.035):
    cands = []
    for i, ca in enumerate(codas_a):
        if ca["nClicks"] < 3 or len(ca["icis"]) < 2:
            continue
        for j, cb in enumerate(codas_b):
            if cb["nClicks"] != ca["nClicks"] or len(cb["icis"]) != len(ca["icis"]):
                continue
            dt_res = (cb["t0"] - ca["t0"]) - coarse_off
            if abs(dt_res) > max_dt_res:
                continue
            ici_err = max(abs(x - y) for x, y in zip(ca["icis"], cb["icis"]))
            if ici_err <= max_ici_err:
                cands.append((ici_err + 0.05 * abs(dt_res), ici_err, i, j))
    cands.sort()
    ua, ub, matches = set(), set(), []
    for _, ici_err, i, j in cands:
        if i not in ua and j not in ub:
            ua.add(i); ub.add(j)
            ca, cb = codas_a[i], codas_b[j]
            if ca["whale"] == "1" and cb["whale"] != "1":
                emitter = "A"
            elif cb["whale"] == "1" and ca["whale"] != "1":
                emitter = "B"
            elif ca["whale"] == "1" and cb["whale"] == "1":
                emitter = "BOTH_1"
            else:
                emitter = "OTHER"
            matches.append({
                "ca": ca, "cb": cb, "tA": ca["t0"], "tB": cb["t0"],
                "diff": cb["t0"] - ca["t0"], "ici_err": ici_err, "emitter": emitter,
            })
    matches.sort(key=lambda x: x["tA"])
    return matches


def summarize_boyle_and_lead(runs, kin, label):
    all_e, w1_l, wo_l, ties = [], 0, 0, 0
    pers_w1, pers_wo, pers_tot = 0, 0, 0
    by_date_lead = defaultdict(lambda: [0, 0])
    for r in runs:
        bs = r["beats"]
        for k, b in enumerate(bs):
            all_e.append(b["e"])
            if b["e"] < 0: w1_l += 1; by_date_lead[r["date"]][0] += 1
            elif b["e"] > 0: wo_l += 1; by_date_lead[r["date"]][1] += 1
            else: ties += 1
            if k > 0 and bs[k - 1]["e"] != 0 and b["e"] != 0:
                pers_tot += 1
                if bs[k - 1]["e"] < 0 and b["e"] < 0: pers_w1 += 1
                elif bs[k - 1]["e"] > 0 and b["e"] > 0: pers_wo += 1
    # Date-cluster bootstrap 95% CI for Role-1 lead share
    rng = random.Random(20261221)
    dts = sorted(by_date_lead)
    boot = []
    for _ in range(2000):
        samp = [dts[rng.randrange(len(dts))] for _ in range(len(dts))]
        a = sum(by_date_lead[d][0] for d in samp)
        b = sum(by_date_lead[d][1] for d in samp)
        boot.append(100.0 * a / max(1, a + b))
    ci_lo, ci_hi = float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))

    iv_rows = []
    for r in runs:
        t = r["tag"]
        if t not in kin: continue
        k = kin[t]; bs = r["beats"]
        for m in range(len(bs) - 1):
            t1, t2 = bs[m]["t_w1"], bs[m + 1]["t_w1"]
            if not (10 <= t1 <= k["dur"] - 10 and 10 <= t2 <= k["dur"] - 10): continue
            mid_i = int(round(0.5 * (t1 + t2) * 10))
            p_m = float(k["p"][mid_i])
            v_m = float(np.mean(k["dpdt"][max(0, mid_i - 10):min(len(k["dpdt"]), mid_i + 11)]))
            atm = 1.0 + p_m / 10.0
            phase = "surface" if p_m < 15.0 else ("descent" if v_m > 0.3 else ("ascent" if v_m < -0.3 else "deep_level"))
            i1, i2 = int(round(t1 * 10)), int(round(t2 * 10))
            iv_rows.append({
                "date": r["date"], "tag": t, "bout": r["bout"], "year": int(r["date"][:4]),
                "dt1": t2 - t1, "dto": bs[m + 1]["t_wo"] - bs[m]["t_wo"],
                "abs_e_ms": abs(bs[m]["e"]) * 1000.0,
                "p": p_m, "log_atm": math.log(atm), "v": v_m, "phase": phase,
                "amp_deg": float(np.median(k["pitch_amp_deg"][i1:i2 + 1])),
            })
    dt1 = np.array([x["dt1"] for x in iv_rows])
    dto = np.array([x["dto"] for x in iv_rows])
    p_a = np.array([x["p"] for x in iv_rows])
    la = np.array([x["log_atm"] for x in iv_rows])
    va = np.array([x["v"] for x in iv_rows])
    ph = np.array([x["phase"] for x in iv_rows])
    X_b = np.column_stack([np.ones(len(iv_rows)), p_a, la, va, (ph == "descent"), (ph == "ascent"), (ph == "deep_level")])
    b1, *_ = np.linalg.lstsq(X_b, dt1, rcond=None)
    bo, *_ = np.linalg.lstsq(X_b, dto, rcond=None)
    res1 = dt1 - X_b @ b1; reso = dto - X_b @ bo
    r2 = 1.0 - float(np.var(res1) / np.var(dt1))

    by_bt = defaultdict(list)
    for i, x in enumerate(iv_rows): by_bt[(x["date"], x["tag"], x["bout"])].append(i)
    wb1, wbo = [], []
    for idxs in by_bt.values():
        if len(idxs) >= 3:
            m1, mo = np.mean(res1[idxs]), np.mean(reso[idxs])
            for ii in idxs:
                wb1.append(res1[ii] - m1); wbo.append(reso[ii] - mo)
    y16 = np.array([x["year"] == 2016 for x in iv_rows])

    print(f"\n=== [{label}] ({len(all_e)} beats, {len(runs)} runs, {len(dts)} dates) ===")
    print(f"  1A Role 1 leads: {w1_l}/{len(all_e)} ({100*w1_l/len(all_e):.1f}%, date-boot 95% CI {ci_lo:.1f}-{ci_hi:.1f}%) | Partner: {wo_l}/{len(all_e)} ({100*wo_l/len(all_e):.1f}%) | ties: {ties} | med e={1000*median(all_e):+.1f} ms")
    print(f"  1A Lead persistence: {pers_w1+pers_wo}/{pers_tot} ({100*(pers_w1+pers_wo)/pers_tot:.1f}%) = Role1 ({pers_w1}) + Partner ({pers_wo})")
    print(f"  1C Intervals (n={len(iv_rows)}, depth {float(np.min(p_a)):.2f}-{float(np.max(p_a)):.2f} m): depth r={pearsonr(p_a, dt1)[0]:+.3f} (p={pearsonr(p_a, dt1)[1]:.3f}) | log(atm) r={pearsonr(la, dt1)[0]:+.3f} (p={pearsonr(la, dt1)[1]:.3f}) | Boyle+phase R^2={100*r2:.2f}%")
    print(f"  1C Tempo r: raw={pearsonr(dt1, dto)[0]:+.4f} -> after Boyle OLS={pearsonr(res1, reso)[0]:+.4f} -> within-bout={pearsonr(wb1, wbo)[0]:+.4f} (n={len(wb1)})")
    print(f"  1C Splits: shallow(<30m, n={int(np.sum(p_a<30))})={pearsonr(res1[p_a<30], reso[p_a<30])[0]:+.4f}, deep(>=50m, n={int(np.sum(p_a>=50))})={pearsonr(res1[p_a>=50], reso[p_a>=50])[0]:+.4f} | 2014-15 (n={int(np.sum(~y16))})={pearsonr(res1[~y16], reso[~y16])[0]:+.4f}, 2016 (n={int(np.sum(y16))})={pearsonr(res1[y16], reso[y16])[0]:+.4f}")
    return iv_rows, by_date_lead, float(pearsonr(dt1, dto)[0])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--shane", type=Path, required=True, help="Path to Shane_Annotations.xlsx")
    ap.add_argument("--s01", type=Path, required=True, help="Path to S01 sperm-whale-dialogues.csv")
    ap.add_argument("--s06", type=Path, required=True, help="Directory containing S06 prh10/prh13 .mat files")
    ap.add_argument("--null-reps", type=int, default=300, help="Selection-preserving cyclic shift replicates")
    ap.add_argument("--export-json", type=Path, default=None)
    args = ap.parse_args()

    codas, meta = load_shane_xlsx(args.shane)
    by_tag = defaultdict(list)
    for c in codas: by_tag[c["tag"]].append(c)
    kin, orig_fs = load_s06_kinematics(args.s06)

    # 0. DATA-INTEGRITY AUDIT
    sw133_audit = audit_sw133a_s01_shift(args.s01, codas, kin)
    non_10hz = {fn: fs for fn, fs in sorted(orig_fs.items()) if abs(fs - 10.0) > 1e-3}
    print("=== 0. DATA-INTEGRITY AUDIT (WORKBOOK, S01 CLOCK SHIFT, S06 SAMPLING RATES) ===")
    print(f"  Shane_Annotations.xlsx: {meta['n_codas']} valid codas ({meta['n_rows_raw']} raw rows), {meta['n_pos_ipi_finite']} finite positive IPIs ({meta['n_pos_ipi_inf']} Inf excluded)")
    print(f"  sw133a exact ICI matches S01 vs Shane: {sw133_audit['n_exact_ici_match']}/{sw133_audit['n_s01']} | shift = {sw133_audit['med_shift_s']:+.4f} s (min {sw133_audit['shift_min_s']:+.4f}, max {sw133_audit['shift_max_s']:+.4f})")
    print(f"  sw133a S01 range: {sw133_audit['s01_range_s']} s | Shane range: {sw133_audit['shane_range_s']} s | S06 sensor dur: {sw133_audit['s06_dur_s']} s (last dive >20 m: {sw133_audit['s06_last_dive_20m_s']} s, post-23800 s med depth={sw133_audit['s06_post_23800_med_p_m']} m)")
    print(f"  sw133a S01 rows past last dive (>20 m): {sw133_audit['s01_past_last_dive_count']}/{sw133_audit['n_s01']} (up to +{sw133_audit['s01_past_last_dive_max_s']} s)")
    print(f"  S06 files loaded: {len(orig_fs)} | non-10 Hz files: {non_10hz}")

    # 1A & 1C: POOLED, PURE SINGLE-PARTNER (EXCL. MIXED RUNS), AND PER-PARTNER EXTRACTION
    runs_all = extract_chorus_runs(codas, one_tag_per_date=False, partner_mode="pooled")
    runs_1pd = extract_chorus_runs(codas, one_tag_per_date=True, partner_mode="pooled")
    mixed_all = [r for r in runs_all if r.get("mixed_partner")]
    mixed_1pd = [r for r in runs_1pd if r.get("mixed_partner")]
    runs_all_pure = extract_chorus_runs(codas, one_tag_per_date=False, partner_mode="pure_only")
    runs_1pd_pure = extract_chorus_runs(codas, one_tag_per_date=True, partner_mode="pure_only")
    runs_all_pp = extract_chorus_runs(codas, one_tag_per_date=False, partner_mode="per_partner")
    runs_1pd_pp = extract_chorus_runs(codas, one_tag_per_date=True, partner_mode="per_partner")
    pp_w1_ids = [b["c_w1"]["row_idx"] for r in runs_1pd_pp for b in r["beats"]]
    pp_shared_w1 = len(pp_w1_ids) - len(set(pp_w1_ids))
    print(f"\n=== PARTNER-LABEL MIXING AUDIT ===")
    print(f"  All tags pooled:  {len(mixed_all)}/{len(runs_all)} runs ({sum(len(r['beats']) for r in mixed_all)}/{sum(len(r['beats']) for r in runs_all)} beats) mix >1 Whale != 1 label")
    print(f"  1 tag/day pooled: {len(mixed_1pd)}/{len(runs_1pd)} runs ({sum(len(r['beats']) for r in mixed_1pd)}/{sum(len(r['beats']) for r in runs_1pd)} beats) mix >1 Whale != 1 label")
    print(f"  1 tag/day per-partner extraction: {len(runs_1pd_pp)} runs ({sum(len(r['beats']) for r in runs_1pd_pp)} beats; {pp_shared_w1} Role-1 beats shared across concurrent partner runs)")

    iv_all, bd_all, r_raw_all = summarize_boyle_and_lead(runs_all, kin, "ALL TAGS (POOLED)")
    iv_1pd, bd_1pd, r_raw_1pd = summarize_boyle_and_lead(runs_1pd, kin, "1 TAG PER DATE (POOLED)")
    iv_1pd_pure, bd_1pd_pure, r_raw_1pd_pure = summarize_boyle_and_lead(runs_1pd_pure, kin, "1 TAG PER DATE (PURE SINGLE-PARTNER, EXCL. MIXED)")
    iv_1pd_pp, bd_1pd_pp, r_raw_1pd_pp = summarize_boyle_and_lead(runs_1pd_pp, kin, "1 TAG PER DATE (PER-PARTNER, 1 LABEL PER RUN)")

    # Selection-preserving cyclic shift null (measures mechanical correlation from |e|<=1s run filter!)
    null_all, n_null_all = selection_preserving_shift_null(codas, False, n_reps=args.null_reps, partner_mode="pooled")
    null_1pd, n_null_1pd = selection_preserving_shift_null(codas, True, n_reps=args.null_reps, partner_mode="pooled")
    null_1pd_pure, n_null_1pd_pure = selection_preserving_shift_null(codas, True, n_reps=args.null_reps, partner_mode="pure_only")
    null_1pd_pp, n_null_1pd_pp = selection_preserving_shift_null(codas, True, n_reps=args.null_reps, partner_mode="per_partner")
    p_sel_all = (1 + sum(x >= r_raw_all for x in null_all)) / (len(null_all) + 1)
    p_sel_1pd = (1 + sum(x >= r_raw_1pd for x in null_1pd)) / (len(null_1pd) + 1)
    p_sel_1pd_pure = (1 + sum(x >= r_raw_1pd_pure for x in null_1pd_pure)) / (len(null_1pd_pure) + 1)
    p_sel_1pd_pp = (1 + sum(x >= r_raw_1pd_pp for x in null_1pd_pp)) / (len(null_1pd_pp) + 1)
    print(f"\n=== SELECTION-PRESERVING CYCLIC SHIFT NULL ({args.null_reps} reps; re-runs full |e|<=1s filter) ===")
    print(f"  All tags (pooled):     obs r={r_raw_all:+.4f} (n={len(iv_all)}) vs shift null med={median(null_all):+.4f} [95% {np.percentile(null_all,2.5):.3f}-{np.percentile(null_all,97.5):.3f}], med n={int(median(n_null_all))}, p={p_sel_all:.4f}")
    print(f"  1 tag/day (pooled):    obs r={r_raw_1pd:+.4f} (n={len(iv_1pd)}) vs shift null med={median(null_1pd):+.4f} [95% {np.percentile(null_1pd,2.5):.3f}-{np.percentile(null_1pd,97.5):.3f}], med n={int(median(n_null_1pd))}, p={p_sel_1pd:.4f}")
    print(f"  1 tag/day (pure only): obs r={r_raw_1pd_pure:+.4f} (n={len(iv_1pd_pure)}) vs shift null med={median(null_1pd_pure):+.4f} [95% {np.percentile(null_1pd_pure,2.5):.3f}-{np.percentile(null_1pd_pure,97.5):.3f}], med n={int(median(n_null_1pd_pure))}, p={p_sel_1pd_pure:.4f}")
    print(f"  1 tag/day (per-part):  obs r={r_raw_1pd_pp:+.4f} (n={len(iv_1pd_pp)}) vs shift null med={median(null_1pd_pp):+.4f} [95% {np.percentile(null_1pd_pp,2.5):.3f}-{np.percentile(null_1pd_pp,97.5):.3f}], med n={int(median(n_null_1pd_pp))}, p={p_sel_1pd_pp:.4f}")

    # Per-date Role-1 lead table (1-tag-per-date)
    print("\n=== PER-DATE BREAKDOWN (1-TAG-PER-DATE DEDUP) ===")
    for dt in sorted(bd_1pd):
        a, b = bd_1pd[dt]
        d_ivs = [x for x in iv_1pd if x["date"] == dt]
        r_d = f"{pearsonr([x['dt1'] for x in d_ivs], [x['dto'] for x in d_ivs])[0]:+.3f}" if len(d_ivs) >= 4 else "  n/a"
        print(f"  {dt}: Role1={a:3d}, Partner={b:3d} ({100*a/max(1,a+b):5.1f}%) | ivs={len(d_ivs):3d}, med depth={median(x['p'] for x in d_ivs):5.1f}m | tempo r={r_d}")

    # 1B. NTP 2-TAG RANGEFINDER + PHYSICAL CONSISTENCY AUDIT
    print("\n=== 1B. NTP 2-TAG ACOUSTIC RANGEFINDER & GEOMETRY AUDIT ===")
    all_4ts = []
    for dt, ta, tb, off in PAIRED_TAGS:
        matches = match_shared_codas(by_tag[ta], by_tag[tb], off)
        em_A = [m for m in matches if m["emitter"] == "A"]
        em_B = [m for m in matches if m["emitter"] == "B"]
        em_both1 = [m for m in matches if m["emitter"] == "BOTH_1"]
        name_A = Counter(c["name"] for c in by_tag[ta] if c["whale"] == "1").most_common(1)[0][0]
        name_B = Counter(c["name"] for c in by_tag[tb] if c["whale"] == "1").most_common(1)[0][0]

        drift_ms_hr, global_d, nodrift_d = None, None, None
        if len(em_A) >= 2 and len(em_B) >= 2:
            ab = em_A + em_B
            tv = np.array([m["tA"] for m in ab]); tref = np.mean(tv)
            yv = np.array([m["diff"] for m in ab])
            sv = np.array([1.0 if m["emitter"] == "A" else -1.0 for m in ab])
            beta, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(ab)), tv - tref, sv]), yv, rcond=None)
            drift_ms_hr = float(beta[1] * 3600.0 * 1000.0)
            global_d = float(beta[2] * C_SOUND)
            nodrift_d = 0.5 * C_SOUND * (median(m["diff"] for m in em_A) - median(m["diff"] for m in em_B))

        used_B, beats_4 = set(), []
        for mA in em_A:
            best_j, best_gap = None, 1.01
            for j, mB in enumerate(em_B):
                if j in used_B: continue
                g = abs(mB["tA"] - mA["tA"])
                if g < best_gap: best_gap = g; best_j = j
            if best_j is not None:
                used_B.add(best_j); mB = em_B[best_j]
                lag_A = mB["tA"] - mA["tA"]; lag_B = mA["tB"] - mB["tB"]
                tau = 0.5 * (lag_A + lag_B); dist_m = tau * C_SOUND
                dt_emit = 0.5 * (lag_A - lag_B)
                ka, kb = kin[ta], kin[tb]
                pA = float(ka["p"][int(round(mA["tA"] * 10))])
                pB = float(kb["p"][int(round(mB["tB"] * 10))])
                # Simultaneous depth difference at Tag A's clock (tA, tA+off)
                pB_sim = float(kb["p"][int(round((mA["tA"] + off) * 10))])
                rec = {
                    "pair": f"{ta}+{tb}", "bout": mA["ca"]["bout"], "tA": mA["tA"],
                    "dist_m": dist_m, "abs_dp": abs(pA - pB), "abs_dp_sim": abs(pA - pB_sim),
                    "ici_err_max": max(mA["ici_err"], mB["ici_err"]),
                    "causal_viol": bool(lag_A > 0 and lag_B > 0),
                    "eligible_25m": bool(dist_m >= 25.0),
                }
                beats_4.append(rec); all_4ts.append(rec)

        d_lt_dp = sum(1 for x in beats_4 if x["dist_m"] < x["abs_dp"])
        strict_2ms = sum(1 for x in beats_4 if x["ici_err_max"] <= 0.002)
        d_s = f"{global_d:.1f} m (no-drift {nodrift_d:.1f} m)" if global_d is not None else "n/a"
        dr_s = f"{drift_ms_hr:+.1f} ms/hr" if drift_ms_hr is not None else "n/a"
        print(f"  {dt} {ta}+{tb} ({name_A}+{name_B}): shared={len(matches)} (A={len(em_A)}, B={len(em_B)}, both1={len(em_both1)}) | drift={dr_s} | global NTP={d_s} | 4-ts={len(beats_4)} (d<|dP|:{d_lt_dp}, ICI<=2ms:{strict_2ms})")
        if len(beats_4) >= 5:
            rb, pb = pearsonr([x["dist_m"] for x in beats_4], [x["abs_dp"] for x in beats_4])
            print(f"    Post-hoc barometer r (n={len(beats_4)}) = {rb:+.4f} (p={pb:.2e})")

    r_bar_all, p_bar_all = pearsonr([x["dist_m"] for x in all_4ts], [x["abs_dp"] for x in all_4ts])
    no_b13 = [x for x in all_4ts if not (x["pair"] == "sw091a+sw091b" and x["bout"] == "13")]
    r_bar_nob13, p_bar_nob13 = pearsonr([x["dist_m"] for x in no_b13], [x["abs_dp"] for x in no_b13])
    print(f"  POOLED 4-ts (n={len(all_4ts)}): med d={median(x['dist_m'] for x in all_4ts):.2f} m (IQR {np.percentile([x['dist_m'] for x in all_4ts],25):.2f}-{np.percentile([x['dist_m'] for x in all_4ts],75):.2f} m)")
    print(f"    Physical consistency audit: d < |dDepth| on {sum(x['dist_m']<x['abs_dp'] for x in all_4ts)}/{len(all_4ts)} beats (simultaneous clock: {sum(x['dist_m']<x['abs_dp_sim'] for x in all_4ts)}/{len(all_4ts)}) | ICI<=2ms subset: {sum(x['ici_err_max']<=0.002 for x in all_4ts)}/{len(all_4ts)}")
    print(f"    Causal test (>25 m eligible): {sum(x['eligible_25m'] for x in all_4ts)}/{len(all_4ts)} eligible | raw |dt_emit|<d/c: {sum(x['causal_viol'] for x in all_4ts)}/{len(all_4ts)}")
    print(f"    Post-hoc barometer r = {r_bar_all:+.4f} (p={p_bar_all:.2e}) | excluding sw091 bout 13 (n={len(no_b13)}): r = {r_bar_nob13:+.4f} (p={p_bar_nob13:.4f})")

    # 1C-2. FINITE CLEAN CROSS-TAG IPI DRIFT (PR #85 CONTROL)
    w1_dr = [c["ipis_ms"][-1] - c["ipis_ms"][0] for c in codas
             if c["whale"] == "1" and (not c["has_inf_ipi"]) and len(c["ipis_ms"]) >= 3]
    xt_a, xt_b, xt_ma, xt_mb = [], [], [], []
    for dt, ta, tb, off in PAIRED_TAGS:
        for m in match_shared_codas(by_tag[ta], by_tag[tb], off):
            if m["ca"]["has_inf_ipi"] or m["cb"]["has_inf_ipi"]:
                continue
            ia, ib = m["ca"]["ipis_ms"], m["cb"]["ipis_ms"]
            if len(ia) >= 3 and len(ib) >= 3:
                ma, mb = median(ia), median(ib)
                da, db = ia[-1] - ia[0], ib[-1] - ib[0]
                if 1.5 <= ma <= 8.0 and 1.5 <= mb <= 8.0 and abs(da) < 1.5 and abs(db) < 1.5:
                    xt_a.append(da); xt_b.append(db); xt_ma.append(ma); xt_mb.append(mb)
    pr_med = pearsonr(xt_ma, xt_mb)
    sr_med = spearmanr(xt_ma, xt_mb)
    pr_dr = pearsonr(xt_a, xt_b)
    sr_dr = spearmanr(xt_a, xt_b)
    wa_dr = wilcoxon(xt_a)
    wb_dr = wilcoxon(xt_b)
    print(f"\n=== 1C-2. FINITE IPI DRIFT & PR #85 CROSS-TAG CONTROL ===")
    print(f"  Single-tag finite Role-1 codas (n={len(w1_dr)}): med(IPI_last-IPI_first)={median(w1_dr):+.4f} ms (Wilcoxon p={wilcoxon(w1_dr).pvalue:.3g})")
    print(f"  Cross-tag clean finite shared codas (n={len(xt_a)}): med IPI Pearson r={pr_med.statistic:+.4f} (p={pr_med.pvalue:.2e}), Spearman rho={sr_med.statistic:+.4f} (p={sr_med.pvalue:.2e})")
    print(f"  Coda-to-coda drift agreement (n={len(xt_a)}): Pearson r={pr_dr.statistic:+.5f} (p={pr_dr.pvalue:.4f}), Spearman rho={sr_dr.statistic:+.5f} (p={sr_dr.pvalue:.4f})")
    print(f"  Shared average shift on same {len(xt_a)} codas: Tag A med={median(xt_a):+.4f} ms (mean {mean(xt_a):+.4f}, Wilcoxon p={wa_dr.pvalue:.4g}) | Tag B med={median(xt_b):+.4f} ms (mean {mean(xt_b):+.4f}, Wilcoxon p={wb_dr.pvalue:.4g})")

    # 1D. EXPLORATORY GLIDE-VS-STROKE CHECK (WITH DEDUP, SINGLE-PARTNER & MUTUAL CONFIRMATION AUDIT)
    print("\n=== 1D. EXPLORATORY GLIDE-VS-STROKE SENSITIVITY CHECK (1-TAG-PER-DATE & MUTUAL CONFIRMATION) ===")
    for lbl_s, src_iv, cond in [
        ("1-tag/day pooled glide (<1.4°)", iv_1pd, lambda x: x["amp_deg"] < 1.4),
        ("1-tag/day pooled stroke (>=1.4°)", iv_1pd, lambda x: x["amp_deg"] >= 1.4),
        ("1-tag/day pooled strict (<1.0°)", iv_1pd, lambda x: x["amp_deg"] < 1.0),
        ("1-tag/day pure glide (<1.4°)", iv_1pd_pure, lambda x: x["amp_deg"] < 1.4),
        ("1-tag/day pure stroke (>=1.4°)", iv_1pd_pure, lambda x: x["amp_deg"] >= 1.4),
    ]:
        sub = [x for x in src_iv if cond(x)]
        print(f"  {lbl_s:34s} (n={len(sub):3d}, med depth={median(x['p'] for x in sub):5.1f}m): med |e|={median(x['abs_e_ms'] for x in sub):5.1f} ms | tempo r={pearsonr([x['dt1'] for x in sub], [x['dto'] for x in sub])[0]:+.4f}")

    # Mutual two-tag confirmed unique mixed_SG count on paired tags
    paired_reg = defaultdict(list)
    mutual_mixed_times = set()
    for dt, ta, tb, off in PAIRED_TAGS:
        ka, kb = kin[ta], kin[tb]
        ms = match_shared_codas(by_tag[ta], by_tag[tb], off)
        confirmed_A_t = {round(m["tA"], 2) for m in ms if m["emitter"] == "A"}
        confirmed_B_tA = {round(m["tA"], 2) for m in ms if m["emitter"] == "B"}
        for r in runs_1pd:
            if r["tag"] not in (ta, tb): continue
            bs = r["beats"]
            for m, b in enumerate(bs):
                tA = b["t_w1"] if r["tag"] == ta else b["t_w1"] - off
                tB = tA + off
                if not (10 <= tA <= ka["dur"] - 10 and 10 <= tB <= kb["dur"] - 10): continue
                ia, ib = int(round(tA * 10)), int(round(tB * 10))
                sA = "S" if float(np.median(ka["pitch_amp_deg"][max(0, ia - 20):ia + 21])) >= 1.4 else "G"
                sB = "S" if float(np.median(kb["pitch_amp_deg"][max(0, ib - 20):ib + 21])) >= 1.4 else "G"
                reg = "both_stroke" if (sA == "S" and sB == "S") else ("both_glide" if (sA == "G" and sB == "G") else "mixed_SG")
                d1 = (bs[m + 1]["t_w1"] - b["t_w1"]) if m < len(bs) - 1 else None
                do = (bs[m + 1]["t_wo"] - b["t_wo"]) if m < len(bs) - 1 else None
                paired_reg[reg].append((abs(b["e"]) * 1000.0, d1, do))
                if reg == "mixed_SG":
                    t_wo_A = b["t_wo"] if r["tag"] == ta else b["t_wo"] - off
                    if any(abs(tA - x) < 0.05 for x in confirmed_A_t) and any(abs(t_wo_A - x) < 0.05 for x in confirmed_B_tA):
                        mutual_mixed_times.add((dt, round(tA, 1)))
    for reg in ("both_stroke", "mixed_SG", "both_glide"):
        lst = paired_reg[reg]
        ivs = [(x[1], x[2]) for x in lst if x[1] is not None and x[2] is not None]
        if lst:
            rv = pearsonr([x[0] for x in ivs], [x[1] for x in ivs])[0] if len(ivs) > 4 else float("nan")
            print(f"  Paired 1-tag/day {reg:12s} (n={len(lst):2d} beats, {len(ivs):2d} ivs): med |e|={median(x[0] for x in lst):5.1f} ms | tempo r={rv:+.4f}")
    print(f"  Strictly mutually two-tag-confirmed unique mixed_SG beats (underpowered): {len(mutual_mixed_times)}")


if __name__ == "__main__":
    main()
