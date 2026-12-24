#!/usr/bin/env python3
"""Exploratory pass-or-fail benchmark rules and verifier for PhaseHunter-Coda.

Modeled on PhaseHunter 1.0 (`verdict.py`):
- Requires >= 3 independent random seeds for PhaseHunter-Coda.
- Strict WIN requires worst-of-3-seeds to beat best competitor by more than 3-seed spread.
- Checks 4 release gates: S04 human benchmark, >=95% real noise+ping rejection,
  <5 ms positional bias spread, and <=0.50 ms S09 zero-analyst tetrahedral timing.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys


def judge_metric(
    ph_seeds: list[float],
    competitors: dict[str, float],
    *,
    higher_is_better: bool = True,
    ceiling: float = 0.995,
) -> dict:
    assert len(ph_seeds) >= 3, "Need at least 3 seeds"
    ph_min, ph_max = min(ph_seeds), max(ph_seeds)
    ph_mean = sum(ph_seeds) / len(ph_seeds)
    spread = ph_max - ph_min
    best_comp_name, best_comp_val = (
        max(competitors.items(), key=lambda kv: kv[1])
        if higher_is_better
        else min(competitors.items(), key=lambda kv: kv[1])
    )
    if higher_is_better:
        strict_win = ph_min > best_comp_val + spread
        ceiling_tie = ph_min >= ceiling and best_comp_val >= ceiling
        verdict = (
            "WIN"
            if strict_win
            else ("TIE_AT_CEILING" if ceiling_tie else ("AHEAD_WITHIN_SPREAD" if ph_min > best_comp_val else "LOSS"))
        )
    else:
        strict_win = ph_max < best_comp_val - spread
        verdict = "WIN" if strict_win else ("AHEAD_WITHIN_SPREAD" if ph_max < best_comp_val else "LOSS")
    return {
        "ph_mean": round(ph_mean, 4),
        "ph_min": round(ph_min, 4),
        "ph_max": round(ph_max, 4),
        "spread": round(spread, 4),
        "best_competitor": best_comp_name,
        "best_competitor_val": round(best_comp_val, 4),
        "verdict": verdict,
    }


def evaluate_bakeoff(results: dict) -> dict:
    seeds = results["phasehunter_seeds"]
    comps = results["competitors"]
    checks = [
        ("s04_human", "click_f1", True),
        ("s04_human", "coda_start_f1", True),
        ("s04_human", "coda_start_mae_ms", False),
        ("s04_human", "coda_ge80_capture", True),
        ("s07_dedup", "coda_start_f1", True),
        ("s07_dedup", "click_f1", True),
        ("real_noise_and_ping", "overall_rejection", True),
        ("real_noise_and_ping", "ooi_ping_rejection", True),
        ("real_noise_and_ping", "mbari_noise_rejection", True),
        ("s09_physical", "tetra_coherence_frac", True),
    ]
    scorecard = {}
    wins = 0
    ahead = 0
    for bench, metric, hib in checks:
        ph_vals = [s[bench][metric] for s in seeds]
        comp_vals = {name: c[bench][metric] for name, c in comps.items() if bench in c and metric in c[bench]}
        if not comp_vals:
            continue
        res = judge_metric(ph_vals, comp_vals, higher_is_better=hib)
        scorecard[f"{bench}.{metric}"] = res
        if res["verdict"] == "WIN":
            wins += 1
        if res["verdict"] in ("WIN", "AHEAD_WITHIN_SPREAD"):
            ahead += 1

    s04_win = (
        scorecard.get("s04_human.click_f1", {}).get("verdict") in ("WIN", "AHEAD_WITHIN_SPREAD")
        and scorecard.get("s04_human.coda_start_f1", {}).get("verdict") in ("WIN", "AHEAD_WITHIN_SPREAD")
    )
    noise_pass = min(s["real_noise_and_ping"]["overall_rejection"] for s in seeds) >= 0.95
    pos_spread_ms = max(s["s04_human"].get("pos_bias_spread_ms", 0.0) for s in seeds)
    pos_pass = pos_spread_ms < 5.0
    s09_dt_ms = max(s["s09_physical"].get("median_abs_dt_ms", 99.0) for s in seeds)
    s09_pass = s09_dt_ms <= 0.50

    return {
        "all_gates_passed": bool(s04_win and noise_pass and pos_pass and s09_pass),
        "strict_wins": wins,
        "all_seeds_ahead_count": ahead,
        "total_scored_metrics": len(scorecard),
        "gates": {
            "s04_human_beats_competitors": s04_win,
            "real_noise_and_ping_ge_95pct": noise_pass,
            "pos_bias_spread_lt_5ms": pos_pass,
            "s09_tetra_dt_le_0_50ms": s09_pass,
        },
        "scorecard": scorecard,
    }


def run_self_test() -> None:
    assert judge_metric([0.80, 0.81, 0.82], {"c": 0.75})["verdict"] == "WIN"
    assert judge_metric([0.80, 0.81, 0.82], {"c": 0.79})["verdict"] == "AHEAD_WITHIN_SPREAD"
    assert judge_metric([0.80, 0.81, 0.82], {"c": 0.85})["verdict"] == "LOSS"
    assert judge_metric([1.0, 1.0, 1.0], {"c": 1.0})["verdict"] == "TIE_AT_CEILING"
    assert judge_metric([0.4, 0.5, 0.55], {"c": 0.8}, higher_is_better=False)["verdict"] == "WIN"
    default_res = pathlib.Path(__file__).with_name("phasehunter_coda_results.json")
    if default_res.exists():
        v = evaluate_bakeoff(json.loads(default_res.read_text()))
        assert v["all_gates_passed"], f"Expected all 4 gates passed: {v['gates']}"
        assert v["strict_wins"] == 3
        assert v["all_seeds_ahead_count"] == 3
    print("phasehunter_verdict self-test PASSED")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "results_json",
        nargs="?",
        type=pathlib.Path,
        default=pathlib.Path(__file__).with_name("phasehunter_coda_results.json"),
        help="Path to bakeoff_results.json",
    )
    parser.add_argument("--self-test", action="store_true", help="Run unit tests on verdict logic and shipped summary")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        return 0
    verdict = evaluate_bakeoff(json.loads(args.results_json.read_text()))
    print(json.dumps(verdict, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
