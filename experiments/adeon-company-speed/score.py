"""Primary scorer for T-2443: Does a hunting sperm whale change its swimming
speed when another whale clicks beside it?

Implements experiments/adeon-company-speed/plan.md verbatim on the two
committed ADEON window tables (2017-2018 and 2019-2020).

Run from repo root:
  python3 -I experiments/adeon-company-speed/score.py --self-test
  python3 -I experiments/adeon-company-speed/score.py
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
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def circ_diff(a: np.ndarray, b: float) -> np.ndarray:
    d = np.abs(a - b) % (2.0 * math.pi)
    return np.minimum(d, 2.0 * math.pi - d)


def load_season(path: Path, season_label: str) -> pd.DataFrame:
    expected = EXPECTED_LF_SHA256[path.name]
    got = sha256_lf(path)
    if got != expected:
        raise ValueError(f"LF SHA-256 mismatch for {path.name}: got {got}, expected {expected}")
    df = pd.read_csv(path)
    df = df[~df["station_day"].astype(str).str.startswith("chb")].copy()
    df["season"] = season_label
    df["abs_speed"] = np.abs(df["speed"].to_numpy(dtype=np.float64))
    df["v_sq"] = df["speed"].to_numpy(dtype=np.float64) ** 2 - df["error"].to_numpy(dtype=np.float64) ** 2

    # Compute n_active and min_sep_rad to other active whales in the same (recording, window)
    n_active = np.ones(len(df), dtype=np.int64)
    min_sep = np.full(len(df), math.inf, dtype=np.float64)
    bearings = df["bearing"].to_numpy(dtype=np.float64)
    whales = df["whale"].to_numpy()
    for _, idx in df.groupby(["recording", "window"]).groups.items():
        idxs = np.asarray(idx, dtype=np.int64)
        uniq_w = np.unique(whales[idxs])
        cnt = len(uniq_w)
        n_active[idxs] = cnt
        if cnt >= 2:
            b_vals = bearings[idxs]
            w_vals = whales[idxs]
            for k in range(len(idxs)):
                others = b_vals[w_vals != w_vals[k]]
                if len(others) > 0:
                    min_sep[idxs[k]] = float(np.min(circ_diff(others, b_vals[k])))
    df["n_active"] = n_active
    df["min_sep_rad"] = min_sep
    return df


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


def track_contrasts(df: pd.DataFrame, col: str, max_err: float | None = None, min_sep_company: float = 0.0) -> pd.DataFrame:
    sub = df.dropna(subset=[col])
    if max_err is not None:
        sub = sub[sub["error"] <= max_err]
    if min_sep_company > 0.0:
        sub = sub[(sub["n_active"] == 1) | (sub["min_sep_rad"] >= min_sep_company)]
    rows = []
    for (season, sd, rec, wh), g in sub.groupby(["season", "station_day", "recording", "whale"]):
        solo = g[g["n_active"] == 1][col]
        comp = g[g["n_active"] >= 2][col]
        if len(solo) >= 1 and len(comp) >= 1:
            rows.append({
                "season": season,
                "station_day": sd,
                "recording": rec,
                "whale": wh,
                "solo_mean": float(solo.mean()),
                "comp_mean": float(comp.mean()),
                "diff": float(comp.mean() - solo.mean()),
            })
    return pd.DataFrame(rows)


def summarize_contrasts(tc: pd.DataFrame) -> dict:
    if len(tc) == 0:
        return {"n_tracks": 0, "n_days": 0, "mean": math.nan, "ci_lo": math.nan, "ci_hi": math.nan, "p_two": math.nan, "solo_mean": math.nan, "comp_mean": math.nan, "pos_days": 0}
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
        "pos_days": int(np.sum(dvals > 0)),
    }


def transition_steps(df: pd.DataFrame) -> dict:
    onsets, offsets, solos = [], [], []
    for (season, sd, rec, wh), g in df.sort_values("window").groupby(["season", "station_day", "recording", "whale"]):
        ws = g["window"].to_numpy()
        na = g["n_active"].to_numpy()
        vs = g["v_sq"].to_numpy()
        for i in range(1, len(ws)):
            if ws[i] != ws[i - 1] + 1:
                continue
            dv = float(vs[i] - vs[i - 1])
            if na[i - 1] == 1 and na[i] >= 2:
                onsets.append((season, sd, dv))
            elif na[i - 1] >= 2 and na[i] == 1:
                offsets.append((season, sd, dv))
            elif na[i - 1] == 1 and na[i] == 1:
                solos.append((season, sd, dv))

    def agg(lst):
        if not lst:
            return {"n": 0, "n_days": 0, "mean": math.nan, "ci_lo": math.nan, "ci_hi": math.nan, "p_two": math.nan}
        d = pd.DataFrame(lst, columns=["season", "sd", "dv"])
        dvals = d.groupby(["season", "sd"])["dv"].mean().to_numpy(dtype=np.float64)
        lo, hi = bootstrap_ci(dvals)
        return {"n": int(len(d)), "n_days": int(len(dvals)), "mean": float(dvals.mean()), "ci_lo": lo, "ci_hi": hi, "p_two": sign_flip_two_sided_p(dvals)}

    return {"solo_to_company": agg(onsets), "company_to_solo": agg(offsets), "solo_to_solo": agg(solos)}


def leave_one_day_out_range(tc: pd.DataFrame) -> dict:
    if len(tc) == 0:
        return {"min": math.nan, "max": math.nan, "n_days": 0}
    by_day = tc.groupby(["season", "station_day"])["diff"].mean()
    dvals = by_day.to_numpy(dtype=np.float64)
    if len(dvals) <= 1:
        return {"min": math.nan, "max": math.nan, "n_days": int(len(dvals))}
    total = float(dvals.sum())
    n = len(dvals)
    lodo = (total - dvals) / (n - 1)
    return {"min": float(np.min(lodo)), "max": float(np.max(lodo)), "n_days": int(n)}


def flag_solo_in_other_gap(df: pd.DataFrame) -> pd.Series:
    """True for solo windows (n_active == 1) that fall strictly inside another whale's
    [min_window, max_window] span within the same recording."""
    spans_by_rec: dict[str, list[tuple[object, int, int]]] = {}
    for (rec, wh), g in df.groupby(["recording", "whale"]):
        w_min = int(g["window"].min())
        w_max = int(g["window"].max())
        spans_by_rec.setdefault(rec, []).append((wh, w_min, w_max))

    in_gap = np.zeros(len(df), dtype=bool)
    recs = df["recording"].to_numpy()
    whs = df["whale"].to_numpy()
    ws = df["window"].to_numpy(dtype=np.int64)
    na = df["n_active"].to_numpy(dtype=np.int64)
    for i in range(len(df)):
        if na[i] != 1:
            continue
        w = int(ws[i])
        wh = whs[i]
        for other_wh, w_min, w_max in spans_by_rec.get(recs[i], ()):
            if other_wh != wh and w_min < w < w_max:
                in_gap[i] = True
                break
    return pd.Series(in_gap, index=df.index)


def run_analysis(repo_root: Path) -> dict:
    adeon = repo_root / "experiments" / "adeon"
    df17 = load_season(adeon / "season-windows.csv", "2017-2018")
    df19 = load_season(adeon / "heading-windows.csv", "2019-2020")
    df_all = pd.concat([df17, df19], ignore_index=True)

    def eval_block(df: pd.DataFrame) -> dict:
        return {
            "P1_v_sq": summarize_contrasts(track_contrasts(df, "v_sq")),
            "P2_abs_speed_low_err": summarize_contrasts(track_contrasts(df, "abs_speed", max_err=0.15)),
            "D1_error": summarize_contrasts(track_contrasts(df, "error")),
            "raw_abs_speed": summarize_contrasts(track_contrasts(df, "abs_speed")),
            "P3_depth": summarize_contrasts(track_contrasts(df, "depth")),
            "P1_sep15": summarize_contrasts(track_contrasts(df, "v_sq", min_sep_company=MIN_SEP_RAD)),
            "P2_sep15": summarize_contrasts(track_contrasts(df, "abs_speed", max_err=0.15, min_sep_company=MIN_SEP_RAD)),
            "P4_transitions": transition_steps(df),
        }

    r17 = eval_block(df17)
    r19 = eval_block(df19)
    rall = eval_block(df_all)

    # Dominant station-day deletion (largest track count per season) & leave-one-station-day-out range
    tc_all_p1 = track_contrasts(df_all, "v_sq")
    tc_all_p2 = track_contrasts(df_all, "abs_speed", max_err=0.15)
    lodo = {
        "P1_v_sq": leave_one_day_out_range(tc_all_p1),
        "P2_abs_speed_low_err": leave_one_day_out_range(tc_all_p2),
    }
    dom_days = []
    for s in ("2017-2018", "2019-2020"):
        cnts = tc_all_p1[tc_all_p1["season"] == s]["station_day"].value_counts()
        if len(cnts) > 0:
            dom_days.append(str(cnts.index[0]))
    no_dom = {
        "dropped_days": dom_days,
        "P1_v_sq": summarize_contrasts(tc_all_p1[~tc_all_p1["station_day"].isin(dom_days)]),
        "P2_abs_speed_low_err": summarize_contrasts(tc_all_p2[~tc_all_p2["station_day"].isin(dom_days)]),
    }

    # Post hoc check: solo windows inside a gap of another whale's track
    df_all["solo_in_other_gap"] = flag_solo_in_other_gap(df_all)
    elig_keys = set(zip(tc_all_p1["season"], tc_all_p1["station_day"], tc_all_p1["recording"], tc_all_p1["whale"]))
    elig_mask = [
        (s, sd, r, w) in elig_keys
        for s, sd, r, w in zip(df_all["season"], df_all["station_day"], df_all["recording"], df_all["whale"])
    ]
    elig_solo = df_all[pd.Series(elig_mask, index=df_all.index) & (df_all["n_active"] == 1)]
    df_true_absence = df_all[~df_all["solo_in_other_gap"]]
    df_gap_only = df_all[(df_all["n_active"] >= 2) | df_all["solo_in_other_gap"]]
    posthoc_true_absence = {
        "eligible_solo_windows_total": int(len(elig_solo)),
        "eligible_solo_windows_in_other_gap": int(elig_solo["solo_in_other_gap"].sum()),
        "true_absence_only": {
            "P1_v_sq": summarize_contrasts(track_contrasts(df_true_absence, "v_sq")),
            "P2_abs_speed_low_err": summarize_contrasts(track_contrasts(df_true_absence, "abs_speed", max_err=0.15)),
        },
        "gap_solo_only": {
            "P1_v_sq": summarize_contrasts(track_contrasts(df_gap_only, "v_sq")),
            "P2_abs_speed_low_err": summarize_contrasts(track_contrasts(df_gap_only, "abs_speed", max_err=0.15)),
        },
    }

    # Evaluate frozen verdict criteria
    def passes(key: str, sep_key: str) -> bool:
        p_all = rall[key]
        s17, s19 = r17[key]["mean"], r19[key]["mean"]
        same_sign = (s17 * s19) > 0
        sep_ok = (rall[sep_key]["mean"] * p_all["mean"]) > 0 and rall[sep_key]["p_two"] <= 0.05
        nodom_ok = (no_dom[key]["mean"] * p_all["mean"]) > 0
        return p_all["p_two"] <= 0.025 and same_sign and sep_ok and nodom_ok

    if passes("P1_v_sq", "P1_sep15") or passes("P2_abs_speed_low_err", "P2_sep15"):
        verdict = "SUPPORTED_EXPLORATORY"
    elif rall["P2_abs_speed_low_err"]["ci_lo"] >= -0.10 and rall["P2_abs_speed_low_err"]["ci_hi"] <= 0.10:
        verdict = "NOT_SUPPORTED_BOUNDED_NULL"
    else:
        verdict = "INCONCLUSIVE"

    return {
        "verdict": verdict,
        "pooled": rall,
        "season_2017_2018": r17,
        "season_2019_2020": r19,
        "leave_one_day_out_range": lodo,
        "without_dominant_days": no_dom,
        "posthoc_true_absence_solo": posthoc_true_absence,
    }


def self_test() -> None:
    rng = np.random.default_rng(123)
    # Planted +0.20 m/s speedup in company across 30 days
    vals = rng.normal(loc=0.20, scale=0.10, size=30)
    p = sign_flip_two_sided_p(vals)
    assert p < 0.001, f"Expected p < 0.001, got {p}"
    # Circular diff test
    assert abs(circ_diff(np.array([0.05]), 2 * math.pi - 0.05)[0] - 0.10) < 1e-12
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
        for key in ("P1_v_sq", "P2_abs_speed_low_err", "D1_error", "raw_abs_speed", "P3_depth", "P1_sep15", "P2_sep15"):
            v = b[key]
            print(
                f"  {key:22s}: n={v['n_tracks']:3d} ({v['n_days']:2d}d, pos={v['pos_days']:2d}) "
                f"solo={v['solo_mean']:+.4f} comp={v['comp_mean']:+.4f} diff={v['mean']:+.4f} "
                f"(95% CI [{v['ci_lo']:+.4f}, {v['ci_hi']:+.4f}], p={v['p_two']:.4f})"
            )
        tr = b["P4_transitions"]
        print(
            f"  P4 transitions (dv_sq): solo->comp={tr['solo_to_company']['mean']:+.4f} (n={tr['solo_to_company']['n']}, p={tr['solo_to_company']['p_two']:.4f}) | "
            f"comp->solo={tr['company_to_solo']['mean']:+.4f} (n={tr['company_to_solo']['n']}, p={tr['company_to_solo']['p_two']:.4f}) | "
            f"solo->solo={tr['solo_to_solo']['mean']:+.4f} (n={tr['solo_to_solo']['n']})"
        )
    lodo = res["leave_one_day_out_range"]
    print(
        f"\nLeave-one-station-day-out range (sorted (season, station_day)): "
        f"P1=[{lodo['P1_v_sq']['min']:+.4f}, {lodo['P1_v_sq']['max']:+.4f}] ({lodo['P1_v_sq']['n_days']}d) | "
        f"P2=[{lodo['P2_abs_speed_low_err']['min']:+.4f}, {lodo['P2_abs_speed_low_err']['max']:+.4f}] ({lodo['P2_abs_speed_low_err']['n_days']}d)"
    )
    nd = res["without_dominant_days"]
    print(f"Without dominant days {nd['dropped_days']}: P1={nd['P1_v_sq']['mean']:+.4f} (p={nd['P1_v_sq']['p_two']:.4f}) | P2={nd['P2_abs_speed_low_err']['mean']:+.4f} (p={nd['P2_abs_speed_low_err']['p_two']:.4f})")
    ta = res["posthoc_true_absence_solo"]
    print(
        f"\n[POST HOC] Solo windows in another whale's track gap: "
        f"{ta['eligible_solo_windows_in_other_gap']}/{ta['eligible_solo_windows_total']} "
        f"({100.0 * ta['eligible_solo_windows_in_other_gap'] / ta['eligible_solo_windows_total']:.1f}%)"
    )
    for label in ("true_absence_only", "gap_solo_only"):
        blk = ta[label]
        p1, p2 = blk["P1_v_sq"], blk["P2_abs_speed_low_err"]
        print(
            f"  {label:18s}: P1={p1['mean']:+.4f} (n={p1['n_tracks']}/{p1['n_days']}d, p={p1['p_two']:.4f}) | "
            f"P2={p2['mean']:+.4f} [{p2['ci_lo']:+.4f}, {p2['ci_hi']:+.4f}] (n={p2['n_tracks']}/{p2['n_days']}d, p={p2['p_two']:.4f})"
        )


if __name__ == "__main__":
    main()
