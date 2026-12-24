"""Task T50 (fwer_meta_audit): Holm-Bonferroni FWER & BH-FDR synthesis across all 65 tests."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402

# Verified directly from theories/failed/overlap-turn.md and iter02..iter11/report.md.
# Nominal hits Iter02b and Iter08 updated to 25,000-rotation p_rot after PR #1272 review
# (preserving original 1,000-rotation p_rot: Iter02b 0.0040 -> 0.001800; Iter08 0.0350 -> 0.024399).
PRIOR_TESTS = [
    ("Iter01", "overlap_turn_5s", "FAILED", 427, 0.5684, -0.005567, 0.011187, -0.009139, "forward"),
    ("Iter02a", "turn_2s", "FAILED", 683, 0.0939, 0.001274, 0.004659, -0.002399, "forward"),
    ("Iter02b", "turn_15s", "FAILED", 227, 0.001800, 0.044376, -0.002532, 0.050795, "forward"),
    ("Iter03", "cum_arc_5s", "FAILED", 427, 0.2777, -0.000481, -0.004334, -0.000870, "forward"),
    ("Iter04a", "yaw_5s", "FAILED", 340, 0.5954, -0.007001, -0.044458, 0.000015, "forward"),
    ("Iter04b", "pitch_5s", "FAILED", 427, 0.6533, -0.010301, 0.001265, -0.005071, "forward"),
    ("Iter05", "roll_5s", "FAILED", 427, 0.8432, -0.028091, 0.003414, 0.008457, "forward"),
    ("Iter06", "odba_5s", "FAILED", 427, 0.8711, -0.002651, -0.001340, 0.001673, "forward"),
    ("Iter07a", "dz_10s", "FAILED", 293, 0.8412, -0.028032, 0.030297, 0.001811, "forward"),
    ("Iter07b", "dv_10s", "FAILED", 293, 0.7343, -0.008211, -0.007416, -0.000775, "forward"),
    ("Iter08", "rev_prior_turn_5s", "OPEN LEAD (exploratory)", 427, 0.024399, 0.004477, -0.008443, 0.003276, "reverse"),
    ("Iter09a", "tight_entry_5s", "FAILED", 427, 0.5485, -0.003715, 0.003132, -0.007126, "forward"),
    ("Iter09b", "click_dose_5s", "FAILED", 427, 0.6404, -0.007643, 0.011380, -0.012716, "forward"),
    ("Iter10", "matched_overlap_5s", "INCONCLUSIVE (underpowered)", 427, 0.5904, -0.006020, -0.005287, -0.011400, "forward"),
    ("Iter11a", "pair_align_5s", "FAILED", 136, 0.4276, -0.7433, 8.0714, None, "forward"),
    ("Iter11b", "pair_vsep_10s", "FAILED", 136, 0.7692, -0.0955, 0.3563, None, "forward"),
]
ALT_NAMES = {"T05": "a_fewer_clicks", "T06": "a_113_prefix", "T09": "a_smaller_ipi"}


def _bucket(verdict: str) -> str:
    if verdict == "POWER_BOUND":
        return "POWER_BOUND"
    if verdict.startswith("INCONCLUSIVE"):
        return "INCONCLUSIVE"
    if verdict.startswith("CANDIDATE POSITIVE") or verdict.startswith("OPEN LEAD"):
        return "OPEN_LEAD"
    return "FAILED"


def run(results_dir: Path | None = None) -> dict:
    """Aggregate prior 16 tests + T01-T49 and run Holm-Bonferroni FWER & BH-FDR."""
    rdir = results_dir or (SUITE_DIR / "results")
    rows = [
        {"task_id": tid, "name": nm, "verdict": vd, "n_dev": n, "p_rot": p,
         "dev_gain": g, "placebo_gain": pg, "later_gain": lg, "direction": dr}
        for tid, nm, vd, n, p, g, pg, lg, dr in PRIOR_TESTS
    ]
    raw_t49 = {i: json.loads((rdir / f"t{i:02d}.json").read_text(encoding="utf-8")) for i in range(1, 50)}
    for i in range(1, 50):
        d = raw_t49[i]
        tid = d["task_id"]
        rows.append({
            "task_id": tid, "name": d.get("name") or d.get("task_name") or ALT_NAMES.get(tid, ""),
            "verdict": d["verdict"], "n_dev": d.get("n_dev"), "p_rot": d.get("p_rot"),
            "dev_gain": d.get("dev_gain"), "placebo_gain": d.get("placebo_gain"),
            "later_gain": d.get("later_gain"),
            "direction": "power" if i >= 47 else ("reverse" if i in (38, 39, 40) else "forward"),
        })

    hyp_t46 = [r for r in rows if r["task_id"].startswith("T") and r["p_rot"] is not None]
    hyp_all = [r for r in rows if r["p_rot"] is not None]
    hyp_fwd = [r for r in hyp_all if r["direction"] == "forward"]
    hyp_rev = [r for r in hyp_all if r["direction"] == "reverse"]

    fams = {
        name: core.holm_bh([(r["task_id"], r["p_rot"]) for r in grp])
        for name, grp in [("t01_t46", hyp_t46), ("combined_all", hyp_all), ("forward_only", hyp_fwd), ("reverse_causality", hyp_rev)]
    }
    by_id = {r["task_id"]: r for r in rows}
    comb_map = {x["task_id"]: x for x in fams["combined_all"]}
    nominal = [
        {**x, "name": by_id[x["task_id"]]["name"], "verdict": by_id[x["task_id"]]["verdict"],
         "direction": by_id[x["task_id"]]["direction"], "dev_gain": by_id[x["task_id"]]["dev_gain"],
         "placebo_gain": by_id[x["task_id"]]["placebo_gain"], "later_gain": by_id[x["task_id"]]["later_gain"]}
        for x in fams["combined_all"] if x["p_raw"] < 0.05
    ]

    cnt_new = Counter(_bucket(r["verdict"]) for r in rows if r["task_id"].startswith("T"))
    cnt_all = Counter(_bucket(r["verdict"]) for r in rows)
    power_bounds = {
        "T47_mde_turn_5s": {"n_dev": raw_t49[47]["n_dev"], "mde_80_deg": raw_t49[47]["mde_80_deg"]},
        "T48_mde_odba_5s": {"n_dev": raw_t49[48]["n_dev"], "mde_80_g": raw_t49[48]["mde_80_g"]},
        "T49_mde_dz_10s": {"n_dev": raw_t49[49]["n_dev"], "mde_80_m": raw_t49[49]["mde_80_m"]},
    }
    fwd_surv = [x for x in fams["forward_only"] if x["survives_fwer_05"]]
    verdict = "NO_FORWARD_SURVIVOR" if not fwd_surv else f"NEEDS_ADVERSARIAL_DISPROOF ({len(fwd_surv)})"

    return {
        "task_id": "T50", "name": "fwer_meta_audit", "verdict": verdict,
        "n_prior_tests": len(PRIOR_TESTS), "n_new_tasks": 49, "n_scored_hypotheses": len(hyp_all),
        "counts_t01_t49": {k: cnt_new[k] for k in ("FAILED", "INCONCLUSIVE", "OPEN_LEAD", "POWER_BOUND")},
        "counts_combined": {k: cnt_all[k] for k in ("FAILED", "INCONCLUSIVE", "OPEN_LEAD", "POWER_BOUND")},
        "nominal_p_lt_05": nominal,
        "fdr_q_lt_05_t01_t46": [x for x in fams["t01_t46"] if x["survives_fdr_05"]],
        "fdr_q_lt_05_combined": [x for x in fams["combined_all"] if x["survives_fdr_05"]],
        "fwer_p_lt_05_t01_t46": [x for x in fams["t01_t46"] if x["survives_fwer_05"]],
        "fwer_p_lt_05_combined": [x for x in fams["combined_all"] if x["survives_fwer_05"]],
        "fwer_p_lt_05_forward": fwd_surv,
        "fwer_p_lt_05_reverse": [x for x in fams["reverse_causality"] if x["survives_fwer_05"]],
        "power_bounds": power_bounds,
        "families": {k: {"m": len(v), "min_p_holm": v[0]["p_holm"], "min_q_bh": min(x["q_bh"] for x in v), "results": v} for k, v in fams.items()},
        "iter08_combined_audit": comb_map["Iter08"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T50 (fwer_meta_audit).")
    parser.add_argument("root", nargs="?", type=Path, help="Inputs root (unused; reads suite results).")
    parser.add_argument("--out", type=Path, default=SUITE_DIR / "results" / "t50.json")
    args = parser.parse_args(argv)

    res = run()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    (SUITE_DIR / "results" / "fwer_summary.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(
        f"T50 (fwer_meta_audit): {res['verdict']} | M={res['n_scored_hypotheses']} | "
        f"nominal={len(res['nominal_p_lt_05'])} | fdr_comb={len(res['fdr_q_lt_05_combined'])} | "
        f"fwer_comb={len(res['fwer_p_lt_05_combined'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
