"""Primary scorer for T-2415: Does another whale's coda pause or slow active echolocation?

Implements experiments/coda-echolocation-pause/plan.md verbatim.
Run from repo root:
  python3 -I experiments/coda-echolocation-pause/score.py --self-test
  python3 -I experiments/coda-echolocation-pause/score.py --data-dir "$D"
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXPECTED_SHA256 = {
    "S19A.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}

EXCLUDED_TAGS = {"sw115b", "sw134a", "sw133b"}

# Verified T-429 / next_click.py inter-tag clock offsets (add offset to second tag to align with first)
# Note: after subtracting 11.23 s from sw091a for sss > 6432, sw091a and sw091b align at 2000.20 s.
PAIR_OFFSETS = [
    ("sw061b", "sw061c", 3833.84),
    ("sw078a", "sw078c", 2466.84),
    ("sw078b", "sw078c", 1242.62),
    ("sw078c", "sw078d", 586.55),
    ("sw090a", "sw090b", 1449.72),
    ("sw091a", "sw091b", 2000.20),
]

BOOTSTRAP_N = 10000
BOOTSTRAP_SEED = 20261224


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> dict[str, Path]:
    paths: dict[str, Path] = {}
    for fname, expected in EXPECTED_SHA256.items():
        p = data_dir / fname
        if not p.exists():
            raise FileNotFoundError(f"Missing required input: {p}")
        got = sha256_file(p)
        if got != expected:
            raise ValueError(f"SHA-256 mismatch for {fname}: got {got}, expected {expected}")
        paths[fname] = p
    return paths


def normalize_date(raw: str) -> str:
    s = str(raw).strip()
    if "/" in s:
        d, m, y = s.split("/")
        return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
    if "-" in s:
        parts = s.split("-")
        if len(parts[0]) == 4:
            return f"{int(parts[0]):04d}-{int(parts[1]):02d}-{int(parts[2]):02d}"
        d, m, y = parts
        return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
    return s


def load_clicks(clall_path: Path, keep_shorts: set[str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    raw: dict[str, list[tuple[float, float]]] = {}
    with clall_path.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tname = parts[2].strip('"')
            if not tname.startswith(("sw14_", "sw15_", "sw16_")):
                continue
            short = "sw" + tname.split("_")[1]
            if short not in keep_shorts:
                continue
            sss = float(parts[1])
            if short == "sw091a" and sss > 6432.0:
                sss -= 11.23
            z = float(parts[3]) if parts[3] != "NA" else math.nan
            raw.setdefault(short, []).append((sss, z))
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for tag, rows in raw.items():
        rows.sort(key=lambda r: r[0])
        arr = np.asarray(rows, dtype=np.float64)
        out[tag] = (arr[:, 0], arr[:, 1])
    return out


def eval_window(
    ts: np.ndarray,
    zs: np.ndarray,
    t0: float,
    pre_sec: float = 10.0,
    post_sec: float = 10.0,
    min_pre_clicks: int = 4,
) -> dict | None:
    i1 = int(np.searchsorted(ts, t0, side="right"))
    i0 = int(np.searchsorted(ts, t0 - pre_sec, side="left"))
    w_pre = ts[i0:i1]
    z_pre = zs[i0:i1]
    if len(w_pre) < min_pre_clicks:
        return None
    icis_pre = np.diff(w_pre)
    if not (np.all((icis_pre >= 0.25) & (icis_pre <= 2.50)) and (t0 - w_pre[-1]) <= 2.0):
        return None
    pre_ici = float(np.median(icis_pre))
    z0 = float(z_pre[-1])
    dz0 = float((z_pre[-1] - z_pre[0]) / (w_pre[-1] - w_pre[0])) if w_pre[-1] > w_pre[0] else math.nan

    i2 = int(np.searchsorted(ts, t0 + post_sec, side="right"))
    w_post = ts[i1:i2]
    seq = np.concatenate(([w_pre[-1]], w_post, [t0 + post_sec]))
    max_gap = float(np.max(np.diff(seq)))
    thresh = max(2.5, 3.0 * pre_ici)
    pause = 1 if max_gap > thresh else 0

    icis_post = np.diff(np.concatenate(([w_pre[-1]], w_post)))
    valid = icis_post[(icis_post >= 0.20) & (icis_post <= 3.00)]
    pace_shift = float(math.log(float(np.median(valid)) / pre_ici)) if len(valid) >= 2 else math.nan

    return {
        "t0": t0,
        "n_pre": int(len(w_pre)),
        "pre_ici": pre_ici,
        "z0": z0,
        "dz0": dz0,
        "n_post": int(len(w_post)),
        "max_gap": max_gap,
        "pause": pause,
        "pace_shift": pace_shift,
    }


def build_controls(
    ts: np.ndarray,
    zs: np.ndarray,
    all_coda_ts: np.ndarray,
    pre_sec: float = 10.0,
    post_sec: float = 10.0,
    min_pre_clicks: int = 4,
) -> pd.DataFrame:
    t_min = float(ts[0]) + 15.0
    t_max = float(ts[-1]) - 15.0
    rows = []
    if t_max <= t_min:
        return pd.DataFrame(columns=["t0", "pre_ici", "z0", "dz0", "pause", "pace_shift"])
    grid = np.arange(t_min, t_max + 1e-9, 10.0)
    for tc in grid:
        if len(all_coda_ts) > 0:
            idx = int(np.searchsorted(all_coda_ts, tc))
            d_left = abs(tc - all_coda_ts[idx - 1]) if idx > 0 else math.inf
            d_right = abs(all_coda_ts[idx] - tc) if idx < len(all_coda_ts) else math.inf
            if min(d_left, d_right) < 60.0:
                continue
        res = eval_window(ts, zs, float(tc), pre_sec=pre_sec, post_sec=post_sec, min_pre_clicks=min_pre_clicks)
        if res is not None:
            rows.append(res)
    return pd.DataFrame(rows)


def match_controls(ev: dict, ctrl: pd.DataFrame) -> tuple[int, int, float, float]:
    if len(ctrl) == 0:
        return 0, 0, math.nan, math.nan
    dz = np.abs(ctrl["z0"].to_numpy() - ev["z0"])
    ddz = np.abs(ctrl["dz0"].to_numpy() - ev["dz0"])
    dici = np.abs(np.log(ctrl["pre_ici"].to_numpy() / ev["pre_ici"]))

    m1 = (dz <= 50.0) & (ddz <= 0.40) & (dici <= 0.25)
    if int(m1.sum()) >= 5:
        sub, tier = ctrl[m1], 1
    else:
        m2 = (dz <= 100.0) & (ddz <= 0.80) & (dici <= 0.40)
        if int(m2.sum()) >= 5:
            sub, tier = ctrl[m2], 2
        else:
            m3 = dici <= 0.40
            if int(m3.sum()) >= 5:
                sub, tier = ctrl[m3], 3
            else:
                sub, tier = ctrl, 4

    c_pause = float(sub["pause"].mean())
    finite_pace = sub["pace_shift"].dropna()
    c_pace = float(finite_pace.mean()) if len(finite_pace) > 0 else math.nan
    return int(len(sub)), tier, c_pause, c_pace


def exact_sign_flip_p(date_vals: np.ndarray) -> float:
    n = len(date_vals)
    if n == 0:
        return math.nan
    obs = float(np.mean(date_vals))
    ge = 0
    total = 1 << n
    for signs in itertools.product((-1.0, 1.0), repeat=n):
        m = float(np.dot(date_vals, signs) / n)
        if m >= obs - 1e-12:
            ge += 1
    return ge / total


def bootstrap_ci(date_vals: np.ndarray, n_boot: int = BOOTSTRAP_N, seed: int = BOOTSTRAP_SEED) -> tuple[float, float]:
    n = len(date_vals)
    if n == 0:
        return math.nan, math.nan
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = date_vals[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def summarize_excess(df: pd.DataFrame, col: str) -> dict:
    valid = df.dropna(subset=[col])
    if len(valid) == 0:
        return {"n_events": 0, "n_dates": 0, "n_bouts": 0, "date_mean": math.nan, "p_exact": math.nan, "ci_lo": math.nan, "ci_hi": math.nan, "bout_mean": math.nan, "pooled_mean": math.nan, "by_date": {}}
    by_date = valid.groupby("date")[col].mean()
    dvals = by_date.to_numpy(dtype=np.float64)
    by_bout = valid.groupby(["tag", "bout_id"])[col].mean()
    lo, hi = bootstrap_ci(dvals)
    return {
        "n_events": int(len(valid)),
        "n_dates": int(len(by_date)),
        "n_bouts": int(len(by_bout)),
        "date_mean": float(dvals.mean()),
        "p_exact": float(exact_sign_flip_p(dvals)),
        "ci_lo": lo,
        "ci_hi": hi,
        "bout_mean": float(by_bout.mean()),
        "pooled_mean": float(valid[col].mean()),
        "by_date": {str(k): float(v) for k, v in by_date.items()},
    }


def check_shared_click(tag: str, t0: float, clicks_all: dict[str, tuple[np.ndarray, np.ndarray]]) -> bool:
    ts, _ = clicks_all[tag]
    i1 = int(np.searchsorted(ts, t0, side="right"))
    i0 = int(np.searchsorted(ts, t0 - 10.0, side="left"))
    w_pre = ts[i0:i1]
    if len(w_pre) == 0:
        return False
    for a, b, off in PAIR_OFFSETS:
        if tag == a and b in clicks_all:
            other_ts = clicks_all[b][0] + off
        elif tag == b and a in clicks_all:
            other_ts = clicks_all[a][0] - off
        else:
            continue
        if len(other_ts) == 0:
            continue
        idx = np.searchsorted(other_ts, w_pre)
        d_left = np.where(idx > 0, np.abs(w_pre - other_ts[np.maximum(idx - 1, 0)]), math.inf)
        d_right = np.where(idx < len(other_ts), np.abs(other_ts[np.minimum(idx, len(other_ts) - 1)] - w_pre), math.inf)
        hits = np.minimum(d_left, d_right) <= 0.15
        if float(hits.mean()) >= 0.50:
            return True
    return False


def run_analysis(data_dir: Path) -> dict:
    paths = verify_inputs(data_dir)
    s19 = pd.read_csv(paths["S19A.csv"], low_memory=False)
    dom = pd.read_csv(paths["DominicaCodas.csv"], low_memory=False)
    coda_date = {k: normalize_date(v) for k, v in zip(dom["codaNUM2018"], dom["Date"])}

    tag_dates: dict[str, str] = {}
    for tag, grp in s19.groupby("Tag"):
        ds = [coda_date[c] for c in grp["codaNUM2018"].dropna() if c in coda_date]
        if ds:
            tag_dates[str(tag)] = pd.Series(ds).mode().iloc[0]

    s19_tags = set(s19["Tag"].dropna().astype(str).unique()) - EXCLUDED_TAGS
    # Also load partner tags (061c, 078a, 078b, 078d, 090a, 106a) for shared-click screen
    partner_tags = {a for a, _, _ in PAIR_OFFSETS} | {b for _, b, _ in PAIR_OFFSETS}
    clicks_all = load_clicks(paths["clall.txt"], s19_tags | partner_tags)

    def score_config(pre_sec: float, post_sec: float, min_pre: int, shift_t0: float = 0.0) -> pd.DataFrame:
        events = []
        for tag in sorted(s19_tags):
            if tag not in clicks_all:
                continue
            ts, zs = clicks_all[tag]
            sub_all = s19[s19["Tag"] == tag]
            all_coda_ts = np.sort(sub_all["TsTo"].dropna().to_numpy(dtype=np.float64))
            f1_ts = np.sort(sub_all[sub_all["Focal"] == 1]["TsTo"].dropna().to_numpy(dtype=np.float64))
            f0 = sub_all[sub_all["Focal"] == 0].sort_values("TsTo")

            tag_events = []
            last_b = -1e9
            bout_id = 0
            for _, r in f0.iterrows():
                t0_orig = r["TsTo"]
                if pd.isna(t0_orig):
                    continue
                t0 = float(t0_orig) + shift_t0
                res = eval_window(ts, zs, t0, pre_sec=pre_sec, post_sec=post_sec, min_pre_clicks=min_pre)
                if res is None:
                    continue
                if float(t0_orig) - last_b >= 60.0:
                    bout_id += 1
                last_b = float(t0_orig)
                has_f1 = bool(np.any((f1_ts >= float(t0_orig) - 10.0) & (f1_ts <= float(t0_orig))))
                shared = check_shared_click(tag, float(t0_orig), clicks_all)
                res.update({
                    "tag": tag,
                    "date": tag_dates.get(tag, "?"),
                    "bout_id": bout_id,
                    "t0_orig": float(t0_orig),
                    "has_f1_pre": int(has_f1),
                    "shared_click": int(shared),
                })
                tag_events.append(res)

            if not tag_events:
                continue
            ctrl = build_controls(ts, zs, all_coda_ts, pre_sec=pre_sec, post_sec=post_sec, min_pre_clicks=min_pre)
            for ev in tag_events:
                n_ctrl, tier, c_pause, c_pace = match_controls(ev, ctrl)
                ev["n_ctrl"] = n_ctrl
                ev["tier"] = tier
                ev["ctrl_pause"] = c_pause
                ev["ctrl_pace"] = c_pace
                ev["ex_pause"] = ev["pause"] - c_pause if not math.isnan(c_pause) else math.nan
                ev["ex_pace"] = ev["pace_shift"] - c_pace if (not math.isnan(ev["pace_shift"]) and not math.isnan(c_pace)) else math.nan
                events.append(ev)
        return pd.DataFrame(events)

    df_main = score_config(pre_sec=10.0, post_sec=10.0, min_pre=4, shift_t0=0.0)
    df_short = score_config(pre_sec=10.0, post_sec=5.0, min_pre=4, shift_t0=0.0)
    df_placebo = score_config(pre_sec=5.0, post_sec=5.0, min_pre=3, shift_t0=-5.0)

    out = {
        "primary_10s": {
            "pause": summarize_excess(df_main, "ex_pause"),
            "pace": summarize_excess(df_main, "ex_pace"),
            "raw_pause_rate": float(df_main["pause"].mean()),
            "ctrl_pause_rate": float(df_main["ctrl_pause"].mean()),
            "raw_pace_mean": float(df_main["pace_shift"].mean()),
            "ctrl_pace_mean": float(df_main["ctrl_pace"].mean()),
            "tier_counts": {int(k): int(v) for k, v in df_main["tier"].value_counts().sort_index().items()},
            "shared_click_count": int(df_main["shared_click"].sum()),
            "has_f1_pre_count": int(df_main["has_f1_pre"].sum()),
        },
        "short_5s": {
            "pause": summarize_excess(df_short, "ex_pause"),
            "pace": summarize_excess(df_short, "ex_pace"),
        },
        "pre_cue_placebo_5s": {
            "pause": summarize_excess(df_placebo, "ex_pause"),
            "pace": summarize_excess(df_placebo, "ex_pace"),
        },
        "no_f1_pre": {
            "pause": summarize_excess(df_main[df_main["has_f1_pre"] == 0], "ex_pause"),
            "pace": summarize_excess(df_main[df_main["has_f1_pre"] == 0], "ex_pace"),
        },
        "no_shared_clicks": {
            "pause": summarize_excess(df_main[df_main["shared_click"] == 0], "ex_pause"),
            "pace": summarize_excess(df_main[df_main["shared_click"] == 0], "ex_pace"),
        },
        "without_sw091a": {
            "pause": summarize_excess(df_main[df_main["tag"] != "sw091a"], "ex_pause"),
            "pace": summarize_excess(df_main[df_main["tag"] != "sw091a"], "ex_pace"),
        },
        "posthoc_dedup_no_090b_caller_31": {
            "pause": summarize_excess(
                df_main[(df_main["tag"] != "sw091a") & ~((df_main["tag"] == "sw090b") & (df_main["t0_orig"] >= 28480.0) & (df_main["t0_orig"] <= 28500.0))],
                "ex_pause",
            ),
            "pace": summarize_excess(
                df_main[(df_main["tag"] != "sw091a") & ~((df_main["tag"] == "sw090b") & (df_main["t0_orig"] >= 28480.0) & (df_main["t0_orig"] <= 28500.0))],
                "ex_pace",
            ),
        },
        "posthoc_tiers_1_2_all": {
            "pause": summarize_excess(df_main[df_main["tier"].isin([1, 2])], "ex_pause"),
            "pace": summarize_excess(df_main[df_main["tier"].isin([1, 2])], "ex_pace"),
        },
        "posthoc_tiers_1_2_dedup": {
            "pause": summarize_excess(df_main[(df_main["tag"] != "sw091a") & df_main["tier"].isin([1, 2])], "ex_pause"),
            "pace": summarize_excess(df_main[(df_main["tag"] != "sw091a") & df_main["tier"].isin([1, 2])], "ex_pace"),
        },
        "leave_one_date_out": {},
        "events": df_main.to_dict(orient="records"),
    }

    for d in sorted(df_main["date"].unique()):
        sub = df_main[df_main["date"] != d]
        out["leave_one_date_out"][d] = {
            "pause_date_mean": summarize_excess(sub, "ex_pause")["date_mean"],
            "pause_p": summarize_excess(sub, "ex_pause")["p_exact"],
            "pace_date_mean": summarize_excess(sub, "ex_pace")["date_mean"],
            "pace_p": summarize_excess(sub, "ex_pace")["p_exact"],
        }

    # Evaluate frozen verdict criteria
    p1 = out["primary_10s"]["pause"]
    p2 = out["primary_10s"]["pace"]
    plac1 = out["pre_cue_placebo_5s"]["pause"]
    plac2 = out["pre_cue_placebo_5s"]["pace"]
    lodo_dom = out["leave_one_date_out"].get("2015-04-01", {})
    nf1_1 = out["no_f1_pre"]["pause"]
    nf1_2 = out["no_f1_pre"]["pace"]
    nsc_1 = out["no_shared_clicks"]["pause"]
    nsc_2 = out["no_shared_clicks"]["pace"]

    p1_pass = (
        p1["date_mean"] >= 0.10
        and p1["p_exact"] <= 0.025
        and lodo_dom.get("pause_date_mean", -1) > 0
        and p1["date_mean"] > plac1["date_mean"]
        and nf1_1["date_mean"] > 0
        and nsc_1["date_mean"] > 0
    )
    p2_pass = (
        p2["date_mean"] >= 0.05
        and p2["p_exact"] <= 0.025
        and lodo_dom.get("pace_date_mean", -1) > 0
        and p2["date_mean"] > plac2["date_mean"]
        and nf1_2["date_mean"] > 0
        and nsc_2["date_mean"] > 0
    )
    if p1_pass or p2_pass:
        verdict = "SUPPORTED_EXPLORATORY"
    elif (p1["n_dates"] >= 5 and p2["n_dates"] >= 5) and (
        (p1["ci_hi"] < 0.25 and p2["ci_hi"] < 0.12) or (p1["date_mean"] <= 0 and p2["date_mean"] <= 0)
    ):
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"
    out["verdict"] = verdict
    return out


def self_test() -> None:
    # Synthetic steady 0.8 s click train with a planted 4.0 s pause at t0 = 500.0
    ts = np.arange(0.0, 1000.0, 0.8)
    ts = ts[(ts <= 500.0) | (ts >= 504.0)]
    zs = 100.0 + 0.5 * ts
    res = eval_window(ts, zs, 500.0)
    assert res is not None and res["pause"] == 1, f"Expected pause=1, got {res}"

    # Synthetic 25% slowdown after t0 = 500.0 (0.8 s -> 1.0 s)
    ts_pre = np.arange(0.0, 500.01, 0.8)
    ts_post = np.arange(501.0, 600.0, 1.0)
    ts2 = np.concatenate([ts_pre, ts_post])
    zs2 = 100.0 + 0.5 * ts2
    res2 = eval_window(ts2, zs2, 500.0)
    assert res2 is not None and res2["pause"] == 0, f"Expected pause=0, got {res2}"
    assert abs(res2["pace_shift"] - math.log(1.0 / 0.8)) < 1e-6, f"Unexpected pace_shift: {res2}"

    # Exact sign-flip test check: all 7 positive -> p = 1/128
    p = exact_sign_flip_p(np.ones(7))
    assert abs(p - 1.0 / 128.0) < 1e-12, f"Expected 1/128, got {p}"
    print("SELF_TEST PASS")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.data_dir:
        ap.error("--data-dir is required unless --self-test is passed")
    res = run_analysis(args.data_dir)
    if args.json_out:
        args.json_out.write_text(json.dumps(res, indent=2), encoding="utf-8")

    p1 = res["primary_10s"]["pause"]
    p2 = res["primary_10s"]["pace"]
    print(f"VERDICT: {res['verdict']}")
    print(
        f"P1 Pause (10s): n={p1['n_events']} ({p1['n_dates']} dates, {p1['n_bouts']} bouts) "
        f"raw={res['primary_10s']['raw_pause_rate']:.4f} ctrl={res['primary_10s']['ctrl_pause_rate']:.4f} "
        f"date_excess={p1['date_mean']:+.4f} (95% CI [{p1['ci_lo']:+.4f}, {p1['ci_hi']:+.4f}], exact_p={p1['p_exact']:.5f}) "
        f"bout={p1['bout_mean']:+.4f} pooled={p1['pooled_mean']:+.4f}"
    )
    print(
        f"P2 Pace  (10s): n={p2['n_events']} ({p2['n_dates']} dates, {p2['n_bouts']} bouts) "
        f"raw={res['primary_10s']['raw_pace_mean']:+.4f} ctrl={res['primary_10s']['ctrl_pace_mean']:+.4f} "
        f"date_excess={p2['date_mean']:+.4f} (95% CI [{p2['ci_lo']:+.4f}, {p2['ci_hi']:+.4f}], exact_p={p2['p_exact']:.5f}) "
        f"bout={p2['bout_mean']:+.4f} pooled={p2['pooled_mean']:+.4f}"
    )
    print(f"Tiers: {res['primary_10s']['tier_counts']}, has_f1_pre={res['primary_10s']['has_f1_pre_count']}, shared_click={res['primary_10s']['shared_click_count']}")
    for name in ("short_5s", "pre_cue_placebo_5s", "no_f1_pre", "no_shared_clicks", "without_sw091a", "posthoc_dedup_no_090b_caller_31", "posthoc_tiers_1_2_all", "posthoc_tiers_1_2_dedup"):
        s1, s2 = res[name]["pause"], res[name]["pace"]
        print(
            f"  {name:20s}: P1={s1['date_mean']:+.4f} (p={s1['p_exact']:.4f}, n={s1['n_events']}/{s1['n_dates']}d) | "
            f"P2={s2['date_mean']:+.4f} (p={s2['p_exact']:.4f}, n={s2['n_events']}/{s2['n_dates']}d)"
        )
    print("By date (P1 pause excess | P2 pace excess):")
    for d in sorted(p1["by_date"]):
        v1 = p1["by_date"].get(d, math.nan)
        v2 = p2["by_date"].get(d, math.nan)
        cnt = sum(1 for e in res["events"] if e["date"] == d)
        print(f"  {d} (n={cnt:2d}): P1={v1:+.4f} | P2={v2:+.4f}")


if __name__ == "__main__":
    main()
