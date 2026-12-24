"""Offline replay for Round-2 blind raw-audio W01 expansion and post hoc descriptives.

Imports unchanged scoring functions from blind_audio_w01_replay_table.py.
Reads only derived TSVs (zero audio download) and completes in <5 seconds.

Usage:
    python3 -I experiments/blind_audio_w01_r2_replay.py \
        --r1-rows experiments/blind-audio-w01-rows.tsv \
        --r2-rows experiments/blind-audio-w01-r2-rows.tsv
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path
from statistics import mean, median

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blind_audio_w01_replay_table as rt  # noqa: E402


def count_within_horizon(gaps: list[float], k: int, horizon: float = 1.00) -> int:
    """Count clicks arriving within `horizon` s after click k+1 along gap sequence `gaps`."""
    tot = 0.0
    c = 0
    for g in gaps[k:]:
        tot += g
        if tot <= horizon + 1e-12:
            c += 1
        else:
            break
    return c


def suffix_perm_null_h10(
    rows: list[dict],
    thresh: float = rt.THRESH_DEFAULT,
    min_len: int = 12,
    horizon: float = 1.00,
):
    """Post hoc h10 suffix permutation null: fix g[:8], shuffle g[8:] within each train independently."""
    sub = [r for r in rows if r["n_clicks"] >= min_len and len(r["gaps"]) >= 9]
    if not sub:
        return None
    obs_hits = obs_iss = hz_mismatches = 0
    by_cluster = Counter()
    for r in sub:
        g = r["gaps"]
        k = next((i + 1 for i in range(7, len(g)) if g[i] >= thresh), None)
        if k is not None:
            j_clk = k + 1
            if j_clk not in r["hz"]:
                continue
            obs_iss += 1
            by_cluster[r["cluster"]] += 1
            hit_hz = int(r["hz"][j_clk][1] <= 2)
            hit_gap = int(count_within_horizon(g, k, horizon) <= 2)
            if hit_hz != hit_gap:
                hz_mismatches += 1
            obs_hits += hit_hz
    obs_rate = obs_hits / obs_iss if obs_iss else float("nan")
    rng = np.random.default_rng(rt.SEED)
    perm_rates = []
    for _ in range(rt.N_PERM):
        ph = pi = 0
        for r in sub:
            g = r["gaps"]
            suf = list(g[8:])
            rng.shuffle(suf)
            pg = g[:8] + suf
            k = next((i + 1 for i in range(7, len(pg)) if pg[i] >= thresh), None)
            if k is not None:
                pi += 1
                ph += int(count_within_horizon(pg, k, horizon) <= 2)
        if pi > 0:
            perm_rates.append(ph / pi)
    p_val = (
        (1 + sum(1 for pr in perm_rates if pr >= obs_rate - 1e-12)) / (1 + len(perm_rates))
        if perm_rates
        else 1.0
    )
    return {
        "obs_hits": obs_hits,
        "obs_issued": obs_iss,
        "obs_rate": obs_rate,
        "perm_mean": mean(perm_rates) if perm_rates else float("nan"),
        "p_perm": p_val,
        "hz_mismatches": hz_mismatches,
        "by_cluster": dict(sorted(by_cluster.items())),
    }


def print_train_detail(label: str, rows: list[dict], thresh: float = rt.THRESH_DEFAULT):
    print(f"\n--- Per-train summary: {label} (n={len(rows)}) ---")
    for r in rows:
        g = r["gaps"]
        k = next((i + 1 for i in range(7, len(g)) if g[i] >= thresh), None)
        left = (len(g) - k) if k is not None else None
        dly = f"{r['delay_ms']:.3f}" if r["delay_ms"] is not None else "na"
        print(
            f"  {r['file_or_enc']:16s} {r['cluster']:10s} n={r['n_clicks']:3d} "
            f"pace={r['pace']*1000:5.1f}ms trig_k={str(k):>4s} left={str(left):>4s} "
            f"dly={dly:>7s}ms ipi={r['ipi_ms']:.2f}ms hs={r['hs']:.3f} snr={r['snr_db']:.1f}dB"
        )


def print_sensitivity_block(label: str, rows: list[dict], conds: tuple[str, ...]):
    print(f"\n--- Sensitivities: {label} ---")
    for cond in conds:
        sub = [r for r in rows if r["cond"] == cond]
        if not sub:
            print(f"  {cond:8s}: n=  0")
            continue
        mp = rt.matched_peer_test(sub, outcome="end", min_len=9)
        mp12 = rt.matched_peer_test(sub, outcome="end", min_len=12)
        loco = rt.run_loco(sub, outcome="end", min_len=9)
        extra = ""
        if loco:
            c_ng = loco["contrasts"]["R_count-R_gap"]
            c_th = loco["contrasts"]["R_gap-W_gap"]
            extra = (
                f" | LOCO cl={loco['n_clusters']} R_count-R_gap={c_ng['gain']:+.4f} "
                f"R_gap-W_gap={c_th['gain']:+.4f}"
            )
        print(
            f"  {cond:8s}: n={len(sub):3d} (>={12}:{sum(r['n_clicks']>=12 for r in sub):2d}) "
            f"raw={mp['hits']}/{mp['issued']} {mp['rem_bins']} "
            f"mp>=12={mp12['matched_hits']}/{mp12['matched']} vs {mp12['expected']:.2f}{extra}"
        )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--r1-rows", type=Path, default=HERE / "blind-audio-w01-rows.tsv")
    ap.add_argument("--r2-rows", type=Path, default=HERE / "blind-audio-w01-r2-rows.tsv")
    args = ap.parse_args()

    r1 = rt.load_rows(args.r1_rows)
    r2 = rt.load_rows(args.r2_rows)
    print(f"Loaded {len(r1)} R1 rows from {args.r1_rows} and {len(r2)} R2 rows from {args.r2_rows}")

    def sel(src, col, stream, cond="primary"):
        return [r for r in src if r["collection"] == col and r["stream"] == stream and r["cond"] == cond]

    # Round-2 pre-registered primary and secondary arms
    s08_r2_6ch = rt.summarize_collection(
        "S08_R2 Hawaii HELD-OUT (6ch primary, thr=6.0)", sel(r2, "S08_R2", "6ch", "primary")
    )
    print_train_detail("S08_R2-6ch primary", sel(r2, "S08_R2", "6ch", "primary"))

    s08_r2_1ch = rt.summarize_collection(
        "S08_R2 Hawaii HELD-OUT (1ch secondary, thr=6.0)", sel(r2, "S08_R2", "1ch", "primary")
    )
    s62_r2_1ch = rt.summarize_collection(
        "S62R_R2 Dominica HELD-OUT (1ch primary, thr=6.0)", sel(r2, "S62R_R2", "1ch", "primary")
    )
    s04_r2_1ch = rt.summarize_collection(
        "S04_R2 Dominica (1ch secondary, thr=6.0; no .xls read)", sel(r2, "S04_R2", "1ch", "primary")
    )
    print_train_detail("S04_R2-1ch primary", sel(r2, "S04_R2", "1ch", "primary"))
    print_train_detail("S62R-1ch R1 primary", sel(r1, "S62R", "1ch", "primary"))

    # Sensitivities on R2 collections
    print_sensitivity_block(
        "S08_R2-6ch", [r for r in r2 if r["collection"] == "S08_R2" and r["stream"] == "6ch"],
        ("tend060", "tend150", "tend200", "thr8", "ref25"),
    )
    print_sensitivity_block(
        "S08_R2-1ch", [r for r in r2 if r["collection"] == "S08_R2" and r["stream"] == "1ch"],
        ("thr8", "thr10"),
    )
    print_sensitivity_block(
        "S62R_R2-1ch", [r for r in r2 if r["collection"] == "S62R_R2" and r["stream"] == "1ch"],
        ("tend060", "tend150", "tend200", "thr8", "thr10", "ref25"),
    )
    print_sensitivity_block(
        "S04_R2-1ch", [r for r in r2 if r["collection"] == "S04_R2" and r["stream"] == "1ch"],
        ("tend060", "tend150", "tend200", "thr8", "thr10", "ref25"),
    )

    print("\n==================== ROUND-2 PRE-REGISTERED VERDICTS ====================")
    def has_support(d):
        if not d:
            return False
        mp = d["end"]["mp"]
        return mp["eligible"] >= 20 and mp["issued_clusters"] >= 4 and mp["issued"] >= 10

    sup_08 = has_support(s08_r2_6ch)
    sup_62 = has_support(s62_r2_1ch)
    print(f"Support: S08_R2-6ch={sup_08}, S62R_R2-1ch={sup_62}")
    if not (sup_08 and sup_62):
        print("H1 (non-counting acoustic slowdown): INCONCLUSIVE (insufficient support in primary arm)")
        print("H2 (specific 100 ms threshold > continuous gap): INCONCLUSIVE")

    # Secondary check: combined Caribbean R2 at primary thr=6.0
    carib_r2_pri = sel(r2, "S62R_R2", "1ch", "primary") + sel(r2, "S04_R2", "1ch", "primary")
    rt.summarize_collection("POST HOC / SECONDARY Caribbean R2 (S62R_R2 + S04_R2, thr=6.0)", carib_r2_pri)

    # Clearly labeled POST HOC descriptives
    print("\n==================== POST HOC DESCRIPTIVES (NOT PRIMARY TESTS) ====================")
    dev = sel(r1, "S08_DEV", "6ch", "dev_far_groups")
    buckets = Counter(
        "9-11" if r["n_clicks"] < 12 else ("12-19" if r["n_clicks"] < 20 else ("20-39" if r["n_clicks"] < 40 else "40+"))
        for r in dev
    )
    print(f"S08_DEV length buckets (n={len(dev)}): {dict(sorted(buckets.items()))}")
    dev_blk = [{**r, "cluster": f"b{int(r['t_start_s'] // 600)}"} for r in dev]
    print("S08_DEV 10-min block counts (single date 2017-07-19):", dict(sorted(Counter(r["cluster"] for r in dev_blk).items())))
    for outcome in ("end", "h10"):
        loco = rt.run_loco(dev_blk, outcome=outcome, min_len=9)
        if loco:
            print(
                f"  [POST HOC S08_DEV 10-min-block LOCO {outcome}] n={loco['n_trains']} opp={loco['n_opp']} "
                f"cl={loco['n_clusters']} " + " ".join(f"{m}={loco['losses'][m]:.4f}" for m in rt.MODELS)
            )
            for k in ("R_count-R_gap", "R_count-W_elapsed", "R_elapsed-W_elapsed", "R_gap-W_gap"):
                print(f"    {k:18s}: {rt.fmt_contrast(loco['contrasts'][k])}")

    # Pooled S08 6ch (DEV + R2, 2 dates)
    s08_6ch_pool = dev + sel(r2, "S08_R2", "6ch", "primary")
    rt.summarize_collection("POST HOC S08 6ch pooled (S08_DEV + S08_R2, 2 dates)", s08_6ch_pool)

    # Post hoc h10 (fixed 1.00 s horizon) suffix permutation check (treats trains within a date as independent)
    print("\n--- Post hoc h10 suffix permutation null (>=12; treats trains within a date as independent) ---")
    for lbl, grp in (
        ("S08_DEV (array_codas.py, 2017-07-19)", dev),
        ("S08_R2-6ch (2017-07-31)", sel(r2, "S08_R2", "6ch", "primary")),
        ("S08 6ch pooled (DEV+R2, 2 dates)", s08_6ch_pool),
    ):
        ph = suffix_perm_null_h10(grp, min_len=12)
        if ph:
            print(
                f"  {lbl}: obs={ph['obs_hits']}/{ph['obs_issued']} ({ph['obs_rate']:.3f}) "
                f"vs perm_mean={ph['perm_mean']:.3f} (p={ph['p_perm']:.4g}) "
                f"hz_gap_mismatches={ph['hz_mismatches']} by_date={ph['by_cluster']}"
            )

    # Pooled Caribbean thr=10, T_end=1.0 (S62R R1 primary + S62R_R2 thr10 + S04_R2 thr10)
    carib_10 = (
        sel(r1, "S62R", "1ch", "primary")
        + sel(r2, "S62R_R2", "1ch", "thr10")
        + sel(r2, "S04_R2", "1ch", "thr10")
    )
    rt.summarize_collection("POST HOC Caribbean 1ch pooled (thr=10, T_end=1.0)", carib_10)

    # Pooled S08 1ch thr=10, T_end=1.0 (R1 primary + R2 thr10)
    s08_1ch_10 = sel(r1, "S08", "1ch", "primary") + sel(r2, "S08_R2", "1ch", "thr10")
    rt.summarize_collection("POST HOC S08 1ch pooled (thr=10, T_end=1.0)", s08_1ch_10)

    # Train length medians to document single-channel crowding vs 6-ch separation
    print("\n--- Train length summary (crowding diagnostic) ---")
    for lbl, grp in (
        ("S08_DEV 6ch", dev),
        ("S08_R2 6ch thr=6", sel(r2, "S08_R2", "6ch", "primary")),
        ("S08 R1 1ch thr=10", sel(r1, "S08", "1ch", "primary")),
        ("S08_R2 1ch thr=6", sel(r2, "S08_R2", "1ch", "primary")),
        ("S62R R1 1ch thr=10", sel(r1, "S62R", "1ch", "primary")),
        ("S04_R2 1ch thr=6", sel(r2, "S04_R2", "1ch", "primary")),
        ("S04_R2 1ch thr=10", sel(r2, "S04_R2", "1ch", "thr10")),
    ):
        ns = [r["n_clicks"] for r in grp]
        if ns:
            print(f"  {lbl:20s}: n={len(ns):2d} len_min={min(ns):3d} med={median(ns):5.1f} max={max(ns):3d}")


if __name__ == "__main__":
    main()
