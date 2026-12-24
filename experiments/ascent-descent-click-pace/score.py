#!/usr/bin/env python3
"""Primary scorer for T-2463: Depth-matched ascent vs. descent click pace across 7 ocean basins (S429C)."""

from __future__ import annotations

import argparse
import hashlib
import json
import shlex
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA256 = {
    "clall": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "tags": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
}

SEED = 20261224
N_PERM = 10000
N_BOOT = 10000
DIVE_GAP_S = 480.0
MIN_DIVE_CLICKS = 100
MIN_DIVE_ZMAX = 250.0
ICI_LO = 0.20
ICI_HI = 2.50
VZ_MIN = 0.30
BAND_M = 50
MIN_BAND_M = 150
MIN_BAND_CLICKS = 10


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> tuple[Path, Path]:
    p_cl = data_dir / "clall.txt"
    p_tg = data_dir / "ListOfTagsUsed.txt"
    for key, p in [("clall", p_cl), ("tags", p_tg)]:
        if not p.exists():
            raise FileNotFoundError(f"Missing {key}: {p}")
        got = sha256_file(p)
        if got != EXPECTED_SHA256[key]:
            raise ValueError(f"SHA-256 mismatch for {key}: got {got}, expected {EXPECTED_SHA256[key]}")
    return p_cl, p_tg


