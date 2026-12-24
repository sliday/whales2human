#!/usr/bin/env python3
"""Standalone, zero-pickle evaluation & scoring code for PhaseHunter-Coda (PR #296).

Reproduces every matching tolerance, peak-picking rule, and precision/recall/F1/MAE
metric used in the PhaseHunter-Coda exploratory benchmark without `torch.load` or
remote code execution:
  - Default mode: re-scores committed per-window predictions JSON (pure Python stdlib)
    and verifies agreement with the summary metrics in `phasehunter_coda_results.json`.
  - Optional `--onnx` mode: runs local `onnxruntime` inference on a 3.0 s `(3, 3000)`
    envelope `.npy` using `phasehunter_coda_v3.onnx` (no pickle, no remote code).

Usage:
    python3 -I experiments/phasehunter_eval.py --self-test
    python3 -I experiments/phasehunter_eval.py
    python3 -I experiments/phasehunter_eval.py experiments/phasehunter-coda/seed137_per_window_disjoint_sw143a.json
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
from typing import Any

MATCHING_SPEC: dict[str, Any] = {
    "env_rate_hz": 1000.0,
    "window_s": 3.0,
    "window_frames": 3000,
    "click_tol_ms": 15.0,
    "coda_tol_ms": 45.0,
    "click_min_sep_ms": 15,
    "coda_min_sep_ms": 120,
    "phasehunter_click_thr": 0.45,
    "phasehunter_coda_thr": 0.50,
    "phasehunter_coda_presence_thr": 0.50,
    "bermant_click_thr": 0.65,
    "bermant_coda_thr": 0.70,
    "s09_tetra_tol_ms": 2.5,
    "tkeo_refine_half_ms": 3.5,
}


def peaks_from_probs(probs: list[float], thr: float, min_sep: int = 15, max_peaks: int = 40) -> list[float]:
    """Greedy NMS peak picker with 3-point parabolic sub-millisecond refinement (1,000 Hz grid)."""
    raw = [float(v) for v in probs]
    work = list(raw)
    n = len(work)
    out: list[float] = []
    for _ in range(max_peaks):
        if n == 0:
            break
        idx = max(range(n), key=work.__getitem__)
        if work[idx] < thr:
            break
        sub = float(idx)
        if 0 < idx < n - 1:
            y0, y1, y2 = raw[idx - 1], raw[idx], raw[idx + 1]
            denom = y0 - 2.0 * y1 + y2
            if denom < -1e-9:
                delta = 0.5 * (y0 - y2) / denom
                sub += max(-0.5, min(0.5, delta))
        out.append(sub / 1000.0)
        lo = max(0, idx - min_sep)
        hi = min(n, idx + min_sep + 1)
        for k in range(lo, hi):
            work[k] = 0.0
    return sorted(out)


def match_events(pred: list[float], truth: list[float], tol_s: float) -> tuple[int, int, int, list[float]]:
    """One-to-one greedy nearest-neighbor event matcher within `tol_s` seconds."""
    used: set[int] = set()
    errs_ms: list[float] = []
    tp = 0
    for p in sorted(pred):
        best_j = -1
        best_d = tol_s + 1.0
        for j, t in enumerate(truth):
            if j in used:
                continue
            d = abs(p - t)
            if d <= tol_s and d < best_d:
                best_j = j
                best_d = d
        if best_j >= 0:
            used.add(best_j)
            tp += 1
            errs_ms.append(best_d * 1000.0)
    fp = len(pred) - tp
    fn = len(truth) - tp
    return tp, fp, fn, errs_ms


def prf1(tp: int, fp: int, fn: int) -> dict[str, float]:
    prec = tp / max(tp + fp, 1)
    rec = tp / max(tp + fn, 1)
    f1 = (2.0 * tp) / max(2 * tp + fp + fn, 1)
    return {"precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4)}


def score_window_predictions(
    windows: list[dict[str, Any]],
    *,
    click_tol_ms: float = MATCHING_SPEC["click_tol_ms"],
    coda_tol_ms: float = MATCHING_SPEC["coda_tol_ms"],
) -> dict[str, Any]:
    """Compute aggregate and per-stem metrics from per-window prediction records."""
    c_tp = c_fp = c_fn = 0
    s_tp = s_fp = s_fn = 0
    s_errs_ms: list[float] = []
    pos_bins: dict[str, list[float]] = {"early": [], "mid": [], "late": []}
    per_stem: dict[str, dict[str, int]] = {}
    win_occ_tot = {0: 0, 1: 0}
    win_occ_hit = {0: 0, 1: 0}
    distinct_primary: dict[tuple[str, int], dict[str, Any]] = {}
    has_focal = False

    click_tol_s = click_tol_ms / 1000.0
    coda_tol_s = coda_tol_ms / 1000.0

    for w in windows:
        pred_c = [float(x) for x in w["pred_clicks_s"]]
        truth_c = [float(x) for x in w["truth_clicks_s"]]
        pred_s = [float(x) for x in w["pred_starts_s"]]
        truth_s = [float(x) for x in w["truth_starts_s"]]

        ctp, cfp, cfn, _ = match_events(pred_c, truth_c, click_tol_s)
        stp, sfp, sfn, errs = match_events(pred_s, truth_s, coda_tol_s)
        c_tp += ctp
        c_fp += cfp
        c_fn += cfn
        s_tp += stp
        s_fp += sfp
        s_fn += sfn
        s_errs_ms.extend(errs)

        # Optional Focal 0 vs Focal 1 recall breakdown (both window-occurrence and distinct-start denominators)
        f_list = w.get("truth_starts_focal")
        if isinstance(f_list, list) and len(f_list) == len(truth_s):
            has_focal = True
            used_j: set[int] = set()
            for p in sorted(pred_s):
                bj, bd = -1, coda_tol_s + 1.0
                for j, t in enumerate(truth_s):
                    if j in used_j:
                        continue
                    d = abs(p - t)
                    if d <= coda_tol_s and d < bd:
                        bj, bd = j, d
                if bj >= 0:
                    used_j.add(bj)
            c_idx_list = w.get("truth_starts_coda_idx") or list(range(len(truth_s)))
            win_id = str(w.get("win_id", ""))
            stem_k = str(w.get("stem", "unknown"))
            for j, fc_raw in enumerate(f_list):
                fc = 1 if int(fc_raw) >= 1 else 0
                hit = j in used_j
                win_occ_tot[fc] += 1
                if hit:
                    win_occ_hit[fc] += 1
                ci = int(c_idx_list[j])
                if f"_c{ci:03d}_" in win_id:
                    distinct_primary[(stem_k, ci)] = {"focal": fc, "hit": hit}

        stem = str(w.get("stem", "unknown"))
        sr = per_stem.setdefault(
            stem, {"n_windows": 0, "c_tp": 0, "c_fp": 0, "c_fn": 0, "s_tp": 0, "s_fp": 0, "s_fn": 0}
        )
        sr["n_windows"] += 1
        sr["c_tp"] += ctp
        sr["c_fp"] += cfp
        sr["c_fn"] += cfn
        sr["s_tp"] += stp
        sr["s_fp"] += sfp
        sr["s_fn"] += sfn

        for st in truth_s:
            if pred_s:
                d_ms = min(abs(p - st) for p in pred_s) * 1000.0
                if d_ms <= coda_tol_ms:
                    bucket = "early" if st < 1.0 else ("mid" if st < 2.0 else "late")
                    pos_bins[bucket].append(d_ms)

    bin_maes = [sum(v) / len(v) for v in pos_bins.values() if v]
    pos_spread = (max(bin_maes) - min(bin_maes)) if len(bin_maes) >= 2 else 0.0
    click_prf = prf1(c_tp, c_fp, c_fn)
    start_prf = prf1(s_tp, s_fp, s_fn)

    stem_summary = {
        stem: {
            "n_windows": r["n_windows"],
            "click_f1": prf1(r["c_tp"], r["c_fp"], r["c_fn"])["f1"],
            "coda_start_f1": prf1(r["s_tp"], r["s_fp"], r["s_fn"])["f1"],
        }
        for stem, r in sorted(per_stem.items())
    }

    out_report: dict[str, Any] = {
        "n_windows": len(windows),
        "click_tol_ms": click_tol_ms,
        "coda_tol_ms": coda_tol_ms,
        "click_tp": c_tp,
        "click_fp": c_fp,
        "click_fn": c_fn,
        "click_precision": click_prf["precision"],
        "click_recall": click_prf["recall"],
        "click_f1": click_prf["f1"],
        "start_tp": s_tp,
        "start_fp": s_fp,
        "start_fn": s_fn,
        "coda_start_precision": start_prf["precision"],
        "coda_start_recall": start_prf["recall"],
        "coda_start_f1": start_prf["f1"],
        "coda_start_mae_ms": round(sum(s_errs_ms) / len(s_errs_ms), 2) if s_errs_ms else 999.0,
        "pos_bias_spread_ms": round(pos_spread, 2),
        "per_stem": stem_summary,
    }
    if has_focal:
        wo_f0 = win_occ_hit[0] / max(win_occ_tot[0], 1)
        wo_f1 = win_occ_hit[1] / max(win_occ_tot[1], 1)
        out_report["focal_window_occurrence"] = {
            "focal0_hit": win_occ_hit[0],
            "focal0_total": win_occ_tot[0],
            "focal0_recall": round(wo_f0, 4),
            "focal1_hit": win_occ_hit[1],
            "focal1_total": win_occ_tot[1],
            "focal1_recall": round(wo_f1, 4),
            "abs_gap": round(abs(wo_f1 - wo_f0), 4),
        }
        dp_tot = {0: 0, 1: 0}
        dp_hit = {0: 0, 1: 0}
        for v in distinct_primary.values():
            dp_tot[v["focal"]] += 1
            if v["hit"]:
                dp_hit[v["focal"]] += 1
        dp_f0 = dp_hit[0] / max(dp_tot[0], 1)
        dp_f1 = dp_hit[1] / max(dp_tot[1], 1)
        out_report["focal_distinct_start_primary"] = {
            "focal0_hit": dp_hit[0],
            "focal0_total": dp_tot[0],
            "focal0_recall": round(dp_f0, 4),
            "focal1_hit": dp_hit[1],
            "focal1_total": dp_tot[1],
            "focal1_recall": round(dp_f1, 4),
            "abs_gap": round(abs(dp_f1 - dp_f0), 4),
        }
    return out_report


def predict_envelope_onnx(onnx_path: pathlib.Path, env_npy_path: pathlib.Path) -> dict[str, Any]:
    """Optional zero-pickle inference on a `(3, 3000)` float32 envelope `.npy` via ONNX Runtime."""
    import numpy as np
    import onnxruntime as ort

    env = np.load(str(env_npy_path)).astype(np.float32)
    if env.ndim == 2:
        env = env[None, :, :]
    if env.shape[1:] != (3, MATCHING_SPEC["window_frames"]):
        raise ValueError(f"Expected envelope shape (B, 3, 3000), got {env.shape}")
    sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    frame_probs, window_presence = sess.run(None, {"env": env})
    clicks = peaks_from_probs(
        frame_probs[0, 0].tolist(),
        thr=MATCHING_SPEC["phasehunter_click_thr"],
        min_sep=MATCHING_SPEC["click_min_sep_ms"],
    )
    starts = (
        peaks_from_probs(
            frame_probs[0, 1].tolist(),
            thr=MATCHING_SPEC["phasehunter_coda_thr"],
            min_sep=MATCHING_SPEC["coda_min_sep_ms"],
        )
        if float(window_presence[0, 1]) >= MATCHING_SPEC["phasehunter_coda_presence_thr"]
        else []
    )
    return {
        "clicks_s": [round(x, 4) for x in clicks],
        "starts_s": [round(x, 4) for x in starts],
        "coda_start_presence_prob": round(float(window_presence[0, 1]), 4),
    }


def run_self_test() -> None:
    # 1. Parabolic peak refinement
    probs = [0.0] * 100
    probs[49], probs[50], probs[51] = 0.6, 0.9, 0.8
    pks = peaks_from_probs(probs, thr=0.5, min_sep=10)
    assert len(pks) == 1 and 0.050 < pks[0] < 0.0505, f"Unexpected refined peak: {pks}"

    # 2. One-to-one event matching & tolerance boundary
    tp, fp, fn, errs = match_events([0.500, 0.505, 1.200], [0.502, 1.250], tol_s=0.015)
    assert (tp, fp, fn) == (1, 2, 1), f"Unexpected match counts: {(tp, fp, fn)}"
    assert len(errs) == 1 and math.isclose(errs[0], 2.0, abs_tol=1e-6)

    # 3. Aggregate scoring on synthetic windows
    sample_wins = [
        {
            "win_id": "w0",
            "stem": "sw143a_Coda_1",
            "truth_clicks_s": [0.500, 0.700, 0.900],
            "pred_clicks_s": [0.502, 0.699, 0.901],
            "truth_starts_s": [0.500],
            "pred_starts_s": [0.502],
        },
        {
            "win_id": "w1",
            "stem": "sw143a_Coda_2",
            "truth_clicks_s": [2.100, 2.300, 2.500],
            "pred_clicks_s": [2.101, 2.300],
            "truth_starts_s": [2.100],
            "pred_starts_s": [2.104],
        },
    ]
    sc = score_window_predictions(sample_wins)
    assert sc["click_tp"] == 5 and sc["click_fp"] == 0 and sc["click_fn"] == 1
    assert sc["start_tp"] == 2 and sc["coda_start_f1"] == 1.0
    assert math.isclose(sc["coda_start_mae_ms"], 3.0, abs_tol=1e-6)
    assert math.isclose(sc["pos_bias_spread_ms"], 2.0, abs_tol=1e-6)

    # 4. Cross-check shipped v3 encounter-disjoint per-window predictions against summary JSON
    pred_path = pathlib.Path(__file__).parent / "phasehunter-coda" / "seed137_per_window_disjoint_sw143a.json"
    res_path = pathlib.Path(__file__).with_name("phasehunter_coda_results.json")
    if pred_path.exists() and res_path.exists():
        wins = json.loads(pred_path.read_text())
        re_scored = score_window_predictions(wins)
        summary = json.loads(res_path.read_text())
        s137 = next(s for s in summary["phasehunter_seeds"] if s["seed"] == 137)["s04_human"]
        assert re_scored["n_windows"] == s137["n_windows"], "v3 Window count mismatch"
        assert math.isclose(re_scored["click_f1"], s137["click_f1"], abs_tol=1e-4), "v3 Click F1 mismatch"
        assert math.isclose(re_scored["coda_start_f1"], s137["coda_start_f1"], abs_tol=1e-4), "v3 Coda-Start F1 mismatch"
        assert math.isclose(re_scored["coda_start_mae_ms"], s137["coda_start_mae_ms"], abs_tol=0.05), "v3 MAE mismatch"

    print("phasehunter_eval self-test PASSED")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "predictions_json",
        nargs="?",
        type=pathlib.Path,
        default=pathlib.Path(__file__).parent / "phasehunter-coda" / "seed137_per_window_disjoint_sw143a.json",
        help="Path to per-window predictions JSON",
    )
    parser.add_argument("--self-test", action="store_true", help="Run unit tests and shipped prediction cross-check")
    parser.add_argument("--onnx", type=pathlib.Path, default=None, help="Optional path to phasehunter_coda_v3.onnx")
    parser.add_argument("--env-npy", type=pathlib.Path, default=None, help="Envelope .npy for --onnx inference")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    if args.onnx is not None:
        if args.env_npy is None:
            raise SystemExit("--env-npy is required with --onnx")
        print(json.dumps(predict_envelope_onnx(args.onnx, args.env_npy), indent=2))
        return 0

    windows = json.loads(args.predictions_json.read_text())
    report = {
        "matching_spec": MATCHING_SPEC,
        "predictions_file": str(args.predictions_json),
        "scores": score_window_predictions(windows),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
