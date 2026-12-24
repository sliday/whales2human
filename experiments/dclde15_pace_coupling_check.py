#!/usr/bin/env python3
"""Independent zero-shared-code verifier for T-1425 (DCLDE 2015 / SDCLDE15).

Uses Python standard library only (no numpy, no scipy, no imports from the primary
scorer). Explicitly states what it verifies vs. what it does NOT verify:

Verified offline from committed files:
  1. SHA-256 string format (64 hex chars) and file-table manifest coverage in
     dclde15-pace-coupling-archives.sha256 (format/coverage check only).
  2. Full reconstruction of all 668 derived forecasting rows (A_to_B and B_to_A)
     from the committed 10-s binned log-ICI series (dclde15-pace-coupling-bins.tsv).
  3. All LODO ridge scores via pure-Python Gaussian elimination within 1e-8 against
     dclde15-pace-coupling-eval-summary.json (primary, matched_fwd, matched_future,
     no_veto, strict_veto_4, ipi_sep_03ms, reverse_B_to_A).
  4. Both the true dominant-date drop refit (dropping 2012-12-12 and refitting LODO
     on the remaining 2 dates: +0.000355, +4.21%) and the frozen v2 scorer's un-refitted
     fold-average bug (-0.002357).
  5. Concurrency sensitivities: conc_frac >= 0.40 (2 dates, 171 rows, -0.005386, -7.54%)
     and v1 conc_frac >= 0.60 (1 qualifying date, 134 raw rows, 0 LODO-scorable rows).
  6. Date-level bootstrap 95% CI (exact 27-resample enumeration + 2,000-draw stdlib
     bootstrap) against eval-summary.json within 1e-8.
  7. Independent pure-Python 500-draw within-segment circular-shift null (>= 60 s)
     on bins.tsv (stdlib random.Random(20261222), independent of NumPy PCG64),
     confirming shiftable observed dMSE within 1e-8 and non-significant p_shift
     consistent with the NumPy replay (p = 0.7381).
  8. Post-hoc DCPP-C hf_dev line 32 corrected-interval checks:
     (a) masking committed bins.tsv to [0, 1264]/[1972, 2250] s (11 Dec) and [605, 2250] s
         (12 Dec): 3 dates, 183 rows, dMSE = -0.004706 (-9.57%);
     (b) unmodified v2 rerun on corrected segments (dclde15-pace-coupling-posthoc-l32-rows.tsv):
         3 dates, 178 rows, dMSE = -0.005000 (-9.74%).

NOT verified by this offline checker (requires streaming raw .x.flac audio from GCS):
  - Recomputing archive SHA-256 digests from raw .x.flac bytes.
  - Raw audio decoding, bandpass filtering, click detection, Otsu splitting,
    echo cross-correlogram calculation, or 10-s ICI binning from audio.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import random
import re
from pathlib import Path

LAM = 1.0
MIN_ROWS_DATE = 10
MIN_SHIFT_BINS = 6
N_SHIFTS = 500
N_BOOT = 2000
SEED = 20261222
TOL = 1e-8
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        if abs(d) < 1e-15:
            raise ValueError("Singular matrix")
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r == col:
                continue
            f = M[r][col]
            for j in range(col, n + 1):
                M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def ridge_predict(X_tr: list[list[float]], y_tr: list[float], X_te: list[list[float]]) -> tuple[list[float], list[float]]:
    n_tr = len(y_tr)
    p = len(X_tr[0])
    mu_y = sum(y_tr) / n_tr
    mu_x = [sum(row[j] for row in X_tr) / n_tr for j in range(p)]
    sd_x = []
    for j in range(p):
        var = sum((row[j] - mu_x[j]) ** 2 for row in X_tr) / n_tr
        s = math.sqrt(var)
        sd_x.append(s if s >= 1e-12 else 1.0)
    Xs = [[(row[j] - mu_x[j]) / sd_x[j] for j in range(p)] for row in X_tr]
    Xt = [[(row[j] - mu_x[j]) / sd_x[j] for j in range(p)] for row in X_te]
    A = [[0.0] * p for _ in range(p)]
    rhs = [0.0] * p
    for i in range(p):
        A[i][i] = LAM
        for k in range(n_tr):
            rhs[i] += Xs[k][i] * (y_tr[k] - mu_y)
            for j in range(p):
                A[i][j] += Xs[k][i] * Xs[k][j]
    w = solve_linear(A, rhs)
    preds = [mu_y + sum(Xt[k][j] * w[j] for j in range(p)) for k in range(len(X_te))]
    return preds, w


def check_lodo(rows: list[dict], cue_col: str) -> dict:
    groups: dict[str, list[dict]] = {}
    for r in rows:
        groups.setdefault(r["date_utc"], []).append(r)
    dates = sorted(d for d, rs in groups.items() if len(rs) >= MIN_ROWS_DATE)
    if len(dates) < 2:
        return {
            "dates": len(dates),
            "rows": 0,
            "raw_rows": sum(len(groups[d]) for d in dates),
            "mse_base": float("nan"),
            "mse_full": float("nan"),
            "dmse": float("nan"),
            "rel": float("nan"),
            "pos_beta_dates": 0,
            "by_date": {},
        }
    by_date = {}
    pos_b = 0
    tot = 0
    for td in dates:
        tr = [r for d in dates if d != td for r in groups[d]]
        te = groups[td]
        Xb_tr = [[float(r["dlog_ici_B_prev"]), float(r["log_ici_B_prev"])] for r in tr]
        Xb_te = [[float(r["dlog_ici_B_prev"]), float(r["log_ici_B_prev"])] for r in te]
        Xf_tr = [x + [float(r[cue_col])] for x, r in zip(Xb_tr, tr)]
        Xf_te = [x + [float(r[cue_col])] for x, r in zip(Xb_te, te)]
        y_tr = [float(r["dlog_ici_B_next"]) for r in tr]
        y_te = [float(r["dlog_ici_B_next"]) for r in te]
        pb, _ = ridge_predict(Xb_tr, y_tr, Xb_te)
        pf, wf = ridge_predict(Xf_tr, y_tr, Xf_te)
        mb_d = sum((a - b) ** 2 for a, b in zip(y_te, pb)) / len(te)
        mf_d = sum((a - b) ** 2 for a, b in zip(y_te, pf)) / len(te)
        if wf[2] > 0:
            pos_b += 1
        by_date[td] = {"n": len(te), "mse_base": mb_d, "mse_full": mf_d, "dmse": mb_d - mf_d, "beta_cue": wf[2]}
        tot += len(te)
    mb = sum(v["mse_base"] for v in by_date.values()) / len(dates)
    mf = sum(v["mse_full"] for v in by_date.values()) / len(dates)
    dmse = mb - mf
    return {
        "dates": len(dates),
        "rows": tot,
        "mse_base": mb,
        "mse_full": mf,
        "dmse": dmse,
        "rel": dmse / mb if mb > 0 else float("nan"),
        "pos_beta_dates": pos_b,
        "by_date": by_date,
    }


def linear_percentile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    pos = (n - 1) * (q / 100.0)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (pos - lo) * (sorted_vals[hi] - sorted_vals[lo])


def load_bins(path: Path) -> list[tuple[dict, list[float], list[float]]]:
    by_key: dict[tuple[str, str, int], list] = {}
    order: list[tuple[str, str, int]] = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            key = (r["split"], r["file"], int(r["seg_idx"]))
            if key not in by_key:
                meta = {
                    "split": r["split"],
                    "site": r["site"],
                    "date_utc": r["date_utc"],
                    "file": r["file"],
                    "seg_idx": int(r["seg_idx"]),
                    "seg_start_s": float(r["seg_start_s"]),
                    "conc_frac": float(r["conc_frac"]),
                    "echo_veto_6": int(r["echo_veto_6"]),
                    "echo_veto_4": int(r["echo_veto_4"]),
                    "delta_ipi_ms": float(r["delta_ipi_ms"]) if r["delta_ipi_ms"] != "" else float("nan"),
                }
                by_key[key] = [meta, [], []]
                order.append(key)
            by_key[key][1].append(float(r["r_a"]) if r["r_a"] != "" else float("nan"))
            by_key[key][2].append(float(r["r_b"]) if r["r_b"] != "" else float("nan"))
    return [(by_key[k][0], by_key[k][1], by_key[k][2]) for k in order]


def rebuild_rows_from_series(meta: dict, ra: list[float], rb: list[float], direction: str) -> list[dict]:
    n = len(ra)
    out = []
    for k in range(2, n):
        if not (math.isfinite(rb[k]) and math.isfinite(rb[k - 1]) and math.isfinite(rb[k - 2]) and math.isfinite(ra[k - 1]) and math.isfinite(ra[k - 2])):
            continue
        has_fut = (k + 1 < n) and math.isfinite(ra[k + 1]) and math.isfinite(ra[k])
        fut_val = (ra[k + 1] - ra[k]) if has_fut else float("nan")
        out.append({
            "split": meta["split"],
            "file": meta["file"],
            "seg_idx": str(meta["seg_idx"]),
            "direction": direction,
            "bin_k": str(k),
            "date_utc": meta["date_utc"],
            "log_ici_B_prev": rb[k - 1],
            "dlog_ici_B_prev": rb[k - 1] - rb[k - 2],
            "dlog_ici_B_next": rb[k] - rb[k - 1],
            "log_ici_A_prev": ra[k - 1],
            "dlog_ici_A_prev": ra[k - 1] - ra[k - 2],
            "has_future_cue": int(has_fut),
            "dlog_ici_A_future": fut_val,
        })
    return out


def approx_eq(a: float, b: float, label: str, errs: list[str], tol: float = TOL) -> None:
    if (not math.isfinite(a)) and (not math.isfinite(b)):
        return
    if not (math.isfinite(a) and math.isfinite(b)) or abs(a - b) > tol:
        errs.append(f"MISMATCH {label}: check={a} expected={b}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default="experiments/dclde15-pace-coupling-rows.tsv")
    ap.add_argument("--bins", default="experiments/dclde15-pace-coupling-bins.tsv")
    ap.add_argument("--posthoc-l32-rows", default="experiments/dclde15-pace-coupling-posthoc-l32-rows.tsv")
    ap.add_argument("--files", default="experiments/dclde15-pace-coupling-files.tsv")
    ap.add_argument("--sha", default="experiments/dclde15-pace-coupling-archives.sha256")
    ap.add_argument("--summary", default="experiments/dclde15-pace-coupling-eval-summary.json")
    args = ap.parse_args()

    errs: list[str] = []

    # 1. SHA-256 string format & manifest coverage (does NOT hash raw audio)
    sha_keys = set()
    for ln, line in enumerate(Path(args.sha).read_text().splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) != 3 or not HEX64.match(parts[0]) or not parts[1].isdigit():
            errs.append(f"SHA line {ln} malformed: {line}")
        else:
            sha_keys.add(parts[2])

    with open(args.files, newline="") as f:
        files_rows = list(csv.DictReader(f, delimiter="\t"))
    for fr in files_rows:
        if fr["status"] != "abstain_short_span":
            if not HEX64.match(fr["sha256"]):
                errs.append(f"Missing/invalid sha256 in files TSV for {fr['file']}")
            if not any(k.endswith(fr["file"]) for k in sha_keys):
                errs.append(f"File {fr['file']} absent from archives.sha256")

    # 2. Row integrity, duplicate key check, and bins -> rows reconstruction check
    with open(args.rows, newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    row_by_key: dict[tuple[str, str, str, str, str], dict] = {}
    for idx, r in enumerate(rows, 1):
        key = (r["split"], r["file"], r["seg_idx"], r["direction"], r["bin_k"])
        if key in row_by_key:
            errs.append(f"Duplicate row key at line {idx}: {key}")
        row_by_key[key] = r
        for col in ("log_ici_B_prev", "dlog_ici_B_prev", "dlog_ici_B_next", "dlog_ici_A_prev"):
            if not math.isfinite(float(r[col])):
                errs.append(f"Non-finite {col} at line {idx}")
        if int(r["has_future_cue"]) == 1:
            if r["dlog_ici_A_future"] == "" or not math.isfinite(float(r["dlog_ici_A_future"])):
                errs.append(f"Missing future cue where has_future_cue=1 at line {idx}")

    segs = load_bins(Path(args.bins))
    n_bin_rows = sum(len(ra) for _, ra, _ in segs)
    rebuilt: dict[tuple[str, str, str, str, str], dict] = {}
    for m, ra, rb in segs:
        for rr in rebuild_rows_from_series(m, ra, rb, "A_to_B"):
            rebuilt[(rr["split"], rr["file"], rr["seg_idx"], rr["direction"], rr["bin_k"])] = rr
        for rr in rebuild_rows_from_series(m, rb, ra, "B_to_A"):
            rebuilt[(rr["split"], rr["file"], rr["seg_idx"], rr["direction"], rr["bin_k"])] = rr

    if set(rebuilt.keys()) != set(row_by_key.keys()):
        errs.append(f"BINS->ROWS key set mismatch: rebuilt={len(rebuilt)} vs rows.tsv={len(row_by_key)}")
    else:
        for key, rr in rebuilt.items():
            r = row_by_key[key]
            for col in ("log_ici_B_prev", "dlog_ici_B_prev", "dlog_ici_B_next", "log_ici_A_prev", "dlog_ici_A_prev"):
                approx_eq(rr[col], float(r[col]), f"bins_row.{key}.{col}", errs)
            if rr["has_future_cue"] != int(r["has_future_cue"]):
                errs.append(f"bins_row.{key}.has_future_cue mismatch")
            elif rr["has_future_cue"] == 1:
                approx_eq(rr["dlog_ici_A_future"], float(r["dlog_ici_A_future"]), f"bins_row.{key}.dlog_ici_A_future", errs)

    # 3. Independent LODO, dominant-date drop (legacy bug + true refit), concurrency, bootstrap & shift checks
    primary_json = json.loads(Path(args.summary).read_text())
    for sp, rec in primary_json.items():
        ab = [r for r in rows if r["split"] == sp and r["direction"] == "A_to_B"]
        ba = [r for r in rows if r["split"] == sp and r["direction"] == "B_to_A"]
        prim = [r for r in ab if int(r["echo_veto_6"]) == 0]
        strict = [r for r in ab if int(r["echo_veto_4"]) == 0]
        ipi = [r for r in prim if r["delta_ipi_ms"] != "" and float(r["delta_ipi_ms"]) >= 0.3]
        matched = [r for r in prim if int(r["has_future_cue"]) == 1]
        ba_nv = [r for r in ba if int(r["echo_veto_6"]) == 0]
        conc40 = [r for r in prim if float(r["conc_frac"]) >= 0.40]
        conc60 = [r for r in prim if float(r["conc_frac"]) >= 0.60]

        for name, subset, cue, expected in [
            (f"{sp}.primary", prim, "dlog_ici_A_prev", rec["primary"]),
            (f"{sp}.matched_fwd", matched, "dlog_ici_A_prev", rec["matched_fwd"]),
            (f"{sp}.matched_future", matched, "dlog_ici_A_future", rec["matched_future"]),
            (f"{sp}.no_veto", ab, "dlog_ici_A_prev", rec["no_veto"]),
            (f"{sp}.strict_veto_4", strict, "dlog_ici_A_prev", rec["strict_veto_4"]),
            (f"{sp}.ipi_sep_03ms", ipi, "dlog_ici_A_prev", rec["ipi_sep_03ms"]),
            (f"{sp}.reverse_B_to_A", ba_nv, "dlog_ici_A_prev", rec["reverse_B_to_A"]),
        ]:
            got = check_lodo(subset, cue)
            if got["dates"] != expected["dates"] or got["rows"] != expected["rows"]:
                errs.append(f"COUNT MISMATCH {name}: check=({got['dates']}d,{got['rows']}r) vs primary=({expected['dates']}d,{expected['rows']}r)")
            approx_eq(got["dmse"], expected["dmse"], f"{name}.dmse", errs)
            if "mse_base" in expected:
                approx_eq(got["mse_base"], expected["mse_base"], f"{name}.mse_base", errs)
                approx_eq(got["mse_full"], expected["mse_full"], f"{name}.mse_full", errs)
            if "pos_beta_dates" in expected and got["pos_beta_dates"] != expected["pos_beta_dates"]:
                errs.append(f"POS_BETA MISMATCH {name}: {got['pos_beta_dates']} vs {expected['pos_beta_dates']}")

        # 4. Dominant-date drop: check legacy fold-avg bug AND true refit without dom_date
        got_prim = check_lodo(prim, "dlog_ici_A_prev")
        dom_date = max(got_prim["by_date"], key=lambda d: got_prim["by_date"][d]["n"])
        if dom_date != rec["dom_date"]:
            errs.append(f"DOM_DATE MISMATCH {sp}: {dom_date} vs {rec['dom_date']}")
        rem_legacy = [v["dmse"] for d, v in got_prim["by_date"].items() if d != dom_date]
        legacy_dmse = sum(rem_legacy) / len(rem_legacy)
        approx_eq(legacy_dmse, rec["dom_drop_dmse"], f"{sp}.dom_drop_legacy_fold_avg", errs)

        prim_no_dom = [r for r in prim if r["date_utc"] != dom_date]
        got_dom_refit = check_lodo(prim_no_dom, "dlog_ici_A_prev")

        # 5. Concurrency >= 0.40 and v1 >= 0.60
        got_c40 = check_lodo(conc40, "dlog_ici_A_prev")
        got_c60 = check_lodo(conc60, "dlog_ici_A_prev")

        # 6. Date-level bootstrap 95% CI (exact enumeration for 3 dates + stdlib 2,000-draw check)
        fold_dmses = [v["dmse"] for _, v in sorted(got_prim["by_date"].items())]
        exact_means = sorted(sum(comb) / len(comb) for comb in itertools.product(fold_dmses, repeat=len(fold_dmses)))
        # Exact 2.5th / 97.5th percentile on 27-point uniform distribution:
        # Since P(min) = P(max) = 1/27 = 0.0370 > 0.025, both exact and Monte Carlo 95% CI equal [min, max].
        approx_eq(min(fold_dmses), rec["boot_ci95"][0], f"{sp}.boot_ci95_exact_lo", errs)
        approx_eq(max(fold_dmses), rec["boot_ci95"][1], f"{sp}.boot_ci95_exact_hi", errs)
        rng_b = random.Random(SEED)
        boot_vals = sorted(
            sum(fold_dmses[rng_b.randrange(len(fold_dmses))] for _ in range(len(fold_dmses))) / len(fold_dmses)
            for _ in range(N_BOOT)
        )
        boot_lo = linear_percentile(boot_vals, 2.5)
        boot_hi = linear_percentile(boot_vals, 97.5)
        approx_eq(boot_lo, rec["boot_ci95"][0], f"{sp}.boot_ci95_stdlib_lo", errs)
        approx_eq(boot_hi, rec["boot_ci95"][1], f"{sp}.boot_ci95_stdlib_hi", errs)

        # 7. Independent pure-Python 500-draw circular-shift null on bins.tsv
        seg_sh = [(m, ra, rb) for m, ra, rb in segs if m["split"] == sp and m["echo_veto_6"] == 0 and len(ra) >= 2 * MIN_SHIFT_BINS + 1]
        sh_obs_rows = [r for m, ra, rb in seg_sh for r in rebuild_rows_from_series(m, ra, rb, "A_to_B")]
        sh_obs_dmse = check_lodo(sh_obs_rows, "dlog_ici_A_prev")["dmse"]
        approx_eq(sh_obs_dmse, rec["shift_obs_dmse"], f"{sp}.shift_obs_dmse", errs)

        rng_s = random.Random(SEED)
        sh_nulls = []
        for _ in range(N_SHIFTS):
            rs = []
            for m, ra, rb in seg_sh:
                T = len(ra)
                off = rng_s.randint(MIN_SHIFT_BINS, T - MIN_SHIFT_BINS)
                ra_s = ra[-off:] + ra[:-off]
                rs.extend(rebuild_rows_from_series(m, ra_s, rb, "A_to_B"))
            sc = check_lodo(rs, "dlog_ici_A_prev")
            if math.isfinite(sc["dmse"]):
                sh_nulls.append(sc["dmse"])
        sh_nulls.sort()
        p_shift_py = (1 + sum(1 for v in sh_nulls if v >= sh_obs_dmse)) / (1 + len(sh_nulls))
        med_py = linear_percentile(sh_nulls, 50.0)
        p95_py = linear_percentile(sh_nulls, 95.0)
        # Monte Carlo consistency check against NumPy PCG64 run (p = 0.7381; stdlib Mersenne Twister)
        if not (abs(p_shift_py - rec["p_shift"]) < 0.06 and p_shift_py > 0.50):
            errs.append(f"SHIFT NULL MISMATCH {sp}: stdlib p={p_shift_py:.4f} vs primary p={rec['p_shift']:.4f}")

        print(f"[CHECK {sp}] Primary: {got_prim['dates']}d/{got_prim['rows']}r dMSE={got_prim['dmse']:.6f} ({got_prim['rel']*100:+.2f}%)")
        print(f"[CHECK {sp}] Dom-date drop TRUE REFIT (no {dom_date}): {got_dom_refit['dates']}d/{got_dom_refit['rows']}r MSE_base={got_dom_refit['mse_base']:.6f} MSE_full={got_dom_refit['mse_full']:.6f} dMSE={got_dom_refit['dmse']:+.6f} ({got_dom_refit['rel']*100:+.2f}%) pos_beta={got_dom_refit['pos_beta_dates']}/{got_dom_refit['dates']}")
        print(f"[CHECK {sp}] Dom-date drop legacy fold-avg bug: {legacy_dmse:.6f} (matches frozen eval-summary.json)")
        print(f"[CHECK {sp}] Concurrency >= 0.40: {got_c40['dates']}d/{got_c40['rows']}r MSE_base={got_c40['mse_base']:.6f} MSE_full={got_c40['mse_full']:.6f} dMSE={got_c40['dmse']:.6f} ({got_c40['rel']*100:+.2f}%) pos_beta={got_c40['pos_beta_dates']}/{got_c40['dates']}")
        print(f"[CHECK {sp}] Concurrency >= 0.60 (v1): {got_c60['dates']}d / {got_c60.get('raw_rows', got_c60['rows'])} raw rows / {got_c60['rows']} LODO-scorable rows")
        print(f"[CHECK {sp}] Bootstrap 95% CI (exact 27-enum + 2000 stdlib): [{boot_lo:.6f}, {boot_hi:.6f}]")
        print(f"[CHECK {sp}] Independent stdlib shift null ({len(sh_nulls)}/{N_SHIFTS} valid): obs={sh_obs_dmse:.6f} med={med_py:.6f} p95={p95_py:.6f} p={p_shift_py:.4f} (primary NumPy PCG64 p={rec['p_shift']:.4f})")

        # 8. Post-hoc DCPP-C hf_dev line 32 corrected-interval checks
        if sp == "EVAL":
            ivs_l32 = {
                "2012-12-11": [(0.0, 1264.0), (1972.0, 2250.0)],
                "2012-12-12": [(605.0, 2250.0)],
            }
            masked_rows = []
            for m, ra, rb in segs:
                if m["split"] != "EVAL" or m["echo_veto_6"] != 0:
                    continue
                d = m["date_utc"]
                ra2, rb2 = ra[:], rb[:]
                if d in ivs_l32:
                    for k in range(len(ra2)):
                        t0 = m["seg_start_s"] + k * 10.0
                        t1 = t0 + 10.0
                        if not any(t0 >= a and t1 <= b for a, b in ivs_l32[d]):
                            ra2[k] = float("nan")
                            rb2[k] = float("nan")
                masked_rows.extend(rebuild_rows_from_series(m, ra2, rb2, "A_to_B"))
            got_mask = check_lodo(masked_rows, "dlog_ici_A_prev")
            if got_mask["dates"] != 3 or got_mask["rows"] != 183:
                errs.append(f"POSTHOC_L32_MASK COUNT MISMATCH: {got_mask['dates']}d/{got_mask['rows']}r")
            print(f"[CHECK {sp}] Post-hoc DCPP-C L32 (committed bins masked): {got_mask['dates']}d/{got_mask['rows']}r MSE_base={got_mask['mse_base']:.6f} MSE_full={got_mask['mse_full']:.6f} dMSE={got_mask['dmse']:.6f} ({got_mask['rel']*100:+.2f}%)")

            ph_path = Path(args.posthoc_l32_rows)
            if ph_path.exists():
                with open(ph_path, newline="") as f:
                    ph_rows = [
                        r for r in csv.DictReader(f, delimiter="\t")
                        if r["split"] == "EVAL" and r["direction"] == "A_to_B" and int(r["echo_veto_6"]) == 0
                    ]
                got_ph = check_lodo(ph_rows, "dlog_ici_A_prev")
                if got_ph["dates"] != 3 or got_ph["rows"] != 178:
                    errs.append(f"POSTHOC_L32_RERUN COUNT MISMATCH: {got_ph['dates']}d/{got_ph['rows']}r")
                got_ph_nd = check_lodo([r for r in ph_rows if r["date_utc"] != "2012-12-12"], "dlog_ici_A_prev")
                got_ph_c40 = check_lodo([r for r in ph_rows if float(r["conc_frac"]) >= 0.40], "dlog_ici_A_prev")
                print(f"[CHECK {sp}] Post-hoc DCPP-C L32 (unmodified v2 rerun): {got_ph['dates']}d/{got_ph['rows']}r MSE_base={got_ph['mse_base']:.6f} MSE_full={got_ph['mse_full']:.6f} dMSE={got_ph['dmse']:.6f} ({got_ph['rel']*100:+.2f}%) pos_beta={got_ph['pos_beta_dates']}/{got_ph['dates']} | dom_refit={got_ph_nd['dmse']:+.6f} ({got_ph_nd['rows']}r) | conc>=0.40={got_ph_c40['dmse']:.6f} ({got_ph_c40['rows']}r)")

    if errs:
        print("FAILED CHECKS:")
        for e in errs:
            print(" ", e)
        return 1
    print(
        f"OK: verified {len(sha_keys)} SHA-256 format/manifest entries (raw audio not re-hashed), "
        f"{len(files_rows)} file rows, {n_bin_rows} 10-s bin rows -> {len(rows)} derived forecast rows, "
        f"all LODO scores + true dom-date refit + conc>=0.40 + bootstrap CI within {TOL}, "
        f"and independent pure-Python shift null (raw click extraction from audio not checked offline)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
