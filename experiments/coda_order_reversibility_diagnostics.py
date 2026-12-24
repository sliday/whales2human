#!/usr/bin/env python3
"""Post-hoc reproducible diagnostics for T-1852 (coda order & time reversibility).

All five diagnostics in this script are explicitly post-hoc and reported separately
from pre-registered primary outcomes:
  D1. Mathematical proof & empirical audit of greedy left-to-right `strict_no_pm1`
      reversibility bias (why S782M gives p_dir=0.006 under post-collapse reversal
      despite p_dir=0.98 under no_repeat) + unbiased raw-reversal test `collapse(rev(x))`.
  D2. Audit of S28V 2018-2020 borderline RHYTHM_DET asymmetry (p_dir=0.0225;
      MAR|2020-02-23 leave-one-out, ascending AND descending sort ratios, blank LocName).
  D3. Within-click-count rhythm order in S782M (4-click codas only: 100% immune to
      +-1-click miscounts) and transition-step decomposition of RHYTHM_DET.
  D4. Empirical-length planted-rule directional power curves (alpha=0.025) matching
      the real day counts, collapsed lengths, and symbol frequencies of S19A, S782M,
      S28V 2018-2020, and S03.
  D5. Exact single-whale vs cross-whale decomposition of A-B-A triples inside
      S19A All-pooled sequences (`strict_no_pm1`, `COUNT no_repeat`, `RHYTHM_DET`).
  D6. Audit of all 13 days dropped by the `down/shuf < 0.50` repetition-sensitive
      screen (n_down vs n_up counts) and Primary Test 1 & Test 2b sensitivity
      restoring the 12 unsorted days (dropping only BAL 2005-07-22) and all 13 days.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import coda_order_reversibility as primary


def raw_reversal_direction_test(
    raw_seqs_by_day: list[tuple[Any, list[int]]],
    mode: str = "strict_no_pm1",
    n_rev: int = 10000,
    seed: int = 20261223,
) -> dict[str, Any]:
    """Unbiased time-reversibility test for ANY (even asymmetric) collapse operator.

    Under time-reversibility of the raw sequence x_d, collapse(x_d) and
    collapse(rev(x_d)) have identical distributions. Thus, for every ordered pair
    (a, b) with a != b, delta_d(a->b) = N_{collapse(x_d)}(a->b) - N_{collapse(rev(x_d))}(a->b)
    is strictly sign-symmetric under flipping x_d <-> rev(x_d) per day.
    """
    day_fwd: dict[Any, Counter[tuple[Any, Any]]] = defaultdict(Counter)
    day_rev: dict[Any, Counter[tuple[Any, Any]]] = defaultdict(Counter)
    all_pairs: set[tuple[Any, Any]] = set()

    for day, raw in raw_seqs_by_day:
        cf = primary.collapse_sequence(raw, mode)
        cr = primary.collapse_sequence(raw[::-1], mode)
        if len(cf) >= primary.MIN_COLLAPSED:
            for a, b in zip(cf[:-1], cf[1:]):
                day_fwd[day][(a, b)] += 1
                all_pairs.add((a, b))
        if len(cr) >= primary.MIN_COLLAPSED:
            for a, b in zip(cr[:-1], cr[1:]):
                day_rev[day][(a, b)] += 1
                all_pairs.add((a, b))

    days = sorted(set(day_fwd.keys()) | set(day_rev.keys()), key=str)
    pairs = sorted(all_pairs)
    if not days or not pairs:
        return {"days": 0, "T_obs": 0.0, "null_mean": 0.0, "p_rawrev": 1.0, "l1o_min": None, "l1o_max": None}

    p_idx = {p: i for i, p in enumerate(pairs)}
    D = len(days)
    P = len(pairs)
    M = np.zeros((D, P), dtype=np.float64)
    W_day = np.zeros((D, P), dtype=np.float64)

    for di, d in enumerate(days):
        fc = day_fwd[d]
        rc = day_rev[d]
        for p in set(fc.keys()) | set(rc.keys()):
            pi = p_idx[p]
            nf = fc.get(p, 0)
            nr = rc.get(p, 0)
            M[di, pi] = nf - nr
            W_day[di, pi] = nf + nr

    W = W_day.sum(axis=0)
    valid = W > 0
    M = M[:, valid]
    W_day = W_day[:, valid]
    W = W[valid]

    tot = M.sum(axis=0)
    T_obs = float(np.sum((tot ** 2) / W))

    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_rev, D))
    sums = signs @ M
    T_null = np.sum((sums ** 2) / W[None, :], axis=1)
    p_val = float((1 + int(np.sum(T_null >= T_obs - 1e-12))) / (n_rev + 1))

    l1o_list = []
    if D >= 2:
        for drop_i in range(D):
            mask = np.ones(D, dtype=bool)
            mask[drop_i] = False
            Mk = M[mask]
            Wk = W_day[mask].sum(axis=0)
            vk = Wk > 0
            Mk = Mk[:, vk]
            Wk = Wk[vk]
            tk = float(np.sum((Mk.sum(axis=0) ** 2) / Wk))
            sk = signs[:, mask] @ Mk
            tnk = np.sum((sk ** 2) / Wk[None, :], axis=1)
            pk = float((1 + int(np.sum(tnk >= tk - 1e-12))) / (n_rev + 1))
            l1o_list.append((days[drop_i], pk))

    return {
        "days": D,
        "T_obs": T_obs,
        "null_mean": float(np.mean(T_null)),
        "p_rawrev": p_val,
        "l1o_min": min(l1o_list, key=lambda x: x[1]) if l1o_list else None,
        "l1o_max": max(l1o_list, key=lambda x: x[1]) if l1o_list else None,
    }


def _s782m_iso_day(date_str: str) -> str:
    m, d, y = date_str.split("/")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def run_d1_greedy_pm1_bias(
    s782m_recs: list[dict],
    s28v_recs: list[dict],
    s03_recs: list[dict],
) -> None:
    print("\n================ D1. GREEDY strict_no_pm1 REVERSIBILITY BIAS AUDIT ================")
    all_counts = []
    day_lens = []
    for rec in s782m_recs:
        cs = rec["COUNT"]
        day_lens.append(len(cs))
        all_counts.extend(cs)
    vals, cnts = np.unique(all_counts, return_counts=True)
    probs = cnts / cnts.sum()
    print(
        f"  S782M retained days: {len(day_lens)}, raw codas: {len(all_counts)}, "
        f"click dist: { {int(v): round(float(p), 4) for v, p in zip(vals, probs)} }"
    )

    rng = np.random.default_rng(20261223)
    n_trials = 200
    fp_post_025 = 0
    fp_post_010 = 0
    fp_raw_025 = 0
    fp_raw_010 = 0
    post_ps = []
    raw_ps = []
    pair_bias_38 = []
    pair_bias_63 = []
    pair_bias_59 = []

    for t in range(n_trials):
        synth_recs = []
        synth_raw = []
        for di, n in enumerate(day_lens):
            raw = rng.choice(vals, size=n, p=probs).tolist()
            synth_recs.append(dict(seq_id=di, day=di, COUNT=raw, RHYTHM_DET=[]))
            synth_raw.append((di, raw))

        res_post = primary.evaluate_direction(
            synth_recs, "COUNT", "strict_no_pm1", n_rev=2000, seed=20261223 + t
        )
        p_post = res_post["p_dir"]
        post_ps.append(p_post)
        if p_post < 0.025:
            fp_post_025 += 1
        if p_post < 0.01:
            fp_post_010 += 1

        n38 = n83 = n63 = n36 = n59 = n95 = 0
        for rec in synth_recs:
            c = primary.collapse_sequence(rec["COUNT"], "strict_no_pm1")
            if len(c) < primary.MIN_COLLAPSED:
                continue
            for a, b in zip(c[:-1], c[1:]):
                if (a, b) == (3, 8):
                    n38 += 1
                elif (a, b) == (8, 3):
                    n83 += 1
                elif (a, b) == (6, 3):
                    n63 += 1
                elif (a, b) == (3, 6):
                    n36 += 1
                elif (a, b) == (5, 9):
                    n59 += 1
                elif (a, b) == (9, 5):
                    n95 += 1
        pair_bias_38.append(n38 - n83)
        pair_bias_63.append(n63 - n36)
        pair_bias_59.append(n59 - n95)

        res_raw = raw_reversal_direction_test(
            synth_raw, mode="strict_no_pm1", n_rev=2000, seed=20261223 + t
        )
        p_raw = res_raw["p_rawrev"]
        raw_ps.append(p_raw)
        if p_raw < 0.025:
            fp_raw_025 += 1
        if p_raw < 0.01:
            fp_raw_010 += 1

    print(
        f"  Synthetic 100% REVERSIBLE i.i.d. draws matching S782M ({n_trials} trials):\n"
        f"    Post-collapse reversal rev(collapse(x)) : FP@0.025 = {fp_post_025}/{n_trials} ({100*fp_post_025/n_trials:.1f}%), "
        f"FP@0.01 = {fp_post_010}/{n_trials} ({100*fp_post_010/n_trials:.1f}%), median p = {np.median(post_ps):.4f}\n"
        f"      Mean N(3->8)-N(8->3) = {np.mean(pair_bias_38):+.2f} (frac>0: {np.mean(np.array(pair_bias_38)>0):.2f}) | "
        f"Mean N(6->3)-N(3->6) = {np.mean(pair_bias_63):+.2f} (frac>0: {np.mean(np.array(pair_bias_63)>0):.2f}) | "
        f"Mean N(5->9)-N(9->5) = {np.mean(pair_bias_59):+.2f} (frac>0: {np.mean(np.array(pair_bias_59)>0):.2f})\n"
        f"    Unbiased raw reversal collapse(rev(x))  : FP@0.025 = {fp_raw_025}/{n_trials} ({100*fp_raw_025/n_trials:.1f}%), "
        f"FP@0.01 = {fp_raw_010}/{n_trials} ({100*fp_raw_010/n_trials:.1f}%), median p = {np.median(raw_ps):.4f}"
    )

    # Also test a 100% mathematically time-reversible Markov-1 chain matching S782M's
    # exact symmetrized empirical bigram matrix: P_sym(i->j) = S_ij / sum_k S_ik where
    # S = (N_obs + N_obs^T) / 2 satisfies detailed balance pi_i P_sym(i->j) = pi_j P_sym(j->i).
    K = len(vals)
    v2i = {int(v): idx for idx, v in enumerate(vals)}
    N_emp = np.zeros((K, K), dtype=np.float64)
    for rec in s782m_recs:
        cs = rec["COUNT"]
        for a, b in zip(cs[:-1], cs[1:]):
            N_emp[v2i[a], v2i[b]] += 1.0
    S_sym = 0.5 * (N_emp + N_emp.T)
    row_sums = S_sym.sum(axis=1)
    pi_sym = row_sums / row_sums.sum()
    P_sym = S_sym / row_sums[:, None]

    fp_m1_post_025 = fp_m1_post_010 = 0
    fp_m1_raw_025 = fp_m1_raw_010 = 0
    m1_post_ps = []
    m1_raw_ps = []
    m1_38 = []
    m1_63 = []
    m1_59 = []
    rng_m1 = np.random.default_rng(20261224)

    for t in range(n_trials):
        synth_recs = []
        synth_raw = []
        for di, n in enumerate(day_lens):
            st = int(rng_m1.choice(K, p=pi_sym))
            raw = [int(vals[st])]
            for _ in range(n - 1):
                st = int(rng_m1.choice(K, p=P_sym[st]))
                raw.append(int(vals[st]))
            synth_recs.append(dict(seq_id=di, day=di, COUNT=raw, RHYTHM_DET=[]))
            synth_raw.append((di, raw))

        res_post = primary.evaluate_direction(
            synth_recs, "COUNT", "strict_no_pm1", n_rev=2000, seed=20261224 + t
        )
        m1_post_ps.append(res_post["p_dir"])
        if res_post["p_dir"] < 0.025:
            fp_m1_post_025 += 1
        if res_post["p_dir"] < 0.01:
            fp_m1_post_010 += 1

        n38 = n83 = n63 = n36 = n59 = n95 = 0
        for rec in synth_recs:
            c = primary.collapse_sequence(rec["COUNT"], "strict_no_pm1")
            if len(c) < primary.MIN_COLLAPSED:
                continue
            for a, b in zip(c[:-1], c[1:]):
                if (a, b) == (3, 8):
                    n38 += 1
                elif (a, b) == (8, 3):
                    n83 += 1
                elif (a, b) == (6, 3):
                    n63 += 1
                elif (a, b) == (3, 6):
                    n36 += 1
                elif (a, b) == (5, 9):
                    n59 += 1
                elif (a, b) == (9, 5):
                    n95 += 1
        m1_38.append(n38 - n83)
        m1_63.append(n63 - n36)
        m1_59.append(n59 - n95)

        res_raw = raw_reversal_direction_test(
            synth_raw, mode="strict_no_pm1", n_rev=2000, seed=20261224 + t
        )
        m1_raw_ps.append(res_raw["p_rawrev"])
        if res_raw["p_rawrev"] < 0.025:
            fp_m1_raw_025 += 1
        if res_raw["p_rawrev"] < 0.01:
            fp_m1_raw_010 += 1

    print(
        f"  Synthetic 100% REVERSIBLE Symmetrized-Markov-1 matching S782M ({n_trials} trials):\n"
        f"    Post-collapse reversal rev(collapse(x)) : FP@0.025 = {fp_m1_post_025}/{n_trials} ({100*fp_m1_post_025/n_trials:.1f}%), "
        f"FP@0.01 = {fp_m1_post_010}/{n_trials} ({100*fp_m1_post_010/n_trials:.1f}%), median p = {np.median(m1_post_ps):.4f}\n"
        f"      Mean N(3->8)-N(8->3) = {np.mean(m1_38):+.2f} (frac>0: {np.mean(np.array(m1_38)>0):.2f}) | "
        f"Mean N(6->3)-N(3->6) = {np.mean(m1_63):+.2f} (frac>0: {np.mean(np.array(m1_63)>0):.2f}) | "
        f"Mean N(5->9)-N(9->5) = {np.mean(m1_59):+.2f} (frac>0: {np.mean(np.array(m1_59)>0):.2f})\n"
        f"    Unbiased raw reversal collapse(rev(x))  : FP@0.025 = {fp_m1_raw_025}/{n_trials} ({100*fp_m1_raw_025/n_trials:.1f}%), "
        f"FP@0.01 = {fp_m1_raw_010}/{n_trials} ({100*fp_m1_raw_010/n_trials:.1f}%), median p = {np.median(m1_raw_ps):.4f}"
    )

    print("  Real data unbiased raw-reversal test `collapse_strict_no_pm1(x)` vs `collapse_strict_no_pm1(rev(x))` (10,000 whole-day flips):")
    for name, recs, day_fn in [
        ("S782M (calendar day)", s782m_recs, lambda r: _s782m_iso_day(r["day"][1])),
        ("S782M ((loc, date))", s782m_recs, lambda r: r["day"]),
        ("S28V 2018-2020 (calendar day)", s28v_recs, lambda r: r["day"][1]),
        ("S03 Galápagos (calendar day)", s03_recs, lambda r: r["day"]),
    ]:
        raw_in = [(day_fn(rec), rec["COUNT"]) for rec in recs]
        res = raw_reversal_direction_test(raw_in, mode="strict_no_pm1", n_rev=10000, seed=20261223)
        l1o_str = (
            f"[{res['l1o_min'][1]:.4f} (-{res['l1o_min'][0]}), {res['l1o_max'][1]:.4f} (-{res['l1o_max'][0]})]"
            if res["l1o_min"]
            else "N/A"
        )
        print(
            f"    {name:30s}: days={res['days']}, T_obs={res['T_obs']:.2f} vs null={res['null_mean']:.2f}, "
            f"p_rawrev={res['p_rawrev']:.4f}, L1O={l1o_str}"
        )


def run_d2_s28v_audit(s28v_path: Path) -> None:
    print("\n================ D2. S28V 2018-2020 AUDIT (ASC/DESC SORT, MAR|2020-02-23, BLANK LOC) ================")
    rows = primary._read_xlsx_sheet(s28v_path, "FULL")
    by_key: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row_idx, r in enumerate(rows, 2):
        y_str, m_str, d_str, n_str = (
            r.get("Year", "").strip(),
            r.get("Month", "").strip(),
            r.get("Day", "").strip(),
            r.get("NumClicks", "").strip(),
        )
        if not (y_str and m_str and d_str and n_str):
            continue
        year, month, day, n = int(float(y_str)), int(float(m_str)), int(float(d_str)), int(float(n_str))
        if not (2018 <= year <= 2020) or n < 3:
            continue
        gaps = primary._extract_ici_gaps(r, n, prefix="ICI")
        if gaps is None:
            continue
        loc = r.get("LocName", "").strip() or "no_place"
        date_iso = f"{year:04d}-{month:02d}-{day:02d}"
        by_key[(loc, date_iso)].append(
            dict(n_clicks=n, rhythm=primary.rhythm_det_symbol(n, gaps), fvunit=r.get("FVUnit", "").strip())
        )

    by_date_locs: dict[str, list[tuple[str, int]]] = defaultdict(list)
    asc_flags = []
    desc_flags = []
    pair_9_10_by_day = []
    mar_detail = None

    for key in sorted(by_key, key=lambda kv: (kv[1], kv[0])):
        loc, dt = key
        items = by_key[key]
        by_date_locs[dt].append((loc, len(items)))
        if len(items) < 20:
            continue
        arr = np.array([x["n_clicks"] for x in items], dtype=np.int64)
        n = len(arr)
        if arr.max() == arr.min():
            continue
        cnts = Counter(arr.tolist())
        same_pairs = sum(v * (v - 1) for v in cnts.values())
        exact_shuf = (n * (n - 1) - same_pairs) / (2.0 * n * (n - 1))
        obs_down = float(np.mean(arr[1:] < arr[:-1]))
        obs_up = float(np.mean(arr[1:] > arr[:-1]))
        r_down = obs_down / exact_shuf
        r_up = obs_up / exact_shuf
        if r_down < 0.50:
            asc_flags.append((key, n, r_down, r_up))
        if r_up < 0.50:
            desc_flags.append((key, n, r_down, r_up))

        rseq = primary.collapse_sequence([x["rhythm"] for x in items], "no_repeat")
        n_9_10 = n_10_9 = 0
        if len(rseq) >= 8:
            n_9_10 = sum(1 for a, b in zip(rseq[:-1], rseq[1:]) if a == (9, "E") and b == (10, "E"))
            n_10_9 = sum(1 for a, b in zip(rseq[:-1], rseq[1:]) if a == (10, "E") and b == (9, "E"))
            if n_9_10 + n_10_9 > 0:
                pair_9_10_by_day.append((key, n_9_10, n_10_9, r_down, r_up))
        if key == ("MAR", "2020-02-23"):
            cseq = primary.collapse_sequence([x["n_clicks"] for x in items], "no_repeat")
            c_up = sum(1 for a, b in zip(cseq[:-1], cseq[1:]) if b > a)
            c_dn = sum(1 for a, b in zip(cseq[:-1], cseq[1:]) if b < a)
            mar_detail = (n, obs_down, obs_up, exact_shuf, r_down, r_up, c_up, c_dn, n_9_10, n_10_9)

    multi_loc_dates = {dt: v for dt, v in by_date_locs.items() if len(v) > 1}
    blank_dates = {dt: v for dt, v in by_date_locs.items() if any(loc == "no_place" for loc, _ in v)}
    print(f"  Multi-island calendar dates in S28V 2018-2020: {multi_loc_dates}")
    print(
        f"  Blank-LocName dates in S28V 2018-2020 (count={len(blank_dates)}): "
        f"overlap with named LocName = {[dt for dt in blank_dates if len(by_date_locs[dt]) > 1]}"
    )
    print(f"  Ascending-sort flags (exact down/shuf < 0.50): {len(asc_flags)}")
    for k, n, rd, ru in asc_flags:
        print(f"    ASC  {k}: n={n}, down/shuf={rd:.3f}, up/shuf={ru:.3f}")
    print(f"  Descending-sort flags (exact up/shuf < 0.50): {len(desc_flags)}")
    for k, n, rd, ru in desc_flags:
        print(f"    DESC {k}: n={n}, down/shuf={rd:.3f}, up/shuf={ru:.3f}")
    if mar_detail:
        n, od, ou, es, rd, ru, cu, cd, n910, n109 = mar_detail
        print(
            f"  MAR|2020-02-23 detail: n={n}, obs_down={od:.3f}, obs_up={ou:.3f}, exact_shuf={es:.3f}, "
            f"down/shuf={rd:.3f}, up/shuf={ru:.3f} | collapsed COUNT steps up={cu} vs down={cd} | "
            f"(9,'E')->(10,'E')={n910} vs (10,'E')->(9,'E')={n109}"
        )
    gt = sum(1 for _, a, b, _, _ in pair_9_10_by_day if b > a)
    lt = sum(1 for _, a, b, _, _ in pair_9_10_by_day if a > b)
    eq = sum(1 for _, a, b, _, _ in pair_9_10_by_day if a == b)
    print(
        f"  Days with (9,'E')<->(10,'E') transitions ({len(pair_9_10_by_day)} days): "
        f"10E->9E > 9E->10E on {gt} days, reverse on {lt} days, tied on {eq} days:"
    )
    for k, a, b, rd, ru in sorted(pair_9_10_by_day, key=lambda x: -abs(x[1] - x[2]))[:8]:
        print(f"    {k}: 9E->10E={a}, 10E->9E={b} (diff={a-b:+d}, down/shuf={rd:.2f}, up/shuf={ru:.2f})")


def run_d3_s782m_rhythm_decomp(s782m_recs: list[dict]) -> None:
    print("\n================ D3. S782M RHYTHM_DET DECOMPOSITION (IMMUNE TO +-1 CLICK MISCOUNTS) ================")
    same_c = pm1_c = ge2_c = 0
    aba_same_c = aba_pm1_c = aba_ge2_c = 0
    tot_tr = tot_aba = 0
    four_click_recs = []

    for rec in s782m_recs:
        rseq = primary.collapse_sequence(rec["RHYTHM_DET"], "no_repeat")
        if len(rseq) >= primary.MIN_COLLAPSED:
            for a, b in zip(rseq[:-1], rseq[1:]):
                d = abs(a[0] - b[0])
                tot_tr += 1
                if d == 0:
                    same_c += 1
                elif d == 1:
                    pm1_c += 1
                else:
                    ge2_c += 1
            for i in range(1, len(rseq) - 1):
                if rseq[i - 1] == rseq[i + 1]:
                    tot_aba += 1
                    d = abs(rseq[i][0] - rseq[i - 1][0])
                    if d == 0:
                        aba_same_c += 1
                    elif d == 1:
                        aba_pm1_c += 1
                    else:
                        aba_ge2_c += 1

        # 4-click codas only (shape letters E, L0, L1, L2) — 100% immune to +-1-click miscounts
        shapes4 = [sym[1] for sym in rec["RHYTHM_DET"] if sym[0] == 4]
        if len(shapes4) >= primary.MIN_RAW:
            four_click_recs.append(
                dict(
                    seq_id=rec["seq_id"],
                    day=_s782m_iso_day(rec["day"][1]),
                    SHAPE4=shapes4,
                )
            )

    print(
        f"  S782M RHYTHM_DET transitions (n={tot_tr}): same-click-count={same_c} ({100*same_c/tot_tr:.1f}%), "
        f"+-1-click={pm1_c} ({100*pm1_c/tot_tr:.1f}%), >=2-click={ge2_c} ({100*ge2_c/tot_tr:.1f}%)"
    )
    print(
        f"  S782M RHYTHM_DET A-B-A triples (n={tot_aba}): same-click-count={aba_same_c} ({100*aba_same_c/tot_aba:.1f}%), "
        f"+-1-click={aba_pm1_c} ({100*aba_pm1_c/tot_aba:.1f}%), >=2-click={aba_ge2_c} ({100*aba_ge2_c/tot_aba:.1f}%)"
    )

    for blk in (10, 4):
        res = primary.evaluate_order(
            four_click_recs, "SHAPE4", "no_repeat", block=blk, n_shuf=1000, seed=20261223
        )
        print(
            f"  S782M 4-click-only shape (BLOCK={blk:2d}): days={res['n_days']}, seqs={res['n_seqs']}, "
            f"syms={res['n_sym']}, triples={res['n_triples']} | "
            f"ABA={res['obs_aba']:.4f} vs {res['null_aba']:.4f} "
            f"(exc={res['aba_excess']:+.4f}, z={res['aba_z']:+.2f}, p={res['p_aba']:.4f}) | "
            f"LZ_gain={res['lz_gain']:+.4f} (z={res['lz_z']:+.2f}, p={res['p_lz']:.4f}) | "
            f"H2_gain={res['bi_gain']:+.4f} (p={res['p_bi']:.4f}) | "
            f"L1O min ABA={res['l1o_aba_min']:+.4f}, min LZ={res['l1o_lz_min']:+.4f}"
        )

    res_dir = primary.evaluate_direction(
        four_click_recs, "SHAPE4", "no_repeat", n_rev=10000, seed=20261223
    )
    print(
        f"  S782M 4-click-only shape direction: days={res_dir['n_days']}, tr={res_dir['n_trans']}, "
        f"T_obs={res_dir['t_obs']:.2f} vs {res_dir['t_null_mean']:.2f}, p_dir={res_dir['p_dir']:.4f}, "
        f"L1O=[{res_dir['l1o_p_range'][0]:.4f}, {res_dir['l1o_p_range'][1]:.4f}]"
    )


def empirical_power_curve(
    day_seqs: list[tuple[Any, list[Any]]],
    q_grid=(0.05, 0.10, 0.15, 0.20, 0.25, 0.30),
    n_trials: int = 100,
    n_rev: int = 1000,
    seed: int = 20261223,
) -> dict[float, float]:
    """Plant a directed 3-symbol cycle on exact empirical day counts, sequence lengths, and symbol frequencies."""
    all_syms = [x for _, s in day_seqs for x in s]
    counts = Counter(all_syms)
    top3 = [k for k, _ in counts.most_common(3)]
    if len(top3) < 3:
        return {q: 0.0 for q in q_grid}
    cyc = {top3[0]: top3[1], top3[1]: top3[2], top3[2]: top3[0]}
    vocab = list(counts.keys())
    probs = np.array([counts[v] for v in vocab], dtype=np.float64)
    probs /= probs.sum()
    day_lens = [(d, len(s)) for d, s in day_seqs]

    rng = np.random.default_rng(seed)
    out = {}
    for q in q_grid:
        hits = 0
        for t in range(n_trials):
            sim_recs = []
            for idx, (d, L) in enumerate(day_lens):
                seq = []
                prev = vocab[int(rng.choice(len(vocab), p=probs))]
                seq.append(prev)
                for _ in range(L - 1):
                    if prev in cyc and rng.random() < q:
                        nxt = cyc[prev]
                    else:
                        while True:
                            nxt = vocab[int(rng.choice(len(vocab), p=probs))]
                            if nxt != prev:
                                break
                    seq.append(nxt)
                    prev = nxt
                sim_recs.append(dict(seq_id=idx, day=d, SYM=seq))
            res = primary.evaluate_direction(
                sim_recs, "SYM", "no_repeat", n_rev=n_rev, seed=seed + int(q * 1000) + t
            )
            if res["p_dir"] < 0.025:
                hits += 1
        out[q] = hits / n_trials
    return out


def run_d4_empirical_power(
    s19a_whale: list[dict],
    s19a_focal: list[dict],
    s782m_recs: list[dict],
    s28v_recs: list[dict],
    s03_recs: list[dict],
) -> None:
    print("\n================ D4. EMPIRICAL-MATCHED DIRECTIONAL POWER CURVES (alpha=0.025, 100 trials/q) ================")

    def prep(recs: list[dict], alphabet: str, day_fn) -> list[tuple[Any, list[Any]]]:
        out = []
        for rec in recs:
            c = primary.collapse_sequence(rec[alphabet], "no_repeat")
            if len(c) >= primary.MIN_COLLAPSED:
                out.append((day_fn(rec), c))
        return out

    targets = [
        ("S19A by-Whale (COUNT no_repeat)", prep(s19a_whale, "COUNT", lambda r: r["day"])),
        ("S19A by-Whale (RHYTHM_DET no_repeat)", prep(s19a_whale, "RHYTHM_DET", lambda r: r["day"])),
        ("S19A Focal==1 (COUNT no_repeat)", prep(s19a_focal, "COUNT", lambda r: r["day"])),
        ("S19A Focal==1 (RHYTHM_DET no_repeat)", prep(s19a_focal, "RHYTHM_DET", lambda r: r["day"])),
        ("S782M Med (COUNT no_repeat)", prep(s782m_recs, "COUNT", lambda r: _s782m_iso_day(r["day"][1]))),
        ("S28V 2018-2020 (COUNT no_repeat)", prep(s28v_recs, "COUNT", lambda r: r["day"][1])),
        ("S03 Galápagos (COUNT no_repeat)", prep(s03_recs, "COUNT", lambda r: r["day"])),
    ]

    for name, seqs in targets:
        n_days = len(set(d for d, _ in seqs))
        n_tr = sum(len(s) - 1 for _, s in seqs)
        pw = empirical_power_curve(seqs, q_grid=(0.05, 0.10, 0.15, 0.20, 0.25, 0.30), n_trials=100, n_rev=1000)
        pstr = " | ".join(f"q={int(q*100)}%: {100*v:.0f}%" for q, v in pw.items())
        print(f"  {name:38s} (days={n_days:2d}, tr={n_tr:4d}): {pstr}")


def run_d5_s19a_pooled_triple_origin(s19a_path: Path) -> None:
    print("\n================ D5. S19A ALL-POOLED A-B-A TRIPLE SPEAKER DECOMPOSITION ================")
    raw = []
    with s19a_path.open(encoding="utf-8-sig", newline="") as f:
        for row_idx, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"].strip()
            if tag == "sw133b":
                continue
            day = primary._parse_s19a_date(r["Date"])
            raw.append((day, tag, row_idx, r))

    tag_counts = Counter((day, tag) for day, tag, _, _ in raw)
    best_tag: dict[str, str] = {}
    for (day, tag), cnt in sorted(tag_counts.items()):
        if day not in best_tag or cnt > tag_counts[(day, best_tag[day])]:
            best_tag[day] = tag

    by_day: dict[str, list[dict]] = defaultdict(list)
    for day, tag, row_idx, r in raw:
        if tag != best_tag[day]:
            continue
        n = int(float(r["nClicks"]))
        tsto = float(r["TsTo"])
        if n < 3 or not math.isfinite(tsto):
            continue
        gaps = primary._extract_ici_gaps(r, n, prefix="ICI")
        if gaps is None:
            continue
        by_day[day].append(
            dict(
                order=(tsto, row_idx),
                COUNT=n,
                RHYTHM_DET=primary.rhythm_det_symbol(n, gaps),
                whale=str(r.get("Whale", "")).strip(),
                focal=str(r.get("Focal", "")).strip() in ("1", "1.0", "TRUE", "True", "true"),
            )
        )
    for seq in by_day.values():
        seq.sort(key=lambda x: x["order"])

    for mode_name, alph, strict in [
        ("COUNT strict_no_pm1", "COUNT", True),
        ("COUNT no_repeat", "COUNT", False),
        ("RHYTHM_DET no_repeat", "RHYTHM_DET", False),
    ]:
        tot_triples = tot_aba = 0
        aba_same = aba_alt = aba_oth = 0
        non_same = non_alt = non_oth = 0

        for day in sorted(by_day):
            rows = by_day[day]
            if len(rows) < primary.MIN_RAW:
                continue
            kept = []
            for r in rows:
                sym = r[alph]
                w = r["whale"]
                if not kept:
                    kept.append((sym, w))
                else:
                    prev_sym = kept[-1][0]
                    if strict:
                        if abs(sym - prev_sym) > 1:
                            kept.append((sym, w))
                    else:
                        if sym != prev_sym:
                            kept.append((sym, w))
            if len(kept) < primary.MIN_COLLAPSED:
                continue
            for i in range(1, len(kept) - 1):
                s0, w0 = kept[i - 1]
                s1, w1 = kept[i]
                s2, w2 = kept[i + 1]
                tot_triples += 1
                is_aba = s0 == s2
                if is_aba:
                    tot_aba += 1
                    if w0 == w1 == w2:
                        aba_same += 1
                    elif w0 == w2 and w0 != w1:
                        aba_alt += 1
                    else:
                        aba_oth += 1
                else:
                    if w0 == w1 == w2:
                        non_same += 1
                    elif w0 == w2 and w0 != w1:
                        non_alt += 1
                    else:
                        non_oth += 1

        tot_same = aba_same + non_same
        tot_alt = aba_alt + non_alt
        tot_oth = aba_oth + non_oth
        print(f"  [{mode_name}] total triples={tot_triples}, A-B-A={tot_aba} ({100*tot_aba/tot_triples:.1f}%):")
        print(
            f"    Inside A-B-A ({tot_aba}): "
            f"same-whale (W-W-W) = {aba_same} ({100*aba_same/tot_aba:.1f}%), "
            f"two-whale alternating (W1-W2-W1) = {aba_alt} ({100*aba_alt/tot_aba:.1f}%), "
            f"other multi-whale = {aba_oth} ({100*aba_oth/tot_aba:.1f}%)"
        )
        print(
            f"    Conditional A-B-A rate by speaker pattern: "
            f"W-W-W = {aba_same}/{tot_same} ({100*aba_same/tot_same:.1f}%), "
            f"W1-W2-W1 = {aba_alt}/{tot_alt} ({100*aba_alt/tot_alt:.1f}%), "
            f"other multi = {aba_oth}/{tot_oth} ({100*aba_oth/tot_oth:.1f}%)"
        )


def _load_unfiltered_candidates(paths: dict[str, Path]) -> tuple[list[dict], list[dict], list[dict]]:
    """Load all >=20-coda candidate day sequences for S782M, S28V 2018-2020, and S03 WITHOUT down/shuf exclusion."""
    # 1. S782M
    s782m_by_day: dict[tuple, list[dict]] = defaultdict(list)
    with paths["S782M/mediterranean_codas.csv"].open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("codacontam") != "clean":
                continue
            try:
                n = int(float(r["nclicks"]))
                cnum = int(float(r["codanum"]))
            except (ValueError, TypeError):
                continue
            if n < 3:
                continue
            gaps = primary._extract_ici_gaps(r, n, prefix="ICI")
            if gaps is None:
                continue
            key = (str(r["loc"]).strip(), str(r["date"]).strip())
            s782m_by_day[key].append(
                dict(order=cnum, day=key, n_clicks=n, rhythm=primary.rhythm_det_symbol(n, gaps))
            )
    s782m_all = []
    for key in sorted(s782m_by_day):
        codas = sorted(s782m_by_day[key], key=lambda x: x["order"])
        if len(codas) >= primary.MIN_RAW:
            s782m_all.append(
                dict(
                    seq_id=key,
                    day=key,
                    COUNT=[c["n_clicks"] for c in codas],
                    RHYTHM_DET=[c["rhythm"] for c in codas],
                )
            )

    # 2. S28V 2018-2020
    s28v_by_day: dict[tuple, list[dict]] = defaultdict(list)
    for row_idx, r in enumerate(primary._read_xlsx_sheet(paths["S28V/rsos211737_si_002.xlsx"], "FULL"), 2):
        y_s, m_s, d_s, n_s = (
            r.get("Year", "").strip(),
            r.get("Month", "").strip(),
            r.get("Day", "").strip(),
            r.get("NumClicks", "").strip(),
        )
        if not (y_s and m_s and d_s and n_s):
            continue
        try:
            yr, mo, dy, n = int(float(y_s)), int(float(m_s)), int(float(d_s)), int(float(n_s))
        except ValueError:
            continue
        if not (2018 <= yr <= 2020) or n < 3:
            continue
        gaps = primary._extract_ici_gaps(r, n, prefix="ICI")
        if gaps is None:
            continue
        loc = r.get("LocName", "").strip() or "no_place"
        dt = f"{yr:04d}-{mo:02d}-{dy:02d}"
        key = (loc, dt)
        s28v_by_day[key].append(
            dict(order=row_idx, day=key, n_clicks=n, rhythm=primary.rhythm_det_symbol(n, gaps))
        )
    s28v_all = []
    for key in sorted(s28v_by_day):
        codas = s28v_by_day[key]
        if len(codas) >= primary.MIN_RAW:
            s28v_all.append(
                dict(
                    seq_id=key,
                    day=key,
                    COUNT=[c["n_clicks"] for c in codas],
                    RHYTHM_DET=[c["rhythm"] for c in codas],
                )
            )

    # 3. S03
    s03_by_day: dict[tuple, list[dict]] = defaultdict(list)
    with paths["S03/codasp.galapagos.20260423.csv"].open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        ici_cols = sorted(
            [c for c in (reader.fieldnames or []) if c.startswith("ICI") and c[3:].isdigit()],
            key=lambda c: int(c[3:]),
        )
        for row_idx, r in enumerate(reader, 2):
            day_str = str(r.get("date", "")).strip()
            if not day_str:
                continue
            gaps = []
            for c in ici_cols:
                v = r.get(c, "")
                if v is None or str(v).strip() in ("", "NA", "0", "0.0"):
                    continue
                g = float(v)
                if math.isfinite(g) and g > 0.0:
                    gaps.append(g)
            n = len(gaps) + 1
            if n < 3:
                continue
            strict_gaps = primary._extract_ici_gaps(r, n, prefix="ICI")
            if strict_gaps is None:
                continue
            pref, cnum = primary._num_suffix(r.get("codanum", str(row_idx)))
            s03_by_day[(day_str, pref)].append(
                dict(order=(cnum, row_idx), day=day_str, n_clicks=n, rhythm=primary.rhythm_det_symbol(n, strict_gaps))
            )
    s03_all = []
    for key in sorted(s03_by_day):
        codas = sorted(s03_by_day[key], key=lambda x: x["order"])
        if len(codas) >= primary.MIN_RAW:
            s03_all.append(
                dict(
                    seq_id=key,
                    day=codas[0]["day"],
                    COUNT=[c["n_clicks"] for c in codas],
                    RHYTHM_DET=[c["rhythm"] for c in codas],
                )
            )
    return s782m_all, s28v_all, s03_all


def run_d6_restored_days_sensitivity(
    paths: dict[str, Path],
    excl_s782m: list[tuple],
    excl_s28v: list[tuple],
    excl_s03: list[tuple],
) -> None:
    print("\n================ D6. AUDIT OF 13 DROPPED DAYS & RESTORED-DAYS SENSITIVITY ================")
    s782m_all, s28v_all, s03_all = _load_unfiltered_candidates(paths)

    dropped_sets = [
        ("S782M", s782m_all, {k for k, _, _ in excl_s782m}),
        ("S28V 2018-2020", s28v_all, {k for k, _, _ in excl_s28v}),
        ("S03 Galápagos", s03_all, {k for k, _, _ in excl_s03}),
    ]

    print("  Step counts (down vs up vs same) on all 13 days dropped by down/shuf < 0.50:")
    for cname, recs, dkeys in dropped_sets:
        for rec in recs:
            if rec["seq_id"] not in dkeys:
                continue
            arr = np.asarray(rec["COUNT"], dtype=np.int64)
            n = len(arr)
            n_dn = int(np.sum(arr[1:] < arr[:-1]))
            n_up = int(np.sum(arr[1:] > arr[:-1]))
            n_eq = int(np.sum(arr[1:] == arr[:-1]))
            cnts = Counter(arr.tolist())
            same_pairs = sum(v * (v - 1) for v in cnts.values())
            exact_shuf = (n * (n - 1) - same_pairs) / (2.0 * n * (n - 1))
            r_dn = (n_dn / (n - 1)) / exact_shuf
            r_up = (n_up / (n - 1)) / exact_shuf
            dn_share = n_dn / (n_dn + n_up) if (n_dn + n_up) > 0 else float("nan")
            print(
                f"    {cname:15s} {str(rec['seq_id']):28s}: n={n:3d} | down={n_dn:2d}, up={n_up:2d}, same={n_eq:3d} "
                f"| down/(down+up)={dn_share:.3f} | down/shuf={r_dn:.3f}, up/shuf={r_up:.3f}"
            )

    # Sensitivity A: Restore the 12 unsorted days (drop ONLY BAL 7/22/2005 which has 0 down steps)
    # Sensitivity B: Restore all 13 days (zero exclusion)
    for label, drop_bal05 in [
        ("RESTORE 12 UNSORTED DAYS (drop only BAL 7/22/2005)", True),
        ("RESTORE ALL 13 DAYS (no down/shuf exclusion)", False),
    ]:
        print(f"\n  --- {label} ---")
        s7_use = [r for r in s782m_all if not (drop_bal05 and r["seq_id"] == ("BAL", "7/22/2005"))]
        colls = [
            ("S782M Mediterranean", s7_use, lambda r: _s782m_iso_day(r["day"][1])),
            ("S28V Caribbean 2018-2020", s28v_all, lambda r: r["day"][1]),
            ("S03 Galápagos", s03_all, lambda r: r["day"]),
        ]
        p1_list = []
        for idx, (cname, recs, day_fn) in enumerate(colls):
            res = primary.evaluate_order(
                recs, "COUNT", "strict_no_pm1", block=primary.BLOCK_PRIMARY, n_shuf=primary.N_SHUF, seed=primary.SEED + 600 + idx
            )
            p1_list.append((cname, res))
            print(
                f"    P1 {cname:24s}: days={res['n_days']:2d}, seqs={res['n_seqs']:2d}, syms={res['n_sym']:3d}, triples={res['n_triples']:3d} | "
                f"ABA={res['obs_aba']:.4f} vs {res['null_aba']:.4f} (exc={res['aba_excess']:+.4f}, z={res['aba_z']:+.2f}, p={res['p_aba']:.4f}, L1O_min={res['l1o_aba_min']:+.4f}) | "
                f"LZ_gain={res['lz_gain']:+.4f} (z={res['lz_z']:+.2f}, p={res['p_lz']:.4f}, L1O_min={res['l1o_lz_min']:+.4f}) | "
                f"H2_gain={res['bi_gain']:+.4f} (p={res['p_bi']:.4f})"
            )

        # Equal-collection pool across all 3 collections
        obs_aba_pool = float(np.mean([r["obs_aba"] for _, r in p1_list]))
        null_aba_pool = np.mean([r["null_aba_draws"] for _, r in p1_list], axis=0)
        exc_aba_pool = obs_aba_pool - float(null_aba_pool.mean())
        p_aba_pool = (1 + int(np.sum(null_aba_pool >= obs_aba_pool - 1e-12))) / (primary.N_SHUF + 1)

        obs_lz_pool = float(np.mean([r["obs_lz"] for _, r in p1_list]))
        null_lz_pool = np.mean([r["null_lz_draws"] for _, r in p1_list], axis=0)
        gain_lz_pool = float(null_lz_pool.mean()) - obs_lz_pool
        p_lz_pool = (1 + int(np.sum(null_lz_pool <= obs_lz_pool + 1e-12))) / (primary.N_SHUF + 1)

        indiv_pass = sum(
            1
            for _, r in p1_list
            if r["aba_excess"] > 0 and r["lz_gain"] > 0 and r["p_aba"] <= 0.025 and r["p_lz"] <= 0.025
        )
        all_l1o = all(r["l1o_aba_min"] > 0 and r["l1o_lz_min"] > 0 for _, r in p1_list)
        if exc_aba_pool > 0 and p_aba_pool <= 0.01 and gain_lz_pool > 0 and p_lz_pool <= 0.01 and indiv_pass >= 2 and all_l1o:
            verdict = "Reversible order holds"
        elif (exc_aba_pool <= 0 and gain_lz_pool <= 0) or all(r["p_aba"] > 0.05 and r["p_lz"] > 0.05 for _, r in p1_list):
            verdict = "Order fails"
        else:
            verdict = "Inconclusive"
        print(
            f"    P1 EQUAL-COLLECTION POOL    : ABA_exc={exc_aba_pool:+.4f} (p={p_aba_pool:.4f}) | "
            f"LZ_gain={gain_lz_pool:+.4f} (p={p_lz_pool:.4f}) | indiv_pass={indiv_pass}/3 | Verdict={verdict}"
        )

        # Primary Test 2b direction checks with restored days
        for idx, (cname, recs, day_fn) in enumerate(colls):
            dc_nr = primary.evaluate_direction(recs, "COUNT", "no_repeat", seed=primary.SEED + 620 + 3 * idx)
            dc_st = primary.evaluate_direction(recs, "COUNT", "strict_no_pm1", seed=primary.SEED + 621 + 3 * idx)
            dr_nr = primary.evaluate_direction(recs, "RHYTHM_DET", "no_repeat", seed=primary.SEED + 622 + 3 * idx)
            rr_st = raw_reversal_direction_test(
                [(day_fn(r), r["COUNT"]) for r in recs], mode="strict_no_pm1", n_rev=10000, seed=primary.SEED
            )
            print(
                f"    P2b {cname:23s}: COUNT_nr p={dc_nr['p_dir']:.4f} (d={dc_nr['n_days']}) | "
                f"COUNT_strict p={dc_st['p_dir']:.4f} (d={dc_st['n_days']}, rawrev p={rr_st['p_rawrev']:.4f}) | "
                f"RHYTHM_DET p={dr_nr['p_dir']:.4f} (d={dr_nr['n_days']}, L1O_max={dr_nr['l1o_p_range'][1]:.4f} -{dr_nr['most_inf_day']})"
            )


def main() -> int:
    ap = argparse.ArgumentParser(description="Post-hoc reproducible diagnostics for T-1852.")
    ap.add_argument("inputs_dir", type=Path, help="Directory with verified pinned archives.")
    args = ap.parse_args()

    paths = primary.verify_all_inputs(args.inputs_dir)
    print("SHA-256 verification passed for all 31 pinned inputs.")

    s782m_day, _, _, excl_s782m = primary.load_s782m(paths["S782M/mediterranean_codas.csv"])
    s28v_18, _, _, _, excl_s28v = primary.load_s28v(paths["S28V/rsos211737_si_002.xlsx"])
    s03_day, _, excl_s03 = primary.load_s03(paths["S03/codasp.galapagos.20260423.csv"])
    s19a_whale, s19a_focal, _, _ = primary.load_s19a(paths["S19A/dswp-2014-2016-retagged-maor-2025.csv"])

    run_d1_greedy_pm1_bias(s782m_day, s28v_18, s03_day)
    run_d2_s28v_audit(paths["S28V/rsos211737_si_002.xlsx"])
    run_d3_s782m_rhythm_decomp(s782m_day)
    run_d4_empirical_power(s19a_whale, s19a_focal, s782m_day, s28v_18, s03_day)
    run_d5_s19a_pooled_triple_origin(paths["S19A/dswp-2014-2016-retagged-maor-2025.csv"])
    run_d6_restored_days_sensitivity(paths, excl_s782m, excl_s28v, excl_s03)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
