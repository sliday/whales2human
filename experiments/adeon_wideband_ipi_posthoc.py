#!/usr/bin/env python3
"""Pure Python 3.12 stdlib post-hoc audit & sensitivity replay for the ADEON 375-512 kHz IPI study.

Reproduces the core post-hoc and review-audit sensitivity tables reported in
theories/current/adeon-wideband-ipi.md strictly offline from
experiments/adeon-wideband-ipi-days.csv and experiments/adeon/*.csv without
modifying the frozen primary scorer (experiments/adeon_wideband_ipi_score.py).

Usage:
    python3 -I experiments/adeon_wideband_ipi_posthoc.py [--out-json PATH]
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "experiments") not in sys.path:
    sys.path.insert(0, str(ROOT / "experiments"))

import adeon_wideband_ipi_score as sc  # noqa: E402

# Site coordinates and seafloor depths from experiments/adeon/current.py
SITE_META = {
    "ble": {"lat": 29.25115, "lon": -78.3504, "seafloor_m": 868.0},
    "sav": {"lat": 32.04192, "lon": -77.3476, "seafloor_m": 814.0},
    "chb": {"lat": 32.07015, "lon": -78.3740, "seafloor_m": 415.0},
    "wil": {"lat": 33.58500, "lon": -76.4506, "seafloor_m": 464.0},
}
AUDIT_SEED = 20261224


def _load_full_rows(csv_path: Path) -> list[dict]:
    raw_by_day = {r["station_day"]: r for r in csv.DictReader(csv_path.open())}
    rows = sc.load_days(csv_path)
    rec_min_ids: dict[str, dict[int, set[str]]] = collections.defaultdict(lambda: collections.defaultdict(set))
    for fn in ("season-minutes.csv", "first-minutes.csv", "vertical-minutes.csv"):
        with (ROOT / "experiments" / "adeon" / fn).open() as f:
            for r in csv.DictReader(f):
                rec_min_ids[r["recording"]][int(r["minute"])].add(r["whale"])
    for r in rows:
        raw = raw_by_day[r["station_day"]]
        r["primary_recording"] = raw["primary_recording"]
        r["bef_dt_s"] = float(raw["bef_dt_s"])
        r["aft_dt_s"] = float(raw["aft_dt_s"])
        r["bef_full_size"] = int(raw["bef_full_size"])
        r["aft_full_size"] = int(raw["aft_full_size"])
        for k in ("bef_med_snr_db", "aft_med_snr_db", "bef_z_cep_h", "aft_z_cep_h", "bef_cep_ipi_ms", "aft_cep_ipi_ms"):
            r[k] = float(raw[k]) if raw[k] != "" else None
        for k in ("bef_n_sel", "aft_n_sel"):
            r[k] = int(raw[k]) if raw[k] != "" else 0
        m = rec_min_ids[r["primary_recording"]]
        r["max_sim_1min"] = max((len(s) for s in m.values()), default=0)
    return rows


def _plan_design(sub: list[dict], include_depth: bool, include_snr: bool) -> list[list[float]]:
    sites = sorted({r["site"] for r in sub})
    seasons = sorted({r["season"] for r in sub})
    Z = []
    for r in sub:
        v = [1.0]
        for s in sites[1:]:
            v.append(1.0 if r["site"] == s else 0.0)
        for se in seasons[1:]:
            v.append(1.0 if r["season"] == se else 0.0)
        v.append(math.log(max(r["med_range_m"], 1.0)))
        if include_depth:
            v.append(r["med_depth_m"])
        if include_snr:
            v.append(r["day_med_snr_db"] if r["day_med_snr_db"] is not None else 0.0)
        Z.append(v)
    return Z


def _derange_null(sub: list[dict], rng: random.Random) -> dict:
    strata = collections.defaultdict(list)
    for i, r in enumerate(sub):
        strata[(r["site"], r["season"])].append(i)
    keep = [i for idxs in strata.values() if len(idxs) >= 2 for i in idxs]
    sub2 = [sub[i] for i in keep]
    bef = [r["bef_ipi_ms"] for r in sub2]
    aft = [r["aft_ipi_ms"] for r in sub2]
    obs_m = statistics.median([abs(a - b) for b, a in zip(bef, aft)])
    st2 = collections.defaultdict(list)
    for i, r in enumerate(sub2):
        st2[(r["site"], r["season"])].append(i)
    nmeds = []
    hits = 0
    for _ in range(sc.N_PERM):
        pa = [0.0] * len(sub2)
        for idxs in st2.values():
            perm = list(idxs)
            while any(a == b for a, b in zip(perm, idxs)):
                rng.shuffle(perm)
            for dst, src in zip(idxs, perm):
                pa[dst] = aft[src]
        nm = statistics.median([abs(x - y) for x, y in zip(pa, bef)])
        nmeds.append(nm)
        if nm <= obs_m + 1e-12:
            hits += 1
    return {
        "n_pairs": len(sub2),
        "dropped_singletons": len(sub) - len(sub2),
        "obs_med_abs_dipi_ms": round(obs_m, 4),
        "null_med_abs_dipi_ms": round(statistics.fmean(nmeds), 4),
        "p_one_sided": round((hits + 1) / (sc.N_PERM + 1), 6),
    }


def run_posthoc(csv_path: Path = sc.DEFAULT_CSV) -> dict:
    rng = random.Random(AUDIT_SEED)
    rows = _load_full_rows(csv_path)
    dev = [r for r in rows if r["split"] == "DEV"]
    blind = [r for r in rows if r["split"] != "DEV"]
    qual = [r for r in blind if r["day_ipi_ms"] is not None]
    abs_r = [r for r in blind if r["day_ipi_ms"] is None]
    unt = [r for r in rows if r["split"] == "BLIND_UNTOUCHED"]
    u_qual = [r for r in unt if r["day_ipi_ms"] is not None]

    # 1. Exact frozen-extractor DEV summary
    dev_q = [r for r in dev if r["day_ipi_ms"] is not None]
    dev_pq = [r for r in dev if r["pair_both_qual"] == 1]
    dev_qfp45 = sum(1 for r in dev for k in ("bef_quiet_z_joint_h", "aft_quiet_z_joint_h") if r[k] is not None and r[k] >= 4.5)
    dev_qfp55 = sum(1 for r in dev for k in ("bef_quiet_z_joint_h", "aft_quiet_z_joint_h") if r[k] is not None and r[k] >= 5.5)
    dev_nw5 = [r for r in dev_q if r["n_whales"] >= 5]
    dev_actual = {
        "n_total": len(dev),
        "n_qual": len(dev_q),
        "n_abstain": len(dev) - len(dev_q),
        "n_both_qual": len(dev_pq),
        "n_within_0p22ms": sum(1 for r in dev_pq if abs(r["pair_dipi_ms"]) <= 0.22),
        "quiet_ge4p5": f"{dev_qfp45}/{2 * len(dev)}",
        "quiet_ge5p5": f"{dev_qfp55}/{2 * len(dev)}",
        "nw_ge5_in_2p62_3p17": f"{sum(1 for r in dev_nw5 if 2.62 <= r['day_ipi_ms'] <= 3.17)}/{len(dev_nw5)}",
        "nw_ge5_lt4p0": f"{sum(1 for r in dev_nw5 if r['day_ipi_ms'] < 4.0)}/{len(dev_nw5)}",
    }

    # 2. Recording unique track IDs vs same-minute co-occurring track IDs (max_sim_1min)
    mw_sim = sc.mann_whitney_perm(
        [float(r["max_sim_1min"]) for r in qual if r["day_ipi_ms"] >= 4.2],
        [float(r["max_sim_1min"]) for r in qual if r["day_ipi_ms"] < 4.0],
        rng,
    )
    r_sim_raw, p_sim_raw = sc.spearman_perm([r["day_ipi_ms"] for r in qual], [float(r["max_sim_1min"]) for r in qual], rng)
    r_sim_frz, p_sim_frz = sc.partial_spearman(
        [r["day_ipi_ms"] for r in qual], [float(r["max_sim_1min"]) for r in qual], sc.build_confounder_matrix(qual, True), rng
    )
    r_sim_pln, p_sim_pln = sc.partial_spearman(
        [r["day_ipi_ms"] for r in qual], [float(r["max_sim_1min"]) for r in qual], _plan_design(qual, True, True), rng
    )
    sub_sim2 = [r for r in blind if r["pair_both_qual"] == 1 and r["max_sim_1min"] >= 2]
    r_h2b_sim, p_h2b_sim = sc.spearman_perm([r["bef_ipi_ms"] for r in sub_sim2], [r["aft_ipi_ms"] for r in sub_sim2], rng)
    obs_sim2 = statistics.median([abs(r["aft_ipi_ms"] - r["bef_ipi_ms"]) for r in sub_sim2])
    st_sim2 = collections.defaultdict(list)
    for i, r in enumerate(sub_sim2):
        st_sim2[(r["site"], r["season"])].append(i)
    nmeds_s2, hits_s2 = [], 0
    bef_s2 = [r["bef_ipi_ms"] for r in sub_sim2]
    aft_s2 = [r["aft_ipi_ms"] for r in sub_sim2]
    for _ in range(sc.N_PERM):
        pa = list(aft_s2)
        for idxs in st_sim2.values():
            if len(idxs) >= 2:
                vs = [aft_s2[i] for i in idxs]
                rng.shuffle(vs)
                for i, v in zip(idxs, vs):
                    pa[i] = v
        nm = statistics.median([abs(x - y) for x, y in zip(pa, bef_s2)])
        nmeds_s2.append(nm)
        if nm <= obs_sim2 + 1e-12:
            hits_s2 += 1

    simultaneous_1min = {
        "qual_uid_ne_sim": f"{sum(1 for r in qual if r['n_whales'] != r['max_sim_1min'])}/{len(qual)}",
        "nw_ge3_without_sim_ge3": f"{sum(1 for r in qual if r['n_whales'] >= 3 and r['max_sim_1min'] < 3)}/{sum(1 for r in qual if r['n_whales'] >= 3)}",
        "h2b_nw_ge2_without_sim_ge2": f"{sum(1 for r in blind if r['pair_both_qual'] == 1 and r['n_whales'] >= 2 and r['max_sim_1min'] < 2)}/{sum(1 for r in blind if r['pair_both_qual'] == 1 and r['n_whales'] >= 2)}",
        "max_uid_blind": max(r["n_whales"] for r in qual),
        "max_sim_1min_blind": max(r["max_sim_1min"] for r in qual),
        "H1_max_sim_1min": {
            "mw_large_vs_small": mw_sim,
            "raw_spearman": {"r": round(r_sim_raw, 4), "p_perm": round(p_sim_raw, 6)},
            "partial_frozen_covs": {"r": round(r_sim_frz, 4), "p_perm": round(p_sim_frz, 6)},
            "partial_plan_covs": {"r": round(r_sim_pln, 4), "p_perm": round(p_sim_pln, 6)},
        },
        "H2b_max_sim_1min_ge2": {
            "n_pairs": len(sub_sim2),
            "obs_med_abs_dipi_ms": round(obs_sim2, 4),
            "null_med_abs_dipi_ms": round(statistics.fmean(nmeds_s2), 4),
            "p_stranger_one_sided": round((hits_s2 + 1) / (sc.N_PERM + 1), 6),
            "spearman_bef_aft": {"r": round(r_h2b_sim, 4), "p_perm": round(p_h2b_sim, 6)},
            "derangement": _derange_null(sub_sim2, rng),
        },
    }

    # 3. H2a restricted strictly to the bracketed primary_recording + top-day leverage + normalized pace
    hr, fr, vr = {}, {}, {}
    for r in csv.DictReader((ROOT / "experiments" / "adeon" / "heading-recordings.csv").open()):
        w = float(r["weight"])
        if w > 0:
            hr[r["recording"]] = (float(r["weighted_product"]) / w if "weighted_product" in r else float(r["common_velocity_m2_s2"]), w)
    for r in csv.DictReader((ROOT / "experiments" / "adeon" / "season-recordings.csv").open()):
        w = float(r["weight"])
        if w > 0:
            hr[r["recording"]] = (float(r["weighted_product"]) / w, w)
        pm = float(r["depth_pair_minutes"])
        if pm > 0:
            vr[r["recording"]] = (float(r["depth_product_sum"]) / pm, pm)
    for r in csv.DictReader((ROOT / "experiments" / "adeon" / "formation-recordings.csv").open()):
        w = float(r["weight"])
        if w > 0:
            fr[r["recording"]] = (float(r["score_sum"]) / w, w)
    for r in csv.DictReader((ROOT / "experiments" / "adeon" / "vertical-recordings.csv").open()):
        pm = float(r["pair_minutes"])
        if pm > 0:
            vr[r["recording"]] = (float(r["product_sum"]) / pm, pm)

    def _rec_h2a(rec_map: dict, day_wkey: str, day_vkey: str) -> dict:
        day_rows = [r for r in qual if day_vkey in r["coord"]]
        day_tot_w = sum(r["coord"][day_wkey] for r in day_rows)
        sub = [(r["day_ipi_ms"], rec_map[r["primary_recording"]][0], rec_map[r["primary_recording"]][1]) for r in day_rows if r["primary_recording"] in rec_map]
        tw = sum(w for _, _, w in sub)
        sw = sum(w for ipi, _, w in sub if ipi < 4.0)
        lw = sum(w for ipi, _, w in sub if ipi >= 4.2)
        rsp, psp = sc.spearman_perm([x[0] for x in sub], [x[1] for x in sub], rng)
        return {
            "n_primary_recs": len(sub),
            "n_days_missing_in_primary": len(day_rows) - len(sub),
            "primary_share_of_day_weight": round(tw / day_tot_w, 4) if day_tot_w > 0 else None,
            "small_weight_share": round(sw / tw, 4) if tw > 0 else None,
            "large_weight_share": round(lw / tw, 4) if tw > 0 else None,
            "spearman_ipi_metric": {"r": round(rsp, 4), "p_perm": round(psp, 6)},
        }

    # Leverage and season split on shared_course day weights
    sc_days = sorted(
        [(r["coord"]["course_weight"], r["station_day"], r["season"], r["day_ipi_ms"]) for r in qual if "course_vel" in r["coord"]],
        reverse=True,
    )
    tot_sc_w = sum(x[0] for x in sc_days)
    top5_w = sum(x[0] for x in sc_days[:5])
    leverage = {}
    for k in (0, 1, 2, 3, 5):
        s_k = sc_days[k:]
        tw_k = sum(x[0] for x in s_k)
        leverage[f"drop_top_{k}"] = {
            "n_days": len(s_k),
            "small_weight_share": round(sum(x[0] for x in s_k if x[3] < 4.0) / tw_k, 4),
            "large_weight_share": round(sum(x[0] for x in s_k if x[3] >= 4.2) / tw_k, 4),
        }
    sc_by_season = {}
    for sea in ("2017-2018", "2019-2020"):
        s_se = [x for x in sc_days if x[2] == sea]
        tw_se = sum(x[0] for x in s_se)
        sc_by_season[sea] = {
            "n_days": len(s_se),
            "small_days": sum(1 for x in s_se if x[3] < 4.0),
            "small_weight_share": round(sum(x[0] for x in s_se if x[3] < 4.0) / tw_se, 4),
            "large_weight_share": round(sum(x[0] for x in s_se if x[3] >= 4.2) / tw_se, 4),
        }

    # Normalized click-pace correlation from neighbours-days.csv
    pace_norm = []
    for nr in csv.DictReader((ROOT / "experiments" / "adeon" / "neighbours-days.csv").open()):
        sd = nr["deployment"].split("_")[0] + nr["date"]
        aa, bb, ab = float(nr["pace_aa"]), float(nr["pace_bb"]), float(nr["pace_ab"])
        if aa > 0 and bb > 0:
            pace_norm.append((sd, ab / math.sqrt(aa * bb)))
    pace_map = dict(pace_norm)
    p_sub = [(r["day_ipi_ms"], pace_map[r["station_day"]]) for r in qual if r["station_day"] in pace_map]
    r_pn, p_pn = sc.spearman_perm([x[0] for x in p_sub], [x[1] for x in p_sub], rng)

    b626 = next(r for r in qual if r["station_day"] == "ble20200626")
    h2a_audit = {
        "shared_course_primary_only": _rec_h2a(hr, "course_weight", "course_vel"),
        "side_by_side_primary_only": _rec_h2a(fr, "form_weight", "form_score"),
        "shared_depth_primary_only": _rec_h2a(vr, "depth_pair_min", "depth_corr"),
        "shared_course_top5_weight_share": round(top5_w / tot_sc_w, 4),
        "shared_course_leverage": leverage,
        "shared_course_by_season": sc_by_season,
        "ble20200626_day_vs_primary": {
            "day_weight": round(b626["coord"]["course_weight"], 3),
            "day_v_common": round(b626["coord"]["course_vel"], 4),
            "primary_weight": round(hr[b626["primary_recording"]][1], 3),
            "primary_v_common": round(hr[b626["primary_recording"]][0], 4),
        },
        "click_pace_normalized_valid_days": {
            "n_valid_days": len(p_sub),
            "n_zero_denom_days": sum(1 for r in qual if "pace_ab" in r["coord"]) - len(p_sub),
            "spearman_r": round(r_pn, 4),
            "p_perm": round(p_pn, 6),
        },
    }

    # 4. Exact plan-text covariates (H1 without log n_sel; H3b without snr & log n_sel)
    enc_103 = sc.merge_encounters(qual, 2)
    plan_covs = {}
    for lbl, sub in (("H1_blind", qual), ("H1_untouched", u_qual), ("H1_encounters_103", enc_103)):
        rp, pp = sc.partial_spearman([r["day_ipi_ms"] for r in sub], [float(r["n_whales"]) for r in sub], _plan_design(sub, True, True), rng)
        plan_covs[lbl] = {"r": round(rp, 4), "p_perm": round(pp, 6)}
    for lbl, sub in (("H3b_blind", qual), ("H3b_encounters_103", enc_103)):
        rp, pp = sc.partial_spearman([r["day_ipi_ms"] for r in sub], [r["med_depth_m"] for r in sub], _plan_design(sub, False, False), rng)
        plan_covs[lbl] = {"r": round(rp, 4), "p_perm": round(pp, 6)}

    # 5. Per-file re-aggregated S3 (Z>=5.5 and CEP-only)
    s3_z55, s3_cep = [], []
    for r in blind:
        bq = r["bef_z_joint_h"] is not None and r["bef_z_joint_h"] >= 5.5
        aq = r["aft_z_joint_h"] is not None and r["aft_z_joint_h"] >= 5.5
        if bq and aq and abs(r["aft_ipi_ms"] - r["bef_ipi_ms"]) <= 0.50:
            s3_z55.append(dict(r, day_ipi_ms=0.5 * (r["bef_ipi_ms"] + r["aft_ipi_ms"]), day_med_snr_db=0.5 * (r["bef_med_snr_db"] + r["aft_med_snr_db"]), day_n_sel=r["bef_n_sel"] + r["aft_n_sel"]))
        elif bq and (not aq or r["bef_z_joint_h"] >= r["aft_z_joint_h"]):
            s3_z55.append(dict(r, day_ipi_ms=r["bef_ipi_ms"], day_med_snr_db=r["bef_med_snr_db"], day_n_sel=r["bef_n_sel"]))
        elif aq:
            s3_z55.append(dict(r, day_ipi_ms=r["aft_ipi_ms"], day_med_snr_db=r["aft_med_snr_db"], day_n_sel=r["aft_n_sel"]))

        bcq = r["bef_z_cep_h"] is not None and r["bef_z_cep_h"] >= 4.5
        acq = r["aft_z_cep_h"] is not None and r["aft_z_cep_h"] >= 4.5
        if bcq and acq and abs(r["aft_cep_ipi_ms"] - r["bef_cep_ipi_ms"]) <= 0.50:
            s3_cep.append(dict(r, day_ipi_ms=0.5 * (r["bef_cep_ipi_ms"] + r["aft_cep_ipi_ms"]), day_med_snr_db=0.5 * (r["bef_med_snr_db"] + r["aft_med_snr_db"]), day_n_sel=r["bef_n_sel"] + r["aft_n_sel"]))
        elif bcq and (not acq or r["bef_z_cep_h"] >= r["aft_z_cep_h"]):
            s3_cep.append(dict(r, day_ipi_ms=r["bef_cep_ipi_ms"], day_med_snr_db=r["bef_med_snr_db"], day_n_sel=r["bef_n_sel"]))
        elif acq:
            s3_cep.append(dict(r, day_ipi_ms=r["aft_cep_ipi_ms"], day_med_snr_db=r["aft_med_snr_db"], day_n_sel=r["aft_n_sel"]))

    reagg_z55_h1 = sc.score_h1(s3_z55, rng)
    reagg_cep_h1 = sc.score_h1(s3_cep, rng)
    reagg_z55_sites = {
        s: {"n": len(vs), "med_ipi_ms": round(statistics.median(vs), 4)}
        for s in ("ble", "sav", "wil", "chb")
        for vs in ([r["day_ipi_ms"] for r in s3_z55 if r["site"] == s],)
        if vs
    }
    n_partner_lt_5p5 = sum(
        1 for r in qual
        if r["day_z_joint_h"] >= 5.5 and r["pair_both_qual"] == 1
        and abs(r["pair_dipi_ms"]) <= 0.50
        and (r["bef_z_joint_h"] < 5.5 or r["aft_z_joint_h"] < 5.5)
    )
    reagg_s3 = {
        "strict_Z5p5_per_file": {
            "n_qual": len(s3_z55),
            "n_partner_lt_5p5_in_frozen": n_partner_lt_5p5,
            "n_ipi_changed_vs_frozen": sum(1 for r in s3_z55 if abs(r["day_ipi_ms"] - next(q["day_ipi_ms"] for q in qual if q["station_day"] == r["station_day"])) > 1e-4),
            "raw_spearman": reagg_z55_h1["H1b_spearman_ipi_nw"],
            "partial_frozen_covs": reagg_z55_h1["H1b_partial_spearman_ipi_nw"],
            "site_medians": reagg_z55_sites,
        },
        "cep_only_per_file": {
            "n_qual": len(s3_cep),
            "raw_spearman": reagg_cep_h1["H1b_spearman_ipi_nw"],
            "partial_frozen_covs": reagg_cep_h1["H1b_partial_spearman_ipi_nw"],
        },
    }

    # 6. Pre-abstention encounter clustering (all 229 blind days first) & encounter-clean S1 & encounter nw>=5
    by_site_all = collections.defaultdict(list)
    for r in blind:
        by_site_all[r["site"]].append(r)
    enc_100, enc_clean_days = [], []
    for site, sr in sorted(by_site_all.items()):
        sr.sort(key=lambda x: x["date"])
        clusters = []
        for r in sr:
            d = dt.date.fromisoformat(r["date"])
            if not clusters or (d - dt.date.fromisoformat(clusters[-1][-1]["date"])).days > 2:
                clusters.append([r])
            else:
                clusters[-1].append(r)
        for cl in clusters:
            has_peek = any(x["split"] != "BLIND_UNTOUCHED" for x in cl)
            qcl = [x for x in cl if x["day_ipi_ms"] is not None]
            if not has_peek:
                enc_clean_days.extend(qcl)
            if qcl:
                enc_100.append({
                    "site": site,
                    "season": cl[0]["season"],
                    "day_ipi_ms": statistics.median([x["day_ipi_ms"] for x in qcl]),
                    "n_whales": max(x["n_whales"] for x in cl),
                    "med_depth_m": statistics.median([x["med_depth_m"] for x in cl]),
                    "med_range_m": statistics.median([x["med_range_m"] for x in cl]),
                    "day_med_snr_db": statistics.median([x["day_med_snr_db"] for x in qcl if x["day_med_snr_db"] is not None]),
                    "day_n_sel": sum(x["day_n_sel"] for x in qcl),
                })
    r_e100_f, p_e100_f = sc.partial_spearman([x["day_ipi_ms"] for x in enc_100], [float(x["n_whales"]) for x in enc_100], sc.build_confounder_matrix(enc_100, True), rng)
    r_e100_p, p_e100_p = sc.partial_spearman([x["day_ipi_ms"] for x in enc_100], [float(x["n_whales"]) for x in enc_100], _plan_design(enc_100, True, True), rng)
    r_ec, p_ec = sc.partial_spearman([x["day_ipi_ms"] for x in enc_clean_days], [float(x["n_whales"]) for x in enc_clean_days], sc.build_confounder_matrix(enc_clean_days, True), rng)
    enc103_nw5 = sc.score_h1(enc_103, rng, small_lt=4.0, large_ge=4.2, group_ge=5)["H1a_group_rate"]
    enc103_nw7_ipis = sorted(x["day_ipi_ms"] for x in enc_103 if x["n_whales"] >= 7)

    encounters_audit = {
        "pre_abstention_n_encounters": len(enc_100),
        "pre_abstention_partial_sum_nsel": {"r": round(r_e100_f, 4), "p_perm": round(p_e100_f, 6)},
        "pre_abstention_partial_plan_covs": {"r": round(r_e100_p, 4), "p_perm": round(p_e100_p, 6)},
        "encounter_clean_s1_n_days": len(enc_clean_days),
        "encounter_clean_s1_partial_frozen_covs": {"r": round(r_ec, 4), "p_perm": round(p_ec, 6)},
        "encounters_103_nw_ge5": enc103_nw5,
        "encounters_103_nw_ge7_small": f"{sum(1 for x in enc103_nw7_ipis if x < 4.0)}/{len(enc103_nw7_ipis)}",
        "encounters_103_nw_ge7_ipi_range_ms": [round(min(enc103_nw7_ipis), 4), round(max(enc103_nw7_ipis), 4)],
    }

    # 7. H2b derangement, per-site / per-season breakdown, and bracket time gaps
    pairs_all = [r for r in blind if r["pair_both_qual"] == 1]
    dts = [r["aft_dt_s"] - r["bef_dt_s"] for r in pairs_all]
    h2b_by_group = {}
    for lbl, pred in (
        ("BLE", lambda r: r["site"] == "ble"),
        ("SAV", lambda r: r["site"] == "sav"),
        ("WIL", lambda r: r["site"] == "wil"),
        ("2017-2018", lambda r: r["season"] == "2017-2018"),
        ("2018-2019", lambda r: r["season"] == "2018-2019"),
        ("2019-2020", lambda r: r["season"] == "2019-2020"),
    ):
        sub = [r for r in pairs_all if pred(r)]
        ad = [abs(r["pair_dipi_ms"]) for r in sub]
        rsp, _ = sc.spearman_perm([r["bef_ipi_ms"] for r in sub], [r["aft_ipi_ms"] for r in sub], rng)
        h2b_by_group[lbl] = {
            "n": len(sub),
            "med_abs_dipi_ms": round(statistics.median(ad), 4),
            "spearman_r": round(rsp, 4),
        }
    nw1_pairs = [r for r in pairs_all if r["n_whales"] == 1]
    nw1_strata = collections.Counter((r["site"], r["season"]) for r in nw1_pairs)
    nw1_n_perms = 1
    for c in nw1_strata.values():
        nw1_n_perms *= math.factorial(c)
    h2b_audit = {
        "pair_dt_s_min": round(min(dts), 1),
        "pair_dt_s_max": round(max(dts), 1),
        "n_pairs_gt_1200s": sum(1 for d in dts if d > 1200.0),
        "single_whale_n_strata": len(nw1_strata),
        "single_whale_total_distinct_perms": nw1_n_perms,
        "derangement_blind_nw_ge2": _derange_null([r for r in pairs_all if r["n_whales"] >= 2], rng),
        "derangement_untouched_nw_ge2": _derange_null([r for r in unt if r["pair_both_qual"] == 1 and r["n_whales"] >= 2], rng),
        "derangement_strict_Z5p5_nw_ge2": _derange_null(
            [r for r in blind if r["bef_z_joint_h"] is not None and r["aft_z_joint_h"] is not None and r["bef_z_joint_h"] >= 5.5 and r["aft_z_joint_h"] >= 5.5 and r["n_whales"] >= 2],
            rng,
        ),
        "by_site_and_season": h2b_by_group,
    }

    # 8. Separate H1 per site (BLE, SAV, WIL) + 3-site KW without CHB + site-by-season medians
    h1_by_site = {}
    for site in ("ble", "sav", "wil"):
        sub = [r for r in qual if r["site"] == site]
        sm = [r["n_whales"] for r in sub if r["day_ipi_ms"] < 4.0]
        lg = [r["n_whales"] for r in sub if r["day_ipi_ms"] >= 4.2]
        rsp, psp = sc.spearman_perm([r["day_ipi_ms"] for r in sub], [float(r["n_whales"]) for r in sub], rng)
        h1_by_site[site] = {
            "n": len(sub),
            "small_n": len(sm),
            "small_mean_nw": round(statistics.fmean(sm), 3),
            "small_nw_ge3": f"{sum(1 for x in sm if x >= 3)}/{len(sm)}",
            "large_n": len(lg),
            "large_mean_nw": round(statistics.fmean(lg), 3),
            "large_nw_ge3": f"{sum(1 for x in lg if x >= 3)}/{len(lg)}",
            "raw_spearman": {"r": round(rsp, 4), "p_perm": round(psp, 6)},
        }
    kw3 = sc.kruskal_wallis_perm({s: [r["day_ipi_ms"] for r in qual if r["site"] == s] for s in ("ble", "sav", "wil")}, rng)
    site_by_season = {}
    for sea in ("2017-2018", "2018-2019", "2019-2020"):
        site_by_season[sea] = {}
        for s in ("ble", "sav", "wil", "chb"):
            vs = [r["day_ipi_ms"] for r in qual if r["season"] == sea and r["site"] == s]
            if vs:
                site_by_season[sea][s] = {"n": len(vs), "med_ipi_ms": round(statistics.median(vs), 4)}

    # 9. Low-lag (<2.3 ms) audit, S7 nw>=2, abstention selection bias, and grazing-angle check
    lag_bands = {}
    for lbl, fn in (
        ("lt_2p3", lambda x: x < 2.3),
        ("2p3_to_2p5", lambda x: 2.3 <= x < 2.5),
        ("2p5_to_4p0", lambda x: 2.5 <= x < 4.0),
        ("ge_4p0", lambda x: x >= 4.0),
    ):
        sub = [r for r in qual if fn(r["day_ipi_ms"])]
        lag_bands[lbl] = {
            "n": len(sub),
            "both_qual": sum(1 for r in sub if r["pair_both_qual"] == 1),
            "z_ge_5p5": sum(1 for r in sub if r["day_z_joint_h"] >= 5.5),
            "cep_ok": sum(1 for r in sub if r["day_cep_ipi_ms"] is not None),
        }
    sub_ge23 = [r for r in qual if r["day_ipi_ms"] >= 2.3]
    r_ge23, p_ge23 = sc.spearman_perm([r["day_ipi_ms"] for r in sub_ge23], [float(r["n_whales"]) for r in sub_ge23], rng)

    sm_nw2 = [r for r in qual if r["day_ipi_ms"] < 4.0 and r["n_whales"] >= 2]
    h_nw2 = [r["station_day"] for r in sm_nw2 if any(r[k] is not None and r[k] >= 4.5 for k in ("bef_lg_nonharm_z", "aft_lg_nonharm_z"))]

    q_nw1 = sum(1 for r in qual if r["n_whales"] == 1)
    t_nw1 = sum(1 for r in blind if r["n_whales"] == 1)
    q_nw5 = sum(1 for r in qual if r["n_whales"] >= 5)
    t_nw5 = sum(1 for r in blind if r["n_whales"] >= 5)
    sel_fisher_p = sc.fisher_exact_two_sided(q_nw1, t_nw1 - q_nw1, q_nw5, t_nw5 - q_nw5)

    grazing = {}
    for site in ("ble", "sav", "wil"):
        sub = [r for r in qual if r["site"] == site]
        h_sea = SITE_META[site]["seafloor_m"]
        # Use vertical height / slant range (note med_range_m is horizontal range from tracker, so slant = hypot(dz, range))
        sin_el = [(h_sea - r["med_depth_m"]) / math.hypot(h_sea - r["med_depth_m"], r["med_range_m"]) for r in sub]
        rsp, psp = sc.spearman_perm(sin_el, [r["day_ipi_ms"] for r in sub], rng)
        grazing[site] = {
            "n": len(sub),
            "seafloor_m": h_sea,
            "spearman_sin_el_ipi": round(rsp, 4),
            "p_perm": round(psp, 6),
        }

    controls_audit = {
        "lag_bands": lag_bands,
        "H1_excluding_lt_2p3ms": {"n": len(sub_ge23), "raw_spearman_r": round(r_ge23, 4), "p_perm": round(p_ge23, 6)},
        "S7_hidden_large_nw_ge2": {"count": f"{len(h_nw2)}/{len(sm_nw2)}", "station_days": h_nw2},
        "abstention_profile": {
            "qual_med_nw": statistics.median([r["n_whales"] for r in qual]),
            "qual_med_depth_m": round(statistics.median([r["med_depth_m"] for r in qual]), 1),
            "qual_med_range_m": round(statistics.median([r["med_range_m"] for r in qual]), 1),
            "abstain_med_nw": statistics.median([r["n_whales"] for r in abs_r]),
            "abstain_med_depth_m": round(statistics.median([r["med_depth_m"] for r in abs_r]), 1),
            "abstain_med_range_m": round(statistics.median([r["med_range_m"] for r in abs_r]), 1),
            "abstain_both_ge8_clicks": f"{sum(1 for r in abs_r if r['bef_n_sel'] >= 8 and r['aft_n_sel'] >= 8)}/{len(abs_r)}",
            "abstain_either_ge8_clicks": f"{sum(1 for r in abs_r if r['bef_n_sel'] >= 8 or r['aft_n_sel'] >= 8)}/{len(abs_r)}",
            "abstain_both_lt8_clicks": f"{sum(1 for r in abs_r if r['bef_n_sel'] < 8 and r['aft_n_sel'] < 8)}/{len(abs_r)}",
            "qual_rate_nw1": f"{q_nw1}/{t_nw1}",
            "qual_rate_nw_ge5": f"{q_nw5}/{t_nw5}",
            "selection_bias_fisher_p": round(sel_fisher_p, 8),
        },
        "grazing_angle_sin_el": grazing,
        "file_sizes_mb": {
            "375k_min": round(min(r[k] for r in rows if r["season"] == "2017-2018" for k in ("bef_full_size", "aft_full_size")) / 1e6, 2),
            "375k_max": round(max(r[k] for r in rows if r["season"] == "2017-2018" for k in ("bef_full_size", "aft_full_size")) / 1e6, 2),
            "512k_min": round(min(r[k] for r in rows if r["season"] != "2017-2018" for k in ("bef_full_size", "aft_full_size")) / 1e6, 2),
            "512k_max": round(max(r[k] for r in rows if r["season"] != "2017-2018" for k in ("bef_full_size", "aft_full_size")) / 1e6, 2),
        },
    }

    return {
        "dev_actual": dev_actual,
        "simultaneous_1min": simultaneous_1min,
        "h2a_audit": h2a_audit,
        "plan_text_covariates": plan_covs,
        "reaggregated_s3": reagg_s3,
        "encounters_audit": encounters_audit,
        "h2b_audit": h2b_audit,
        "h1_by_site": h1_by_site,
        "h3a_three_site_kw_no_chb": kw3,
        "site_by_season_medians": site_by_season,
        "controls_audit": controls_audit,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproducible post-hoc audit for ADEON 375-512 kHz IPI study.")
    parser.add_argument("--csv", type=Path, default=sc.DEFAULT_CSV)
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()
    out = run_posthoc(args.csv)
    txt = json.dumps(out, indent=2, sort_keys=True)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(txt + "\n")
    print(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
