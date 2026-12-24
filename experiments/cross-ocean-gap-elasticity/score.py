#!/usr/bin/env python3
"""T-2631: Cross-ocean leave-one-gap-out coda tempo elasticity (S02, S782M, S01, S03, S19A).

Frozen plan: experiments/cross-ocean-gap-elasticity/plan.md
Note: s03_galapagos_2023.csv has no CodaType/Clan columns, so S03 cells use
(date, date, f"n{nClicks}").
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA256 = {
    "S02": ("pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("med.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S03": ("s03_galapagos_2023.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
    "S19A": ("S19A.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}

MIN_CLICKS = 5
MIN_CELL_N = 10
N_SHUF = 500
N_BOOT = 2000
N_FLIPS_LARGE = 10000
BAD_TYPES = {"", "NA", "N/A", "#N/A", "NAN", "NONE", "NOISE", "*NOISE*"}
DATE_RE_YMD = re.compile(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})")
DATE_RE_COMPACT = re.compile(r"^(\d{4})(\d{2})(\d{2})$")
DATE_RE_DMY = re.compile(r"^(\d{1,2})[-/](\d{1,2})[-/](\d{4})")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_date(val: str) -> str:
    s = val.strip()
    m = DATE_RE_YMD.match(s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"{y:04d}-{mo:02d}-{d:02d}" if (1950 <= y <= 2030 and 1 <= mo <= 12 and 1 <= d <= 31) else ""
    m = DATE_RE_COMPACT.match(s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"{y:04d}-{mo:02d}-{d:02d}" if (1950 <= y <= 2030 and 1 <= mo <= 12 and 1 <= d <= 31) else ""
    m = DATE_RE_DMY.match(s)
    if m:
        a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"{y:04d}-{a:02d}-{b:02d}" if (1950 <= y <= 2030 and 1 <= a <= 31 and 1 <= b <= 31) else ""
    return ""


def clean_type(val: str) -> str:
    s = val.strip()
    if s.upper() in BAD_TYPES or "NOISE" in s.upper():
        return ""
    return s


def parse_positive_icis(row: dict[str, str], max_k: int, expected_m: int | None = None) -> list[float] | None:
    vals: list[float] = []
    if expected_m is not None:
        for j in range(1, expected_m + 1):
            raw = row.get(f"ICI{j}", "").strip()
            if not raw:
                return None
            try:
                v = float(raw)
            except ValueError:
                return None
            if not (math.isfinite(v) and v > 0.0):
                return None
            vals.append(v)
        return vals
    for j in range(1, max_k + 1):
        raw = row.get(f"ICI{j}", "").strip()
        if not raw:
            break
        try:
            v = float(raw)
        except ValueError:
            break
        if not math.isfinite(v) or v <= 0.0:
            break
        vals.append(v)
    return vals if len(vals) >= MIN_CLICKS - 1 else None


def load_s01_date_map(s01_path: Path) -> dict[str, str]:
    dmap: dict[str, str] = {}
    with s01_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            cid = row.get("codaNUM2018", "").strip()
            dt = norm_date(row.get("Date", ""))
            if cid and dt:
                dmap[cid] = dt
    return dmap


def load_cohort(key: str, data_dir: Path) -> list[dict]:
    fname, exp_sha = EXPECTED_SHA256[key]
    path = data_dir / fname
    got = sha256_file(path)
    if got != exp_sha:
        raise ValueError(f"SHA-256 mismatch for {key} ({fname}): {got} != {exp_sha}")

    rows: list[dict] = []
    if key == "S02":
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                dt = norm_date(r.get("date", ""))
                clan = r.get("clan_name", "").strip()
                ctype = clean_type(r.get("coda_type", ""))
                if not dt or not clan or clan.upper() in BAD_TYPES or not ctype:
                    continue
                try:
                    nc = int(float(r.get("nclicks", "0")))
                except ValueError:
                    continue
                if nc < MIN_CLICKS:
                    continue
                icis = parse_positive_icis(r, 40, nc - 1)
                if icis is None:
                    continue
                rows.append({"date": dt, "group": clan, "ctype": ctype, "icis": icis})

    elif key == "S782M":
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                dt = norm_date(r.get("date", ""))
                ctype = clean_type(r.get("codatype", ""))
                if not dt or not ctype:
                    continue
                try:
                    nc = int(float(r.get("nclicks", "0")))
                except ValueError:
                    continue
                if nc < MIN_CLICKS:
                    continue
                icis = parse_positive_icis(r, 20, nc - 1)
                if icis is None:
                    continue
                rows.append({"date": dt, "group": dt, "ctype": ctype, "icis": icis})

    elif key == "S01":
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                dt = norm_date(r.get("Date", ""))
                unit = r.get("Unit", "").strip() or dt
                ctype = clean_type(r.get("CodaType", ""))
                if not dt or not ctype:
                    continue
                try:
                    nc = int(float(r.get("nClicks", "0")))
                except ValueError:
                    continue
                if nc < MIN_CLICKS:
                    continue
                icis = parse_positive_icis(r, 20, nc - 1)
                if icis is None:
                    continue
                rows.append({"date": dt, "group": unit, "ctype": ctype, "icis": icis})

    elif key == "S03":
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                dt = norm_date(r.get("date", ""))
                if not dt:
                    continue
                icis = parse_positive_icis(r, 25, None)
                if icis is None:
                    continue
                nc = len(icis) + 1
                rows.append({"date": dt, "group": dt, "ctype": f"n{nc}", "icis": icis})

    elif key == "S19A":
        s01_dmap = load_s01_date_map(data_dir / EXPECTED_SHA256["S01"][0])
        raw_s19: list[dict] = []
        tag_dates: dict[str, Counter] = defaultdict(Counter)
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r.get("Focal", "").strip() not in ("1", "1.0"):
                    continue
                tag = r.get("Tag", "").strip()
                ctype = clean_type(r.get("guy_coda_type", ""))
                if not tag or not ctype:
                    continue
                cid = r.get("codaNUM2018", "").strip()
                dt = s01_dmap.get(cid, "")
                if dt:
                    tag_dates[tag][dt] += 1
                icis = parse_positive_icis(r, 40, None)
                if icis is None:
                    continue
                raw_s19.append({"tag": tag, "row_dt": dt, "ctype": ctype, "icis": icis})
        modal_dt = {t: cnt.most_common(1)[0][0] for t, cnt in tag_dates.items() if cnt}
        dated = []
        for item in raw_s19:
            dt = item["row_dt"] or modal_dt.get(item["tag"], "")
            if dt:
                dated.append({**item, "date": dt, "m": len(item["icis"])})
        # Cross-tag dedup within same (date, m): max|ICI_a - ICI_b| <= 0.002 s, keep lexicographically first tag
        dated.sort(key=lambda x: (x["date"], x["m"], x["tag"]))
        kept_by_dm: dict[tuple[str, int], list[dict]] = defaultdict(list)
        for item in dated:
            dm = (item["date"], item["m"])
            is_dup = False
            for prev in kept_by_dm[dm]:
                if prev["tag"] != item["tag"]:
                    if max(abs(a - b) for a, b in zip(prev["icis"], item["icis"])) <= 0.002:
                        is_dup = True
                        break
            if not is_dup:
                kept_by_dm[dm].append(item)
                rows.append({"date": item["date"], "group": item["tag"], "ctype": item["ctype"], "icis": item["icis"]})

    # Compute per-coda log-ICIs, sample SD (ddof=1), min_ici, and fix even/uneven class per coda_type
    sds_by_type: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        logs = [math.log(v) for v in r["icis"]]
        r["logs"] = logs
        r["min_ici"] = min(r["icis"])
        m = len(logs)
        mu = sum(logs) / m
        sd = math.sqrt(sum((x - mu) ** 2 for x in logs) / (m - 1))
        r["sd"] = sd
        sds_by_type[r["ctype"]].append(sd)

    rhythm_class = {ct: ("even" if float(np.median(vals)) < 0.25 else "uneven") for ct, vals in sds_by_type.items()}
    for r in rows:
        r["rhythm"] = rhythm_class[r["ctype"]]
    return rows


def cell_elasticities(L: np.ndarray) -> tuple[float, float, float] | None:
    """L: shape (n, m) with m >= 4. Returns (beta_first, beta_interior, beta_last) or None."""
    n, m = L.shape
    row_sum = L.sum(axis=1)
    betas = np.empty(m, dtype=np.float64)
    for j in range(m):
        y = L[:, j]
        t_minus = (row_sum - y) / (m - 1.0)
        tc = t_minus - t_minus.mean()
        var_t = float(np.dot(tc, tc))
        if var_t <= 1e-12:
            return None
        yc = y - y.mean()
        betas[j] = float(np.dot(tc, yc) / var_t)
    b_first = float(betas[0])
    b_last = float(betas[-1])
    b_int = float(betas[1:-1].mean())
    return b_first, b_int, b_last


def two_sided_sign_flip_p(vals: np.ndarray, seed: int = 20261224) -> float:
    d = np.asarray(vals, dtype=np.float64)
    n = len(d)
    if n == 0:
        return 1.0
    obs = abs(float(d.mean()))
    if n <= 16:
        cnt = 0
        for signs in itertools.product((-1.0, 1.0), repeat=n):
            if abs(float(np.dot(d, signs)) / n) >= obs - 1e-15:
                cnt += 1
        return cnt / (1 << n)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_FLIPS_LARGE, n))
    means = np.abs((signs * d[None, :]).mean(axis=1))
    return float((1 + np.sum(means >= obs - 1e-15)) / (N_FLIPS_LARGE + 1))


def score_subset(rows: list[dict], run_shuf: bool = True, seed: int = 20261224) -> dict:
    cells: dict[tuple[str, str, str], list[list[float]]] = defaultdict(list)
    for r in rows:
        cells[(r["date"], r["group"], r["ctype"])].append(r["logs"])

    # Group qualifying cells by date
    by_date: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    qual_mats: list[tuple[str, np.ndarray]] = []
    n_codas = 0
    for (dt, grp, ct), mats in sorted(cells.items()):
        # Ensure consistent gap length within cell (S01/S02 types can rarely mix nClicks)
        by_m: dict[int, list[list[float]]] = defaultdict(list)
        for v in mats:
            by_m[len(v)].append(v)
        for m, sub in sorted(by_m.items()):
            if len(sub) < MIN_CELL_N:
                continue
            L = np.asarray(sub, dtype=np.float64)
            el = cell_elasticities(L)
            if el is None:
                continue
            by_date[dt].append(el)
            qual_mats.append((dt, L))
            n_codas += len(sub)

    dates = sorted(by_date.keys())
    if not dates:
        return {"n_cells": 0, "n_dates": 0, "n_codas": 0}

    bf_d = np.array([np.mean([x[0] for x in by_date[d]]) for d in dates])
    bi_d = np.array([np.mean([x[1] for x in by_date[d]]) for d in dates])
    bl_d = np.array([np.mean([x[2] for x in by_date[d]]) for d in dates])
    dl_d = bl_d - bi_d
    df_d = bf_d - bi_d

    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(dates), size=(N_BOOT, len(dates)))
    dl_boot = dl_d[idx].mean(axis=1)
    df_boot = df_d[idx].mean(axis=1)

    res = {
        "n_cells": len(qual_mats),
        "n_dates": len(dates),
        "n_codas": n_codas,
        "beta_first": float(bf_d.mean()),
        "beta_interior": float(bi_d.mean()),
        "beta_last": float(bl_d.mean()),
        "diff_last": float(dl_d.mean()),
        "diff_last_ci_lo": float(np.quantile(dl_boot, 0.025)),
        "diff_last_ci_hi": float(np.quantile(dl_boot, 0.975)),
        "p_diff_last": two_sided_sign_flip_p(dl_d, seed=seed),
        "n_dates_last_stiffer": int(np.sum(dl_d < 0)),
        "diff_first": float(df_d.mean()),
        "diff_first_ci_lo": float(np.quantile(df_boot, 0.025)),
        "diff_first_ci_hi": float(np.quantile(df_boot, 0.975)),
        "p_diff_first": two_sided_sign_flip_p(df_d, seed=seed + 1),
    }

    if run_shuf:
        rng_s = np.random.default_rng(seed)
        d_to_i = {d: i for i, d in enumerate(dates)}
        nd = len(dates)
        sum_bi = np.zeros((N_SHUF, nd))
        sum_dl = np.zeros((N_SHUF, nd))
        cnt_d = np.zeros((N_SHUF, nd))
        for dt, L in qual_mats:
            di = d_to_i[dt]
            n_r, m = L.shape
            for s in range(N_SHUF):
                Ls = np.empty_like(L)
                for j in range(m):
                    Ls[:, j] = L[rng_s.permutation(n_r), j]
                el = cell_elasticities(Ls)
                if el is not None:
                    sum_bi[s, di] += el[1]
                    sum_dl[s, di] += (el[2] - el[1])
                    cnt_d[s, di] += 1.0
        with np.errstate(invalid="ignore", divide="ignore"):
            bi_s = np.nanmean(np.where(cnt_d > 0, sum_bi / cnt_d, np.nan), axis=1)
            dl_s = np.nanmean(np.where(cnt_d > 0, sum_dl / cnt_d, np.nan), axis=1)
        res["shuf_beta_interior_mean"] = float(np.mean(bi_s))
        res["p_shuf_interior_pos"] = float((1 + np.sum(bi_s >= res["beta_interior"] - 1e-12)) / (N_SHUF + 1))
        res["shuf_diff_last_mean"] = float(np.mean(dl_s))
        res["p_shuf_diff_last"] = float((1 + np.sum(np.abs(dl_s - np.mean(dl_s)) >= abs(res["diff_last"] - np.mean(dl_s)) - 1e-12)) / (N_SHUF + 1))

    return res


def self_test() -> None:
    rng = np.random.default_rng(99)
    # 1. Independent gaps -> beta ~ 0, diff_last ~ 0
    rows_ind = []
    for d in range(15):
        for _ in range(30):
            logs = rng.normal(-1.5, 0.2, size=5).tolist()
            rows_ind.append({"date": f"2020-01-{d+1:02d}", "group": "G", "ctype": "T", "logs": logs})
    r_ind = score_subset(rows_ind, run_shuf=False)
    assert abs(r_ind["beta_interior"]) < 0.15 and abs(r_ind["diff_last"]) < 0.15, f"Indep failed: {r_ind}"

    # 2. Planted stiff ending (first 4 gaps scale with c, last gap stiff)
    rows_stiff = []
    for d in range(15):
        for _ in range(30):
            c = rng.normal(0.0, 0.3)
            logs = [c + rng.normal(0, 0.03), c + rng.normal(0, 0.03), c + rng.normal(0, 0.03), c + rng.normal(0, 0.03), 0.15 * c + rng.normal(0, 0.03)]
            rows_stiff.append({"date": f"2020-01-{d+1:02d}", "group": "G", "ctype": "T", "logs": logs})
    r_stiff = score_subset(rows_stiff, run_shuf=False)
    assert r_stiff["beta_interior"] > 0.8 and r_stiff["diff_last"] < -0.6 and r_stiff["p_diff_last"] < 0.005, f"Stiff failed: {r_stiff}"
    print(f"SELF-TEST PASS: indep beta_int={r_ind['beta_interior']:+.3f}; planted stiff-ending beta_int={r_stiff['beta_interior']:+.3f}, beta_last={r_stiff['beta_last']:+.3f}, diff_last={r_stiff['diff_last']:+.3f} (p={r_stiff['p_diff_last']:.5f})")


def per_gap_113(rows: list[dict], seed: int = 20261224) -> dict:
    """Per-gap leave-one-gap-out elasticity for 4-gap (5-click) 1+1+3 cells."""
    cells: dict[tuple[str, str, str], list[list[float]]] = defaultdict(list)
    for r in rows:
        if r["ctype"] == "1+1+3" and len(r["logs"]) == 4:
            cells[(r["date"], r["group"], r["ctype"])].append(r["logs"])
    by_d: dict[str, list[np.ndarray]] = defaultdict(list)
    n_cells = 0
    for (dt, grp, ct), sub in sorted(cells.items()):
        if len(sub) < MIN_CELL_N:
            continue
        L = np.asarray(sub, dtype=np.float64)
        rs = L.sum(axis=1)
        bs = np.empty(4, dtype=np.float64)
        ok = True
        for j in range(4):
            y = L[:, j]
            tm = (rs - y) / 3.0
            tc = tm - tm.mean()
            vt = float(np.dot(tc, tc))
            if vt <= 1e-12:
                ok = False
                break
            bs[j] = float(np.dot(tc, y - y.mean()) / vt)
        if ok:
            by_d[dt].append(bs)
            n_cells += 1
    dates = sorted(by_d.keys())
    if not dates:
        return {"n_cells": 0, "n_dates": 0}
    mat = np.array([np.mean(by_d[d], axis=0) for d in dates])
    d12 = mat[:, 0] - mat[:, 1]
    d23 = mat[:, 1] - mat[:, 2]
    return {
        "n_cells": n_cells,
        "n_dates": len(dates),
        "betas": [float(v) for v in mat.mean(axis=0)],
        "diff_1_2": float(d12.mean()),
        "p_1_2": two_sided_sign_flip_p(d12, seed=seed),
        "diff_2_3": float(d23.mean()),
        "p_2_3": two_sided_sign_flip_p(d23, seed=seed + 1),
    }


def even_vs_uneven_diff_last(rows: list[dict], seed: int = 20261224) -> dict:
    """Compare even vs uneven diff_last across dates (unpaired date permutation + paired shared-date sign-flip)."""
    def date_dl(sub_rows: list[dict]) -> dict[str, float]:
        cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
        for r in sub_rows:
            cells[(r["date"], r["group"], r["ctype"], len(r["logs"]))].append(r["logs"])
        by_d: dict[str, list[float]] = defaultdict(list)
        for (dt, grp, ct, m), sub in sorted(cells.items()):
            if len(sub) < MIN_CELL_N:
                continue
            el = cell_elasticities(np.asarray(sub, dtype=np.float64))
            if el is not None:
                by_d[dt].append(el[2] - el[1])
        return {d: float(np.mean(v)) for d, v in by_d.items()}

    ev = date_dl([r for r in rows if r["rhythm"] == "even"])
    un = date_dl([r for r in rows if r["rhythm"] == "uneven"])
    if not ev or not un:
        return {"n_even_dates": len(ev), "n_uneven_dates": len(un), "n_shared_dates": 0}
    ev_v = np.array(list(ev.values()))
    un_v = np.array(list(un.values()))
    unpaired_diff = float(un_v.mean() - ev_v.mean())
    # Permutation test on unpaired date means
    rng = np.random.default_rng(seed)
    pool = np.concatenate([un_v, ev_v])
    nu = len(un_v)
    cnt = 0
    for _ in range(N_FLIPS_LARGE):
        perm = rng.permutation(pool)
        if abs(float(perm[:nu].mean() - perm[nu:].mean())) >= abs(unpaired_diff) - 1e-15:
            cnt += 1
    p_unpaired = float((1 + cnt) / (N_FLIPS_LARGE + 1))

    shared = sorted(set(ev.keys()) & set(un.keys()))
    paired_diffs = np.array([un[d] - ev[d] for d in shared])
    return {
        "n_even_dates": len(ev),
        "n_uneven_dates": len(un),
        "unpaired_diff_uneven_minus_even": unpaired_diff,
        "p_unpaired": p_unpaired,
        "n_shared_dates": len(shared),
        "paired_diff_uneven_minus_even": float(paired_diffs.mean()) if len(shared) else math.nan,
        "p_paired": two_sided_sign_flip_p(paired_diffs, seed=seed + 2) if len(shared) else 1.0,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.data_dir:
        ap.error("--data-dir required")

    out: dict = {
        "cohorts": {},
        "min_ici_gt_005": {},
        "even_vs_uneven": {},
        "even_vs_uneven_min_ici_gt_005": {},
        "per_gap_113": {},
        "s01_uneven_excl_113": {},
        "verdict": "",
    }
    for key in ["S02", "S782M", "S01", "S03", "S19A"]:
        rows = load_cohort(key, args.data_dir)
        rows05 = [r for r in rows if r["min_ici"] > 0.050]
        out["cohorts"][key] = {
            "all": score_subset(rows, run_shuf=True),
            "even": score_subset([r for r in rows if r["rhythm"] == "even"], run_shuf=False),
            "uneven": score_subset([r for r in rows if r["rhythm"] == "uneven"], run_shuf=False),
        }
        out["min_ici_gt_005"][key] = {
            "all": score_subset(rows05, run_shuf=False),
            "even": score_subset([r for r in rows05 if r["rhythm"] == "even"], run_shuf=False),
            "uneven": score_subset([r for r in rows05 if r["rhythm"] == "uneven"], run_shuf=False),
        }
        out["even_vs_uneven"][key] = even_vs_uneven_diff_last(rows)
        out["even_vs_uneven_min_ici_gt_005"][key] = even_vs_uneven_diff_last(rows05)
        if key in ("S01", "S19A"):
            out["per_gap_113"][key] = per_gap_113(rows)
        if key == "S01":
            u_no113 = [r for r in rows if r["rhythm"] == "uneven" and r["ctype"] != "1+1+3"]
            u_no113_05 = [r for r in rows05 if r["rhythm"] == "uneven" and r["ctype"] != "1+1+3"]
            out["s01_uneven_excl_113"] = {
                "all": score_subset(u_no113, run_shuf=False),
                "min_ici_gt_005": score_subset(u_no113_05, run_shuf=False),
            }

    # Frozen verdict rule (plan.md Section 4)
    oceans = ["S02", "S782M", "S01", "S03"]
    stiff_pass = []
    any_sig_pass = []
    all_signs = []
    ev_un_sig = []
    for k in oceans:
        a = out["cohorts"][k]["all"]
        a05 = out["min_ici_gt_005"][k]["all"]
        if a["n_dates"] > 0:
            all_signs.append(1 if a["diff_last"] > 0 else -1)
        if a["n_dates"] > 0 and a["p_diff_last"] <= 0.0125 and abs(a["diff_last"]) >= 0.15:
            if a05["n_dates"] > 0 and a05["p_diff_last"] <= 0.025 and (a05["diff_last"] * a["diff_last"] > 0):
                any_sig_pass.append(k)
                if a["diff_last"] < 0:
                    stiff_pass.append(k)
        eu = out["even_vs_uneven"][k]
        if eu.get("n_even_dates", 0) > 0 and eu.get("n_uneven_dates", 0) > 0:
            if abs(eu["unpaired_diff_uneven_minus_even"]) >= 0.15 and eu["p_unpaired"] <= 0.0125:
                ev_un_sig.append(k)

    single_universal_sign = len(set(all_signs)) == 1
    # Literal plan.md Section 4 reading: "without a single universal sign across all catalogues" covers both alternatives
    if len(stiff_pass) >= 3:
        verdict = "UNIVERSAL_STIFF_ENDING"
    elif (not single_universal_sign) and (len(any_sig_pass) >= 2 or len(ev_un_sig) >= 1):
        verdict = "ARCHITECTURE_DEPENDENT"
    else:
        verdict = "UNIFORM_OR_NULL"
    out["verdict"] = verdict
    out["single_universal_sign_all4"] = single_universal_sign
    out["oceans_stiff_pass"] = stiff_pass
    out["oceans_any_sig_pass"] = any_sig_pass
    out["oceans_even_vs_uneven_sig"] = ev_un_sig

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(out, indent=2), encoding="utf-8")

    print(f"VERDICT: {verdict} (stiff_pass={stiff_pass}, single_universal_sign={single_universal_sign}, even_vs_uneven_sig={ev_un_sig})")
    for k in ["S02", "S782M", "S01", "S03", "S19A"]:
        for sub in ["all", "even", "uneven"]:
            r = out["cohorts"][k][sub]
            if r["n_dates"] == 0:
                continue
            extra = f" shuf_bi={r['shuf_beta_interior_mean']:+.3f}(p={r['p_shuf_interior_pos']:.3f}) shuf_dl={r['shuf_diff_last_mean']:+.3f}(p={r['p_shuf_diff_last']:.3f})" if "shuf_beta_interior_mean" in r else ""
            print(f"{k:5s} {sub:6s} ({r['n_cells']:3d}c/{r['n_dates']:3d}d/{r['n_codas']:5d}): b1={r['beta_first']:+.3f} bi={r['beta_interior']:+.3f} bm={r['beta_last']:+.3f} | diff_last={r['diff_last']:+.3f} [{r['diff_last_ci_lo']:+.3f},{r['diff_last_ci_hi']:+.3f}] p={r['p_diff_last']:.4f} | diff_first={r['diff_first']:+.3f} p={r['p_diff_first']:.4f}{extra}")
        r05 = out["min_ici_gt_005"][k]["all"]
        if r05["n_dates"] > 0:
            print(f"  {k:5s} min_ICI>0.05 all ({r05['n_cells']:3d}c/{r05['n_dates']:3d}d): diff_last={r05['diff_last']:+.3f} p={r05['p_diff_last']:.4f} | diff_first={r05['diff_first']:+.3f} p={r05['p_diff_first']:.4f}")
        eu = out["even_vs_uneven"][k]
        if eu.get("n_even_dates", 0) > 0 and eu.get("n_uneven_dates", 0) > 0:
            print(f"  {k:5s} even_vs_uneven: unpaired={eu['unpaired_diff_uneven_minus_even']:+.3f} (p={eu['p_unpaired']:.4f}, {eu['n_uneven_dates']}u vs {eu['n_even_dates']}e) | paired ({eu['n_shared_dates']}d)={eu['paired_diff_uneven_minus_even']:+.3f} (p={eu['p_paired']:.4f})")
        eu05 = out["even_vs_uneven_min_ici_gt_005"][k]
        if eu05.get("n_even_dates", 0) > 0 and eu05.get("n_uneven_dates", 0) > 0:
            print(f"  {k:5s} even_vs_uneven (>0.05s): unpaired={eu05['unpaired_diff_uneven_minus_even']:+.3f} (p={eu05['p_unpaired']:.4f}, {eu05['n_uneven_dates']}u vs {eu05['n_even_dates']}e) | paired ({eu05['n_shared_dates']}d)={eu05['paired_diff_uneven_minus_even']:+.3f} (p={eu05['p_paired']:.4f})")
    for k in ("S01", "S19A"):
        pg = out["per_gap_113"][k]
        print(f"  {k:5s} 1+1+3 per-gap ({pg['n_cells']}c/{pg['n_dates']}d): betas={[round(x, 3) for x in pg['betas']]} | g1-g2={pg['diff_1_2']:+.3f} (p={pg['p_1_2']:.4f}) | g2-g3={pg['diff_2_3']:+.3f} (p={pg['p_2_3']:.4f})")
    s_no = out["s01_uneven_excl_113"]["all"]
    s_no05 = out["s01_uneven_excl_113"]["min_ici_gt_005"]
    print(f"S01 uneven excl 1+1+3: all ({s_no['n_cells']}c/{s_no['n_dates']}d) diff_last={s_no['diff_last']:+.3f} p={s_no['p_diff_last']:.4f} | >0.05 ({s_no05['n_cells']}c/{s_no05['n_dates']}d) diff_last={s_no05['diff_last']:+.3f} p={s_no05['p_diff_last']:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
