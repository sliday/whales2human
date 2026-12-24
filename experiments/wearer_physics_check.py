#!/usr/bin/env python3
"""Independent zero-shared-code checker for wearer-physics.

Imports NOTHING from wearer_physics.py or wearer_physics_replay_table.py.
Uses:
- Independent pure-NumPy Newton-Raphson L2 logistic regression solver (no L-BFGS)
- Independent exact pairwise Mann-Whitney U AUC (no rank-sum shortcut)
- Independent histogram ECE, log loss, Brier, balanced accuracy
- Independent greedy peak-level-matched pairing, per-fold boat scoring,
  recording-grouped bootstrap CIs, dual-tag loudness check, and clean 595-coda
  disputed-sheet exclusion verification (sw140b_Coda_27, sw143a_Coda_8)
- Optional raw-audio re-extraction check on a deterministic sample of S07 WAVs
  using FFT bandpass filtering (distinct from Butterworth SOS sosfiltfilt)
  and direct analytic-signal Hilbert transform.
"""
from __future__ import annotations

import argparse
import csv
import math
import urllib.request
import wave
from collections import defaultdict
from pathlib import Path

import numpy as np

PHYS = ["env_coh", "wav_coh", "ipi_mad_log", "acf_peak", "d2m_db", "p0_share"]
BASE_REL = ["rel_level_db", "snr_db"]
DISPUTED = frozenset({"sw140b_Coda_27", "sw143a_Coda_8"})
S07_REV = "a2e5d6dd02fc60343e1288c33314e14e8b7aa5be"
S07_BASE = f"https://huggingface.co/datasets/orrp/DSWP/resolve/{S07_REV}"


