"""Primary scorer for T-2441: Frozen May 2018 (S04) transfer test of T-2434.

Fits M0 and M1 (ridge lambda = 1.0) once on the 409 clean 2014-2016 S19A triples
and evaluates them unchanged on the 27 launch May 2018 S04 workbooks.

Run from repo root:
  python3 -I experiments/coda-contour-may-transfer/score.py --self-test
  python3 -I experiments/coda-contour-may-transfer/score.py --data-dir "$D"
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import xlrd

EXPECTED_TRAIN_SHA256 = {
    "S19A.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}

RIDGE_LAMBDA = 1.0
SHIFT_N = 1000
SEED = 20261224
BASE_COLS = ["s_Bprev", "log_mean_ici_Bprev", "log_n_Bprev", "log_dt"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_s04_manifest(repo_root: Path) -> dict[str, str]:
    manifest = {}
    for line in (repo_root / "experiments" / "inputs.sha256").read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) == 2 and parts[1].endswith(".xls"):
            manifest[Path(parts[1]).name] = parts[0].lower()
    if len(manifest) != 27:
        raise ValueError(f"Expected 27 S04 .xls entries in experiments/inputs.sha256, found {len(manifest)}")
    return manifest


def normalize_date(raw: str) -> str:
    s = str(raw).strip()
    if "/" in s:
        d, m, y = s.split("/")
        return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
    p = s.split("-")
    if len(p[0]) == 4:
        return f"{int(p[0]):04d}-{int(p[1]):02d}-{int(p[2]):02d}"
    return f"{int(p[2]):04d}-{int(p[1]):02d}-{int(p[0]):02d}"


def compute_slope(icis: np.ndarray) -> float:
    m = len(icis)
    y = np.log(icis)
    u = np.arange(m, dtype=np.float64) / (m - 1) - 0.5
    return float(np.dot(u, y - y.mean()) / np.dot(u, u))


def fit_ridge(X: np.ndarray, y: np.ndarray, lam: float = RIDGE_LAMBDA) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    Z = (X - mu) / sd
    A = np.column_stack([np.ones(len(Z)), Z])
    reg = np.eye(Z.shape[1] + 1) * lam
    reg[0, 0] = 0.0
    beta = np.linalg.solve(A.T @ A + reg, A.T @ y)
    return mu, sd, beta


def predict_ridge(X: np.ndarray, mu: np.ndarray, sd: np.ndarray, beta: np.ndarray) -> np.ndarray:
    Z = (X - mu) / sd
    A = np.column_stack([np.ones(len(Z)), Z])
    return A @ beta


def load_s19a_clean_triples(data_dir: Path) -> pd.DataFrame:
    for fname, digest in EXPECTED_TRAIN_SHA256.items():
        p = data_dir / fname
        if sha256_file(p) != digest:
            raise ValueError(f"SHA-256 mismatch for {fname}")

    s19 = pd.read_csv(data_dir / "S19A.csv", low_memory=False)
    dom = pd.read_csv(data_dir / "DominicaCodas.csv", low_memory=False)
    coda_date = {int(float(k)): normalize_date(v) for k, v in zip(dom["codaNUM2018"], dom["Date"]) if pd.notna(k)}

    tag_dates: dict[str, str] = {}
    for tag, grp in s19.groupby("Tag"):
        ds = [coda_date[int(float(c))] for c in grp["codaNUM2018"].dropna() if int(float(c)) in coda_date]
        if ds:
            tag_dates[str(tag)] = pd.Series(ds).mode().iloc[0]

    parsed = []
    for row_idx, r in s19.iterrows():
        tag = str(r["Tag"]).strip() if pd.notna(r["Tag"]) else ""
        if not tag or tag == "sw133b" or tag not in tag_dates:
            continue
        if pd.isna(r["TsTo"]) or pd.isna(r["Focal"]) or pd.isna(r["nClicks"]):
            continue
        n = int(r["nClicks"])
        if n < 4 or n > 40:
            continue
        icis = []
        ok = True
        for k in range(1, n):
            v = r[f"ICI{k}"]
            if pd.isna(v) or float(v) <= 0.005:
                ok = False
                break
            icis.append(float(v))
        if not ok:
            continue
        arr = np.asarray(icis, dtype=np.float64)
        parsed.append({
            "row_id": int(row_idx) + 2,
            "tag": tag,
            "date": tag_dates[tag],
            "t0": float(r["TsTo"]),
            "focal": int(r["Focal"]),
            "n": n,
            "icis": arr,
            "dur": float(arr.sum()),
            "mean_ici": float(arr.mean()),
            "slope": compute_slope(arr),
            "is_dup": False,
        })

    by_dn: dict[tuple[str, int], list[int]] = {}
    for idx, p in enumerate(parsed):
        by_dn.setdefault((p["date"], p["n"]), []).append(idx)
    for idxs in by_dn.values():
        for i_p in range(len(idxs)):
            i = idxs[i_p]
            for j_p in range(i_p + 1, len(idxs)):
                j = idxs[j_p]
                if parsed[i]["tag"] != parsed[j]["tag"] and np.max(np.abs(parsed[i]["icis"] - parsed[j]["icis"])) <= 0.002:
                    parsed[i]["is_dup"] = True
                    parsed[j]["is_dup"] = True

    by_tag: dict[str, list[dict]] = {}
    for p in parsed:
        by_tag.setdefault(p["tag"], []).append(p)

    triples = []
    for tag, rows in sorted(by_tag.items()):
        rows.sort(key=lambda x: (x["t0"], x["row_id"]))
        f1 = [r for r in rows if r["focal"] == 1]
        f0 = [r for r in rows if r["focal"] == 0]
        for pos in range(1, len(f1)):
            bp, bn = f1[pos - 1], f1[pos]
            dt = bn["t0"] - bp["t0"]
            if dt <= 0.0 or dt > 20.0:
                continue
            cands = [a for a in f0 if a["t0"] > bp["t0"] and (a["t0"] + a["dur"]) <= bn["t0"]]
            if not cands:
                continue
            a = cands[-1]
            if bp["is_dup"] or a["is_dup"] or bn["is_dup"]:
                continue
            triples.append({
                "date": bp["date"],
                "s_Bprev": bp["slope"],
                "s_A": a["slope"],
                "s_Bnext": bn["slope"],
                "log_mean_ici_Bprev": math.log(bp["mean_ici"]),
                "log_n_Bprev": math.log(bp["n"]),
                "log_dt": math.log(dt),
            })
    return pd.DataFrame(triples)


def load_s04_triples(s04_dir: Path, manifest: dict[str, str]) -> pd.DataFrame:
    triples = []
    for name in sorted(manifest.keys()):
        p = s04_dir / name
        if not p.exists():
            raise FileNotFoundError(f"Missing S04 workbook: {p}")
        if sha256_file(p) != manifest[name]:
            raise ValueError(f"SHA-256 mismatch for {name}")

        tag = name.split("_")[0]
        date = "2018-05-20" if tag in ("sw140a", "sw140b") else "2018-05-23"
        wb = xlrd.open_workbook(str(p))
        sh = wb.sheet_by_index(0)
        rows = []
        for r in range(1, sh.nrows):
            try:
                n = int(float(sh.cell_value(r, 0)))
                foc = int(float(sh.cell_value(r, 1)))
            except (ValueError, TypeError):
                continue
            if n < 4 or n > 40 or foc not in (0, 1):
                continue
            try:
                ipi = float(sh.cell_value(r, 3))
            except (ValueError, TypeError):
                ipi = math.nan
            toas = []
            ok = True
            for k in range(n):
                col = 4 + k
                if col >= sh.ncols:
                    ok = False
                    break
                try:
                    toas.append(float(sh.cell_value(r, col)))
                except (ValueError, TypeError):
                    ok = False
                    break
            if not ok or len(toas) != n:
                continue
            icis = np.diff(np.asarray(toas, dtype=np.float64))
            if np.any(icis <= 0.005):
                continue
            rows.append({
                "row_id": r + 1,
                "t0": float(toas[0]),
                "tend": float(toas[-1]),
                "focal": foc,
                "n": n,
                "ipi": ipi,
                "mean_ici": float(icis.mean()),
                "slope": compute_slope(icis),
            })

        rows.sort(key=lambda x: (x["t0"], x["row_id"]))
        f1 = [x for x in rows if x["focal"] == 1]
        f0 = [x for x in rows if x["focal"] == 0]
        for i in range(1, len(f1)):
            bp, bn = f1[i - 1], f1[i]
            dt = bn["t0"] - bp["t0"]
            if dt <= 0.0 or dt > 20.0:
                continue
            cands = [a for a in f0 if a["t0"] > bp["t0"] and a["tend"] <= bn["t0"]]
            if not cands:
                continue
            a = cands[-1]
            fut = [af for af in f0 if af["t0"] >= bn["tend"] and af["t0"] <= bn["t0"] + 20.0]
            s_afut = fut[0]["slope"] if fut else math.nan
            ipi_diff = abs(a["ipi"] - bn["ipi"]) if (not math.isnan(a["ipi"]) and not math.isnan(bn["ipi"])) else math.nan
            triples.append({
                "workbook": name,
                "tag": tag,
                "date": date,
                "s_Bprev": bp["slope"],
                "s_A": a["slope"],
                "s_Bnext": bn["slope"],
                "s_Afut": s_afut,
                "log_mean_ici_Bprev": math.log(bp["mean_ici"]),
                "log_n_Bprev": math.log(bp["n"]),
                "log_dt": math.log(dt),
                "same_n": int(bp["n"] == bn["n"]),
                "ipi_diff": ipi_diff,
            })
    return pd.DataFrame(triples)


def eval_frozen(df: pd.DataFrame, m0_params, m1_params, cue_col: str = "s_A") -> dict:
    if len(df) == 0:
        return {"n": 0, "n_dates": 0, "mse0": math.nan, "mse1": math.nan, "dmse": math.nan, "rel_gain": math.nan, "pooled_dmse": math.nan, "by_date": {}, "by_tag": {}}
    y = df["s_Bnext"].to_numpy(dtype=np.float64)
    p0 = predict_ridge(df[BASE_COLS].to_numpy(dtype=np.float64), *m0_params)
    p1 = predict_ridge(df[BASE_COLS + [cue_col]].to_numpy(dtype=np.float64), *m1_params)
    se0 = (y - p0) ** 2
    se1 = (y - p1) ** 2
    df_tmp = df.assign(se0=se0, se1=se1)

    by_date = {}
    for d, g in df_tmp.groupby("date"):
        m0_d = float(g["se0"].mean())
        m1_d = float(g["se1"].mean())
        by_date[str(d)] = {"n": int(len(g)), "mse0": m0_d, "mse1": m1_d, "dmse": m0_d - m1_d, "rel": (m0_d - m1_d) / m0_d if m0_d > 0 else math.nan}

    by_tag = {}
    for t, g in df_tmp.groupby("tag"):
        m0_t = float(g["se0"].mean())
        m1_t = float(g["se1"].mean())
        by_tag[str(t)] = {"n": int(len(g)), "mse0": m0_t, "mse1": m1_t, "dmse": m0_t - m1_t, "rel": (m0_t - m1_t) / m0_t if m0_t > 0 else math.nan}

    m0_eq = float(np.mean([v["mse0"] for v in by_date.values()]))
    m1_eq = float(np.mean([v["mse1"] for v in by_date.values()]))
    dmse_eq = m0_eq - m1_eq
    pooled_m0 = float(se0.mean())
    pooled_m1 = float(se1.mean())
    return {
        "n": int(len(df)),
        "n_dates": int(len(by_date)),
        "mse0": m0_eq,
        "mse1": m1_eq,
        "dmse": dmse_eq,
        "rel_gain": dmse_eq / m0_eq if m0_eq > 0 else math.nan,
        "pooled_mse0": pooled_m0,
        "pooled_mse1": pooled_m1,
        "pooled_dmse": pooled_m0 - pooled_m1,
        "pooled_rel_gain": (pooled_m0 - pooled_m1) / pooled_m0 if pooled_m0 > 0 else math.nan,
        "by_date": by_date,
        "by_tag": by_tag,
    }


def run_shift_null_frozen(df: pd.DataFrame, m0_params, m1_params, obs_dmse: float, n_perm: int = SHIFT_N, seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)
    y = df["s_Bnext"].to_numpy(dtype=np.float64)
    X_base = df[BASE_COLS].to_numpy(dtype=np.float64)
    se0 = (y - predict_ridge(X_base, *m0_params)) ** 2
    s_a_orig = df["s_A"].to_numpy(dtype=np.float64)
    dates = sorted(df["date"].unique())
    date_idx = {d: np.where(df["date"].to_numpy() == d)[0] for d in dates}

    null_dmses = np.empty(n_perm, dtype=np.float64)
    for k in range(n_perm):
        s_a_p = s_a_orig.copy()
        for d in dates:
            idx = date_idx[d]
            if len(idx) > 1:
                s_a_p[idx] = rng.permutation(s_a_p[idx])
        p1 = predict_ridge(np.column_stack([X_base, s_a_p]), *m1_params)
        se1 = (y - p1) ** 2
        null_dmses[k] = float(np.mean([se0[date_idx[d]].mean() - se1[date_idx[d]].mean() for d in dates]))

    p_shift = float((np.sum(null_dmses >= obs_dmse - 1e-12) + 1) / (n_perm + 1))
    return {"median_null_dmse": float(np.median(null_dmses)), "p95_null_dmse": float(np.percentile(null_dmses, 95)), "p_shift": p_shift}


def run_transfer(data_dir: Path, repo_root: Path) -> dict:
    train_df = load_s19a_clean_triples(data_dir)
    if len(train_df) != 409:
        raise ValueError(f"Expected 409 clean S19A training triples, got {len(train_df)}")

    y_tr = train_df["s_Bnext"].to_numpy(dtype=np.float64)
    m0_params = fit_ridge(train_df[BASE_COLS].to_numpy(dtype=np.float64), y_tr)
    m1_params = fit_ridge(train_df[BASE_COLS + ["s_A"]].to_numpy(dtype=np.float64), y_tr)

    manifest = load_s04_manifest(repo_root)
    test_df = load_s04_triples(data_dir / "S04", manifest)

    primary = eval_frozen(test_df, m0_params, m1_params, "s_A")
    shift_null = run_shift_null_frozen(test_df, m0_params, m1_params, primary["dmse"])
    same_n = eval_frozen(test_df[test_df["same_n"] == 1].reset_index(drop=True), m0_params, m1_params, "s_A")
    ipi_dist = eval_frozen(test_df[test_df["ipi_diff"] >= 0.30].reset_index(drop=True), m0_params, m1_params, "s_A")
    no_140a = eval_frozen(test_df[test_df["tag"] != "sw140a"].reset_index(drop=True), m0_params, m1_params, "s_A")

    df_fut = test_df.dropna(subset=["s_Afut"]).reset_index(drop=True)
    fut_past = eval_frozen(df_fut, m0_params, m1_params, "s_A")
    fut_placebo = eval_frozen(df_fut, m0_params, m1_params, "s_Afut")

    # Post hoc diagnostics requested in review: leave-one-workbook-out, within-date workbook bootstrap CI,
    # and within-date residual slope on standardized s_A after M1's frozen base terms.
    lowo = {}
    for wb_name in sorted(test_df["workbook"].unique()):
        sub_wb = test_df[test_df["workbook"] != wb_name].reset_index(drop=True)
        r_wb = eval_frozen(sub_wb, m0_params, m1_params, "s_A")
        lowo[wb_name] = {
            "n_dropped": int((test_df["workbook"] == wb_name).sum()),
            "eq_rel_gain": r_wb["rel_gain"],
            "pooled_rel_gain": r_wb["pooled_rel_gain"],
        }

    # Count workbooks favoring M1
    y_all = test_df["s_Bnext"].to_numpy(dtype=np.float64)
    p0_all = predict_ridge(test_df[BASE_COLS].to_numpy(dtype=np.float64), *m0_params)
    p1_all = predict_ridge(test_df[BASE_COLS + ["s_A"]].to_numpy(dtype=np.float64), *m1_params)
    df_se = test_df.assign(se0=(y_all - p0_all) ** 2, se1=(y_all - p1_all) ** 2)
    wb_gains = df_se.groupby("workbook").apply(lambda g: float(g["se0"].mean() - g["se1"].mean()), include_groups=False)
    n_wb_favor_m1 = int((wb_gains > 0).sum())
    n_wb_total = int(len(wb_gains))

    # Within-date workbook-cluster bootstrap 95% CI (10,000 resamples, seed SEED)
    rng_b = np.random.default_rng(SEED)
    by_date_wbs = {
        d: [
            (g["se0"].to_numpy(dtype=np.float64), g["se1"].to_numpy(dtype=np.float64))
            for _, g in gd.groupby("workbook", sort=True)
        ]
        for d, gd in df_se.groupby("date", sort=True)
    }
    boot_rels = np.empty(10000, dtype=np.float64)
    for b in range(10000):
        m0_ds, m1_ds = [], []
        for d, wbs in by_date_wbs.items():
            idx = rng_b.integers(0, len(wbs), size=len(wbs))
            s0 = np.concatenate([wbs[i][0] for i in idx])
            s1 = np.concatenate([wbs[i][1] for i in idx])
            m0_ds.append(float(s0.mean()))
            m1_ds.append(float(s1.mean()))
        m0_b = float(np.mean(m0_ds))
        m1_b = float(np.mean(m1_ds))
        boot_rels[b] = (m0_b - m1_b) / m0_b if m0_b > 0 else math.nan
    wb_boot_ci = [float(np.percentile(boot_rels, 2.5)), float(np.percentile(boot_rels, 97.5))]

    # Within-date OLS slope of (y - M1_base_pred) on standardized z_A
    mu1, sd1, b1 = m1_params
    Z_all = (test_df[BASE_COLS + ["s_A"]].to_numpy(dtype=np.float64) - mu1) / sd1
    base_m1_pred = b1[0] + Z_all[:, :-1] @ b1[1:-1]
    resid_m1_base = y_all - base_m1_pred
    z_a_all = Z_all[:, -1]
    within_date_slopes = {}
    for d in sorted(test_df["date"].unique()):
        mask = test_df["date"].to_numpy() == d
        za_d = z_a_all[mask]
        rd = resid_m1_base[mask]
        within_date_slopes[str(d)] = float(np.cov(za_d, rd, ddof=0)[0, 1] / np.var(za_d))

    both_dates_pos = all(v["dmse"] > 0 for v in primary["by_date"].values())
    beats_future = fut_past["dmse"] > fut_placebo["dmse"]
    if primary["dmse"] > 0 and both_dates_pos and shift_null["p_shift"] <= 0.05 and beats_future:
        verdict = "TRANSFER_HELD_EXPLORATORY"
    elif primary["dmse"] <= 0 or primary["pooled_dmse"] <= 0 or not beats_future:
        verdict = "TRANSFER_FAILED"
    else:
        verdict = "INCONCLUSIVE"

    return {
        "verdict": verdict,
        "train_n": int(len(train_df)),
        "frozen_beta_m0": [float(x) for x in m0_params[2]],
        "frozen_beta_m1": [float(x) for x in m1_params[2]],
        "primary": primary,
        "shift_null": shift_null,
        "same_n": same_n,
        "ipi_dist": ipi_dist,
        "no_140a": no_140a,
        "future_matched_past": fut_past,
        "future_matched_placebo": fut_placebo,
        "posthoc_lowo": lowo,
        "posthoc_n_wb_favor_m1": n_wb_favor_m1,
        "posthoc_n_wb_total": n_wb_total,
        "posthoc_wb_boot_ci_rel": wb_boot_ci,
        "posthoc_within_date_zA_slopes": within_date_slopes,
    }


def self_test() -> None:
    rng = np.random.default_rng(7)
    n_tr = 200
    X_tr = rng.normal(size=(n_tr, 5))
    y_tr = 0.4 * X_tr[:, 0] + 0.3 * X_tr[:, 4] + rng.normal(scale=0.1, size=n_tr)
    m0 = fit_ridge(X_tr[:, :4], y_tr)
    m1 = fit_ridge(X_tr, y_tr)
    X_te = rng.normal(size=(80, 5))
    y_te = 0.4 * X_te[:, 0] + 0.3 * X_te[:, 4] + rng.normal(scale=0.1, size=80)
    mse0 = float(np.mean((y_te - predict_ridge(X_te[:, :4], *m0)) ** 2))
    mse1 = float(np.mean((y_te - predict_ridge(X_te, *m1)) ** 2))
    assert mse0 - mse1 > 0.05, f"Self-test failed: {mse0} vs {mse1}"
    print("SELF_TEST PASS")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--repo-root", type=Path, default=Path("."))
    ap.add_argument("--json-out", type=Path)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.data_dir:
        ap.error("--data-dir required")
    res = run_transfer(args.data_dir, args.repo_root)
    if args.json_out:
        args.json_out.write_text(json.dumps(res, indent=2), encoding="utf-8")

    p = res["primary"]
    sn = res["shift_null"]
    print(f"VERDICT: {res['verdict']}")
    print(f"Frozen S19A fit (n={res['train_n']}): beta_A={res['frozen_beta_m1'][-1]:+.6f}")
    print(
        f"May 2018 Primary (n={p['n']}, {p['n_dates']} dates): "
        f"eq-date MSE0={p['mse0']:.6f} -> MSE1={p['mse1']:.6f}, dMSE={p['dmse']:+.6f} (rel={p['rel_gain']*100:+.2f}%) | "
        f"pooled dMSE={p['pooled_dmse']:+.6f} (rel={p['pooled_rel_gain']*100:+.2f}%)"
    )
    print(f"Shift null (1000 perms): median={sn['median_null_dmse']:+.6f}, p95={sn['p95_null_dmse']:+.6f}, p_shift={sn['p_shift']:.4f}")
    for d, v in sorted(p["by_date"].items()):
        print(f"  Date {d} (n={v['n']:2d}): MSE0={v['mse0']:.6f} -> MSE1={v['mse1']:.6f}, dMSE={v['dmse']:+.6f} ({v['rel']*100:+.2f}%)")
    for t, v in sorted(p["by_tag"].items()):
        print(f"  Tag  {t:6s} (n={v['n']:2d}): MSE0={v['mse0']:.6f} -> MSE1={v['mse1']:.6f}, dMSE={v['dmse']:+.6f} ({v['rel']*100:+.2f}%)")
    for name in ("same_n", "ipi_dist", "no_140a", "future_matched_past", "future_matched_placebo"):
        s = res[name]
        print(f"  {name:24s}: n={s['n']:2d}/{s['n_dates']}d, eq-date dMSE={s['dmse']:+.6f} ({s['rel_gain']*100:+.2f}%), pooled dMSE={s['pooled_dmse']:+.6f} ({s['pooled_rel_gain']*100:+.2f}%)")
    ci = res["posthoc_wb_boot_ci_rel"]
    print(f"Post hoc workbook bootstrap 95% CI (rel): [{ci[0]*100:+.2f}%, {ci[1]*100:+.2f}%] | workbooks favoring M1: {res['posthoc_n_wb_favor_m1']}/{res['posthoc_n_wb_total']}")
    print("Post hoc within-date z_A slopes after M1 base terms:", {k: round(v, 4) for k, v in res["posthoc_within_date_zA_slopes"].items()})
    worst_wb = max(res["posthoc_lowo"].items(), key=lambda kv: kv[1]["eq_rel_gain"])
    print(f"Post hoc LOWO largest swing: drop {worst_wb[0]} (n={worst_wb[1]['n_dropped']}) -> eq-date {worst_wb[1]['eq_rel_gain']*100:+.2f}%, pooled {worst_wb[1]['pooled_rel_gain']*100:+.2f}%")


if __name__ == "__main__":
    main()
