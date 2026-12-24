"""Primary scorer for T-2445: Does a hunting sperm whale swim straighter
when another whale clicks beside it?

Implements experiments/adeon-company-straightness/plan.md verbatim on the
two committed ADEON window tables (2017-2018 and 2019-2020).

Run from repo root:
  python3 -I experiments/adeon-company-straightness/score.py --self-test
  python3 -I experiments/adeon-company-straightness/score.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

EXPECTED_LF_SHA256 = {
    "season-windows.csv": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8",
    "heading-windows.csv": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
}

N_PERM = 10000
SEED = 20261224
MIN_SEP_RAD = math.radians(15.0)


def sha256_lf(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def circ_diff(a: np.ndarray, b: float) -> np.ndarray:
    d = np.abs(a - b) % (2.0 * math.pi)
    return np.minimum(d, 2.0 * math.pi - d)


def load_season_pairs(path: Path, season_label: str) -> pd.DataFrame:
    if sha256_lf(path) != EXPECTED_LF_SHA256[path.name]:
        raise ValueError(f"LF SHA-256 mismatch for {path.name}")
    df = pd.read_csv(path)
    df = df[~df["station_day"].astype(str).str.startswith("chb")].copy()
    df["season"] = season_label

    n_active = np.ones(len(df), dtype=np.int64)
    min_sep = np.full(len(df), math.inf, dtype=np.float64)
    bearings = df["bearing"].to_numpy(dtype=np.float64)
    whales = df["whale"].to_numpy()
    for _, idx in df.groupby(["recording", "window"]).groups.items():
        idxs = np.asarray(idx, dtype=np.int64)
        cnt = len(np.unique(whales[idxs]))
        n_active[idxs] = cnt
        if cnt >= 2:
            bv, wv = bearings[idxs], whales[idxs]
            for k in range(len(idxs)):
                others = bv[wv != wv[k]]
                if len(others) > 0:
                    min_sep[idxs[k]] = float(np.min(circ_diff(others, bv[k])))
    df["n_active"] = n_active
    df["min_sep_rad"] = min_sep

    pairs = []
    for (sd, rec, wh), g in df.sort_values("window").groupby(["station_day", "recording", "whale"]):
        ws = g["window"].to_numpy()
        na = g["n_active"].to_numpy()
        sp = g["speed"].to_numpy(dtype=np.float64)
        er = g["error"].to_numpy(dtype=np.float64)
        ms = g["min_sep_rad"].to_numpy(dtype=np.float64)
        for i in range(1, len(ws)):
            if ws[i] != ws[i - 1] + 1:
                continue
            if na[i - 1] == 1 and na[i] == 1:
                state = "solo"
            elif na[i - 1] >= 2 and na[i] >= 2:
                state = "comp"
            else:
                continue
            dv_sq = float((sp[i] - sp[i - 1]) ** 2 - (er[i] ** 2 + er[i - 1] ** 2))
            well_res = int(abs(sp[i - 1]) > 2.0 * er[i - 1] and abs(sp[i]) > 2.0 * er[i])
            rev = int(sp[i] * sp[i - 1] < 0.0) if well_res else math.nan
            low_err = int(er[i - 1] <= 0.15 and er[i] <= 0.15)
            sep15 = int(state == "solo" or (ms[i - 1] >= MIN_SEP_RAD and ms[i] >= MIN_SEP_RAD))
            pairs.append({
                "season": season_label,
                "station_day": sd,
                "recording": rec,
                "whale": wh,
                "state": state,
                "dv_sq": dv_sq,
                "rev": rev,
                "low_err": low_err,
                "high_err": 1 - low_err,
                "sep15": sep15,
            })
    return pd.DataFrame(pairs)


def sign_flip_two_sided_p(vals: np.ndarray, n_perm: int = N_PERM, seed: int = SEED) -> float:
    n = len(vals)
    if n == 0:
        return math.nan
    obs = abs(float(vals.mean()))
    rng = np.random.default_rng(seed)
    signs = rng.choice((-1.0, 1.0), size=(n_perm, n))
    perm_means = np.abs((signs * vals).mean(axis=1))
    return float((np.sum(perm_means >= obs - 1e-12) + 1) / (n_perm + 1))


def bootstrap_ci(vals: np.ndarray, n_boot: int = N_PERM, seed: int = SEED) -> tuple[float, float]:
    n = len(vals)
    if n == 0:
        return math.nan, math.nan
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = vals[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def track_contrasts(pairs: pd.DataFrame, col: str, low_err_only: bool = False, sep15_only: bool = False) -> pd.DataFrame:
    sub = pairs.dropna(subset=[col])
    if low_err_only:
        sub = sub[sub["low_err"] == 1]
    if sep15_only:
        sub = sub[sub["sep15"] == 1]
    rows = []
    for (season, sd, rec, wh), g in sub.groupby(["season", "station_day", "recording", "whale"]):
        s_vals = g[g["state"] == "solo"][col]
        c_vals = g[g["state"] == "comp"][col]
        if len(s_vals) >= 1 and len(c_vals) >= 1:
            rows.append({
                "season": season,
                "station_day": sd,
                "solo_mean": float(s_vals.mean()),
                "comp_mean": float(c_vals.mean()),
                "diff": float(c_vals.mean() - s_vals.mean()),
            })
    return pd.DataFrame(rows)


def summarize(tc: pd.DataFrame) -> dict:
    if len(tc) == 0:
        return {"n_tracks": 0, "n_days": 0, "solo_mean": math.nan, "comp_mean": math.nan, "mean": math.nan, "ci_lo": math.nan, "ci_hi": math.nan, "p_two": math.nan, "neg_days": 0}
    by_day = tc.groupby(["season", "station_day"])["diff"].mean()
    dvals = by_day.to_numpy(dtype=np.float64)
    lo, hi = bootstrap_ci(dvals)
    return {
        "n_tracks": int(len(tc)),
        "n_days": int(len(dvals)),
        "solo_mean": float(tc.groupby(["season", "station_day"])["solo_mean"].mean().mean()),
        "comp_mean": float(tc.groupby(["season", "station_day"])["comp_mean"].mean().mean()),
        "mean": float(dvals.mean()),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_two": sign_flip_two_sided_p(dvals),
        "neg_days": int(np.sum(dvals < 0)),
    }


def run_analysis(repo_root: Path) -> dict:
    adeon = repo_root / "experiments" / "adeon"
    p17 = load_season_pairs(adeon / "season-windows.csv", "2017-2018")
    p19 = load_season_pairs(adeon / "heading-windows.csv", "2019-2020")
    pall = pd.concat([p17, p19], ignore_index=True)

    def eval_block(p: pd.DataFrame) -> dict:
        return {
            "P1_dv_sq": summarize(track_contrasts(p, "dv_sq")),
            "P2_rev": summarize(track_contrasts(p, "rev")),
            "P1_low_err": summarize(track_contrasts(p, "dv_sq", low_err_only=True)),
            "P2_low_err": summarize(track_contrasts(p, "rev", low_err_only=True)),
            "P1_sep15": summarize(track_contrasts(p, "dv_sq", sep15_only=True)),
            "P2_sep15": summarize(track_contrasts(p, "rev", sep15_only=True)),
        }

    r17 = eval_block(p17)
    r19 = eval_block(p19)
    rall = eval_block(pall)

    tc1 = track_contrasts(pall, "dv_sq")
    tc2 = track_contrasts(pall, "rev")
    dom_days = []
    for s in ("2017-2018", "2019-2020"):
        cnts = tc1[tc1["season"] == s]["station_day"].value_counts()
        if len(cnts) > 0:
            dom_days.append(str(cnts.index[0]))
    no_dom = {
        "dropped_days": dom_days,
        "P1_dv_sq": summarize(tc1[~tc1["station_day"].isin(dom_days)]),
        "P2_rev": summarize(tc2[~tc2["station_day"].isin(dom_days)]),
    }

    def passes(key: str, low_k: str, sep_k: str) -> bool:
        pa = rall[key]
        same_sign = (r17[key]["mean"] * r19[key]["mean"]) > 0
        low_ok = (rall[low_k]["mean"] * pa["mean"]) > 0
        sep_ok = (rall[sep_k]["mean"] * pa["mean"]) > 0
        nodom_ok = (no_dom[key]["mean"] * pa["mean"]) > 0
        return pa["p_two"] <= 0.025 and same_sign and low_ok and sep_ok and nodom_ok

    if passes("P1_dv_sq", "P1_low_err", "P1_sep15") or passes("P2_rev", "P2_low_err", "P2_sep15"):
        verdict = "SUPPORTED_EXPLORATORY"
    elif rall["P2_rev"]["ci_lo"] >= -0.15 and rall["P2_rev"]["ci_hi"] <= 0.15:
        verdict = "NOT_SUPPORTED_BOUNDED_NULL"
    else:
        verdict = "INCONCLUSIVE"

    # Post hoc within-track checks on high-error share and high-error-only dv_sq
    tc_high_share = track_contrasts(pall, "high_err")
    tc_high_only = track_contrasts(pall[pall["high_err"] == 1], "dv_sq")
    posthoc_error_checks = {
        "within_track_high_err_share": summarize(tc_high_share),
        "within_track_high_err_dv_sq": summarize(tc_high_only),
    }

    return {
        "verdict": verdict,
        "pooled": rall,
        "season_2017_2018": r17,
        "season_2019_2020": r19,
        "without_dominant_days": no_dom,
        "posthoc_error_checks": posthoc_error_checks,
    }


def self_test() -> None:
    # Planted straighter swimming in company: dv_sq lower by 0.5 across 25 days
    rng = np.random.default_rng(99)
    vals = rng.normal(loc=-0.5, scale=0.25, size=25)
    assert sign_flip_two_sided_p(vals) < 0.001
    print("SELF_TEST PASS")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--repo-root", type=Path, default=Path("."))
    ap.add_argument("--json-out", type=Path)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    res = run_analysis(args.repo_root)
    if args.json_out:
        args.json_out.write_text(json.dumps(res, indent=2), encoding="utf-8")

    print(f"VERDICT: {res['verdict']}")
    for sname in ("pooled", "season_2017_2018", "season_2019_2020"):
        b = res[sname]
        print(f"\n=== {sname} ===")
        for key in ("P1_dv_sq", "P2_rev", "P1_low_err", "P2_low_err", "P1_sep15", "P2_sep15"):
            v = b[key]
            print(
                f"  {key:12s}: n={v['n_tracks']:3d} ({v['n_days']:2d}d, neg={v['neg_days']:2d}) "
                f"solo={v['solo_mean']:+.4f} comp={v['comp_mean']:+.4f} diff={v['mean']:+.4f} "
                f"(95% CI [{v['ci_lo']:+.4f}, {v['ci_hi']:+.4f}], p={v['p_two']:.4f})"
            )
    nd = res["without_dominant_days"]
    print(f"\nWithout dominant days {nd['dropped_days']}: P1={nd['P1_dv_sq']['mean']:+.4f} (p={nd['P1_dv_sq']['p_two']:.4f}) | P2={nd['P2_rev']['mean']:+.4f} (p={nd['P2_rev']['p_two']:.4f})")
    pe = res["posthoc_error_checks"]
    print("\n=== posthoc_error_checks ===")
    for key in ("within_track_high_err_share", "within_track_high_err_dv_sq"):
        v = pe[key]
        print(
            f"  {key:28s}: n={v['n_tracks']:3d} ({v['n_days']:2d}d) "
            f"solo={v['solo_mean']:+.4f} comp={v['comp_mean']:+.4f} diff={v['mean']:+.4f} "
            f"(95% CI [{v['ci_lo']:+.4f}, {v['ci_hi']:+.4f}], p={v['p_two']:.4f})"
        )


if __name__ == "__main__":
    main()
