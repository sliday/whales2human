#!/usr/bin/env python3
"""Independent stdlib-only companion verifier for experiments/adeon_wideband_ipi_score.py.

Imports NOTHING from adeon_wideband_ipi_score.py. Re-implements all statistical engines
independently from scratch:
- Modified Gram-Schmidt QR orthonormal projection for partial Spearman correlations
  (replacing normal-equation Gaussian elimination)
- Direct O(nx * ny) pairwise counting for Mann-Whitney U / AUC (replacing rank-sum formula)
- Log-factorial (math.lgamma) hypergeometric & binomial exact tests (replacing math.comb)
- Independent PRNG seed (987654321) for Monte Carlo permutation p-values & bootstrap CIs
  (proving results are not RNG-seed-specific), plus strict deterministic parity (tol = 1e-4)
  across every deterministic field in the full JSON schema via a zero-exemption fail-closed
  recursive validator.

Usage:
    python3 -I experiments/adeon_wideband_ipi_check.py --selftest
    python3 -I experiments/adeon_wideband_ipi_check.py --primary-json /path/to/primary.json
"""
from __future__ import annotations

import argparse
import collections
import copy
import csv
import datetime as dt
import json
import math
import random
import statistics
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ADEON_DIR = REPO_ROOT / "experiments" / "adeon"
DEFAULT_CSV = REPO_ROOT / "experiments" / "adeon-wideband-ipi-days.csv"
DEFAULT_SHA = REPO_ROOT / "experiments" / "adeon-wideband-ipi.sha256"

CHECK_SEED = 987654321
N_PERM = 10000
N_BOOT = 2000

DET_FLOAT_TOL = 1e-4
MC_P_TOL = 0.004  # Floor for binomial-SE-scaled MC p tolerance
MC_CI_TOL = 0.12
MC_NULL_TOL = 0.05

PRIOR_PEEK_S3_DAYS = frozenset({
    "ble20200113", "ble20200626", "ble20200706",
    "sav20200402", "sav20200412", "sav20200817",
    "wil20191026", "wil20191110", "wil20191122", "wil20191125",
    "wil20191127", "wil20191201", "wil20200511",
    "chb20200224", "chb20200513", "chb20200531", "chb20200603", "chb20200808",
})


def _parse_float(val: str | None) -> float | None:
    if val is None or val == "":
        return None
    x = float(val)
    if not math.isfinite(x):
        return None
    return x


def _quantile(vals: list[float], q: float) -> float:
    if not vals:
        return math.nan
    s = sorted(vals)
    if len(s) == 1:
        return s[0]
    pos = q * (len(s) - 1)
    i0 = int(pos)
    i1 = min(len(s) - 1, i0 + 1)
    return s[i0] * (1.0 - (pos - i0)) + s[i1] * (pos - i0)


def _midranks(vals: list[float]) -> list[float]:
    n = len(vals)
    pairs = sorted((v, i) for i, v in enumerate(vals))
    out = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and pairs[j + 1][0] == pairs[i][0]:
            j += 1
        rk = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            out[pairs[k][1]] = rk
        i = j + 1
    return out


def _corr(a: list[float], b: list[float]) -> float:
    n = len(a)
    if n < 3:
        return math.nan
    ma = sum(a) / n
    mb = sum(b) / n
    sa = sb = sab = 0.0
    for x, y in zip(a, b):
        dx = x - ma
        dy = y - mb
        sa += dx * dx
        sb += dy * dy
        sab += dx * dy
    if sa <= 1e-30 or sb <= 1e-30:
        return math.nan
    return sab / math.sqrt(sa * sb)


def _spearman_check(x: list[float], y: list[float], rng: random.Random) -> tuple[float, float]:
    if len(x) < 3:
        return math.nan, math.nan
    rx = _midranks(x)
    ry = _midranks(y)
    obs = _corr(rx, ry)
    if math.isnan(obs):
        return math.nan, math.nan
    buf = list(ry)
    hits = 0
    for _ in range(N_PERM):
        rng.shuffle(buf)
        if abs(_corr(rx, buf)) >= abs(obs) - 1e-12:
            hits += 1
    return obs, (hits + 1) / (N_PERM + 1)


def _orthonormal_basis_mgs(cols: list[list[float]]) -> list[list[float]]:
    """Modified Gram-Schmidt QR orthonormalization of design-matrix columns."""
    basis: list[list[float]] = []
    for col in cols:
        v = list(col)
        for q in basis:
            dot = sum(vi * qi for vi, qi in zip(v, q))
            for i in range(len(v)):
                v[i] -= dot * q[i]
        norm = math.sqrt(sum(vi * vi for vi in v))
        if norm > 1e-10:
            basis.append([vi / norm for vi in v])
    return basis


def _project_orth(y: list[float], basis: list[list[float]]) -> list[float]:
    r = list(y)
    for q in basis:
        dot = sum(ri * qi for ri, qi in zip(r, q))
        for i in range(len(r)):
            r[i] -= dot * q[i]
    return r


def _partial_spearman_qr(x: list[float], y: list[float], Z_rows: list[list[float]], rng: random.Random) -> tuple[float, float]:
    n = len(x)
    p = len(Z_rows[0])
    if n < p + 4:
        return math.nan, math.nan
    cols = [[Z_rows[i][j] for i in range(n)] for j in range(p)]
    Q = _orthonormal_basis_mgs(cols)
    ex = _project_orth(_midranks(x), Q)
    ey = _project_orth(_midranks(y), Q)
    obs = _corr(ex, ey)
    if math.isnan(obs):
        return math.nan, math.nan
    buf = list(ey)
    hits = 0
    for _ in range(N_PERM):
        rng.shuffle(buf)
        ep = _project_orth(buf, Q)
        if abs(_corr(ex, ep)) >= abs(obs) - 1e-12:
            hits += 1
    return obs, (hits + 1) / (N_PERM + 1)


