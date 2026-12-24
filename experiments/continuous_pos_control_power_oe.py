"""Post-review supplemental audit of the T-1417 power pool and O/E per retention level.

Does NOT import continuous_pos_control.py (the frozen primary scorer). Uses the
independent data loader and SciPy L-BFGS-B H0 models from
continuous_pos_control_check.py to:
  1. Audit the exact power-pool cluster/tag/minute counts under the frozen
     >=20 usable pure-baseline minutes rule (32 clusters: 9, 14, 9; 51.25 min/cluster)
     versus real active exposures (28 clusters; 122.21 min/cluster) and the
     27-cluster FPR pool (6, 12, 9).
  2. Compute exact expected O/E at each retention level r in {1.00, 0.85, 0.70,
     0.55, 0.40, 0.25} for both lag-propagated (prop=1) and non-propagated
     (prop=0) thinning, plus direct O/E at each frozen MDE80 deletion level and
     the propagated deletion share matching observed pooled O/E = 0.9316.

Usage:
    python3 -I experiments/continuous_pos_control_power_oe.py <inputs_dir> [--write-tsv <path>]
"""
from __future__ import annotations

import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

# Allow running with python3 -I from repo root
sys.path.insert(0, str(Path(__file__).resolve().parent))
import continuous_pos_control_check as chk  # noqa: E402


