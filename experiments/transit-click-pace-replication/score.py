#!/usr/bin/env python3
"""Primary scorer for T-2465: Out-of-sample replication of T-2463 transit-column faster clicking on ascent.

Tests two zero-overlap archives:
1. S299R (Norway 2016-2017, 13 unseen BP baseline tags excluding sw16_131a, sw16_134a)
2. S744A (Azores 2017 sw17_196a, CC0, 27 dives with CLreg and CLreg_depth)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

EXPECTED_SHA256 = {
    "S299R": "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d",
    "S744A": "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004",
}
OVERLAP_S429C = {"sw16_131a", "sw16_134a"}
SEED = 20261224
N_PERM = 10000
N_BOOT = 10000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> tuple[Path, Path]:
    p_299 = data_dir / "s299r_supplement.csv"
    if not p_299.exists():
        alt = data_dir / "Supplement_data.csv"
        if alt.exists():
            p_299 = alt
    p_744 = data_dir / "sw17_196a_data.mat"
    for k, p in [("S299R", p_299), ("S744A", p_744)]:
        if not p.exists():
            raise FileNotFoundError(f"Missing {k}: {p}")
        got = sha256_file(p)
        if got != EXPECTED_SHA256[k]:
            raise ValueError(f"SHA-256 mismatch for {k}: got {got}, expected {EXPECTED_SHA256[k]}")
    return p_299, p_744


def sign_flip_p(vals: np.ndarray, seed: int = SEED, n_perm: int = N_PERM) -> float:
    n = len(vals)
    if n == 0:
        return float("nan")
    obs = abs(float(np.mean(vals)))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_perm, n))
    means = np.abs(signs @ vals / n)
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_perm + 1))


def boot_ci(vals: np.ndarray, seed: int = SEED, n_boot: int = N_BOOT) -> tuple[float, float]:
    n = len(vals)
    if n == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return (float(lo), float(hi))


def summarize_units(unit_vals: list[float], n_dives: int, n_bands: int) -> dict:
    if not unit_vals:
        return {"n_units": 0, "n_dives": 0, "n_bands": 0, "mean_delta": None, "pct_shift": None, "ci_lo": None, "ci_hi": None, "p_signflip": None}
    arr = np.array(unit_vals, dtype=float)
    lo, hi = boot_ci(arr)
    m = float(np.mean(arr))
    return {
        "n_units": int(len(arr)),
        "n_dives": int(n_dives),
        "n_bands": int(n_bands),
        "mean_delta": m,
        "pct_shift": float((np.exp(m) - 1.0) * 100.0),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_signflip": sign_flip_p(arr),
        "n_pos": int(np.sum(arr > 0)),
        "n_neg": int(np.sum(arr < 0)),
    }


def score_s299r_tags(df: pd.DataFrame) -> dict:
    by_tag_dives: dict[str, list[list[dict]]] = {}
    for ind, g in df.groupby("ind", sort=True):
        g = g.sort_values("sfromtot", kind="mergesort")
        s = g["sfromtot"].to_numpy(dtype=float)
        zm = g["zm"].to_numpy(dtype=float)
        vz = g["vspeed_mean"].to_numpy(dtype=float)
        li = g["ln_ici"].to_numpy(dtype=float)
        splits = np.where(np.diff(s) >= 480.0)[0] + 1
        bounds = np.concatenate(([0], splits, [len(s)]))
        dives = []
        for a, b in zip(bounds[:-1], bounds[1:]):
            zmax = float(np.max(zm[a:b]))
            if zmax < 250.0:
                continue
            d_i: dict[int, list[float]] = defaultdict(list)
            d_v: dict[int, list[float]] = defaultdict(list)
            a_i: dict[int, list[float]] = defaultdict(list)
            a_v: dict[int, list[float]] = defaultdict(list)
            for k in range(a, b):
                bd = int(zm[k] // 50) * 50
                if bd < 150:
                    continue
                if vz[k] > 0.30:
                    d_i[bd].append(float(li[k]))
                    d_v[bd].append(abs(float(vz[k])))
                elif vz[k] < -0.30:
                    a_i[bd].append(float(li[k]))
                    a_v[bd].append(abs(float(vz[k])))
            bands = []
            for bd in sorted(d_i.keys()):
                if len(d_i[bd]) >= 1 and len(a_i[bd]) >= 1:
                    delta = float(np.median(a_i[bd]) - np.median(d_i[bd]))
                    dvz = float(np.median(a_v[bd]) - np.median(d_v[bd]))
                    bands.append(
                        {
                            "delta": delta,
                            "transit": (bd + 50) <= 0.75 * zmax,
                            "speed_ok": abs(dvz) <= 0.30,
                        }
                    )
            if bands:
                dives.append(bands)
        if dives:
            by_tag_dives[str(ind)] = dives

    def agg(pred):
        tag_map = {}
        nd, nb = 0, 0
        for tag, dives in sorted(by_tag_dives.items()):
            dmeans = []
            for bands in dives:
                kept = [b["delta"] for b in bands if pred(b)]
                if kept:
                    dmeans.append(float(np.mean(kept)))
                    nb += len(kept)
            if dmeans:
                tag_map[tag] = float(np.mean(dmeans))
                nd += len(dmeans)
        return tag_map, summarize_units(list(tag_map.values()), nd, nb)

    tr_map, tr_res = agg(lambda b: b["transit"])
    _, tr_spd_res = agg(lambda b: b["transit"] and b["speed_ok"])
    all_map, all_res = agg(lambda b: True)
    _, bot_res = agg(lambda b: not b["transit"])

    # Same-day cluster guard (strip trailing letter a/b)
    by_day: dict[str, list[float]] = defaultdict(list)
    for tag, val in tr_map.items():
        day_k = tag.rstrip("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
        by_day[day_k].append(val)
    day_vals = [float(np.mean(v)) for v in by_day.values()]

    return {
        "strict_transit": tr_res,
        "strict_transit_speed_matched": tr_spd_res,
        "strict_transit_day_clusters": summarize_units(day_vals, tr_res["n_dives"], tr_res["n_bands"]),
        "all_bands": all_res,
        "bottom_layer": bot_res,
        "per_tag_strict_transit": {k: round(v, 6) for k, v in sorted(tr_map.items())},
        "per_tag_all_bands": {k: round(v, 6) for k, v in sorted(all_map.items())},
    }


def score_s299r(path: Path) -> dict:
    raw = pd.read_csv(path, low_memory=False)
    for col in ["sfromtot", "depth_first", "depth_last", "vspeed_mean", "ClickN", "ICI_med"]:
        raw[col] = pd.to_numeric(raw[col], errors="coerce")
    raw = raw.dropna(subset=["sfromtot", "depth_first", "depth_last", "vspeed_mean", "ClickN", "ICI_med"])
    raw = raw[(raw["ExposureType"] == "BP") & (raw["ClickN"] >= 5) & (raw["ICI_med"] >= 0.20) & (raw["ICI_med"] <= 2.50)].copy()
    raw["zm"] = 0.5 * (raw["depth_first"] + raw["depth_last"])
    raw["ln_ici"] = np.log(raw["ICI_med"])

    # Filter label == 'RC' per plan ("regular search trains")
    df_unseen_all_labels = raw[~raw["ind"].isin(OVERLAP_S429C)].copy()
    df_unseen_rc = df_unseen_all_labels[df_unseen_all_labels["label"].astype(str).str.strip() == "RC"].copy()
    df_overlap_rc = raw[(raw["ind"].isin(OVERLAP_S429C)) & (raw["label"].astype(str).str.strip() == "RC")].copy()

    # Sign-convention audit on eligible unseen RC rows (and all-label rows)
    def sign_audit(sub: pd.DataFrame) -> dict:
        dz = sub["depth_last"].to_numpy(dtype=float) - sub["depth_first"].to_numpy(dtype=float)
        vz = sub["vspeed_mean"].to_numpy(dtype=float)
        same = (np.sign(dz) == np.sign(vz))
        fast = np.abs(vz) > 0.30
        return {
            "n_rows": int(len(sub)),
            "n_sign_match": int(np.sum(same)),
            "n_fast_gt_030": int(np.sum(fast)),
            "n_fast_disagree": int(np.sum(fast & (~same))),
        }

    res = score_s299r_tags(df_unseen_rc)
    res["n_buzz_rows_excluded"] = int(len(df_unseen_all_labels) - len(df_unseen_rc))
    res["sign_convention_check_rc"] = sign_audit(df_unseen_rc)
    res["sign_convention_check_all_labels"] = sign_audit(df_unseen_all_labels)
    res["sensitivity_unfiltered_labels_strict_transit"] = score_s299r_tags(df_unseen_all_labels)["strict_transit"]
    ov = score_s299r_tags(df_overlap_rc)
    res["posthoc_overlapping_s429c_tags"] = {
        "per_tag_all_bands": ov["per_tag_all_bands"],
        "per_tag_strict_transit": ov["per_tag_strict_transit"],
    }
    return res


def score_s744a(path: Path) -> dict:
    m = loadmat(path, squeeze_me=True, struct_as_record=False)
    w = m["whale"]
    dive_bands: list[list[dict]] = []
    for k in range(len(w)):
        td = np.asarray(w[k].CLreg, dtype=float)
        zd = np.asarray(w[k].CLreg_depth, dtype=float)
        if len(td) < 100 or float(np.max(zd)) < 250.0:
            continue
        zmax = float(np.max(zd))
        imax = int(np.argmax(zd))
        d_i: dict[int, list[float]] = defaultdict(list)
        d_v: dict[int, list[float]] = defaultdict(list)
        a_i: dict[int, list[float]] = defaultdict(list)
        a_v: dict[int, list[float]] = defaultdict(list)
        n = len(td)
        for i in range(1, n - 1):
            ici = float(td[i] - td[i - 1])
            if not (0.20 <= ici <= 2.50):
                continue
            j0 = max(0, i - 5)
            j1 = min(n - 1, i + 5)
            dt = float(td[j1] - td[j0])
            if dt < 1.0:
                continue
            vz = float((zd[j1] - zd[j0]) / dt)
            bd = int(zd[i] // 50) * 50
            if bd < 150:
                continue
            if i < imax and vz > 0.30:
                d_i[bd].append(float(np.log(ici)))
                d_v[bd].append(abs(vz))
            elif i > imax and vz < -0.30:
                a_i[bd].append(float(np.log(ici)))
                a_v[bd].append(abs(vz))
        bands = []
        for bd in sorted(d_i.keys()):
            if len(d_i[bd]) >= 10 and len(a_i[bd]) >= 10:
                delta = float(np.median(a_i[bd]) - np.median(d_i[bd]))
                dvz = float(np.median(a_v[bd]) - np.median(d_v[bd]))
                bands.append(
                    {
                        "delta": delta,
                        "transit": (bd + 50) <= 0.75 * zmax,
                        "speed_ok": abs(dvz) <= 0.30,
                    }
                )
        if bands:
            dive_bands.append(bands)

    def agg(pred):
        dmeans = []
        nb = 0
        for bands in dive_bands:
            kept = [b["delta"] for b in bands if pred(b)]
            if kept:
                dmeans.append(float(np.mean(kept)))
                nb += len(kept)
        return summarize_units(dmeans, len(dmeans), nb)

    return {
        "strict_transit": agg(lambda b: b["transit"]),
        "strict_transit_speed_matched": agg(lambda b: b["transit"] and b["speed_ok"]),
        "all_bands": agg(lambda b: True),
        "bottom_layer": agg(lambda b: not b["transit"]),
    }


def run_self_test() -> None:
    rng = np.random.default_rng(11)
    vals_neg = rng.normal(-0.10, 0.03, size=20)
    p = sign_flip_p(vals_neg)
    assert p < 0.001, f"Expected p < 0.001, got {p}"
    vals_zero = np.array([0.05, -0.05] * 10)
    p0 = sign_flip_p(vals_zero)
    assert p0 > 0.90, f"Expected p > 0.90, got {p0}"
    print(f"SELF-TEST PASS: sign_flip_p(neg)={p:.5f}, sign_flip_p(zero)={p0:.4f}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0
    if not args.data_dir:
        ap.error("--data-dir required")

    p_299, p_744 = verify_inputs(args.data_dir)
    results = {
        "S299R_unseen_norway_13tags": score_s299r(p_299),
        "S744A_unseen_azores_2017": score_s744a(p_744),
    }
    print(json.dumps(results, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