def _log_comb(n: int, k: int) -> float:
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def _fisher_lgamma(a: int, b: int, c: int, d: int) -> float:
    r1, r2 = a + b, c + d
    c1, c2 = a + c, b + d
    n = r1 + r2
    if n == 0 or r1 == 0 or r2 == 0 or c1 == 0 or c2 == 0:
        return 1.0
    lden = _log_comb(n, c1)

    def pk(k: int) -> float:
        return math.exp(_log_comb(r1, k) + _log_comb(r2, c1 - k) - lden)

    p0 = pk(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    tot = 0.0
    for k in range(lo, hi + 1):
        p = pk(k)
        if p <= p0 * (1.0 + 1e-12):
            tot += p
    return min(1.0, tot)


def _binom_lgamma(k: int, n: int) -> float:
    if n == 0:
        return 1.0
    l2 = n * math.log(2.0)
    p0 = math.exp(_log_comb(n, k) - l2)
    tot = 0.0
    for j in range(n + 1):
        p = math.exp(_log_comb(n, j) - l2)
        if p <= p0 * (1.0 + 1e-12):
            tot += p
    return min(1.0, tot)


def _mw_direct(xs: list[float], ys: list[float], rng: random.Random) -> dict:
    nx, ny = len(xs), len(ys)
    if nx == 0 or ny == 0:
        return {"nx": nx, "ny": ny, "u_auc": math.nan, "diff_mean": math.nan, "diff_med": math.nan, "p_perm": math.nan}
    # Direct pairwise U count (independent of rank-sum algebra)
    u = 0.0
    for x in xs:
        for y in ys:
            if x > y:
                u += 1.0
            elif x == y:
                u += 0.5
    auc = u / (nx * ny)
    comb = xs + ys
    rk = _midranks(comb)
    mean_rk = 0.5 * (nx + ny + 1)
    obs_dev = abs(sum(rk[:nx]) - nx * mean_rk)
    pool = list(rk)
    hits = 0
    for _ in range(N_PERM):
        rng.shuffle(pool)
        if abs(sum(pool[:nx]) - nx * mean_rk) >= obs_dev - 1e-12:
            hits += 1
    diffs = []
    for _ in range(N_BOOT):
        mx = sum(xs[rng.randrange(nx)] for _ in range(nx)) / nx
        my = sum(ys[rng.randrange(ny)] for _ in range(ny)) / ny
        diffs.append(mx - my)
    return {
        "nx": nx,
        "ny": ny,
        "mean_x": round(statistics.fmean(xs), 4),
        "med_x": round(statistics.median(xs), 4),
        "mean_y": round(statistics.fmean(ys), 4),
        "med_y": round(statistics.median(ys), 4),
        "diff_mean": round(statistics.fmean(xs) - statistics.fmean(ys), 4),
        "diff_mean_ci95": [round(_quantile(diffs, 0.025), 4), round(_quantile(diffs, 0.975), 4)],
        "diff_med": round(statistics.median(xs) - statistics.median(ys), 4),
        "u_auc": round(auc, 4),
        "p_perm": round((hits + 1) / (N_PERM + 1), 6),
    }


def _kw_check(groups: dict[str, list[float]], rng: random.Random) -> dict:
    keep = {k: v for k, v in groups.items() if len(v) >= 2}
    if len(keep) < 2:
        return {"k": len(keep), "H": math.nan, "p_perm": math.nan}
    keys = sorted(keep)
    lens = [len(keep[k]) for k in keys]
    flat = [x for k in keys for x in keep[k]]
    n = len(flat)
    rk = _midranks(flat)
    avg_all = 0.5 * (n + 1)

    def stat(rvals: list[float]) -> float:
        off = 0
        ss_between = 0.0
        for ln in lens:
            mg = sum(rvals[off : off + ln]) / ln
            ss_between += ln * (mg - avg_all) ** 2
            off += ln
        return 12.0 * ss_between / (n * (n + 1))

    h0 = stat(rk)
    buf = list(rk)
    hits = 0
    for _ in range(N_PERM):
        rng.shuffle(buf)
        if stat(buf) >= h0 - 1e-12:
            hits += 1
    return {
        "k": len(keys),
        "n_total": n,
        "H": round(h0, 4),
        "p_perm": round((hits + 1) / (N_PERM + 1), 6),
        "by_group": {k: {"n": len(keep[k]), "med": round(statistics.median(keep[k]), 4), "mean": round(statistics.fmean(keep[k]), 4)} for k in keys},
    }


def _load_coord() -> dict[str, dict]:
    out: dict[str, dict] = collections.defaultdict(dict)
    s1 = collections.defaultdict(lambda: [0.0, 0.0, 0, 0.0])
    with (ADEON_DIR / "season-recordings.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            sd = r["station_day"]
            s1[sd][0] += float(r["weight"])
            s1[sd][1] += float(r["weighted_product"])
            s1[sd][2] += int(r["depth_pair_minutes"])
            s1[sd][3] += float(r["depth_product_sum"])
    for sd, (w, wp, dpm, dp) in s1.items():
        if w > 0:
            out[sd]["course_vel"] = wp / w
            out[sd]["course_weight"] = w
        if dpm > 0:
            out[sd]["depth_corr"] = dp / dpm
            out[sd]["depth_pair_min"] = dpm
    with (ADEON_DIR / "heading-days.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            out[r["station_day"]]["course_vel"] = float(r["common_velocity_m2_s2"])
            out[r["station_day"]]["course_weight"] = float(r["weight"])
    with (ADEON_DIR / "formation-days.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            if r["score"] == "":
                continue
            out[r["station_day"]]["form_score"] = float(r["score"])
            out[r["station_day"]]["form_weight"] = float(r["weight"])
    v3 = collections.defaultdict(lambda: [0, 0.0])
    with (ADEON_DIR / "vertical-recordings.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            v3[r["station_day"]][0] += int(r["pair_minutes"])
            v3[r["station_day"]][1] += float(r["product_sum"])
    for sd, (pm, ps) in v3.items():
        if pm > 0:
            out[sd]["depth_corr"] = ps / pm
            out[sd]["depth_pair_min"] = pm
    with (ADEON_DIR / "neighbours-days.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            sd = r["deployment"].split("_")[0] + r["date"]
            if r["pace_ab"] != "":
                out[sd]["pace_ab"] = float(r["pace_ab"])
    return out


def _load_data(csv_path: Path) -> list[dict]:
    coord = _load_coord()
    out = []
    with csv_path.open(newline="") as f:
        for r in csv.DictReader(f):
            d = dict(r)
            for k in (
                "n_whales", "day_max_whales", "n_whale_minutes", "rec_minutes", "n_recs_day",
                "bef_bytes_read", "bef_full_size", "aft_bytes_read", "aft_full_size",
                "bef_n_sel", "aft_n_sel", "day_n_sel", "pair_both_qual",
            ):
                d[k] = int(r[k])
            for k in (
                "med_depth_m", "med_range_m", "single_dz_m", "day_ipi_ms", "day_z_joint_h",
                "day_med_snr_db", "pair_dipi_ms", "day_cep_ipi_ms",
                "bef_ipi_ms", "bef_z_joint_h", "bef_cep_ipi_ms", "bef_z_cep_h", "bef_med_snr_db",
                "aft_ipi_ms", "aft_z_joint_h", "aft_cep_ipi_ms", "aft_z_cep_h", "aft_med_snr_db",
                "bef_lg_nonharm_z", "aft_lg_nonharm_z", "bef_quiet_z_joint_h", "aft_quiet_z_joint_h",
            ):
                d[k] = _parse_float(r.get(k))
            d["coord"] = coord.get(r["station_day"], {})
            out.append(d)
    return out


def _verify_csv_and_sha_integrity(all_rows: list[dict], sha_path: Path) -> None:
    """Independently verify split labels, per-file -> day aggregation, and SHA-256 manifest coverage."""
    if len(all_rows) != 249:
        raise AssertionError(f"Expected 249 station-days, got {len(all_rows)}")
    expected_objs: dict[str, tuple[int, int]] = {}
    for r in all_rows:
        sd = r["station_day"]
        is_dev = r["season"] == "2018-2019" and r["site"] == "ble" and "2018-11-01" <= r["date"] <= "2019-01-31"
        expected_split = "DEV" if is_dev else ("BLIND_PEEKED" if sd in PRIOR_PEEK_S3_DAYS else "BLIND_UNTOUCHED")
        if r["split"] != expected_split:
            raise AssertionError(f"Split mismatch on {sd}: {r['split']} != {expected_split}")
        expected_objs[r["bef_obj"]] = (r["bef_bytes_read"], r["bef_full_size"])
        expected_objs[r["aft_obj"]] = (r["aft_bytes_read"], r["aft_full_size"])

        bq = r["bef_z_joint_h"] is not None and r["bef_z_joint_h"] >= 4.5
        aq = r["aft_z_joint_h"] is not None and r["aft_z_joint_h"] >= 4.5
        exp_pq = 1 if (bq and aq) else 0
        if r["pair_both_qual"] != exp_pq:
            raise AssertionError(f"pair_both_qual mismatch on {sd}: {r['pair_both_qual']} != {exp_pq}")
        if exp_pq:
            exp_dp = round(r["aft_ipi_ms"] - r["bef_ipi_ms"], 4)
            if r["pair_dipi_ms"] is None or abs(r["pair_dipi_ms"] - exp_dp) > 2e-4:
                raise AssertionError(f"pair_dipi_ms mismatch on {sd}: {r['pair_dipi_ms']} vs {exp_dp}")
        if bq and aq and abs(r["aft_ipi_ms"] - r["bef_ipi_ms"]) <= 0.50:
            exp_ipi = round(0.5 * (r["bef_ipi_ms"] + r["aft_ipi_ms"]), 4)
            exp_z = max(r["bef_z_joint_h"], r["aft_z_joint_h"])
            exp_snr = round(0.5 * (r["bef_med_snr_db"] + r["aft_med_snr_db"]), 2)
            exp_nsel = r["bef_n_sel"] + r["aft_n_sel"]
        elif bq and (not aq or r["bef_z_joint_h"] >= r["aft_z_joint_h"]):
            exp_ipi = r["bef_ipi_ms"]
            exp_z = r["bef_z_joint_h"]
            exp_snr = r["bef_med_snr_db"]
            exp_nsel = r["bef_n_sel"]
        elif aq:
            exp_ipi = r["aft_ipi_ms"]
            exp_z = r["aft_z_joint_h"]
            exp_snr = r["aft_med_snr_db"]
            exp_nsel = r["aft_n_sel"]
        else:
            exp_ipi = None
            exp_z = None
            exp_snr = None
            exp_nsel = 0
        if (exp_ipi is None) != (r["day_ipi_ms"] is None) or (exp_ipi is not None and abs(r["day_ipi_ms"] - exp_ipi) > 2e-4):
            raise AssertionError(f"day_ipi_ms mismatch on {sd}: {r['day_ipi_ms']} vs {exp_ipi}")
        if (exp_z is None) != (r["day_z_joint_h"] is None) or (exp_z is not None and abs(r["day_z_joint_h"] - exp_z) > 2e-3):
            raise AssertionError(f"day_z_joint_h mismatch on {sd}: {r['day_z_joint_h']} vs {exp_z}")
        if (exp_snr is None) != (r["day_med_snr_db"] is None) or (exp_snr is not None and abs(r["day_med_snr_db"] - exp_snr) > 0.02):
            raise AssertionError(f"day_med_snr_db mismatch on {sd}: {r['day_med_snr_db']} vs {exp_snr}")
        if r["day_n_sel"] != exp_nsel:
            raise AssertionError(f"day_n_sel mismatch on {sd}: {r['day_n_sel']} != {exp_nsel}")

        bcq = r["bef_z_cep_h"] is not None and r["bef_z_cep_h"] >= 4.5
        acq = r["aft_z_cep_h"] is not None and r["aft_z_cep_h"] >= 4.5
        if bcq and acq and abs(r["aft_cep_ipi_ms"] - r["bef_cep_ipi_ms"]) <= 0.50:
            exp_cep = round(0.5 * (r["bef_cep_ipi_ms"] + r["aft_cep_ipi_ms"]), 4)
        elif bcq and (not acq or r["bef_z_cep_h"] >= r["aft_z_cep_h"]):
            exp_cep = r["bef_cep_ipi_ms"]
        elif acq:
            exp_cep = r["aft_cep_ipi_ms"]
        else:
            exp_cep = None
        if (exp_cep is None) != (r["day_cep_ipi_ms"] is None) or (exp_cep is not None and abs(r["day_cep_ipi_ms"] - exp_cep) > 2e-4):
            raise AssertionError(f"day_cep_ipi_ms mismatch on {sd}: {r['day_cep_ipi_ms']} vs {exp_cep}")

    if not sha_path.exists():
        raise AssertionError(f"Required SHA-256 manifest missing: {sha_path}")
    sha_objs: dict[str, tuple[int, int]] = {}
    for lineno, raw in enumerate(sha_path.read_text().splitlines(), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        parts = ln.split()
        if len(parts) < 3 or len(parts[0]) != 64 or any(c not in "0123456789abcdefABCDEF" for c in parts[0]):
            raise AssertionError(f"Malformed SHA line {lineno}: {ln}")
        if not parts[2].startswith("bytes=") or "/" not in parts[2]:
            raise AssertionError(f"Malformed bytes field on SHA line {lineno}: {ln}")
        br_s, fs_s = parts[2][6:].split("/", 1)
        sha_objs[parts[1]] = (int(br_s), int(fs_s))
    if sha_objs != expected_objs:
        raise AssertionError(f"SHA manifest mismatch: {len(sha_objs)} manifest entries vs {len(expected_objs)} CSV entries")


def _cluster_encounters(rows: list[dict], max_gap: int = 2) -> list[dict]:
    by_s = collections.defaultdict(list)
    for r in rows:
        by_s[r["site"]].append(r)
    encs = []
    for st, srows in sorted(by_s.items()):
        srows.sort(key=lambda x: x["date"])
        cl: list[list[dict]] = []
        for r in srows:
            cur = dt.date.fromisoformat(r["date"])
            if not cl or (cur - dt.date.fromisoformat(cl[-1][-1]["date"])).days > max_gap:
                cl.append([r])
            else:
                cl[-1].append(r)
        for i, grp in enumerate(cl):
            ipis = [x["day_ipi_ms"] for x in grp if x["day_ipi_ms"] is not None]
            if not ipis:
                continue
            cw = sum(x["coord"].get("course_weight", 0.0) for x in grp)
            cwp = sum(x["coord"].get("course_weight", 0.0) * x["coord"].get("course_vel", 0.0) for x in grp if "course_vel" in x["coord"])
            fw = sum(x["coord"].get("form_weight", 0.0) for x in grp)
            fws = sum(x["coord"].get("form_weight", 0.0) * x["coord"].get("form_score", 0.0) for x in grp if "form_score" in x["coord"])
            encs.append({
                "encounter_id": f"{st}_E{i:03d}_{grp[0]['date']}",
                "site": st,
                "season": grp[0]["season"],
                "day_ipi_ms": statistics.median(ipis),
                "day_z_joint_h": max(x["day_z_joint_h"] for x in grp if x["day_z_joint_h"] is not None),
                "n_whales": max(x["n_whales"] for x in grp),
                "med_depth_m": statistics.median([x["med_depth_m"] for x in grp]),
                "med_range_m": statistics.median([x["med_range_m"] for x in grp]),
                "day_med_snr_db": statistics.median([x["day_med_snr_db"] for x in grp if x["day_med_snr_db"] is not None]),
                "day_n_sel": sum(x["day_n_sel"] for x in grp),
                "coord": {
                    **({"course_vel": cwp / cw, "course_weight": cw} if cw > 0 else {}),
                    **({"form_score": fws / fw, "form_weight": fw} if fw > 0 else {}),
                },
            })
    return encs


def _design_Z(rows: list[dict], with_depth: bool) -> list[list[float]]:
    sites = sorted({r["site"] for r in rows})
    seasons = sorted({r["season"] for r in rows})
    Z = []
    for r in rows:
        v = [1.0]
        for s in sites[1:]:
            v.append(1.0 if r["site"] == s else 0.0)
        for se in seasons[1:]:
            v.append(1.0 if r["season"] == se else 0.0)
        v.append(math.log(max(r["med_range_m"], 1.0)))
        if with_depth:
            v.append(r["med_depth_m"])
        v.append(r["day_med_snr_db"] if r["day_med_snr_db"] is not None else 0.0)
        v.append(math.log(max(r["day_n_sel"], 1)))
        Z.append(v)
    return Z


def _run_h1(qual: list[dict], rng: random.Random, small_lt: float = 4.0, large_ge: float = 4.2, group_ge: int = 3) -> dict:
    sm = [r for r in qual if r["day_ipi_ms"] < small_lt]
    md = [r for r in qual if small_lt <= r["day_ipi_ms"] < large_ge]
    lg = [r for r in qual if r["day_ipi_ms"] >= large_ge]
    lg_k = sum(1 for r in lg if r["n_whales"] >= group_ge)
    sm_k = sum(1 for r in sm if r["n_whales"] >= group_ge)
    pf = _fisher_lgamma(lg_k, len(lg) - lg_k, sm_k, len(sm) - sm_k)
    rl = lg_k / len(lg) if lg else math.nan
    rs = sm_k / len(sm) if sm else math.nan
    bdiffs = []
    if lg and sm:
        for _ in range(N_BOOT):
            bl = sum(1 for _ in range(len(lg)) if lg[rng.randrange(len(lg))]["n_whales"] >= group_ge) / len(lg)
            bs = sum(1 for _ in range(len(sm)) if sm[rng.randrange(len(sm))]["n_whales"] >= group_ge) / len(sm)
            bdiffs.append(bs - bl)
    mw_nw = _mw_direct([float(r["n_whales"]) for r in lg], [float(r["n_whales"]) for r in sm], rng)
    mw_ipi = _mw_direct([r["day_ipi_ms"] for r in qual if r["n_whales"] >= group_ge], [r["day_ipi_ms"] for r in qual if r["n_whales"] < group_ge], rng)
    ipis = [r["day_ipi_ms"] for r in qual]
    nws = [float(r["n_whales"]) for r in qual]
    r_sp, p_sp = _spearman_check(ipis, nws, rng)
    r_pt, p_pt = _partial_spearman_qr(ipis, nws, _design_Z(qual, True), rng)
    return {
        "n_qual": len(qual),
        "n_small": len(sm),
        "n_mid": len(md),
        "n_large": len(lg),
        "power_gate_met": len(lg) >= 15 and len(sm) >= 40,
        "H1a_group_rate": {
            "large_ge_k": f"{lg_k}/{len(lg)}",
            "large_rate": round(rl, 4) if not math.isnan(rl) else None,
            "small_ge_k": f"{sm_k}/{len(sm)}",
            "small_rate": round(rs, 4) if not math.isnan(rs) else None,
            "diff_small_minus_large": round(rs - rl, 4) if bdiffs else None,
            "diff_ci95": [round(_quantile(bdiffs, 0.025), 4), round(_quantile(bdiffs, 0.975), 4)] if bdiffs else None,
            "fisher_p_two_sided": round(pf, 6),
        },
        "H1a_n_whales_large_vs_small": mw_nw,
        "H1b_ipi_group_vs_small": mw_ipi,
        "H1b_spearman_ipi_nw": {"r": round(r_sp, 4) if not math.isnan(r_sp) else None, "p_perm": round(p_sp, 6) if not math.isnan(p_sp) else None},
        "H1b_partial_spearman_ipi_nw": {"r": round(r_pt, 4) if not math.isnan(r_pt) else None, "p_perm": round(p_pt, 6) if not math.isnan(p_pt) else None},
    }


def _run_h2a(qual: list[dict], rng: random.Random) -> dict:
    out = {}
    for lbl, vk, wk in (
        ("shared_course", "course_vel", "course_weight"),
        ("side_by_side", "form_score", "form_weight"),
        ("shared_depth", "depth_corr", "depth_pair_min"),
        ("click_pace", "pace_ab", None),
    ):
        sub = [r for r in qual if vk in r["coord"]]
        if not sub:
            out[lbl] = {"n_days": 0}
            continue
        sm = [r for r in sub if r["day_ipi_ms"] < 4.0]
        md = [r for r in sub if 4.0 <= r["day_ipi_ms"] < 4.2]
        lg = [r for r in sub if r["day_ipi_ms"] >= 4.2]
        lg5 = [r for r in sub if r["day_ipi_ms"] >= 5.0]
        r_sp, p_sp = _spearman_check([r["day_ipi_ms"] for r in sub], [r["coord"][vk] for r in sub], rng)
        wt = sum(r["coord"][wk] for r in sub) if wk else len(sub)
        ws = sum(r["coord"][wk] for r in sm) if wk else len(sm)
        wl = sum(r["coord"][wk] for r in lg) if wk else len(lg)
        sv = (sum(r["coord"][wk] * r["coord"][vk] for r in sm) / ws) if (wk and ws > 0) else (statistics.fmean([r["coord"][vk] for r in sm]) if sm else math.nan)
        lv = (sum(r["coord"][wk] * r["coord"][vk] for r in lg) / wl) if (wk and wl > 0) else (statistics.fmean([r["coord"][vk] for r in lg]) if lg else math.nan)
        out[lbl] = {
            "n_days": len(sub),
            "n_small_lt4p0": len(sm),
            "n_mid_4p0_4p2": len(md),
            "n_large_ge4p2": len(lg),
            "n_bull_ge5p0": len(lg5),
            "small_day_share": round(len(sm) / len(sub), 4),
            "small_day_binom_p": round(_binom_lgamma(len(sm), len(sub)), 6),
            "small_weight_share": round(ws / wt, 4) if wt > 0 else None,
            "large_weight_share": round(wl / wt, 4) if wt > 0 else None,
            "small_weighted_metric": round(sv, 4) if not math.isnan(sv) else None,
            "large_weighted_metric": round(lv, 4) if not math.isnan(lv) else None,
            "spearman_ipi_metric": {"r": round(r_sp, 4) if not math.isnan(r_sp) else None, "p_perm": round(p_sp, 6) if not math.isnan(p_sp) else None},
        }
    return out


def _run_h2b(rows: list[dict], rng: random.Random, z_min: float) -> dict:
    out = {}
    for lbl, fn in (
        ("all_qual_pairs", lambda r: True),
        ("single_whale_nw1", lambda r: r["n_whales"] == 1),
        ("multi_whale_nw_ge2", lambda r: r["n_whales"] >= 2),
        ("large_group_nw_ge3", lambda r: r["n_whales"] >= 3),
    ):
        sub = [
            r for r in rows
            if r["bef_ipi_ms"] is not None and r["aft_ipi_ms"] is not None
            and r["bef_z_joint_h"] is not None and r["aft_z_joint_h"] is not None
            and r["bef_z_joint_h"] >= z_min and r["aft_z_joint_h"] >= z_min and fn(r)
        ]
        if len(sub) < 3:
            out[lbl] = {"n_pairs": len(sub)}
            continue
        bef = [r["bef_ipi_ms"] for r in sub]
        aft = [r["aft_ipi_ms"] for r in sub]
        ad = [abs(a - b) for b, a in zip(bef, aft)]
        obs_m = statistics.median(ad)
        r_sp, p_sp = _spearman_check(bef, aft, rng)
        strata = collections.defaultdict(list)
        for i, r in enumerate(sub):
            strata[(r["site"], r["season"])].append(i)
        nmeds = []
        hits = 0
        for _ in range(N_PERM):
            pa = list(aft)
            for idxs in strata.values():
                if len(idxs) >= 2:
                    vs = [aft[i] for i in idxs]
                    rng.shuffle(vs)
                    for i, v in zip(idxs, vs):
                        pa[i] = v
            nm = statistics.median([abs(x - y) for x, y in zip(pa, bef)])
            nmeds.append(nm)
            if nm <= obs_m + 1e-12:
                hits += 1
        out[lbl] = {
            "n_pairs": len(sub),
            "obs_med_abs_dipi_ms": round(obs_m, 4),
            "obs_mean_abs_dipi_ms": round(statistics.fmean(ad), 4),
            "null_med_abs_dipi_ms": round(statistics.fmean(nmeds), 4),
            "p_stranger_one_sided": round((hits + 1) / (N_PERM + 1), 6),
            "frac_within_0p25ms": round(sum(1 for d in ad if d <= 0.25) / len(ad), 4),
            "frac_within_0p50ms": round(sum(1 for d in ad if d <= 0.50) / len(ad), 4),
            "spearman_bef_aft": {"r": round(r_sp, 4), "p_perm": round(p_sp, 6)},
        }
    return out


def _run_h3(qual: list[dict], rng: random.Random) -> dict:
    by_s = collections.defaultdict(list)
    for r in qual:
        by_s[r["site"]].append(r["day_ipi_ms"])
    kw = _kw_check(by_s, rng)
    pw = {}
    for a, b in (("ble", "sav"), ("ble", "wil"), ("sav", "wil")):
        if len(by_s[a]) >= 3 and len(by_s[b]) >= 3:
            pw[f"{a}_vs_{b}"] = _mw_direct(by_s[a], by_s[b], rng)
    ipis = [r["day_ipi_ms"] for r in qual]
    deps = [r["med_depth_m"] for r in qual]
    rr, pr = _spearman_check(ipis, deps, rng)
    rp, pp = _partial_spearman_qr(ipis, deps, _design_Z(qual, False), rng)
    bsd = {}
    for st in sorted(by_s):
        sub = [r for r in qual if r["site"] == st]
        if len(sub) >= 5:
            rs, ps = _spearman_check([r["day_ipi_ms"] for r in sub], [r["med_depth_m"] for r in sub], rng)
            bsd[st] = {"n": len(sub), "r": round(rs, 4), "p_perm": round(ps, 6)}
    return {
        "H3a_site_kruskal": kw,
        "H3a_pairwise": pw,
        "H3b_depth_raw_spearman": {"n": len(qual), "r": round(rr, 4), "p_perm": round(pr, 6)},
        "H3b_depth_partial_spearman": {"r": round(rp, 4), "p_perm": round(pp, 6)},
        "H3b_by_site": bsd,
    }


def _run_h4(rows: list[dict], rng: random.Random) -> dict:
    out = {}
    for mdz in (50.0, 100.0):
        sub = [
            r for r in rows
            if r["n_whales"] == 1 and r["pair_both_qual"] == 1
            and r["pair_dipi_ms"] is not None and abs(r["pair_dipi_ms"]) <= 0.50
            and r["single_dz_m"] is not None and abs(r["single_dz_m"]) >= mdz
            and r["bef_ipi_ms"] is not None
        ]
        if len(sub) < 3:
            out[f"dz_ge_{int(mdz)}m"] = {"n_dives": len(sub), "power_gate_met": False}
            continue
        dzs = [r["single_dz_m"] for r in sub]
        dp = [100.0 * r["pair_dipi_ms"] / r["bef_ipi_ms"] for r in sub]
        rs, ps = _spearman_check(dzs, dp, rng)
        mx, my = statistics.fmean(dzs), statistics.fmean(dp)
        den = sum((x - mx) ** 2 for x in dzs)
        sl = (sum((x - mx) * (y - my) for x, y in zip(dzs, dp)) / den * 100.0) if den > 1e-12 else math.nan
        bsl = []
        for _ in range(N_BOOT):
            ix = [rng.randrange(len(sub)) for _ in range(len(sub))]
            bx = [dzs[i] for i in ix]
            by = [dp[i] for i in ix]
            bmx, bmy = statistics.fmean(bx), statistics.fmean(by)
            bd = sum((x - bmx) ** 2 for x in bx)
            if bd > 1e-12:
                bsl.append(sum((x - bmx) * (y - bmy) for x, y in zip(bx, by)) / bd * 100.0)
        out[f"dz_ge_{int(mdz)}m"] = {
            "n_dives": len(sub),
            "power_gate_met": len(sub) >= 15,
            "spearman_r": round(rs, 4),
            "p_perm": round(ps, 6),
            "slope_pct_per_100m": round(sl, 4) if not math.isnan(sl) else None,
            "slope_ci95": [round(_quantile(bsl, 0.025), 4), round(_quantile(bsl, 0.975), 4)] if bsl else None,
        }
    return out


def _run_s7(rows: list[dict]) -> dict:
    qzs = [r[k] for r in rows for k in ("bef_quiet_z_joint_h", "aft_quiet_z_joint_h") if r[k] is not None]
    smm = [r for r in rows if r["day_ipi_ms"] is not None and r["day_ipi_ms"] < 4.0 and r["n_whales"] >= 3]
    h45 = sum(1 for r in smm if any(r[k] is not None and r[k] >= 4.5 for k in ("bef_lg_nonharm_z", "aft_lg_nonharm_z")))
    h55 = sum(1 for r in smm if any(r[k] is not None and r[k] >= 5.5 for k in ("bef_lg_nonharm_z", "aft_lg_nonharm_z")))
    return {
        "n_quiet_files": len(qzs),
        "quiet_z_median": round(statistics.median(qzs), 3) if qzs else None,
        "quiet_z_max": round(max(qzs), 3) if qzs else None,
        "quiet_fp_ge4p5": f"{sum(1 for z in qzs if z >= 4.5)}/{len(qzs)}",
        "quiet_fp_ge5p5": f"{sum(1 for z in qzs if z >= 5.5)}/{len(qzs)}",
        "small_multi_nw_ge3_n": len(smm),
        "hidden_nonharm_large_ge4p5": f"{h45}/{len(smm)}",
        "hidden_nonharm_large_ge5p5": f"{h55}/{len(smm)}",
    }


def compute_companion(csv_path: Path, seed: int = CHECK_SEED, sha_path: Path = DEFAULT_SHA) -> dict:
    rng = random.Random(seed)
    all_rows = _load_data(csv_path)
    _verify_csv_and_sha_integrity(all_rows, sha_path)

    dev_rows = [r for r in all_rows if r["split"] == "DEV"]
    blind_rows = [r for r in all_rows if r["split"] != "DEV"]
    unt_rows = [r for r in all_rows if r["split"] == "BLIND_UNTOUCHED"]
    b_qual = [r for r in blind_rows if r["day_ipi_ms"] is not None]
    u_qual = [r for r in unt_rows if r["day_ipi_ms"] is not None]
    enc_b = _cluster_encounters(b_qual, 2)
    enc_u = _cluster_encounters(u_qual, 2)
    sz_qual = [r for r in b_qual if r["day_z_joint_h"] is not None and r["day_z_joint_h"] >= 5.5]
    cep_q = [dict(r, day_ipi_ms=r["day_cep_ipi_ms"]) for r in blind_rows if r["day_cep_ipi_ms"] is not None]
    ble_q = [r for r in b_qual if r["site"] == "ble"]
    s4 = {se: _run_h1([r for r in b_qual if r["season"] == se], rng) for se in ("2017-2018", "2018-2019", "2019-2020")}
    s5 = {
        "large_ge4p0_nw3": _run_h1(b_qual, rng, 4.0, 4.0, 3)["H1a_group_rate"],
        "large_ge4p5_nw3": _run_h1(b_qual, rng, 4.0, 4.5, 3)["H1a_group_rate"],
        "large_ge5p0_nw3": _run_h1(b_qual, rng, 4.0, 5.0, 3)["H1a_group_rate"],
        "large_ge4p2_nw2": _run_h1(b_qual, rng, 4.0, 4.2, 2)["H1a_group_rate"],
        "large_ge4p2_nw4": _run_h1(b_qual, rng, 4.0, 4.2, 4)["H1a_group_rate"],
        "large_ge4p2_nw5": _run_h1(b_qual, rng, 4.0, 4.2, 5)["H1a_group_rate"],
    }
    ipis = [r["day_ipi_ms"] for r in b_qual]
    return {
        "accounting": {
            "total_station_days": len(all_rows),
            "dev_excluded": len(dev_rows),
            "blind_total": len(blind_rows),
            "blind_qualifying": len(b_qual),
            "blind_abstained": len(blind_rows) - len(b_qual),
            "untouched_total": len(unt_rows),
            "untouched_qualifying": len(u_qual),
            "blind_encounters_ge3d": len(enc_b),
            "untouched_encounters_ge3d": len(enc_u),
            "blind_ipi_summary_ms": {
                "min": round(min(ipis), 4) if ipis else None,
                "p10": round(_quantile(ipis, 0.10), 4) if ipis else None,
                "p25": round(_quantile(ipis, 0.25), 4) if ipis else None,
                "med": round(statistics.median(ipis), 4) if ipis else None,
                "p75": round(_quantile(ipis, 0.75), 4) if ipis else None,
                "p90": round(_quantile(ipis, 0.90), 4) if ipis else None,
                "max": round(max(ipis), 4) if ipis else None,
            },
        },
        "H1_primary_blind": _run_h1(b_qual, rng),
        "H1_S1_untouched": _run_h1(u_qual, rng),
        "H1_S2_encounters": _run_h1(enc_b, rng),
        "H1_S2_untouched_encounters": _run_h1(enc_u, rng),
        "H1_S3_strict_Z5p5": _run_h1(sz_qual, rng),
        "H1_S3_cep_only": _run_h1(cep_q, rng),
        "H1_S4_ble_only": _run_h1(ble_q, rng),
        "H1_S4_by_season": s4,
        "H1_S5_thresholds": s5,
        "H2a_coordination_blind": _run_h2a(b_qual, rng),
        "H2a_coordination_untouched": _run_h2a(u_qual, rng),
        "H2b_coherence_blind": _run_h2b(blind_rows, rng, 4.5),
        "H2b_coherence_untouched": _run_h2b(unt_rows, rng, 4.5),
        "H2b_coherence_strict_Z5p5": _run_h2b(blind_rows, rng, 5.5),
        "H3_site_depth_blind": _run_h3(b_qual, rng),
        "H3_site_depth_untouched": _run_h3(u_qual, rng),
        "H3_site_depth_encounters": _run_h3(enc_b, rng),
        "H4_single_whale_dive_blind": _run_h4(blind_rows, rng),
        "S7_controls_blind": _run_s7(blind_rows),
    }


def _field_tol(path: str) -> tuple[float, str]:
    leaf = path.split(".")[-1].split("[")[0]
    if leaf in ("p_perm", "p_stranger_one_sided"):
        return MC_P_TOL, "mc_p"
    if leaf in ("diff_ci95", "diff_mean_ci95", "slope_ci95"):
        return MC_CI_TOL, "mc_ci"
    if leaf == "null_med_abs_dipi_ms":
        return MC_NULL_TOL, "mc_null"
    return DET_FLOAT_TOL, "det_float"


def recursive_parity_check(primary, companion, path: str = "$") -> dict:
    """Zero-exemption fail-closed recursive full-schema parity verifier."""
    errors: list[str] = []
    counts = {"exact": 0, "det_float": 0, "mc_p": 0, "mc_ci": 0, "mc_null": 0}
    max_diffs = {"det_float": 0.0, "mc_p": 0.0, "mc_ci": 0.0, "mc_null": 0.0}

    def walk(a, b, p: str) -> None:
        if isinstance(a, dict) and isinstance(b, dict):
            ka, kb = set(a.keys()), set(b.keys())
            for missing in sorted(ka - kb):
                errors.append(f"{p}.{missing}: missing in companion")
            for extra in sorted(kb - ka):
                errors.append(f"{p}.{extra}: extra in companion")
            for k in sorted(ka & kb):
                walk(a[k], b[k], f"{p}.{k}")
            return
        if isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                errors.append(f"{p}: list length {len(a)} != {len(b)}")
                return
            leaf = p.split(".")[-1].split("[")[0]
            if (
                leaf in ("diff_ci95", "diff_mean_ci95", "slope_ci95")
                and len(a) == 2
                and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in a + b)
            ):
                fa0, fa1, fb0, fb1 = float(a[0]), float(a[1]), float(b[0]), float(b[1])
                if not all(math.isfinite(v) for v in (fa0, fa1, fb0, fb1)):
                    errors.append(f"{p}: non-finite float in CI {a!r} vs {b!r}")
                    return
                width = max(abs(fa1 - fa0), abs(fb1 - fb0))
                tol = max(MC_CI_TOL, 0.10 * width)
                for i, (fa, fb) in enumerate(((fa0, fb0), (fa1, fb1))):
                    diff = abs(fa - fb)
                    counts["mc_ci"] += 1
                    if diff > max_diffs["mc_ci"]:
                        max_diffs["mc_ci"] = diff
                    if diff > tol:
                        errors.append(f"{p}[{i}]: mc_ci diff {diff:.6g} > tol {tol:.4g} ({fa} vs {fb})")
                return
            for i, (ai, bi) in enumerate(zip(a, b)):
                walk(ai, bi, f"{p}[{i}]")
            return
        if isinstance(a, bool) or isinstance(b, bool):
            if type(a) is not type(b) or a != b:
                errors.append(f"{p}: bool mismatch {a!r} vs {b!r}")
            else:
                counts["exact"] += 1
            return
        if a is None or b is None:
            if a is not b:
                errors.append(f"{p}: None mismatch {a!r} vs {b!r}")
            else:
                counts["exact"] += 1
            return
        if isinstance(a, str) or isinstance(b, str):
            if type(a) is not type(b) or a != b:
                errors.append(f"{p}: str mismatch {a!r} vs {b!r}")
            else:
                counts["exact"] += 1
            return
        if isinstance(a, int) or isinstance(b, int):
            if type(a) is not type(b) or a != b:
                errors.append(f"{p}: int/type mismatch {a!r} ({type(a).__name__}) vs {b!r} ({type(b).__name__})")
            else:
                counts["exact"] += 1
            return
        if isinstance(a, float) and isinstance(b, float):
            fa, fb = a, b
            if not (math.isfinite(fa) and math.isfinite(fb)):
                errors.append(f"{p}: non-finite float {fa} vs {fb}")
                return
            tol, bucket = _field_tol(p)
            if bucket == "mc_p":
                if not (0.0 <= fa <= 1.0 and 0.0 <= fb <= 1.0):
                    errors.append(f"{p}: p-value outside [0, 1] ({fa} vs {fb})")
                    return
                p_ref = min(max(0.5 * (fa + fb), 0.0), 1.0)
                tol = max(MC_P_TOL, 5.0 * math.sqrt(p_ref * (1.0 - p_ref) / N_PERM))
            diff = abs(fa - fb)
            counts[bucket] += 1
            if diff > max_diffs[bucket]:
                max_diffs[bucket] = diff
            if diff > tol:
                errors.append(f"{p}: {bucket} diff {diff:.6g} > tol {tol:.4g} ({fa} vs {fb})")
            return
        errors.append(f"{p}: type mismatch {type(a).__name__} vs {type(b).__name__}")

    walk(primary, companion, path)
    return {"passed": len(errors) == 0, "counts": counts, "max_diffs": {k: round(v, 6) for k, v in max_diffs.items()}, "errors": errors}


def run_selftest() -> int:
    """Negative mutation selftest proving the recursive validator fails closed on 14 distinct corruptions."""
    base = {
        "accounting": {"blind_total": 229, "blind_ipi_summary_ms": {"med": 3.125}},
        "H1_primary_blind": {
            "power_gate_met": True,
            "H1a_group_rate": {"large_ge_k": "2/20", "fisher_p_two_sided": 0.004123, "diff_ci95": [0.12, 0.45]},
            "H1b_spearman_ipi_nw": {"r": -0.3210, "p_perm": 0.0021},
        },
        "H2b_coherence_blind": {"multi_whale_nw_ge2": {"null_med_abs_dipi_ms": 0.650}},
    }
    clean = recursive_parity_check(base, copy.deepcopy(base))
    assert clean["passed"], f"clean baseline failed: {clean}"

    mutations = []
    # 1. Missing key
    m = copy.deepcopy(base); del m["accounting"]["blind_total"]; mutations.append(("missing_key", m))
    # 2. Extra key
    m = copy.deepcopy(base); m["extra_root"] = 1; mutations.append(("extra_key", m))
    # 3. Deterministic float shift (+0.0002 > 1e-4)
    m = copy.deepcopy(base); m["H1_primary_blind"]["H1b_spearman_ipi_nw"]["r"] += 0.0002; mutations.append(("det_float_drift", m))
    # 4. Exact Fisher p drift (+0.0002 > 1e-4)
    m = copy.deepcopy(base); m["H1_primary_blind"]["H1a_group_rate"]["fisher_p_two_sided"] += 0.0002; mutations.append(("fisher_drift", m))
    # 5. NaN injection
    m = copy.deepcopy(base); m["accounting"]["blind_ipi_summary_ms"]["med"] = float("nan"); mutations.append(("nan_value", m))
    # 6. Inf injection
    m = copy.deepcopy(base); m["accounting"]["blind_ipi_summary_ms"]["med"] = float("inf"); mutations.append(("inf_value", m))
    # 7. Int mismatch
    m = copy.deepcopy(base); m["accounting"]["blind_total"] = 228; mutations.append(("int_drift", m))
    # 8. String mismatch
    m = copy.deepcopy(base); m["H1_primary_blind"]["H1a_group_rate"]["large_ge_k"] = "3/20"; mutations.append(("str_drift", m))
    # 9. MC p-value drift beyond binomial-SE bound
    m = copy.deepcopy(base); m["H1_primary_blind"]["H1b_spearman_ipi_nw"]["p_perm"] = 0.05; mutations.append(("mc_p_drift", m))
    # 10. Bool vs int type confusion
    m = copy.deepcopy(base); m["H1_primary_blind"]["power_gate_met"] = 1; mutations.append(("bool_int_type", m))
    # 11. Bootstrap CI drift beyond max(0.12, 0.10 * width)
    m = copy.deepcopy(base); m["H1_primary_blind"]["H1a_group_rate"]["diff_ci95"][1] = 0.65; mutations.append(("mc_ci_drift", m))
    # 12. Int vs float type confusion (229 vs 229.00001)
    m = copy.deepcopy(base); m["accounting"]["blind_total"] = 229.00001; mutations.append(("int_float_type", m))
    # 13. Negative p-value injection
    m = copy.deepcopy(base); m["H1_primary_blind"]["H1b_spearman_ipi_nw"]["p_perm"] = -0.005; mutations.append(("negative_p", m))
    # 14. Small MC p-value drift beyond binomial-SE bound (0.0021 -> 0.0200)
    m = copy.deepcopy(base); m["H1_primary_blind"]["H1b_spearman_ipi_nw"]["p_perm"] = 0.0200; mutations.append(("small_mc_p_drift", m))

    caught = 0
    for name, mut in mutations:
        r = recursive_parity_check(base, mut)
        if not r["passed"]:
            caught += 1
        else:
            print(f"SELFTEST FAIL: mutation {name} was NOT caught!", file=sys.stderr)
            return 1
    # Verify exact analytical math checks: MGS-QR partial correlation, lgamma Fisher, and binomial
    assert abs(_fisher_lgamma(0, 10, 10, 0) - 2.0 / math.comb(20, 10)) < 1e-12
    assert abs(_binom_lgamma(10, 10) - 2.0 / 1024.0) < 1e-12
    z_vec = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    e1 = [1.0, -2.0, 1.0, 0.0, 0.0, 0.0]
    e2 = [0.0, 0.0, 0.0, 1.0, -2.0, 1.0]
    Q_test = _orthonormal_basis_mgs([[1.0] * 6, z_vec])
    rx_orth = _project_orth([2.0 * z + a for z, a in zip(z_vec, e1)], Q_test)
    ry_orth = _project_orth([3.0 * z + b for z, b in zip(z_vec, e2)], Q_test)
    assert abs(_corr(rx_orth, ry_orth)) < 1e-12
    ry_anti = _project_orth([3.0 * z - 2.0 * a for z, a in zip(z_vec, e1)], Q_test)
    assert abs(_corr(rx_orth, ry_anti) + 1.0) < 1e-12
    print(f"SELFTEST PASS: {caught}/{len(mutations)} negative mutations caught + exact QR/Fisher/binomial checks OK.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent companion verifier for ADEON 375-512 kHz IPI study.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--primary-json", type=Path, default=None)
    parser.add_argument("--out-json", type=Path, default=None)
    parser.add_argument("--seed", type=int, default=CHECK_SEED)
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        return run_selftest()

    comp = compute_companion(args.csv, seed=args.seed)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(comp, indent=2, sort_keys=True) + "\n")

    if args.primary_json is not None:
        primary = json.loads(args.primary_json.read_text())
        parity = recursive_parity_check(primary, comp)
        print(json.dumps(parity, indent=2, sort_keys=True))
        return 0 if parity["passed"] else 1

    print(json.dumps(comp, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