def build_models_and_pools(data: dict):
    models = {}
    power_windows = []  # (ds, cluster, tag, recs, s0, s1)
    active_cluster_mins = defaultdict(int)
    fpr_clusters = defaultdict(set)

    for ds_name in ("S23", "S148M_1617", "S160W"):
        d = data[ds_name]
        clusters = sorted({cl for cl, _ in d.values()})
        bf, by, bc = [], [], []
        for tag, (cl, recs) in d.items():
            for i in range(len(recs)):
                if chk.five_ok(recs, i, True):
                    bf.append(chk.feat_row(recs, i))
                    by.append(float(recs[i][2]))
                    bc.append(cl)
        bf = np.array(bf, dtype=float)
        by = np.array(by, dtype=float)
        bc = np.array(bc, dtype=object)
        models[ds_name] = {c: chk.fit_lbfgs(bf[bc != c], by[bc != c], 1.0) for c in clusters}

        # Power pool (>=20 usable contiguous pure-baseline minutes after 5 prior, capped at 41)
        # plus active-exposure minutes and FPR-eligible clusters
        for tag, (cl, recs) in sorted(d.items()):
            n = len(recs)
            # Active episodes on this tag
            act_lens = []
            i = 0
            while i < n:
                if recs[i][4] != "active":
                    i += 1
                    continue
                sess = recs[i][5]
                j = i + 1
                while j < n and recs[j][4] == "active" and recs[j][5] == sess and recs[j][1]:
                    j += 1
                act_lens.append(j - i)
                scored = sum(1 for k in range(i, j) if chk.five_ok(recs, k, False))
                if scored > 0:
                    active_cluster_mins[(ds_name, cl)] += scored
                i = j

            # Contiguous baseline runs
            best = None
            has_fpr_cand = False
            L_fpr = max(10, min(41, int(sorted(act_lens)[len(act_lens) // 2]))) if act_lens else None
            i = 0
            while i < n:
                if recs[i][4] != "baseline":
                    i += 1
                    continue
                j = i + 1
                while j < n and recs[j][4] == "baseline" and recs[j][1]:
                    j += 1
                avail = j - (i + 5)
                if avail >= 20:
                    if best is None or avail > best[0]:
                        best = (avail, i + 5, min(i + 5 + 41, j))
                if L_fpr is not None and j - (i + 5) >= L_fpr:
                    has_fpr_cand = True
                i = j
            if best is not None:
                power_windows.append((ds_name, cl, tag, recs, best[1], best[2]))
            if has_fpr_cand:
                fpr_clusters[ds_name].add(cl)

    return models, power_windows, active_cluster_mins, fpr_clusters


def sim_window_vec(recs, s0: int, s1: int, model, ret: float, n_rep: int, rng: np.random.Generator, propagate: bool):
    mld, keep, mu, sd, params = model
    w_full = np.zeros(8, dtype=float)
    w_full[keep] = params[1:] / sd
    b_eff = float(params[0] - np.dot(mu / sd, params[1:]))

    L = s1 - s0
    depth_logit = np.zeros(L, dtype=float)
    for off in range(L):
        idx = s0 + off
        d1 = max(0.0, recs[idx - 1][3])
        d2 = max(0.0, recs[idx - 2][3])
        d5 = max(0.0, recs[idx - 5][3])
        ld = math.log1p(d1)
        depth_logit[off] = (
            b_eff
            + w_full[3] * ld
            + w_full[4] * (ld - mld) ** 2
            + w_full[5] * (d1 - d2) / 100.0
            + w_full[6] * (d1 - d5) / 400.0
            + w_full[7] * abs(d1 - d2) / 100.0
        )
    w1, w2, w35 = w_full[0], w_full[1], w_full[2] / 3.0
    orig_bz = np.array([recs[k][2] for k in range(s0 - 5, s1)], dtype=np.float64)
    bz = np.broadcast_to(orig_bz, (n_rep, L + 5)).copy()
    O = np.zeros(n_rep, dtype=np.float64)
    E = np.zeros(n_rep, dtype=np.float64)
    for off in range(L):
        pos = 5 + off
        if propagate:
            z = depth_logit[off] + w1 * bz[:, pos - 1] + w2 * bz[:, pos - 2] + w35 * (bz[:, pos - 3] + bz[:, pos - 4] + bz[:, pos - 5])
        else:
            z = depth_logit[off] + w1 * orig_bz[pos - 1] + w2 * orig_bz[pos - 2] + w35 * (orig_bz[pos - 3] + orig_bz[pos - 4] + orig_bz[pos - 5])
        z = np.clip(z, -35.0, 35.0)
        p = 1.0 / (1.0 + np.exp(-z))
        if orig_bz[pos] == 1.0 and ret < 1.0:
            y = (rng.random(n_rep) < ret).astype(np.float64)
            if propagate:
                bz[:, pos] = y
        else:
            y = bz[:, pos]
        O += y
        E += p
    return O, E


def eval_retention(dc_keys, by_dc, models, ret: float, n_rep: int, rng: np.random.Generator, propagate: bool):
    tot_O = np.zeros(n_rep, dtype=np.float64)
    tot_E = np.zeros(n_rep, dtype=np.float64)
    for ds_name, cl in dc_keys:
        m = models[ds_name][cl]
        for _, recs, s0, s1 in by_dc[(ds_name, cl)]:
            o, e = sim_window_vec(recs, s0, s1, m, ret, n_rep, rng, propagate)
            tot_O += o
            tot_E += e
    oe = float(tot_O.sum() / tot_E.sum())
    slice_oe = tot_O / tot_E
    return {
        "mean_O": float(tot_O.mean()),
        "mean_E": float(tot_E.mean()),
        "oe": oe,
        "slice_sd": float(slice_oe.std()),
    }


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: continuous_pos_control_power_oe.py <inputs_dir> [--write-tsv <path>]")
    root = Path(sys.argv[1])
    out_tsv = Path(sys.argv[sys.argv.index("--write-tsv") + 1]) if "--write-tsv" in sys.argv else None

    data = chk.load_all(root)
    models, power_windows, active_cluster_mins, fpr_clusters = build_models_and_pools(data)

    by_dc = defaultdict(list)
    for ds_name, cl, tag, recs, s0, s1 in power_windows:
        by_dc[(ds_name, cl)].append((tag, recs, s0, s1))
    dc_keys = sorted(by_dc)

    tsv_rows = []
    print("=== POWER POOL VS REAL EXPOSURES VS FPR POOL ===")
    for ds_name in ("S23", "S148M_1617", "S160W"):
        cl_list = [k for k in dc_keys if k[0] == ds_name]
        n_tags = sum(len(by_dc[k]) for k in cl_list)
        mins = [sum(s1 - s0 for _, _, s0, s1 in by_dc[k]) for k in cl_list]
        act_mins = [v for (d, _), v in sorted(active_cluster_mins.items()) if d == ds_name]
        print(
            f"  {ds_name:10s}: power_pool={len(cl_list):2d} cl, {n_tags:2d} tags, {sum(mins):4d} min "
            f"(mean {np.mean(mins):.2f} min/cl) | active={len(act_mins):2d} cl, {sum(act_mins):4d} min "
            f"(mean {np.mean(act_mins):.2f} min/cl) | fpr_pool={len(fpr_clusters[ds_name]):2d} cl"
        )
        tsv_rows.append({
            "section": "pool", "dataset": ds_name, "prop": "", "retention": "", "deleted_pct": "",
            "n_clusters": len(cl_list), "n_tags": n_tags, "total_min": sum(mins),
            "mean_min_per_cl": f"{np.mean(mins):.4f}", "median_min_per_cl": f"{np.median(mins):.1f}",
            "mean_O": "", "mean_E": "", "O_over_E": "", "oe_pct_vs_1": "", "oe_pct_vs_r1": "", "slice_sd": "",
            "note": f"fpr_clusters={len(fpr_clusters[ds_name])};active_clusters={len(act_mins)};active_min={sum(act_mins)};active_mean_min={np.mean(act_mins):.4f}",
        })

    all_p_mins = [sum(s1 - s0 for _, _, s0, s1 in by_dc[k]) for k in dc_keys]
    all_a_mins = list(active_cluster_mins.values())
    tot_fpr_cl = sum(len(v) for v in fpr_clusters.values())
    print(
        f"  POOLED    : power_pool={len(dc_keys):2d} cl, {len(power_windows):2d} tags, {sum(all_p_mins):4d} min "
        f"(mean {np.mean(all_p_mins):.2f}, median {np.median(all_p_mins):.1f}, range {min(all_p_mins)}-{max(all_p_mins)} min/cl)"
    )
    print(
        f"  REAL ACT  : active={len(all_a_mins):2d} cl, {sum(all_a_mins):4d} min "
        f"(mean {np.mean(all_a_mins):.2f}, median {np.median(all_a_mins):.1f}, range {min(all_a_mins)}-{max(all_a_mins)} min/cl) | fpr_pool={tot_fpr_cl} cl"
    )
    tsv_rows.append({
        "section": "pool", "dataset": "POOLED", "prop": "", "retention": "", "deleted_pct": "",
        "n_clusters": len(dc_keys), "n_tags": len(power_windows), "total_min": sum(all_p_mins),
        "mean_min_per_cl": f"{np.mean(all_p_mins):.4f}", "median_min_per_cl": f"{np.median(all_p_mins):.1f}",
        "mean_O": "", "mean_E": "", "O_over_E": "", "oe_pct_vs_1": "", "oe_pct_vs_r1": "", "slice_sd": "",
        "note": f"fpr_clusters={tot_fpr_cl};active_clusters={len(all_a_mins)};active_min={sum(all_a_mins)};active_mean_min={np.mean(all_a_mins):.4f}",
    })

    # Exact O/E per retention level (n_rep=2000, seed=0)
    rng = np.random.default_rng(0)
    n_rep = 2000
    grid = [1.00, 0.85, 0.70, 0.55, 0.40, 0.25]
    oe_r1 = {}
    for prop in (True, False):
        print(f"\n=== O/E PER RETENTION LEVEL (prop={int(prop)}, 32 clusters, {n_rep} reps, seed=0) ===")
        for ret in grid:
            st = eval_retention(dc_keys, by_dc, models, ret, n_rep, rng, prop)
            if ret == 1.00:
                oe_r1[prop] = st["oe"]
            pct1 = 100.0 * (st["oe"] - 1.0)
            pct_r1 = 100.0 * (st["oe"] / oe_r1[prop] - 1.0)
            print(
                f"  r={ret:.2f} (del={100*(1-ret):4.1f}%): mean_O={st['mean_O']:6.2f} mean_E={st['mean_E']:6.2f} "
                f"O/E={st['oe']:.4f} (vs 1.00: {pct1:+6.2f}%; vs r=1.00: {pct_r1:+6.2f}%; sd={st['slice_sd']:.4f})"
            )
            tsv_rows.append({
                "section": "grid", "dataset": "POOLED", "prop": str(int(prop)),
                "retention": f"{ret:.3f}", "deleted_pct": f"{100*(1-ret):.1f}",
                "n_clusters": len(dc_keys), "n_tags": len(power_windows), "total_min": sum(all_p_mins),
                "mean_min_per_cl": f"{np.mean(all_p_mins):.4f}", "median_min_per_cl": f"{np.median(all_p_mins):.1f}",
                "mean_O": f"{st['mean_O']:.4f}", "mean_E": f"{st['mean_E']:.4f}",
                "O_over_E": f"{st['oe']:.6f}", "oe_pct_vs_1": f"{pct1:.4f}",
                "oe_pct_vs_r1": f"{pct_r1:.4f}", "slice_sd": f"{st['slice_sd']:.6f}",
                "note": "standard_retention_grid",
            })

    # Reference points: frozen MDE80 values + observed pooled O/E = 0.931628
    # Exact frozen MDE80 deletion shares from continuous-pos-control-placebo.tsv linear interpolation:
    # prop=1: N=5: 57.647% (r=0.4235), N=8: 38.571% (r=0.6143), N=12: 30.000% (r=0.7000),
    #         N=20: 26.889% (r=0.7311), N=28: 25.266% (r=0.7473)
    # prop=0: N=28: 14.489% (r=0.8551)
    # Observed pooled O/E = 591 / 634.3731 = 0.931628 -> propagated deletion ~12.0% (r=0.880)
    refs = [
        (True, 0.424, "MDE80_N5_prop1"),
        (True, 0.614, "MDE80_N8_prop1"),
        (True, 0.700, "MDE80_N12_prop1"),
        (True, 0.731, "MDE80_N20_prop1"),
        (True, 0.747, "MDE80_N28_prop1"),
        (False, 0.855, "MDE80_N28_prop0"),
        (True, 0.880, "matched_obs_OE_0.9316_prop1"),
    ]
    print("\n=== REFERENCE POINTS (MDE80 & OBSERVED O/E=0.9316 MATCH; 4000 reps) ===")
    for prop, ret, label in refs:
        st = eval_retention(dc_keys, by_dc, models, ret, 4000, rng, prop)
        pct1 = 100.0 * (st["oe"] - 1.0)
        pct_r1 = 100.0 * (st["oe"] / oe_r1[prop] - 1.0)
        print(
            f"  {label:28s} (prop={int(prop)}, r={ret:.3f}, del={100*(1-ret):4.1f}%): "
            f"O/E={st['oe']:.4f} (vs 1.00: {pct1:+6.2f}%; vs r=1.00: {pct_r1:+6.2f}%)"
        )
        tsv_rows.append({
            "section": "reference", "dataset": "POOLED", "prop": str(int(prop)),
            "retention": f"{ret:.3f}", "deleted_pct": f"{100*(1-ret):.1f}",
            "n_clusters": len(dc_keys), "n_tags": len(power_windows), "total_min": sum(all_p_mins),
            "mean_min_per_cl": f"{np.mean(all_p_mins):.4f}", "median_min_per_cl": f"{np.median(all_p_mins):.1f}",
            "mean_O": f"{st['mean_O']:.4f}", "mean_E": f"{st['mean_E']:.4f}",
            "O_over_E": f"{st['oe']:.6f}", "oe_pct_vs_1": f"{pct1:.4f}",
            "oe_pct_vs_r1": f"{pct_r1:.4f}", "slice_sd": f"{st['slice_sd']:.6f}",
            "note": label,
        })

    if out_tsv is not None:
        cols = [
            "section", "dataset", "prop", "retention", "deleted_pct",
            "n_clusters", "n_tags", "total_min", "mean_min_per_cl", "median_min_per_cl",
            "mean_O", "mean_E", "O_over_E", "oe_pct_vs_1", "oe_pct_vs_r1", "slice_sd", "note",
        ]
        with open(out_tsv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            for r in tsv_rows:
                w.writerow(r)
        print(f"\nWrote {len(tsv_rows)} rows to {out_tsv}")
    print("POWER_OE_AUDIT_OK")


if __name__ == "__main__":
    main()