def newton_l2_fit(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Independent Newton-Raphson solver for ridge logistic regression."""
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    std = np.where(std > 1e-12, std, 1.0)
    Z = np.column_stack([(X - mean) / std, np.ones(len(X))])
    d = Z.shape[1]
    theta = np.zeros(d, dtype=np.float64)
    pen = np.eye(d, dtype=np.float64) * lam
    pen[-1, -1] = 0.0  # unpenalized intercept
    for _ in range(40):
        eta = np.clip(Z @ theta, -30.0, 30.0)
        prob = 1.0 / (1.0 + np.exp(-eta))
        grad = Z.T @ (prob - y) + pen @ theta
        wt = prob * (1.0 - prob)
        hess = (Z * wt[:, None]).T @ Z + pen + 1e-12 * np.eye(d)
        step = np.linalg.solve(hess, grad)
        theta -= step
        if float(np.max(np.abs(step))) < 1e-10:
            break
    return mean, std, theta


def newton_pred(model: tuple[np.ndarray, np.ndarray, np.ndarray], X: np.ndarray) -> np.ndarray:
    mean, std, theta = model
    Z = np.column_stack([(X - mean) / std, np.ones(len(X))])
    return 1.0 / (1.0 + np.exp(-np.clip(Z @ theta, -30.0, 30.0)))


def pairwise_auc(y: list[int], s: list[float]) -> float:
    pos = [si for yi, si in zip(y, s) if yi == 1]
    neg = [si for yi, si in zip(y, s) if yi == 0]
    if not pos or not neg:
        return float("nan")
    wins = 0.0
    for a in pos:
        for b in neg:
            if a > b:
                wins += 1.0
            elif a == b:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def calc_ll_bits(y: list[int], p: list[float]) -> float:
    s = 0.0
    for yi, pi in zip(y, p):
        pc = min(max(pi, 1e-6), 1.0 - 1e-6)
        s += -(yi * math.log2(pc) + (1 - yi) * math.log2(1.0 - pc))
    return s / len(y)


def calc_ece(y: list[int], p: list[float]) -> float:
    bins: list[list[tuple[int, float]]] = [[] for _ in range(10)]
    for yi, pi in zip(y, p):
        idx = min(9, max(0, int(pi * 10.0)))
        bins[idx].append((yi, pi))
    n = len(y)
    return sum((len(b) / n) * abs(sum(x[0] for x in b) / len(b) - sum(x[1] for x in b) / len(b)) for b in bins if b)


def calc_ba(y: list[int], p: list[float]) -> float:
    tp = sum(1 for yi, pi in zip(y, p) if yi == 1 and pi >= 0.5)
    pos = sum(y)
    tn = sum(1 for yi, pi in zip(y, p) if yi == 0 and pi < 0.5)
    neg = len(y) - pos
    return 0.5 * (tp / pos + tn / neg) if pos and neg else float("nan")


def fft_tapered_bandpass(x: np.ndarray, fs: int, f_lo: float = 2000.0, f_hi: float = 20000.0) -> np.ndarray:
    """Independent FFT-domain bandpass (zero shared scipy filter code)."""
    n = len(x)
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    spec = np.fft.rfft(x)
    hi = min(f_hi, 0.45 * fs)
    h_hp = 1.0 / (1.0 + (f_lo / np.maximum(freqs, 1e-9)) ** 8)
    h_lp = 1.0 / (1.0 + (freqs / hi) ** 8)
    h = np.sqrt(h_hp * h_lp)
    h[0] = 0.0
    return np.fft.irfft(spec * (h * h), n=n)


def analytic_env(x: np.ndarray) -> np.ndarray:
    n = len(x)
    spec = np.fft.fft(x)
    h = np.zeros(n)
    if n % 2 == 0:
        h[0] = h[n // 2] = 1.0
        h[1 : n // 2] = 2.0
    else:
        h[0] = 1.0
        h[1 : (n + 1) // 2] = 2.0
    return np.abs(np.fft.ifft(spec * h))


def check_raw_s07_sample(tsv_rows: list[dict[str, str]], s19a_path: Path, work_dir: Path, n_clips: int = 8) -> None:
    """Independently stream & verify n_clips S07 tag WAVs against the TSV."""
    with open(s19a_path, newline="", encoding="utf-8") as f:
        s19a_all = list(csv.DictReader(f))
    sw = [(i + 2, r) for i, r in enumerate(s19a_all[:218])]
    seen_rec: list[str] = []
    for _, r in sw:
        if r["REC"] not in seen_rec:
            seen_rec.append(r["REC"])
    rank = {rc: k for k, rc in enumerate(seen_rec)}
    seq = sorted(sw, key=lambda pr: (rank[pr[1]["REC"]], int(float(pr[1]["Whale"])), pr[0]))
    clips = [c for c in range(1204, 1423) if c != 1390]
    clip_map = {c: (ln, r) for c, (ln, r) in zip(clips, seq)}

    elig_s07 = [r for r in tsv_rows if r["source_id"] == "S07" and r["panel"] == "tag_primary" and r["eligible"] == "1"]
    step = max(1, len(elig_s07) // n_clips)
    chosen = elig_s07[::step][:n_clips]
    tmp = work_dir / "_chk_tmp.wav"
    diffs_env, diffs_d2m, diffs_p0, diffs_snr = [], [], [], []
    for row in chosen:
        clip_num = int(row["view_id"].split("clip")[1])
        ln, r = clip_map[clip_num]
        assert ln == int(row["view_id"].split(":")[1]), "Join mismatch"
        req = urllib.request.Request(f"{S07_BASE}/{clip_num}.wav", headers={"User-Agent": "w2h-check/1.0"})
        data = urllib.request.urlopen(req, timeout=60).read()
        tmp.write_bytes(data)
        with wave.open(str(tmp), "rb") as wf:
            fs = wf.getframerate()
            nch = wf.getnchannels()
            sw_b = wf.getsampwidth()
            raw_b = wf.readframes(wf.getnframes())
        tmp.unlink()
        if sw_b == 2:
            x = np.frombuffer(raw_b, dtype="<i2").astype(np.float64) / 32768.0
        elif sw_b == 3:
            b = np.frombuffer(raw_b, dtype=np.uint8).reshape(-1, 3)
            v = b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)
            v = np.where(v >= (1 << 23), v - (1 << 24), v)
            x = v.astype(np.float64) / float(1 << 23)
        else:
            raise ValueError(f"Unexpected sampwidth {sw_b}")
        ch0 = x.reshape(-1, nch)[:, 0]
        bp = fft_tapered_bandpass(ch0, fs)
        n_cl = int(r["nClicks"])
        marks = [0.5]
        for k in range(1, min(n_cl, 41)):
            marks.append(marks[-1] + float(r[f"ICI{k}"]))
        envs, d2ms, p0s, snrs = [], [], [], []
        srch = int(round(0.002 * fs))
        pre = int(round(0.010 * fs))
        post = int(round(0.025 * fs))
        for tm in marks:
            c0 = int(round(tm * fs))
            if c0 - srch < 0 or c0 + srch >= len(bp):
                continue
            pk = c0 - srch + int(np.argmax(analytic_env(bp[c0 - srch : c0 + srch + 1])))
            if pk - pre < 0 or pk + post >= len(bp):
                continue
            win = bp[pk - pre : pk + post]
            evw = analytic_env(win)
            bg = win[0 : int(round(0.008 * fs))]
            sig2 = max(float(np.median(bg * bg) / 0.454936423119572), 1e-18)
            d_lo, d_hi = pre + int(round(-0.0005 * fs)), pre + int(round(0.006 * fs))
            m_lo, m_hi = pre + int(round(0.008 * fs)), pre + int(round(0.025 * fs))
            p_d_raw = float(np.mean(win[d_lo:d_hi] ** 2))
            snrs.append(10.0 * math.log10(max(p_d_raw, 1e-18) / sig2))
            ev = np.maximum(evw[pre - int(round(0.001 * fs)) : pre + int(round(0.008 * fs))] - float(np.median(evw[0 : int(round(0.008 * fs))])), 0.0)
            if np.linalg.norm(ev) > 0:
                envs.append(ev / np.linalg.norm(ev))
            other = any(abs(om - tm) > 1e-4 and -0.010 <= om - pk / fs <= 0.026 for om in marks)
            if not other:
                pd = max(p_d_raw - sig2, 0.1 * sig2)
                pm = max(float(np.mean(win[m_lo:m_hi] ** 2)) - sig2, 0.1 * sig2)
                d2ms.append(10.0 * math.log10(pd / pm))
            ex = np.maximum(win[d_lo : pre + int(round(0.010 * fs))] ** 2 - sig2, 0.0)
            if np.sum(ex) > 0:
                p0s.append(float(np.sum(ex[: int(round(0.002 * fs))]) / np.sum(ex)))
        ec = float(np.median([float(np.dot(envs[i], envs[j])) for i in range(len(envs)) for j in range(i + 1, len(envs))]))
        d2m = float(np.median(d2ms))
        p0 = float(np.median(p0s))
        snr = float(np.median(snrs))
        diffs_env.append(abs(ec - float(row["env_coh"])))
        diffs_d2m.append(abs(d2m - float(row["d2m_db"])))
        diffs_p0.append(abs(p0 - float(row["p0_share"])))
        diffs_snr.append(abs(snr - float(row["snr_db"])))
    print(
        f"RAW S07 SAMPLE CHECK (n={len(chosen)}, FFT bandpass vs SOS): "
        f"median |d_env_coh|={np.median(diffs_env):.4f}, "
        f"|d_d2m_db|={np.median(diffs_d2m):.3f} dB, "
        f"|d_p0_share|={np.median(diffs_p0):.4f}, "
        f"|d_snr_db|={np.median(diffs_snr):.3f} dB"
    )
    assert np.median(diffs_env) < 0.05 and np.median(diffs_d2m) < 2.0 and np.median(diffs_p0) < 0.05


def check_panel(
    pool: list[dict[str, str]],
    boat: list[dict[str, str]],
    dates: list[str],
    name: str,
    verify_stored: bool = False,
) -> None:
    print(f"\n=== [CHECK] {name} (n={len(pool)}) ===")
    max_p_diff = 0.0
    oof: dict[str, dict[str, float]] = {"M1_rel": {}, "M2_phys6": {}, "M3_rel+phys6": {}}
    fold_m2: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}

    for label, cols, col_p in [("M1_rel", BASE_REL, "m1_rel_oof_p"), ("M2_phys6", PHYS, "m2_oof_p"), ("M3_rel+phys6", BASE_REL + PHYS, "m3_oof_p")]:
        aucs, bas, lls, eces = [], [], [], []
        for d in dates:
            tr = [r for r in pool if r["date"] != d]
            te = [r for r in pool if r["date"] == d]
            Xtr = np.array([[float(r[c]) for c in cols] for r in tr])
            ytr = np.array([int(r["is_wearer"]) for r in tr], dtype=np.float64)
            Xte = np.array([[float(r[c]) for c in cols] for r in te])
            yte = [int(r["is_wearer"]) for r in te]
            mdl = newton_l2_fit(Xtr, ytr, 1.0)
            if label == "M2_phys6":
                fold_m2[d] = mdl
            p_nw = newton_pred(mdl, Xte)
            for r, pi in zip(te, p_nw):
                oof[label][r["view_id"]] = float(pi)
            if verify_stored:
                p_st = [float(r[col_p]) for r in te]
                max_p_diff = max(max_p_diff, max(abs(a - b) for a, b in zip(p_nw, p_st)))
            aucs.append(pairwise_auc(yte, list(p_nw)))
            bas.append(calc_ba(yte, list(p_nw)))
            lls.append(calc_ll_bits(yte, list(p_nw)))
            eces.append(calc_ece(yte, list(p_nw)))
        print(f"[CHECK] {label:12s} | eq-date AUC={np.mean(aucs):.6f} BA={np.mean(bas):.6f} LL={np.mean(lls):.6f} ECE={np.mean(eces):.6f}")
    if verify_stored:
        print(f"[CHECK] Newton-Raphson vs L-BFGS stored OOF max |diff| = {max_p_diff:.2e}")
        assert max_p_diff < 1e-4, f"Solver disagreement: {max_p_diff}"

    # All-row models evaluated on unclipped rows
    uncl = [r for r in pool if r["clipped_any"] == "0"]
    for label in ("M1_rel", "M2_phys6", "M3_rel+phys6"):
        aucs = [pairwise_auc([int(r["is_wearer"]) for r in uncl if r["date"] == d], [oof[label][r["view_id"]] for r in uncl if r["date"] == d]) for d in dates]
        lls = [calc_ll_bits([int(r["is_wearer"]) for r in uncl if r["date"] == d], [oof[label][r["view_id"]] for r in uncl if r["date"] == d]) for d in dates]
        print(f"[CHECK] ALL->UNCL {label:12s} (n={len(uncl)}): AUC={np.mean(aucs):.6f} LL={np.mean(lls):.6f}")

    # Unclipped LODO refit
    u_m1_ll, u_m3_ll, u_m1_auc, u_m2_auc, u_m3_auc = [], [], [], [], []
    u_p1: dict[str, float] = {}
    u_p3: dict[str, float] = {}
    for d in dates:
        tr = [r for r in uncl if r["date"] != d]
        te = [r for r in uncl if r["date"] == d]
        ytr = np.array([int(r["is_wearer"]) for r in tr], dtype=np.float64)
        yte = [int(r["is_wearer"]) for r in te]
        p1 = list(newton_pred(newton_l2_fit(np.array([[float(r[c]) for c in BASE_REL] for r in tr]), ytr), np.array([[float(r[c]) for c in BASE_REL] for r in te])))
        p2 = list(newton_pred(newton_l2_fit(np.array([[float(r[c]) for c in PHYS] for r in tr]), ytr), np.array([[float(r[c]) for c in PHYS] for r in te])))
        p3 = list(newton_pred(newton_l2_fit(np.array([[float(r[c]) for c in BASE_REL + PHYS] for r in tr]), ytr), np.array([[float(r[c]) for c in BASE_REL + PHYS] for r in te])))
        for r, a, c in zip(te, p1, p3):
            u_p1[r["view_id"]] = a
            u_p3[r["view_id"]] = c
        u_m1_ll.append(calc_ll_bits(yte, p1))
        u_m3_ll.append(calc_ll_bits(yte, p3))
        u_m1_auc.append(pairwise_auc(yte, p1))
        u_m2_auc.append(pairwise_auc(yte, p2))
        u_m3_auc.append(pairwise_auc(yte, p3))
    print(f"[CHECK] Unclipped refit (n={len(uncl)}): M1_rel AUC={np.mean(u_m1_auc):.6f} LL={np.mean(u_m1_ll):.6f} | M2 AUC={np.mean(u_m2_auc):.6f} | M3 AUC={np.mean(u_m3_auc):.6f} LL={np.mean(u_m3_ll):.6f}")

    # Independent recording-grouped bootstrap CI for unclipped M3-M1 dLL
    rng = np.random.default_rng(7711)
    by_dr: dict[str, dict[str, list[dict[str, str]]]] = {d: defaultdict(list) for d in dates}
    for r in uncl:
        by_dr[r["date"]][r["file_stem"]].append(r)
    d_recs = {d: sorted(by_dr[d]) for d in dates}
    boot_dll = []
    for _ in range(1000):
        vals = []
        ok = True
        for d in dates:
            chosen = rng.choice(d_recs[d], size=len(d_recs[d]), replace=True)
            rs = [r for rc in chosen for r in by_dr[d][rc]]
            yd = [int(r["is_wearer"]) for r in rs]
            if len(set(yd)) < 2:
                ok = False
                break
            vals.append(calc_ll_bits(yd, [u_p1[r["view_id"]] for r in rs]) - calc_ll_bits(yd, [u_p3[r["view_id"]] for r in rs]))
        if ok:
            boot_dll.append(float(np.mean(vals)))
    print(f"[CHECK] Recording-grouped 95% CI unclipped M3-M1 dLL: [{np.percentile(boot_dll, 2.5):+.4f}, {np.percentile(boot_dll, 97.5):+.4f}]")

    # Independent greedy +-3 dB peak-level pairing
    by_rec: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in pool:
        by_rec[r["file_stem"]].append(r)
    w2 = w1 = tot = 0
    for rec in sorted(by_rec):
        ws = [r for r in by_rec[rec] if r["is_wearer"] == "1"]
        ns = [r for r in by_rec[rec] if r["is_wearer"] == "0"]
        pairs = []
        for i, a in enumerate(ws):
            for j, b in enumerate(ns):
                diff = abs(float(a["rel_level_db"]) - float(b["rel_level_db"]))
                if diff <= 3.0:
                    pairs.append((diff, i, j))
        pairs.sort()
        seen_w, seen_n = set(), set()
        for _, i, j in pairs:
            if i in seen_w or j in seen_n:
                continue
            seen_w.add(i)
            seen_n.add(j)
            tot += 1
            if oof["M2_phys6"][ws[i]["view_id"]] > oof["M2_phys6"][ns[j]["view_id"]]:
                w2 += 1
            if oof["M1_rel"][ws[i]["view_id"]] > oof["M1_rel"][ns[j]["view_id"]]:
                w1 += 1
    print(f"[CHECK] Level-matched +-3 dB peak-level: M2={w2}/{tot} vs M1_rel={w1}/{tot}")
    fail_rule = (float(np.mean(u_m3_ll)) >= float(np.mean(u_m1_ll))) and (w2 / tot <= 0.55 or w2 <= w1)
    print(f"[CHECK] Frozen FAILED rule (plan line 89) triggered: {fail_rule}")

    # Per-fold + full 3-date boat scoring
    Xb = np.array([[float(r[c]) for c in PHYS] for r in boat])
    m2_full = newton_l2_fit(np.array([[float(r[c]) for c in PHYS] for r in pool]), np.array([int(r["is_wearer"]) for r in pool], dtype=np.float64), 1.0)
    pf = newton_pred(m2_full, Xb)
    fold_strs = []
    for d in dates:
        pd = newton_pred(fold_m2[d], Xb)
        fold_strs.append(f"excl {d}: {int(np.sum(pd>=0.5))}/{len(boat)}@0.5, {int(np.sum(pd>=0.8))}/{len(boat)}@0.8")
    print(f"[CHECK] Boat M2 full={int(np.sum(pf>=0.5))}/{len(boat)}@0.5, {int(np.sum(pf>=0.8))}/{len(boat)}@0.8 | " + " ; ".join(fold_strs))

    # SNR-eq AUC check (stored 710-model m2_eq_p)
    eq_aucs = []
    for d in dates:
        ys, ps = [], []
        for r in uncl:
            if r["date"] != d:
                continue
            if r["is_wearer"] == "1":
                ys.append(1)
                ps.append(float(r["m2_eq_p"]) if r["m2_eq_p"] != "" else float(r["m2_oof_p"]))
            else:
                ys.append(0)
                ps.append(float(r["m2_oof_p"]))
        eq_aucs.append(pairwise_auc(ys, ps))
    print(f"[CHECK] SNR-eq M2 AUC mean={np.mean(eq_aucs):.6f} ({[round(v, 4) for v in eq_aucs]})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv", type=Path, default=Path("experiments/wearer-physics-rows.tsv"))
    ap.add_argument("--s19a", type=Path, default=None)
    ap.add_argument("--work-dir", type=Path, default=None)
    ap.add_argument("--raw-sample", type=int, default=8)
    args = ap.parse_args()

    with open(args.tsv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    primary_all = [r for r in rows if r["panel"] == "tag_primary" and r["eligible"] == "1"]
    primary_clean = [r for r in primary_all if r["file_stem"] not in DISPUTED]
    boat = [r for r in rows if r["panel"] == "boat_stranger" and r["eligible"] == "1"]
    dates = sorted({r["date"] for r in primary_all})

    forbidden = {"rel_level_db", "peak_dbfs", "snr_db", "clipped_any", "clipped_frac"}
    assert forbidden.isdisjoint(PHYS)

    check_panel(primary_all, boat, dates, "ALL 710 CODAS", verify_stored=True)
    check_panel(primary_clean, boat, dates, "CLEAN 595 CODAS (excl sw140b_Coda_27 & sw143a_Coda_8)", verify_stored=False)

    # Dual-tag 11 single-credit loudness check
    ov: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in rows:
        if r["dual_group"] and r["eligible"] == "1" and not r["dual_group"].startswith("sw061b_ov:"):
            ov[r["dual_group"]].append(r)
    sc_tot = sc_m2 = sc_pk = sc_rel = sc_snr = 0
    for grp in ov.values():
        if len(grp) == 2 and sorted(int(r["is_wearer"]) for r in grp) == [0, 1]:
            w = [r for r in grp if r["is_wearer"] == "1"][0]
            nw = [r for r in grp if r["is_wearer"] == "0"][0]
            sc_tot += 1
            sc_m2 += int(float(w["m2_oof_p"]) > float(nw["m2_oof_p"]))
            sc_pk += int(float(w["peak_dbfs"]) > float(nw["peak_dbfs"]))
            sc_rel += int(float(w["rel_level_db"]) > float(nw["rel_level_db"]))
            sc_snr += int(float(w["snr_db"]) > float(nw["snr_db"]))
    print(f"\n[CHECK] Dual-tag single-credit (n={sc_tot}): M2={sc_m2}/{sc_tot}, peak_dbfs={sc_pk}/{sc_tot}, rel_level_db={sc_rel}/{sc_tot}, snr_db={sc_snr}/{sc_tot}")
    assert sc_tot == 11 and sc_m2 == 11 and sc_pk == 11 and sc_rel == 11 and sc_snr == 11

    if args.s19a and args.work_dir and args.raw_sample > 0:
        check_raw_s07_sample(rows, args.s19a, args.work_dir, args.raw_sample)


if __name__ == "__main__":
    main()