def load_tag_meta(path: Path) -> dict[str, dict]:
    meta = {}
    with path.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            parts = shlex.split(line)
            if len(parts) < 5:
                continue
            tag = parts[1]
            # Same-day cluster key: strip trailing letter(s) after digits if present (e.g. sw14_106a -> sw14_106)
            day_key = tag.rstrip("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
            meta[tag] = {
                "location": parts[2],
                "year": parts[3],
                "sex": parts[4],
                "day_key": f"{parts[2]}:{parts[3]}:{day_key}",
            }
    return meta


def score_tag_arrays(ts: np.ndarray, zs: np.ndarray) -> list[dict]:
    if len(ts) < MIN_DIVE_CLICKS:
        return []
    order = np.argsort(ts, kind="mergesort")
    ts = ts[order]
    zs = zs[order]
    keep = np.ones(len(ts), dtype=bool)
    keep[1:] = ts[1:] > ts[:-1]
    ts = ts[keep]
    zs = zs[keep]
    if len(ts) < MIN_DIVE_CLICKS:
        return []

    gaps = np.diff(ts)
    splits = np.where(gaps >= DIVE_GAP_S)[0] + 1
    bounds = np.concatenate(([0], splits, [len(ts)]))

    dive_records = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        n = int(b - a)
        if n < MIN_DIVE_CLICKS:
            continue
        td = ts[a:b]
        zd = zs[a:b]
        zmax = float(np.max(zd))
        if zmax < MIN_DIVE_ZMAX:
            continue
        imax = int(np.argmax(zd))

        desc_icis: dict[int, list[float]] = defaultdict(list)
        desc_vzs: dict[int, list[float]] = defaultdict(list)
        asc_icis: dict[int, list[float]] = defaultdict(list)
        asc_vzs: dict[int, list[float]] = defaultdict(list)

        for i in range(1, n - 1):
            ici = float(td[i] - td[i - 1])
            if not (ICI_LO <= ici <= ICI_HI):
                continue
            j0 = max(0, i - 5)
            j1 = min(n - 1, i + 5)
            dt = float(td[j1] - td[j0])
            if dt < 1.0:
                continue
            vz = float((zd[j1] - zd[j0]) / dt)
            band = int(zd[i] // BAND_M) * BAND_M
            if band < MIN_BAND_M:
                continue
            if i < imax and vz > VZ_MIN:
                desc_icis[band].append(float(np.log(ici)))
                desc_vzs[band].append(abs(vz))
            elif i > imax and vz < -VZ_MIN:
                asc_icis[band].append(float(np.log(ici)))
                asc_vzs[band].append(abs(vz))

        band_rows = []
        for bd in sorted(desc_icis.keys()):
            if len(desc_icis[bd]) >= MIN_BAND_CLICKS and len(asc_icis[bd]) >= MIN_BAND_CLICKS:
                d_val = float(np.median(asc_icis[bd]) - np.median(desc_icis[bd]))
                dvz = float(np.median(asc_vzs[bd]) - np.median(desc_vzs[bd]))
                band_rows.append(
                    {
                        "band": bd,
                        "delta": d_val,
                        "dvz": dvz,
                        "is_transit": (bd + BAND_M) <= 0.75 * zmax,
                        "is_speed_matched": abs(dvz) <= 0.30,
                    }
                )
        if band_rows:
            dive_records.append({"zmax": zmax, "bands": band_rows})
    return dive_records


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


def summarize_tag_deltas(tag_deltas: dict[str, tuple[float, int, int]]) -> dict:
    if not tag_deltas:
        return {"n_tags": 0, "n_dives": 0, "n_bands": 0, "mean_delta": None, "ci_lo": None, "ci_hi": None, "p_signflip": None}
    vals = np.array([v[0] for v in tag_deltas.values()], dtype=float)
    lo, hi = boot_ci(vals)
    return {
        "n_tags": int(len(vals)),
        "n_dives": int(sum(v[1] for v in tag_deltas.values())),
        "n_bands": int(sum(v[2] for v in tag_deltas.values())),
        "mean_delta": float(np.mean(vals)),
        "pct_shift": float((np.exp(np.mean(vals)) - 1.0) * 100.0),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_signflip": sign_flip_p(vals),
        "n_pos_tags": int(np.sum(vals > 0)),
        "n_neg_tags": int(np.sum(vals < 0)),
    }


def aggregate_subset(all_dives: dict[str, list[dict]], band_filter) -> dict[str, tuple[float, int, int]]:
    out = {}
    for tag, dives in sorted(all_dives.items()):
        dive_means = []
        n_bands = 0
        for d in dives:
            kept = [b["delta"] for b in d["bands"] if band_filter(b)]
            if kept:
                dive_means.append(float(np.mean(kept)))
                n_bands += len(kept)
        if dive_means:
            out[tag] = (float(np.mean(dive_means)), len(dive_means), n_bands)
    return out


def run_self_test() -> None:
    rng = np.random.default_rng(7)
    for label, asc_shift, expect in [("symmetric", 0.0, 0.0), ("slower_ascent", 0.10, 0.10)]:
        tag_vals = []
        for _ in range(25):
            # 1 synthetic dive: descend 150->600m at 1.0 m/s, ascend 600->150m at 1.0 m/s
            ts_list, zs_list = [0.0], [150.0]
            t, z = 0.0, 150.0
            while z < 600.0:
                dt = float(0.60 * np.exp(rng.normal(0.0, 0.03)))
                t += dt
                z += 1.0 * dt
                ts_list.append(t)
                zs_list.append(z)
            while z > 150.0:
                dt = float(0.60 * np.exp(asc_shift + rng.normal(0.0, 0.03)))
                t += dt
                z -= 1.0 * dt
                ts_list.append(t)
                zs_list.append(z)
            dives = score_tag_arrays(np.array(ts_list), np.array(zs_list))
            assert len(dives) == 1
            tag_vals.append(float(np.mean([b["delta"] for b in dives[0]["bands"]])))
        m = float(np.mean(tag_vals))
        assert abs(m - expect) < 0.015, f"{label} failed: got {m}, expected {expect}"
    print("SELF-TEST PASS: symmetric delta ~ 0 and +10% slower ascent delta ~ +0.10 recovered within 0.015")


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

    p_cl, p_tg = verify_inputs(args.data_dir)
    meta = load_tag_meta(p_tg)

    all_dives: dict[str, list[dict]] = {}
    cur_tag: str | None = None
    ts_buf: list[float] = []
    zs_buf: list[float] = []

    with p_cl.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag != cur_tag:
                if cur_tag is not None and cur_tag in meta and ts_buf:
                    dives = score_tag_arrays(np.array(ts_buf, dtype=float), np.array(zs_buf, dtype=float))
                    if dives:
                        all_dives[cur_tag] = dives
                cur_tag = tag
                ts_buf, zs_buf = [], []
            if tag in meta:
                try:
                    t = float(parts[1])
                    z = float(parts[3])
                except ValueError:
                    continue
                ts_buf.append(t)
                zs_buf.append(z)
        if cur_tag is not None and cur_tag in meta and ts_buf:
            dives = score_tag_arrays(np.array(ts_buf, dtype=float), np.array(zs_buf, dtype=float))
            if dives:
                all_dives[cur_tag] = dives

    td_all = aggregate_subset(all_dives, lambda b: True)
    td_speed = aggregate_subset(all_dives, lambda b: b["is_speed_matched"])
    td_transit = aggregate_subset(all_dives, lambda b: b["is_transit"])
    td_bottom = aggregate_subset(all_dives, lambda b: not b["is_transit"])
    td_both = aggregate_subset(all_dives, lambda b: b["is_speed_matched"] and b["is_transit"])

    # Same-day cluster aggregation (all bands + post hoc strict transit)
    by_day: dict[str, list[float]] = defaultdict(list)
    for tag, (d, _, _) in td_all.items():
        by_day[meta[tag]["day_key"]].append(d)
    day_vals = np.array([float(np.mean(v)) for v in by_day.values()], dtype=float)
    d_lo, d_hi = boot_ci(day_vals)

    by_day_tr: dict[str, list[float]] = defaultdict(list)
    for tag, (d, _, _) in td_transit.items():
        by_day_tr[meta[tag]["day_key"]].append(d)
    day_tr_vals = np.array([float(np.mean(v)) for v in by_day_tr.values()], dtype=float)
    dt_lo, dt_hi = boot_ci(day_tr_vals)

    locs = sorted({m["location"] for m in meta.values()})
    by_loc = {}
    by_loc_transit = {}
    by_loc_bottom = {}
    for loc in locs:
        by_loc[loc] = summarize_tag_deltas({t: v for t, v in td_all.items() if meta[t]["location"] == loc})
        by_loc_transit[loc] = summarize_tag_deltas({t: v for t, v in td_transit.items() if meta[t]["location"] == loc})
        by_loc_bottom[loc] = summarize_tag_deltas({t: v for t, v in td_bottom.items() if meta[t]["location"] == loc})

    results = {
        "primary_all_tags": summarize_tag_deltas(td_all),
        "guard_speed_matched": summarize_tag_deltas(td_speed),
        "guard_strict_transit": summarize_tag_deltas(td_transit),
        "posthoc_pooled_bottom": summarize_tag_deltas(td_bottom),
        "posthoc_speed_and_transit": summarize_tag_deltas(td_both),
        "guard_same_day_cluster": {
            "n_day_clusters": int(len(day_vals)),
            "mean_delta": float(np.mean(day_vals)),
            "ci_lo": d_lo,
            "ci_hi": d_hi,
            "p_signflip": sign_flip_p(day_vals),
            "n_pos_days": int(np.sum(day_vals > 0)),
            "n_neg_days": int(np.sum(day_vals < 0)),
        },
        "posthoc_same_day_cluster_transit": {
            "n_day_clusters": int(len(day_tr_vals)),
            "mean_delta": float(np.mean(day_tr_vals)),
            "ci_lo": dt_lo,
            "ci_hi": dt_hi,
            "p_signflip": sign_flip_p(day_tr_vals),
            "n_pos_days": int(np.sum(day_tr_vals > 0)),
            "n_neg_days": int(np.sum(day_tr_vals < 0)),
        },
        "by_region": by_loc,
        "posthoc_by_region_transit": by_loc_transit,
        "posthoc_by_region_bottom": by_loc_bottom,
    }

    print(json.dumps(results, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
