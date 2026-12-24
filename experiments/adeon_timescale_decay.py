#!/usr/bin/env python3
"""Timescale decay of single-hydrophone sperm whale click attribution on stationary seafloor tracks (SADEON/SADEONP).

Reuses the exact merged #1060 / T-1435 4-channel direct-path 3D-DOA whale tracks, SHA-256 verification,
and mono-Ch1 feature extraction across all 26 pinned evaluation dates (BLE & SAV, 16 kHz / 24-bit),
evaluating SHORT (0.05-2.50 s, unmatched to match T-1435) -> 1:1 dt-matched MEDIUM (5.0-20.0 s) -> LONG (20.0-60.0 s) decay of
M_AMP, M_SPEC_16K, M_IPI_16K, and M_ACOUST_16K via LODO across dates and exact 2^N sign-flip p_date.

Usage:
  python3 -I experiments/adeon_timescale_decay.py --selftest
  python3 -I experiments/adeon_timescale_decay.py --adeon-dir "$ADEON_DIR" \
    --sha256 experiments/adeon-listener.sha256 --out-json experiments/adeon-timescale-decay.json
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
import time
from collections import defaultdict

import numpy as np
from scipy.stats import t as student_t

_THIS_DIR = str(pathlib.Path(__file__).resolve().parent)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)
import adeon_attribution as aa  # noqa: E402
import adeon_listener as al  # noqa: E402

PAIR_SEED = 42
MIN_PAIRS_CLASS = 50
FILE_PRECAP_CLASS = 6000
MAX_PAIRS_PER_CLASS = 4000
L2_REG = 1.0
DT_SANITY_LO = 0.48
DT_SANITY_HI = 0.52


def fit_logistic_l2(X: np.ndarray, y: np.ndarray, reg: float = L2_REG) -> dict:
    n1, n0 = int(np.sum(y == 1)), int(np.sum(y == 0))
    sw = np.where(y == 1, 0.5 / max(1, n1), 0.5 / max(1, n0)) * len(y)
    mu = np.mean(X, axis=0)
    sd = np.std(X, axis=0)
    sd = np.where(sd > 1e-9, sd, 1.0)
    Xs = (X - mu) / sd
    Xa = np.column_stack([Xs, np.ones(len(Xs), dtype=np.float64)])
    w = np.zeros(Xa.shape[1], dtype=np.float64)
    R = np.diag([reg] * X.shape[1] + [1e-6])
    converged = False
    for _ in range(30):
        z = np.clip(Xa @ w, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        grad = Xa.T @ (sw * (p - y)) + R @ w
        wt = sw * np.maximum(p * (1.0 - p), 1e-6)
        H = (Xa.T * wt[None, :]) @ Xa + R
        step = np.linalg.solve(H, grad)
        w -= step
        if float(np.max(np.abs(step))) < 1e-7:
            converged = True
            break
    if not converged:
        raise RuntimeError("Newton-IRLS logistic regression did not converge within 30 iterations")
    return dict(w=w[:-1], b=float(w[-1]), mu=mu, sd=sd)


def predict_logistic(X: np.ndarray, m: dict) -> np.ndarray:
    z = np.clip(((X - m["mu"]) / m["sd"]) @ m["w"] + m["b"], -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z))


def roc_auc_exact(y_true: np.ndarray, scores: np.ndarray) -> float:
    y = np.asarray(y_true, dtype=np.int64)
    s = np.asarray(scores, dtype=np.float64)
    n1, n0 = int(np.sum(y == 1)), int(np.sum(y == 0))
    if n1 == 0 or n0 == 0:
        return 0.5
    order = np.argsort(s, kind="mergesort")
    ss, ys = s[order], y[order]
    ranks = np.empty(len(s), dtype=np.float64)
    i = 0
    while i < len(s):
        j = i + 1
        while j < len(s) and ss[j] == ss[i]:
            j += 1
        ranks[i:j] = 0.5 * (i + j - 1) + 1.0
        i = j
    return float((float(np.sum(ranks[ys == 1])) - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def pair_metrics(y: np.ndarray, p: np.ndarray) -> dict:
    m1, m0 = y == 1, y == 0
    fnr = float(np.mean(p[m1] < 0.5)) if np.any(m1) else 0.5
    fpr = float(np.mean(p[m0] >= 0.5)) if np.any(m0) else 0.5
    return dict(ber=0.5 * (fnr + fpr), auc=roc_auc_exact(y, p), n1=int(np.sum(m1)), n0=int(np.sum(m0)))


def exact_sign_flip_p(vals: list[float]) -> tuple[float, str]:
    x = np.asarray(vals, dtype=np.float64)
    n = len(x)
    obs = abs(float(np.mean(x)))
    total = 1 << n
    bits = np.arange(n, dtype=np.uint32)
    ge = 0
    for st in range(0, total, 65536):
        en = min(total, st + 65536)
        ints = np.arange(st, en, dtype=np.uint32)[:, None]
        signs = np.where(((ints >> bits[None, :]) & 1) == 1, 1.0, -1.0)
        ge += int(np.sum(np.abs(signs @ x) / n >= obs - 1e-12))
    return float(ge / total), f"exact_2^{n}"


def ci95(vals: list[float]) -> list[float]:
    x = np.asarray(vals, dtype=np.float64)
    n = len(x)
    if n < 2:
        return [float(x[0]), float(x[0])]
    m = float(np.mean(x))
    half = float(student_t.ppf(0.975, n - 1)) * float(np.std(x, ddof=1) / math.sqrt(n))
    return [m - half, m + half]


def evaluate_decay_gate(
    n_dates: int,
    mean_drop: float,
    p_auc: float,
    med_dt_auc: float | None,
    long_dt_auc: float | None,
) -> str:
    dt_ok = (
        med_dt_auc is not None
        and long_dt_auc is not None
        and DT_SANITY_LO <= med_dt_auc <= DT_SANITY_HI
        and DT_SANITY_LO <= long_dt_auc <= DT_SANITY_HI
    )
    if n_dates >= 10 and dt_ok and mean_drop >= 0.10 and p_auc < 0.05:
        return "PASS_DECAY"
    return "FAIL_OR_UNDERPOWERED"


def run_selftest() -> None:
    print("Running adeon_timescale_decay.py --selftest ...", flush=True)
    # 1) Exact 2^N sign-flip parity
    p6, m6 = exact_sign_flip_p([0.15] * 6)
    assert m6 == "exact_2^6" and abs(p6 - 2.0 / 64.0) < 1e-12
    print(f"  [PASS 1/3] Exact sign-flip ({m6} -> p={p6:.6f})")

    # 2) Gate enforces all four clauses (N>=10, dt sanity in [0.48,0.52], drop>=0.10, p<0.05)
    assert evaluate_decay_gate(16, 0.14, 0.000031, 0.500, 0.500) == "PASS_DECAY"
    assert evaluate_decay_gate(9, 0.14, 0.004, 0.500, 0.500) == "FAIL_OR_UNDERPOWERED"
    assert evaluate_decay_gate(16, 0.14, 0.000031, 0.550, 0.500) == "FAIL_OR_UNDERPOWERED"
    assert evaluate_decay_gate(16, 0.14, 0.000031, 0.500, 0.450) == "FAIL_OR_UNDERPOWERED"
    assert evaluate_decay_gate(16, 0.09, 0.000031, 0.500, 0.500) == "FAIL_OR_UNDERPOWERED"
    assert evaluate_decay_gate(16, 0.14, 0.06, 0.500, 0.500) == "FAIL_OR_UNDERPOWERED"
    print("  [PASS 2/3] H3a_ATL 4-clause gate enforcement verified")

    # 3) 1:1 2-second dt-bin matching eliminates strong lag confounding
    rng = np.random.default_rng(PAIR_SEED)
    pd = rng.uniform(20.0, 45.0, size=2000).tolist()
    nd = rng.uniform(30.0, 60.0, size=2000).tolist()
    raw_auc = roc_auc_exact(np.array([1] * len(pd) + [0] * len(nd)), np.array(pd + nd))
    pb, nb = {}, {}
    for k, dv in enumerate(pd):
        pb.setdefault(int(dv // 2.0), []).append(k)
    for k, dv in enumerate(nd):
        nb.setdefault(int(dv // 2.0), []).append(k)
    mp_i, mn_i = [], []
    for bk in sorted(set(pb) & set(nb)):
        cnt = min(len(pb[bk]), len(nb[bk]))
        mp_i.extend(rng.choice(pb[bk], cnt, replace=False).tolist())
        mn_i.extend(rng.choice(nb[bk], cnt, replace=False).tolist())
    matched_auc = roc_auc_exact(
        np.array([1] * len(mp_i) + [0] * len(mn_i)),
        np.array([pd[k] for k in mp_i] + [nd[k] for k in mn_i]),
    )
    assert raw_auc < 0.30 and DT_SANITY_LO <= matched_auc <= DT_SANITY_HI
    print(f"  [PASS 3/3] 1:1 dt-bin matching neutralized lag skew ({raw_auc:.4f} -> {matched_auc:.4f})")
    print("ALL 3 SELFTESTS PASSED.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--adeon-dir", type=pathlib.Path)
    ap.add_argument("--sha256", type=pathlib.Path)
    ap.add_argument("--out-json", type=pathlib.Path)
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return
    if not args.adeon_dir or not args.sha256 or not args.out_json:
        ap.error("--adeon-dir, --sha256, and --out-json are required unless --selftest is set")

    t0 = time.time()
    sha_map = al.load_sha256_map(args.sha256)
    specs = al.HOLDOUT_MANIFEST
    raw_items = []
    clicks_by_dep: dict[str, list[dict]] = defaultdict(list)
    c_by_dep: dict[str, float] = {}

    print(f"=== Loading & SHA-256 verifying {len(specs)} pinned SADEON files ===", flush=True)
    for sp in specs:
        fpath = args.adeon_dir / sp.filename
        exp_sha = al.resolve_expected_sha(sp, sha_map)
        x_raw = al.load_flac_4ch(fpath, expected_sha=exp_sha)
        p_floor = al.quiet_floor_psd(x_raw[:, 0])
        x_bp, env = al.preprocess_bandpass_env(x_raw)
        coh, _ = al.detect_coherent_clicks(x_bp, env)
        clicks_by_dep[sp.amar].extend(coh)
        c_by_dep[sp.amar] = sp.c_mps
        raw_items.append(dict(spec=sp, x_raw0=x_raw[:, 0].copy(), x_bp0=x_bp[:, 0].copy(), env0=env[:, 0].copy(), p_floor=p_floor, coh=coh))

    cals = {am: al.calibrate_deployment_geometry(cl, c_by_dep[am], strict=False) for am, cl in sorted(clicks_by_dep.items())}
    if not all(c["passed"] for c in cals.values()):
        raise RuntimeError(f"Calibration failed: {cals}")

    by_date: dict[str, list[dict]] = defaultdict(list)
    for it in raw_items:
        sp = it["spec"]
        L_eff = cals[sp.amar]["L_eff_m"]
        phys = al.invert_3d_phys_clicks(it["coh"], sp.c_mps, L_eff)
        major = al.track_whales_3d(phys)
        clusters = al.cluster_whales_no_chaining(phys, major)
        sw_whales = [w for w in clusters if al.classify_track_species(it["x_raw0"], it["p_floor"], w["ts"])["cls"] == "SW"]
        if len(sw_whales) < 2:
            continue
        mp = set()
        for a in range(len(sw_whales)):
            for b in range(a + 1, len(sw_whales)):
                if al.check_multipath_link(phys, sw_whales[a]["primary_idxs"], sw_whales[b]["primary_idxs"]):
                    mp.add((a, b))
                    mp.add((b, a))
        all_sw = []
        for wi, w in enumerate(sw_whales):
            for k in range(len(w["ts"])):
                t_s = float(w["ts"][k])
                feat = aa.extract_click_mono_features(t_s, it["x_raw0"], it["x_bp0"], it["env0"])
                all_sw.append(dict(t=t_s, whale=wi, u=w["us"][k], feat=feat))
        all_sw.sort(key=lambda z: z["t"])
        if len(all_sw) >= 30:
            by_date[sp.date_utc].append(dict(file=sp.filename, site=sp.site, dep=sp.deployment, clicks=all_sw, mp=mp))

    print(f"Extracted 3D-DOA SW tracks across {len(by_date)} multi-whale dates in {time.time() - t0:.1f}s.", flush=True)

    regimes = [("SHORT", 0.05, 2.50, False), ("MEDIUM", 5.0, 20.0, True), ("LONG", 20.0, 60.0, True)]
    m_cols = {
        "M_AMP": [0, 1],
        "M_SPEC_16K": [2, 3, 4, 5, 6],
        "M_IPI_16K": [7, 8],
        "M_ACOUST_16K": list(range(9)),
    }
    reg_date_data = {}
    for rname, dmin, dmax, mdt in regimes:
        ov_w = max(10.0, dmax) if mdt else 10.0
        rng = np.random.default_rng(PAIR_SEED)
        dd = {}
        for d_str, flist in sorted(by_date.items()):
            pf, nf, pd, nd = [], [], [], []
            for fobj in flist:
                cs, mp = fobj["clicks"], fobj["mp"]
                n = len(cs)
                ts = np.array([c["t"] for c in cs], float)
                ws = np.array([c["whale"] for c in cs], int)
                ov = np.zeros(n, dtype=bool)
                for i in range(n):
                    lo = int(np.searchsorted(ts, ts[i] - ov_w, "left"))
                    hi = int(np.searchsorted(ts, ts[i] + ov_w, "right"))
                    for j in range(lo, hi):
                        if ws[j] != ws[i] and (ws[i], ws[j]) not in mp and al.ang_dist_deg(cs[i]["u"], cs[j]["u"]) >= 15.0:
                            ov[i] = True
                            break
                pi, ni = [], []
                for i in np.where(ov)[0]:
                    lo = int(np.searchsorted(ts, ts[i] + dmin, "left"))
                    hi = int(np.searchsorted(ts, ts[i] + dmax, "right"))
                    for j in range(lo, hi):
                        if not ov[j]:
                            continue
                        if ws[j] == ws[i]:
                            pi.append((i, j))
                        elif (ws[i], ws[j]) not in mp and al.ang_dist_deg(cs[i]["u"], cs[j]["u"]) >= 15.0:
                            ni.append((i, j))
                if not pi or not ni:
                    continue
                if len(pi) > FILE_PRECAP_CLASS:
                    pi = [pi[k] for k in rng.choice(len(pi), FILE_PRECAP_CLASS, replace=False)]
                if len(ni) > FILE_PRECAP_CLASS:
                    ni = [ni[k] for k in rng.choice(len(ni), FILE_PRECAP_CLASS, replace=False)]
                for i, j in pi:
                    fa, fs_, fi = aa.compute_non_ici_pair_features(cs[i]["feat"], cs[j]["feat"])
                    pf.append(np.concatenate([fa, fs_, fi]))
                    pd.append(cs[j]["t"] - cs[i]["t"])
                for i, j in ni:
                    fa, fs_, fi = aa.compute_non_ici_pair_features(cs[i]["feat"], cs[j]["feat"])
                    nf.append(np.concatenate([fa, fs_, fi]))
                    nd.append(cs[j]["t"] - cs[i]["t"])
            if len(pf) < MIN_PAIRS_CLASS or len(nf) < MIN_PAIRS_CLASS:
                continue
            if mdt:
                bw = 2.0
                pb, nb = {}, {}
                for k, dv in enumerate(pd):
                    pb.setdefault(int(dv // bw), []).append(k)
                for k, dv in enumerate(nd):
                    nb.setdefault(int(dv // bw), []).append(k)
                mp_i, mn_i = [], []
                for bk in sorted(set(pb) & set(nb)):
                    cnt = min(len(pb[bk]), len(nb[bk]))
                    mp_i.extend(rng.choice(pb[bk], cnt, replace=False).tolist())
                    mn_i.extend(rng.choice(nb[bk], cnt, replace=False).tolist())
                if len(mp_i) < MIN_PAIRS_CLASS:
                    continue
                if len(mp_i) > MAX_PAIRS_PER_CLASS:
                    sel = rng.choice(len(mp_i), MAX_PAIRS_PER_CLASS, replace=False)
                    mp_i, mn_i = [mp_i[k] for k in sel], [mn_i[k] for k in sel]
                X = np.vstack([pf[k] for k in mp_i] + [nf[k] for k in mn_i])
                y = np.array([1] * len(mp_i) + [0] * len(mn_i), int)
                dts = np.array([pd[k] for k in mp_i] + [nd[k] for k in mn_i], float)
                dd[d_str] = (X, y, dts, flist[0]["site"])
            else:
                if len(pf) > MAX_PAIRS_PER_CLASS:
                    sel = rng.choice(len(pf), MAX_PAIRS_PER_CLASS, replace=False)
                    pf, pd = [pf[k] for k in sel], [pd[k] for k in sel]
                if len(nf) > MAX_PAIRS_PER_CLASS:
                    sel = rng.choice(len(nf), MAX_PAIRS_PER_CLASS, replace=False)
                    nf, nd = [nf[k] for k in sel], [nd[k] for k in sel]
                X = np.vstack(pf + nf)
                y = np.array([1] * len(pf) + [0] * len(nf), int)
                dts = np.array(pd + nd, float)
                dd[d_str] = (X, y, dts, flist[0]["site"])
        reg_date_data[rname] = dd

    out = dict(source="SADEON_16kHz_seafloor", regimes={}, decay_tests={})
    for rname, _, _, mdt in regimes:
        dd = reg_date_data[rname]
        dates = sorted(dd.keys())
        r_res = dict(
            n_dates=len(dates),
            dates=dates,
            sites={d: dd[d][3] for d in dates},
            dt_sanity_auc_mean=float(np.mean([roc_auc_exact(dd[d][1], dd[d][2]) for d in dates])) if (mdt and dates) else None,
            lodo={},
        )
        if len(dates) >= 2:
            for mn, cols in m_cols.items():
                per = {}
                for te in dates:
                    Xtr = np.vstack([dd[d][0][:, cols] for d in dates if d != te])
                    ytr = np.concatenate([dd[d][1] for d in dates if d != te])
                    mod = fit_logistic_l2(Xtr, ytr)
                    per[te] = pair_metrics(dd[te][1], predict_logistic(dd[te][0][:, cols], mod))
                bers = [per[d]["ber"] for d in dates]
                aucs = [per[d]["auc"] for d in dates]
                r_res["lodo"][mn] = dict(
                    mean_ber=float(np.mean(bers)),
                    ci95_ber=ci95(bers),
                    mean_auc=float(np.mean(aucs)),
                    ci95_auc=ci95(aucs),
                    per_date=per,
                )
        out["regimes"][rname] = r_res

    both_sl = sorted(set(out["regimes"]["SHORT"]["dates"]) & set(out["regimes"]["LONG"]["dates"]))
    med_dt_auc = out["regimes"]["MEDIUM"]["dt_sanity_auc_mean"]
    long_dt_auc = out["regimes"]["LONG"]["dt_sanity_auc_mean"]
    dt_sanity_ok = bool(
        med_dt_auc is not None
        and long_dt_auc is not None
        and DT_SANITY_LO <= med_dt_auc <= DT_SANITY_HI
        and DT_SANITY_LO <= long_dt_auc <= DT_SANITY_HI
    )
    for mn in m_cols:
        if len(both_sl) < 2 or mn not in out["regimes"]["SHORT"]["lodo"] or mn not in out["regimes"]["LONG"]["lodo"]:
            out["decay_tests"][mn] = dict(
                n_dates=len(both_sl),
                dt_sanity_ok=dt_sanity_ok,
                verdict="FAIL_OR_UNDERPOWERED",
            )
            continue
        sh_p = out["regimes"]["SHORT"]["lodo"][mn]["per_date"]
        lg_p = out["regimes"]["LONG"]["lodo"][mn]["per_date"]
        drops_auc = [sh_p[d]["auc"] - lg_p[d]["auc"] for d in both_sl]
        drops_ber = [lg_p[d]["ber"] - sh_p[d]["ber"] for d in both_sl]
        p_a, pm = exact_sign_flip_p(drops_auc)
        p_b, _ = exact_sign_flip_p(drops_ber)
        mean_drop = float(np.mean(drops_auc))
        del_means = [float(np.mean([drops_auc[k] for k in range(len(drops_auc)) if k != i])) for i in range(len(drops_auc))]
        max_lev = max(abs(m - mean_drop) / abs(mean_drop) for m in del_means) if abs(mean_drop) > 1e-12 else 0.0
        ble_d = [sh_p[d]["auc"] - lg_p[d]["auc"] for d in both_sl if out["regimes"]["SHORT"]["sites"][d] == "BLE"]
        sav_d = [sh_p[d]["auc"] - lg_p[d]["auc"] for d in both_sl if out["regimes"]["SHORT"]["sites"][d] == "SAV"]
        out["decay_tests"][mn] = dict(
            n_dates=len(both_sl),
            auc_short=float(np.mean([sh_p[d]["auc"] for d in both_sl])),
            auc_long=float(np.mean([lg_p[d]["auc"] for d in both_sl])),
            mean_auc_drop=mean_drop,
            ci95_auc_drop=ci95(drops_auc),
            p_auc=p_a,
            p_method=pm,
            posthoc_date_deletion_range=[min(del_means), max(del_means)],
            max_leverage=float(max_lev),
            ber_short=float(np.mean([sh_p[d]["ber"] for d in both_sl])),
            ber_long=float(np.mean([lg_p[d]["ber"] for d in both_sl])),
            mean_ber_rise=float(np.mean(drops_ber)),
            ci95_ber_rise=ci95(drops_ber),
            p_ber=p_b,
            n_decayed=int(sum(v > 0 for v in drops_auc)),
            ble_mean_drop=float(np.mean(ble_d)) if ble_d else None,
            n_ble=len(ble_d),
            sav_mean_drop=float(np.mean(sav_d)) if sav_d else None,
            n_sav=len(sav_d),
            dt_sanity_ok=dt_sanity_ok,
            verdict=evaluate_decay_gate(len(both_sl), mean_drop, p_a, med_dt_auc, long_dt_auc),
        )

    args.out_json.write_text(json.dumps(out, indent=2) + "\n")
    print(f"\n=== SADEON Timescale Decay Results ({len(both_sl)} paired dates, {time.time() - t0:.1f}s) ===")
    for rname in ("SHORT", "MEDIUM", "LONG"):
        r = out["regimes"][rname]
        print(
            f"  {rname:6s} (n={r['n_dates']}, dt_auc={r['dt_sanity_auc_mean']}): "
            + " | ".join(f"{mn}:BER={v['mean_ber']:.4f}/AUC={v['mean_auc']:.4f}" for mn, v in r["lodo"].items())
        )
    print(json.dumps(out["decay_tests"], indent=2))


if __name__ == "__main__":
    main()
