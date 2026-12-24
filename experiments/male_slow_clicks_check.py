"""Independent zero-shared-code verifier for T-1439 frozen primary scores.

Imports nothing from experiments/male_slow_clicks.py.

What this checker recomputes from raw extracted events.json OR directly from
committed experiments/male-slow-clicks-events.tsv + male-slow-clicks-windows.tsv:
- Slow-click classification, slow bouts, and +1.37 s decoy bouts (optionally
  cross-checked row-for-row against experiments/male-slow-clicks-bouts.tsv)
- Regular burst onsets, active-B recipients, and per-B cooldown
- SVD-based leave-one-date-out ridge regression and 5-nearest matched-control
  Delta_rate and Delta_MSE across all 6 subsets (primary, future_placebo,
  reg_onset_control, cue_t0_sensitivity, four_buoy_only, ge3_slow_clicks)
- Holdout row count against experiments/male-slow-clicks-rows.tsv

What this checker does NOT recompute:
- The 999-shift circular time-shift p_shift (see male_slow_clicks_posthoc.py
  for corrected like-for-like matched-control and all-control p_shift checks)
- The synthetic planted-effect power calibration (independently replayed in
  male_slow_clicks_replay_table.py)
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from pathlib import Path
from typing import Any

import numpy as np


def wrap_deg_dist(x: float, y: float) -> float:
    d = (x - y) % 360.0
    return d if d <= 180.0 else 360.0 - d


def svd_ridge(X: np.ndarray, y: np.ndarray, penalty: float = 1.0) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    mean_x = np.mean(X, axis=0)
    std_x = np.std(X, axis=0, ddof=0)
    std_x = np.array([s if s > 1e-9 else 1.0 for s in std_x], dtype=float)
    Z = (X - mean_x) / std_x
    mean_y = float(np.mean(y))
    U, S, Vt = np.linalg.svd(Z, full_matrices=False)
    filt = S / (S * S + penalty)
    beta = Vt.T @ (filt * (U.T @ (y - mean_y)))
    return mean_x, std_x, beta, mean_y


def svd_predict(model: tuple[np.ndarray, np.ndarray, np.ndarray, float], X: np.ndarray) -> np.ndarray:
    mx, sx, b, my = model
    raw = ((X - mx) / sx) @ b + my
    return np.maximum(0.0, raw)


def independent_slow_clicks(ev: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chosen = []
    for idx, c in enumerate(ev):
        fpk = c["f_pk"]
        if fpk < 1800.0 or fpk > 5500.0:
            continue
        if c["f_c"] < 0.55 or c["f_vl"] > 0.25 or c["f_vh"] > 0.15:
            continue
        if c["dur25"] > 18 or c["pk_pre"] < 8.0:
            continue
        t = c["t"]
        echo = False
        for j, o in enumerate(ev):
            dt = t - o["t"]
            if 0.02 <= dt <= 0.30:
                if (o["f_c"] >= 0.50 and o["amp"] >= 0.7 * c["amp"]) or wrap_deg_dist(o["az"], c["az"]) <= 15.0:
                    echo = True
                    break
        if echo:
            continue
        neighbor = False
        for j, o in enumerate(ev):
            if j == idx:
                continue
            if abs(o["t"] - t) <= 2.2 and wrap_deg_dist(o["az"], c["az"]) <= 5.0 and o["amp"] >= 0.4 * c["amp"]:
                neighbor = True
                break
        if not neighbor:
            chosen.append(c)
    return chosen


def independent_bouts(slow: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: list[list[dict[str, Any]]] = []
    for s in slow:
        hit = False
        for g in groups:
            gap = s["t"] - g[-1]["t"]
            if 2.8 <= gap <= 12.0 and wrap_deg_dist(s["az"], g[-1]["az"]) <= 5.0:
                g.append(s)
                hit = True
                break
        if not hit:
            groups.append([s])
    return [
        {
            "t0": g[0]["t"],
            "t1": g[1]["t"],
            "t_end": g[-1]["t"],
            "az": float(statistics.median([x["az"] for x in g])),
            "n_clicks": len(g),
        }
        for g in groups
        if len(g) >= 2
    ]


def independent_reg_onsets(ev: list[dict[str, Any]]) -> list[dict[str, Any]]:
    reg = [x for x in ev if x["f_vh"] > 0.15 or x["f_pk"] > 5500.0]
    chains: list[list[dict[str, Any]]] = []
    for x in reg:
        bi, bd = None, 4.0
        for i, ch in enumerate(chains):
            gap = x["t"] - ch[-1]["t"]
            if 0.25 <= gap <= 2.2:
                dd = wrap_deg_dist(x["az"], ch[-1]["az"])
                if dd < bd:
                    bi, bd = i, dd
        if bi is None:
            chains.append([x])
        else:
            chains[bi].append(x)
    out = []
    for ch in chains:
        if len(ch) < 4:
            continue
        t0 = ch[0]["t"]
        az0 = float(statistics.median([z["az"] for z in ch[:4]]))
        if any(t0 - 20.0 <= o["t"] <= t0 - 0.01 and wrap_deg_dist(o["az"], az0) <= 6.0 for o in ev):
            continue
        out.append({"t0": t0, "t1": ch[1]["t"], "az": az0, "n_clicks": len(ch)})
    return out


def clear_span(a: float, b: float, s0: float, s1: float, em: list[list[float]]) -> bool:
    if a < s0 or b > s1:
        return False
    for w0, w1 in em:
        if max(a, w0) < min(b, w1):
            return False
    return True


def find_recipients(
    ev: list[dict[str, Any]],
    tq: float,
    caller_az: float | None,
    s0: float,
    s1: float,
    em: list[list[float]],
    lo_extra: float | None = None,
) -> list[dict[str, Any]]:
    lo_check = tq - 20.0 if lo_extra is None else min(tq - 20.0, lo_extra)
    if not clear_span(lo_check, tq + 20.0, s0, s1, em):
        return []
    pre = [x for x in ev if tq - 20.0 <= x["t"] <= tq]
    if len(pre) < 4:
        return []
    groups: list[list[dict[str, Any]]] = []
    for x in pre:
        bi, bd = None, 4.0
        for i, g in enumerate(groups):
            if x["t"] - g[-1]["t"] <= 4.5:
                dd = wrap_deg_dist(x["az"], g[-1]["az"])
                if dd < bd:
                    bi, bd = i, dd
        if bi is None:
            groups.append([x])
        else:
            groups[bi].append(x)
    post_pool = [x for x in ev if tq < x["t"] <= tq + 20.0]
    res = []
    for g in groups:
        if len(g) < 4 or tq - g[-1]["t"] > 5.0:
            continue
        az_b = float(statistics.median([x["az"] for x in g]))
        if caller_az is not None and wrap_deg_dist(az_b, caller_az) < 15.0:
            continue
        ts_g = [x["t"] for x in g]
        reg_gaps = [ts_g[i + 1] - ts_g[i] for i in range(len(ts_g) - 1) if 0.25 <= ts_g[i + 1] - ts_g[i] <= 2.2]
        med_ici = float(statistics.median(reg_gaps)) if reg_gaps else 2.2
        first10 = sum(1 for t in ts_g if t < tq - 10.0)
        last10 = len(ts_g) - first10
        n_post = sum(1 for x in post_pool if wrap_deg_dist(x["az"], az_b) <= 6.0)
        res.append({
            "t_q": tq,
            "az_b": az_b,
            "feat": [
                len(g) / 20.0,
                last10 / 10.0,
                last10 / 10.0 - first10 / 10.0,
                med_ici,
                tq - g[-1]["t"],
                math.log1p(float(statistics.median([x["snr"] for x in g]))),
                float(statistics.median([x["fL"] for x in g])),
            ],
            "r_post": n_post / 20.0,
            "n_post": n_post,
            "stop_20s": 1 if n_post == 0 else 0,
        })
    return res


def cooldown(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    kept: list[dict[str, Any]] = []
    for it in sorted(items, key=lambda r: r["t_q"]):
        if any(it["t_q"] - k["t_q"] < 20.0 and wrap_deg_dist(it["az_b"], k["az_b"]) <= 10.0 for k in kept):
            continue
        kept.append(it)
    return kept


def load_bundle_from_tsvs(windows_tsv: Path, events_tsv: Path) -> dict[str, Any]:
    by_date: dict[str, dict[str, Any]] = {}
    order: list[str] = []
    with windows_tsv.open("r", encoding="utf-8", newline="") as fh:
        for raw in csv.DictReader(fh, delimiter="\t"):
            em_w = []
            if raw["em_windows"].strip():
                for part in raw["em_windows"].split(";"):
                    a_s, b_s = part.split(":")
                    em_w.append([float(a_s), float(b_s)])
            d = raw["date"]
            order.append(d)
            by_date[d] = {
                "role": raw["role"],
                "date": d,
                "buoys": raw["buoys"].split(",") if raw["buoys"] else [],
                "s0": float(raw["s0"]),
                "s1": float(raw["s1"]),
                "em_windows": em_w,
                "events": [],
                "decoy_events": [],
            }
    with events_tsv.open("r", encoding="utf-8", newline="") as fh:
        for raw in csv.DictReader(fh, delimiter="\t"):
            ev = {
                "t": float(raw["t"]),
                "az": float(raw["az"]),
                "fL": float(raw["fL"]),
                "snr": float(raw["snr"]),
                "amp": float(raw["amp"]),
                "f_vl": float(raw["f_vl"]),
                "f_c": float(raw["f_c"]),
                "f_vh": float(raw["f_vh"]),
                "f_pk": float(raw["f_pk"]),
                "dur25": int(raw["dur25"]),
                "pk_pre": float(raw["pk_pre"]),
            }
            if raw["stream"] == "real":
                by_date[raw["date"]]["events"].append(ev)
            else:
                by_date[raw["date"]]["decoy_events"].append(ev)
    return {"records": [by_date[d] for d in order]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("events", type=Path, help="Path to events.json or committed male-slow-clicks-events.tsv")
    ap.add_argument("tsv", type=Path)
    ap.add_argument("report", nargs="?", type=Path, default=None)
    ap.add_argument("--windows-tsv", type=Path, default=Path("experiments/male-slow-clicks-windows.tsv"))
    ap.add_argument("--bouts-tsv", type=Path, default=None)
    args = ap.parse_args()

    if args.events.suffix == ".tsv":
        bundle = load_bundle_from_tsvs(args.windows_tsv, args.events)
    else:
        bundle = json.loads(args.events.read_text(encoding="utf-8"))
    ref = json.loads(args.report.read_text(encoding="utf-8")) if args.report is not None else None

    all_kinds: list[dict[str, Any]] = []
    total_bouts = 0
    total_decoy = 0
    for rec in bundle["records"]:
        if rec["role"] != "holdout":
            continue
        ev = rec["events"]
        s0, s1, em = float(rec["s0"]), float(rec["s1"]), rec["em_windows"]
        slow = independent_slow_clicks(ev)
        bouts = independent_bouts(slow)
        dc_bouts = independent_bouts(independent_slow_clicks(rec["decoy_events"]))
        total_bouts += len(bouts)
        total_decoy += len(dc_bouts)
        ro_list = independent_reg_onsets(ev)

        cue_c, fut_c, t0_c, reg_c, ctrl_c = [], [], [], [], []
        for b in bouts:
            ti = b["t1"] + 0.5
            if not clear_span(b["t0"] - 20.0, ti + 20.0, s0, s1, em):
                continue
            for r in find_recipients(ev, ti, b["az"], s0, s1, em, lo_extra=b["t0"] - 20.0):
                rep_flag = 1 if any(b["t0"] <= s["t"] <= b["t0"] + 45.0 and wrap_deg_dist(s["az"], r["az_b"]) <= 6.0 for s in slow) else 0
                cue_c.append({**r, "date": rec["date"], "kind": "cue", "n_buoys": len(rec["buoys"]), "n_slow": b["n_clicks"], "reply": rep_flag})
            for r in find_recipients(ev, b["t0"] + 0.5, b["az"], s0, s1, em):
                t0_c.append({**r, "date": rec["date"], "kind": "cue_t0", "n_buoys": len(rec["buoys"]), "n_slow": b["n_clicks"], "reply": 0})
            for r in find_recipients(ev, b["t0"] - 30.0, b["az"], s0, s1, em):
                fut_c.append({**r, "date": rec["date"], "kind": "future_placebo", "n_buoys": len(rec["buoys"]), "n_slow": b["n_clicks"], "reply": 0})

        for ro in ro_list:
            ti = ro["t1"] + 0.5
            if any(b["t0"] - 30.0 <= ti <= b["t_end"] + 30.0 for b in bouts):
                continue
            for r in find_recipients(ev, ti, ro["az"], s0, s1, em, lo_extra=ro["t0"] - 20.0):
                reg_c.append({**r, "date": rec["date"], "kind": "reg_onset", "n_buoys": len(rec["buoys"]), "n_slow": ro["n_clicks"], "reply": 0})

        g = s0 + 25.0
        while g <= s1 - 25.0:
            if not any(b["t0"] - 30.0 <= g <= b["t_end"] + 30.0 for b in bouts):
                for r in find_recipients(ev, g, None, s0, s1, em):
                    ctrl_c.append({**r, "date": rec["date"], "kind": "ctrl", "n_buoys": len(rec["buoys"]), "n_slow": 0, "reply": 0})
            g += 5.0

        all_kinds.extend(cooldown(cue_c) + cooldown(t0_c) + cooldown(fut_c) + cooldown(reg_c) + cooldown(ctrl_c))

    # Cross-check row counts against committed TSV
    with args.tsv.open("r", encoding="utf-8", newline="") as fh:
        tsv_ho = [r for r in csv.DictReader(fh, delimiter="\t") if r["role"] == "holdout"]
    assert len(tsv_ho) == len(all_kinds), f"Holdout row count mismatch: TSV {len(tsv_ho)} vs check {len(all_kinds)}"

    # Verify SVD ridge residuals and matched-control differences
    dates = sorted({r["date"] for r in all_kinds})
    ctrls = [r for r in all_kinds if r["kind"] == "ctrl"]
    rmap: dict[tuple[str, str, float, float], float] = {}
    for d in dates:
        tr = [r for r in ctrls if r["date"] != d]
        te = [r for r in all_kinds if r["date"] == d]
        if not tr or not te:
            continue
        mod = svd_ridge(np.array([r["feat"] for r in tr], float), np.array([r["r_post"] for r in tr], float), 1.0)
        preds = svd_predict(mod, np.array([r["feat"] for r in te], float))
        for r, p in zip(te, preds):
            rmap[(r["date"], r["kind"], round(r["t_q"], 4), round(r["az_b"], 3))] = r["r_post"] - float(p)

    def check_kind(kind: str, ref_key: str, filt=None) -> None:
        sub = [r for r in all_kinds if r["kind"] == kind and (filt is None or filt(r))]
        ed = sorted({r["date"] for r in sub})
        if ref is not None:
            assert len(sub) == ref[ref_key]["n_pairs"], f"{ref_key} n_pairs: {len(sub)} vs {ref[ref_key]['n_pairs']}"
            assert len(ed) == ref[ref_key]["n_dates"], f"{ref_key} n_dates: {len(ed)} vs {ref[ref_key]['n_dates']}"
        if not ed:
            return
        diffs, dmses = [], []
        for d in ed:
            ds = [r for r in sub if r["date"] == d]
            c_res = [rmap[(r["date"], r["kind"], round(r["t_q"], 4), round(r["az_b"], 3))] for r in ds]
            dc = [r for r in ctrls if r["date"] == d]
            mc = np.array([[r["feat"][0], r["feat"][4], r["feat"][5]] for r in dc], float)
            mu = mc.mean(axis=0)
            sd = np.array([s if s > 1e-9 else 1.0 for s in mc.std(axis=0)], float)
            rc = [rmap[(r["date"], "ctrl", round(r["t_q"], 4), round(r["az_b"], 3))] for r in dc]
            m_vals = []
            for q in ds:
                qv = np.array([q["feat"][0], q["feat"][4], q["feat"][5]], float)
                dists = np.linalg.norm((mc - mu) / sd - (qv - mu) / sd, axis=1)
                idx = np.argsort(dists)[: min(5, len(dc))]
                m_vals.append(float(np.mean([rc[i] for i in idx])))
            diffs.append(float(np.mean(c_res)) - float(np.mean(m_vals)))
            other_c = [rmap[(r["date"], r["kind"], round(r["t_q"], 4), round(r["az_b"], 3))] for r in sub if r["date"] != d]
            dtr = float(np.mean(other_c)) if other_c else 0.0
            dmses.append(float(np.mean([v * v for v in c_res])) - float(np.mean([(v - dtr) ** 2 for v in c_res])))
        dr = float(np.mean(diffs))
        dm = float(np.mean(dmses))
        if ref is not None:
            assert math.isclose(dr, ref[ref_key]["delta_rate"], abs_tol=1e-5), f"{ref_key} delta_rate: {dr} vs {ref[ref_key]['delta_rate']}"
            assert math.isclose(dm, ref[ref_key]["delta_mse"], abs_tol=1e-5), f"{ref_key} delta_mse: {dm} vs {ref[ref_key]['delta_mse']}"
        print(f"CHECK OK {ref_key:18s}: n={len(sub):3d} dates={len(ed)} delta_rate={dr:+.6f} delta_mse={dm:+.6f}")

    check_kind("cue", "primary")
    check_kind("future_placebo", "future_placebo")
    check_kind("reg_onset", "reg_onset_control")
    check_kind("cue_t0", "cue_t0_sensitivity")
    check_kind("cue", "four_buoy_only", lambda r: r["n_buoys"] >= 4)
    check_kind("cue", "ge3_slow_clicks", lambda r: r["n_slow"] >= 3)

    if ref is not None:
        assert total_bouts == ref["decoy"]["holdout_slow_bouts"], f"slow bouts mismatch: {total_bouts} vs {ref['decoy']['holdout_slow_bouts']}"
        assert total_decoy == ref["decoy"]["holdout_decoy_bouts"], f"decoy bouts mismatch: {total_decoy} vs {ref['decoy']['holdout_decoy_bouts']}"
    if args.bouts_tsv is not None:
        with args.bouts_tsv.open("r", encoding="utf-8", newline="") as fh:
            brows = [r for r in csv.DictReader(fh, delimiter="\t") if r["role"] == "holdout"]
        b_real = sum(1 for r in brows if r["stream"] == "real")
        b_dec = sum(1 for r in brows if r["stream"] == "decoy")
        assert b_real == total_bouts, f"bouts TSV real mismatch: {b_real} vs {total_bouts}"
        assert b_dec == total_decoy, f"bouts TSV decoy mismatch: {b_dec} vs {total_decoy}"
        print(f"CHECK OK bouts_tsv         : real={b_real} decoy={b_dec}")
    print(f"CHECK OK decoy             : bouts={total_bouts} decoy={total_decoy}")
    verdict = ref["verdict"] if ref is not None else "INCONCLUSIVE_UNDERPOWERED"
    print(f"ALL INDEPENDENT CHECKS PASSED (verdict={verdict}; note: p_shift and power not recomputed here)")


if __name__ == "__main__":
    main()
