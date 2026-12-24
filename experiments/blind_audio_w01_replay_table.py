"""Offline replay of blind raw-audio W01 analysis from derived burst TSV.

Reads experiments/blind-audio-w01-rows.tsv (derived numbers only, zero audio)
and reproduces every pre-registered statistic, control, bootstrap CI, and
verdict in <5 seconds.

Usage:
    python3 -I experiments/blind_audio_w01_replay_table.py \
        --rows experiments/blind-audio-w01-rows.tsv
"""
from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

import numpy as np

THRESH_DEFAULT = 0.100
RIDGE = 1.0
SEED = 20261222
BINS = (10, 11, 12, 13, 16)
N_BOOT = 10000
N_PERM = 1000
MODELS = ("R_count", "R_elapsed", "R_gap", "W_elapsed", "W_gap")


def load_rows(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            gaps = [float(x) / 1000.0 for x in r["gaps_ms"].split(",") if x]
            hz = {}
            for tok in r["horizon_counts"].split(";"):
                if not tok:
                    continue
                j_s, c06, c10, c15 = tok.split(":")
                hz[int(j_s)] = (int(c06), int(c10), int(c15))
            rows.append(
                {
                    "collection": r["collection"],
                    "stream": r["stream"],
                    "cond": r["cond"],
                    "file_or_enc": r["file_or_enc"],
                    "date_or_base": r["date_or_base"],
                    "cluster": r["cluster"],
                    "train_idx": int(r["train_idx"]),
                    "t_start_s": float(r["t_start_s"]),
                    "n_clicks": int(r["n_clicks"]),
                    "pace": float(r["pace_ms"]) / 1000.0,
                    "snr_db": float(r["median_snr_db"]),
                    "hs": float(r["median_hs"]),
                    "ipi_ms": float(r["median_ipi_ms"]),
                    "ipi_prom": float(r["ipi_prom"]),
                    "delay_ms": float(r["delay_ms"]) if r["delay_ms"] != "" else None,
                    "gaps": gaps,
                    "hz": hz,
                }
            )
    return rows


def w01_opening(gaps: list[float]) -> float | None:
    if len(gaps) < 8:
        return None
    q = gaps[:8]
    if min(q) < 0.015 - 1e-8 or max(q[:2]) > 0.230 + 1e-7:
        return None
    k0 = 1 if q[1] > q[0] else 0
    pace = median(q[k0 + 1 : k0 + 7] if q[k0] >= 0.100 - 1e-10 else q[:6])
    return pace if 0.030 <= pace <= 0.060 else None


def opportunities(row: dict, thresh: float = THRESH_DEFAULT, outcome: str = "end"):
    """Yield (j, feat_dict, y) for clicks 9..first trigger (or last click)."""
    g = row["gaps"]
    n = len(g) + 1
    if n < 9:
        return
    pace = row["pace"]
    for j in range(9, n + 1):
        cur = g[j - 2]
        prev = g[j - 3]
        recent = sum(g[j - 5 : j - 2]) / 3.0
        e_before = sum(g[: j - 2])
        e_now = e_before + cur
        if outcome == "end":
            y = 1.0 if (n - j) <= 2 else 0.0
        else:
            idx = {"h06": 0, "h10": 1, "h15": 2}[outcome]
            if j not in row["hz"]:
                break
            y = 1.0 if row["hz"][j][idx] <= 2 else 0.0
        f = {
            "j": j,
            "pace": math.log(max(pace, 1e-6)),
            "e_before": math.log(max(e_before, 1e-6)),
            "prev": math.log(max(prev, 1e-6)),
            "recent": math.log(max(recent, 1e-6)),
            "e_now": math.log(max(e_now, 1e-6)),
            "cur": math.log(max(cur, 1e-6)),
            "trig": 1.0 if cur >= thresh else 0.0,
        }
        yield j, f, y
        if cur >= thresh:
            break


def design_row(f: dict, model: str) -> list[float]:
    x = [
        1.0
        if (f["j"] >= b and (i == len(BINS) - 1 or f["j"] < BINS[i + 1]))
        else 0.0
        for i, b in enumerate(BINS)
    ]
    x.extend([f["pace"], f["e_before"], f["prev"], f["recent"]])
    if model in ("R_elapsed", "W_elapsed"):
        x.append(f["e_now"])
    if model in ("R_gap", "W_gap"):
        x.append(f["cur"])
    if model in ("W_elapsed", "W_gap"):
        x.append(f["trig"])
    return x


def build_matrix(rows: list[dict], model: str, thresh: float = THRESH_DEFAULT, outcome: str = "end"):
    X, y, own = [], [], []
    for ci, r in enumerate(rows):
        for _, f, yy in opportunities(r, thresh=thresh, outcome=outcome):
            X.append(design_row(f, model))
            y.append(yy)
            own.append(ci)
    return np.asarray(X, float), np.asarray(y, float), np.asarray(own, int)


def fit_logistic_ridge(X: np.ndarray, y: np.ndarray, ridge: float = RIDGE):
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd[sd == 0.0] = 1.0
    Z = np.hstack([np.ones((len(X), 1)), (X - mu) / sd])
    w = np.zeros(Z.shape[1], dtype=float)
    pen = np.full(Z.shape[1], ridge, dtype=float)
    pen[0] = 0.0
    for _ in range(100):
        z = np.clip(Z @ w, -35.0, 35.0)
        p = 1.0 / (1.0 + np.exp(-z))
        grad = Z.T @ (p - y) + pen * w
        H = (Z * (p * (1.0 - p))[:, None]).T @ Z + np.diag(pen)
        try:
            step = np.linalg.solve(H, grad)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(H, grad, rcond=None)[0]
        w -= step
        if float(np.max(np.abs(step))) < 1e-10:
            break
    return mu, sd, w


def eval_model_losses(train: list[dict], test: list[dict], model: str, thresh: float = THRESH_DEFAULT, outcome: str = "end") -> np.ndarray:
    Xtr, ytr, _ = build_matrix(train, model, thresh=thresh, outcome=outcome)
    Xte, yte, own = build_matrix(test, model, thresh=thresh, outcome=outcome)
    out = np.zeros(len(test), dtype=float)
    if len(Xtr) == 0 or len(Xte) == 0:
        return out
    if len(np.unique(ytr)) < 2:
        p0 = float(np.clip(ytr.mean(), 1e-6, 1.0 - 1e-6))
        ll = -(yte * math.log2(p0) + (1.0 - yte) * math.log2(1.0 - p0))
    else:
        mu, sd, w = fit_logistic_ridge(Xtr, ytr)
        Z = np.hstack([np.ones((len(Xte), 1)), (Xte - mu) / sd])
        z = np.clip(Z @ w, -35.0, 35.0)
        p = np.clip(1.0 / (1.0 + np.exp(-z)), 1e-12, 1.0 - 1e-12)
        ll = -(yte * np.log2(p) + (1.0 - yte) * np.log2(1.0 - p))
    np.add.at(out, own, ll)
    return out


def cluster_stats(rows: list[dict], vals: dict[str, np.ndarray], seed: int = SEED):
    by_cl = defaultdict(list)
    for i, r in enumerate(rows):
        by_cl[r["cluster"]].append(i)
    clusters = sorted(by_cl.keys())
    means = {m: {c: float(np.mean(vals[m][by_cl[c]])) for c in clusters} for m in vals}
    eq = {m: float(np.mean([means[m][c] for c in clusters])) for m in vals}
    contrasts = {}
    for a, b in (
        ("R_count", "R_gap"),
        ("R_count", "W_elapsed"),
        ("R_elapsed", "W_elapsed"),
        ("R_gap", "W_gap"),
    ):
        diff = np.array([means[a][c] - means[b][c] for c in clusters], float)
        gain = float(diff.mean())
        rng = np.random.default_rng(seed)
        if len(diff) >= 2:
            boot = np.array(
                [diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(N_BOOT)]
            )
            lo, hi = float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))
            omit = [float(np.delete(diff, k).mean()) for k in range(len(diff))]
            omit_lo, omit_hi = min(omit), max(omit)
        else:
            lo = hi = omit_lo = omit_hi = gain
        won = int((diff > 1e-12).sum())
        lost = int((diff < -1e-12).sum())
        tied = len(diff) - won - lost
        pct = 100.0 * gain / eq[a] if eq[a] > 0 else 0.0
        contrasts[f"{a}-{b}"] = {
            "gain": gain,
            "pct": pct,
            "ci_lo": lo,
            "ci_hi": hi,
            "omit_lo": omit_lo,
            "omit_hi": omit_hi,
            "won": won,
            "tied": tied,
            "lost": lost,
            "by_cluster": dict(zip(clusters, diff.tolist())),
        }
    return clusters, eq, contrasts


def run_loco(rows: list[dict], thresh: float = THRESH_DEFAULT, outcome: str = "end", min_len: int = 9):
    sub = [r for r in rows if r["n_clicks"] >= min_len]
    clusters = sorted({r["cluster"] for r in sub})
    if len(clusters) < 2 or len(sub) < 2:
        return None
    losses = {m: np.zeros(len(sub), dtype=float) for m in MODELS}
    idx_by_cl = defaultdict(list)
    for i, r in enumerate(sub):
        idx_by_cl[r["cluster"]].append(i)
    for cl in clusters:
        tr = [r for r in sub if r["cluster"] != cl]
        te = [r for r in sub if r["cluster"] == cl]
        te_idx = idx_by_cl[cl]
        for m in MODELS:
            ll = eval_model_losses(tr, te, m, thresh=thresh, outcome=outcome)
            for k, gi in enumerate(te_idx):
                losses[m][gi] = ll[k]
    n_opp = sum(sum(1 for _ in opportunities(r, thresh=thresh, outcome=outcome)) for r in sub)
    cl_list, eq, contrasts = cluster_stats(sub, losses)
    return {
        "n_trains": len(sub),
        "n_opp": n_opp,
        "n_clusters": len(cl_list),
        "losses": eq,
        "contrasts": contrasts,
    }


def run_transfer(train_rows: list[dict], test_rows: list[dict], thresh: float = THRESH_DEFAULT, outcome: str = "end", min_len: int = 9):
    tr = [r for r in train_rows if r["n_clicks"] >= min_len]
    te = [r for r in test_rows if r["n_clicks"] >= min_len]
    if not tr or not te:
        return None
    losses = {m: eval_model_losses(tr, te, m, thresh=thresh, outcome=outcome) for m in MODELS}
    n_opp = sum(sum(1 for _ in opportunities(r, thresh=thresh, outcome=outcome)) for r in te)
    cl_list, eq, contrasts = cluster_stats(te, losses)
    return {
        "n_trains": len(te),
        "n_opp": n_opp,
        "n_clusters": len(cl_list),
        "losses": eq,
        "contrasts": contrasts,
    }


def matched_peer_test(rows: list[dict], thresh: float = THRESH_DEFAULT, outcome: str = "end", min_len: int = 9):
    """Exact W01 matched-peer rule within collection & cluster."""
    by_cl = defaultdict(list)
    for r in rows:
        by_cl[r["cluster"]].append(r)
    issued = hits = matched = m_hits = 0
    expected = 0.0
    rem_bins = [0, 0, 0, 0]
    cl_diffs = []
    issued_cls = set()
    obs_cl, ref_cl = [], []
    for cl in sorted(by_cl):
        group = by_cl[cl]
        o_list, e_list = [], []
        for g_row in group:
            if g_row["n_clicks"] < min_len:
                continue
            g = g_row["gaps"]
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= thresh), None)
            if k is None:
                continue
            if outcome == "end":
                hit = (len(g) - k) <= 2
            else:
                idx = {"h06": 0, "h10": 1, "h15": 2}[outcome]
                j_clk = k + 1
                if j_clk not in g_row["hz"]:
                    continue
                hit = g_row["hz"][j_clk][idx] <= 2
            issued += 1
            issued_cls.add(cl)
            hits += int(hit)
            rem_bins[min(3, len(g) - k)] += 1
            elapsed = sum(g[:k])
            pace = g_row["pace"]
            peers = []
            for h_row in group:
                h = h_row["gaps"]
                if len(h) < k or max(h[7:k]) >= thresh:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(h_row["pace"] - pace)
                if dt <= 0.100 and dp <= 0.010:
                    if outcome == "end":
                        p_hit = (len(h) - k) <= 2
                    else:
                        idx = {"h06": 0, "h10": 1, "h15": 2}[outcome]
                        j_clk = k + 1
                        if j_clk not in h_row["hz"]:
                            continue
                        p_hit = h_row["hz"][j_clk][idx] <= 2
                    peers.append((dt + 4.0 * dp, p_hit))
            if peers:
                near = sorted(peers, key=lambda x: x[0])[:3]
                o_list.append(1.0 if hit else 0.0)
                e_list.append(mean(1.0 if p[1] else 0.0 for p in near))
        if o_list:
            matched += len(o_list)
            m_hits += int(sum(o_list))
            expected += float(sum(e_list))
            mo, me = mean(o_list), mean(e_list)
            obs_cl.append(mo)
            ref_cl.append(me)
            cl_diffs.append(mo - me)
    ci = (0.0, 0.0)
    if len(cl_diffs) >= 2:
        arr = np.asarray(cl_diffs, float)
        rng = np.random.default_rng(SEED)
        boot = np.array([arr[rng.integers(0, len(arr), len(arr))].mean() for _ in range(N_BOOT)])
        ci = (float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5)))
    elif cl_diffs:
        ci = (cl_diffs[0], cl_diffs[0])
    return {
        "eligible": sum(1 for r in rows if r["n_clicks"] >= min_len),
        "issued": issued,
        "issued_clusters": len(issued_cls),
        "hits": hits,
        "rem_bins": rem_bins,
        "matched": matched,
        "matched_hits": m_hits,
        "expected": expected,
        "matched_clusters": len(cl_diffs),
        "eq_obs": mean(obs_cl) if obs_cl else float("nan"),
        "eq_exp": mean(ref_cl) if ref_cl else float("nan"),
        "eq_diff": mean(cl_diffs) if cl_diffs else float("nan"),
        "ci_lo": ci[0],
        "ci_hi": ci[1],
        "won": sum(1 for d in cl_diffs if d > 1e-12),
        "tied": sum(1 for d in cl_diffs if abs(d) <= 1e-12),
        "lost": sum(1 for d in cl_diffs if d < -1e-12),
    }


def time_reversed_test(rows: list[dict], thresh: float = THRESH_DEFAULT, min_len: int = 12):
    """Exact T-1299 style forward vs time-reversed W01 net score (+1 hit, -1 FA, 0 abstain)."""
    by_cl = defaultdict(list)
    n_both = n_fwd_only = n_rev_only = 0
    fwd_h = fwd_fa = fwd_ab = 0
    rev_h = rev_fa = rev_ab = 0
    for r in rows:
        if r["n_clicks"] < min_len:
            continue
        g = r["gaps"]
        rg = list(reversed(g))
        f_ok = w01_opening(g) is not None
        r_ok = w01_opening(rg) is not None
        if f_ok and r_ok:
            n_both += 1
            kf = next((i + 1 for i in range(7, len(g)) if g[i] >= thresh), None)
            kr = next((i + 1 for i in range(7, len(rg)) if rg[i] >= thresh), None)
            sf = 0 if kf is None else (1 if len(g) - kf <= 2 else -1)
            sr = 0 if kr is None else (1 if len(rg) - kr <= 2 else -1)
            if sf == 1: fwd_h += 1
            elif sf == -1: fwd_fa += 1
            else: fwd_ab += 1
            if sr == 1: rev_h += 1
            elif sr == -1: rev_fa += 1
            else: rev_ab += 1
            by_cl[r["cluster"]].append(sf - sr)
        elif f_ok:
            n_fwd_only += 1
        elif r_ok:
            n_rev_only += 1
    cl_gains = [mean(v) for _, v in sorted(by_cl.items())]
    non_ties = [x for x in cl_gains if abs(x) > 1e-12]
    wins = sum(1 for x in non_ties if x > 0)
    # Exact one-sided binomial p (p=0.5)
    p_sign = (
        sum(math.comb(len(non_ties), k) for k in range(wins, len(non_ties) + 1)) / (2 ** len(non_ties))
        if non_ties
        else 1.0
    )
    return {
        "n_both": n_both,
        "n_fwd_only": n_fwd_only,
        "n_rev_only": n_rev_only,
        "fwd": (fwd_h, fwd_fa, fwd_ab),
        "rev": (rev_h, rev_fa, rev_ab),
        "n_clusters": len(cl_gains),
        "n_nontied": len(non_ties),
        "wins": wins,
        "eq_gain": mean(cl_gains) if cl_gains else float("nan"),
        "p_sign": p_sign,
    }


def suffix_perm_null(rows: list[dict], thresh: float = THRESH_DEFAULT, min_len: int = 12):
    """Fix first 8 gaps & burst length; permute g[8:] 1,000 times."""
    sub = [r for r in rows if r["n_clicks"] >= min_len and len(r["gaps"]) >= 9]
    if not sub:
        return None
    obs_hits = obs_iss = 0
    for r in sub:
        g = r["gaps"]
        k = next((i + 1 for i in range(7, len(g)) if g[i] >= thresh), None)
        if k is not None:
            obs_iss += 1
            obs_hits += int((len(g) - k) <= 2)
    obs_rate = obs_hits / obs_iss if obs_iss else float("nan")
    rng = np.random.default_rng(SEED)
    perm_rates = []
    for _ in range(N_PERM):
        ph = pi = 0
        for r in sub:
            g = r["gaps"]
            suf = list(g[8:])
            rng.shuffle(suf)
            pg = g[:8] + suf
            k = next((i + 1 for i in range(7, len(pg)) if pg[i] >= thresh), None)
            if k is not None:
                pi += 1
                ph += int((len(pg) - k) <= 2)
        if pi > 0:
            perm_rates.append(ph / pi)
    p_val = (1 + sum(1 for pr in perm_rates if pr >= obs_rate - 1e-12)) / (1 + len(perm_rates)) if perm_rates else 1.0
    return {
        "n_trains": len(sub),
        "obs_hits": obs_hits,
        "obs_issued": obs_iss,
        "obs_rate": obs_rate,
        "perm_mean": mean(perm_rates) if perm_rates else float("nan"),
        "p_perm": p_val,
    }


def fmt_contrast(c: dict) -> str:
    return (
        f"{c['gain']:+.5f} ({c['pct']:+.2f}%) "
        f"CI=[{c['ci_lo']:+.5f}, {c['ci_hi']:+.5f}] "
        f"omit=[{c['omit_lo']:+.5f}, {c['omit_hi']:+.5f}] "
        f"W/T/L={c['won']}/{c['tied']}/{c['lost']}"
    )


def summarize_collection(label: str, rows: list[dict]):
    print(f"\n==================== {label} ====================")
    clusters = sorted({r["cluster"] for r in rows})
    n12 = sum(1 for r in rows if r["n_clicks"] >= 12)
    print(
        f"Eligible trains: {len(rows)} (>=12 clicks: {n12}), clusters: {len(clusters)}"
    )
    if not rows:
        return {}
    snrs = [r["snr_db"] for r in rows]
    hss = [r["hs"] for r in rows]
    ipis = [r["ipi_ms"] for r in rows if r["ipi_ms"] > 0]
    print(
        f"Acoustics: SNR med={median(snrs):.1f} dB, high_share med={median(hss):.3f}, "
        f"IPI med={(median(ipis) if ipis else float('nan')):.2f} ms (n_valid={len(ipis)})"
    )
    out = {}
    for outcome in ("end", "h10"):
        mp = matched_peer_test(rows, outcome=outcome, min_len=9)
        mp12 = matched_peer_test(rows, outcome=outcome, min_len=12)
        print(
            f"  [Matched peer {outcome}] all: {mp['hits']}/{mp['issued']} raw ({mp['rem_bins']}), "
            f"matched {mp['matched_hits']}/{mp['matched']} vs {mp['expected']:.2f} "
            f"(cl={mp['matched_clusters']}: {mp['eq_obs']:.1%} vs {mp['eq_exp']:.1%}, "
            f"diff={mp['eq_diff']:+.3f} CI=[{mp['ci_lo']:+.3f},{mp['ci_hi']:+.3f}] "
            f"W/T/L={mp['won']}/{mp['tied']}/{mp['lost']})"
        )
        print(
            f"  [Matched peer {outcome}] >=12: {mp12['hits']}/{mp12['issued']} raw ({mp12['rem_bins']}), "
            f"matched {mp12['matched_hits']}/{mp12['matched']} vs {mp12['expected']:.2f} "
            f"(cl={mp12['matched_clusters']}: {mp12['eq_obs']:.1%} vs {mp12['eq_exp']:.1%}, "
            f"diff={mp12['eq_diff']:+.3f} CI=[{mp12['ci_lo']:+.3f},{mp12['ci_hi']:+.3f}] "
            f"W/T/L={mp12['won']}/{mp12['tied']}/{mp12['lost']})"
        )
        loco = run_loco(rows, outcome=outcome, min_len=9)
        loco12 = run_loco(rows, outcome=outcome, min_len=12)
        if loco:
            print(
                f"  [LOCO {outcome}] n={loco['n_trains']} opp={loco['n_opp']} cl={loco['n_clusters']} "
                + " ".join(f"{m}={loco['losses'][m]:.4f}" for m in MODELS)
            )
            for key in ("R_count-R_gap", "R_count-W_elapsed", "R_elapsed-W_elapsed", "R_gap-W_gap"):
                print(f"    {key:18s}: {fmt_contrast(loco['contrasts'][key])}")
        if loco12:
            print(
                f"  [LOCO {outcome} >=12] n={loco12['n_trains']} opp={loco12['n_opp']} cl={loco12['n_clusters']} "
                f"R_count-R_gap={fmt_contrast(loco12['contrasts']['R_count-R_gap'])}"
            )
        out[outcome] = {"mp": mp, "mp12": mp12, "loco": loco, "loco12": loco12}
    rev = time_reversed_test(rows, min_len=12)
    print(
        f"  [Time-reversed >=12] both={rev['n_both']} (fwd_only={rev['n_fwd_only']}, rev_only={rev['n_rev_only']}), "
        f"fwd={rev['fwd']} rev={rev['rev']}, eq_gain={rev['eq_gain']:+.3f}, "
        f"wins={rev['wins']}/{rev['n_nontied']} non-tied cl (p={rev['p_sign']:.4g})"
    )
    perm = suffix_perm_null(rows, min_len=12)
    if perm:
        print(
            f"  [Suffix perm null >=12] obs={perm['obs_hits']}/{perm['obs_issued']} ({perm['obs_rate']:.3f}) "
            f"vs perm_mean={perm['perm_mean']:.3f} (p={perm['p_perm']:.4g})"
        )
    out["rev"] = rev
    out["perm"] = perm
    return out


def threshold_sweep(label: str, rows: list[dict]):
    print(f"\n--- Shifted threshold sweep ({label}, LOCO end, >=9) ---")
    for th in (0.060, 0.080, 0.100, 0.120, 0.150):
        res = run_loco(rows, thresh=th, outcome="end", min_len=9)
        mp = matched_peer_test(rows, thresh=th, outcome="end", min_len=12)
        if res:
            c1 = res["contrasts"]["R_gap-W_gap"]
            print(
                f"  thr={int(th*1000):3d}ms: R_gap-W_gap={c1['gain']:+.5f} CI=[{c1['ci_lo']:+.5f},{c1['ci_hi']:+.5f}] | "
                f"mp>=12 {mp['matched_hits']}/{mp['matched']} vs {mp['expected']:.2f}"
            )


def evaluate_verdicts(s08_1ch: dict, s62_1ch: dict, s08_6ch: dict, tr_08_62: dict | None, tr_62_08: dict | None):
    print("\n==================== PRE-REGISTERED VERDICTS ====================")
    # Support check
    def has_support(d):
        if not d:
            return False
        mp = d["end"]["mp"]
        return mp["eligible"] >= 20 and mp["issued_clusters"] >= 4 and mp["issued"] >= 10

    sup08 = has_support(s08_1ch)
    sup62 = has_support(s62_1ch)
    print(f"Support: S08-1ch={sup08}, S62R-1ch={sup62}")
    if not (sup08 and sup62):
        print("H1 (non-counting acoustic slowdown): INCONCLUSIVE (insufficient support in primary collection)")
        print("H2 (specific 100 ms threshold > continuous gap): INCONCLUSIVE")
        return "INCONCLUSIVE", "INCONCLUSIVE"

    # H1 checks
    h1_checks = {}
    for nm, d in (("S08-1ch", s08_1ch), ("S62R-1ch", s62_1ch)):
        if not d.get("end", {}).get("loco") or not d.get("h10", {}).get("loco"):
            print("H1: INCONCLUSIVE (insufficient clusters for LOCO)")
            print("H2: INCONCLUSIVE")
            return "INCONCLUSIVE", "INCONCLUSIVE"
        c_end = d["end"]["loco"]["contrasts"]["R_count-R_gap"]
        c_h10 = d["h10"]["loco"]["contrasts"]["R_count-R_gap"]
        h1_checks[f"{nm}_end"] = c_end["gain"] > 0 and c_end["ci_lo"] > 0
        h1_checks[f"{nm}_h10"] = c_h10["gain"] > 0 and c_h10["ci_lo"] > 0
        h1_checks[f"{nm}_rev"] = (not math.isnan(d["rev"]["eq_gain"])) and d["rev"]["eq_gain"] > 0
    if s08_6ch and s08_6ch.get("end", {}).get("loco"):
        c6 = s08_6ch["end"]["loco"]["contrasts"]["R_count-R_gap"]
        h1_checks["S08-6ch_end"] = c6["gain"] > 0
    else:
        h1_checks["S08-6ch_end"] = None
    print("H1 checks:", h1_checks)
    if all(v is True for v in h1_checks.values()):
        h1 = "SUPPORTED"
    elif any(
        d["end"]["loco"]["contrasts"]["R_count-R_gap"]["gain"] <= 0
        or d["h10"]["loco"]["contrasts"]["R_count-R_gap"]["gain"] <= 0
        for d in (s08_1ch, s62_1ch)
    ) or h1_checks.get("S08-6ch_end") is False:
        h1 = "FAIL"
    else:
        h1 = "INCONCLUSIVE"

    # H2 checks (specific 100 ms threshold beats continuous gap in LOCO AND transfer + matched-peer >=12)
    h2_checks = {}
    for nm, d in (("S08-1ch", s08_1ch), ("S62R-1ch", s62_1ch)):
        for k in ("R_elapsed-W_elapsed", "R_gap-W_gap"):
            c = d["end"]["loco"]["contrasts"][k]
            h2_checks[f"{nm}_loco_{k}"] = c["gain"] > 0 and c["ci_lo"] > 0 and c["omit_lo"] > 0 and c["pct"] >= 1.0
        mp12 = d["end"]["mp12"]
        h2_checks[f"{nm}_mp12"] = mp12["matched"] > 0 and mp12["matched_hits"] > mp12["expected"]
    for nm, tr in (("S08->S62R", tr_08_62), ("S62R->S08", tr_62_08)):
        if tr:
            for k in ("R_elapsed-W_elapsed", "R_gap-W_gap"):
                c = tr["contrasts"][k]
                h2_checks[f"{nm}_{k}"] = c["gain"] > 0 and c["ci_lo"] > 0 and c["omit_lo"] > 0 and c["pct"] >= 1.0
    print("H2 checks:", h2_checks)
    if h1 == "SUPPORTED" and all(v is True for v in h2_checks.values()):
        h2 = "SUPPORTED"
    elif any(
        d["end"]["loco"]["contrasts"][k]["gain"] <= 0
        for d in (s08_1ch, s62_1ch)
        for k in ("R_elapsed-W_elapsed", "R_gap-W_gap")
    ):
        h2 = "FAIL"
    else:
        h2 = "INCONCLUSIVE"
    print(f"FINAL VERDICT: H1={h1} | H2={h2}")
    return h1, h2


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rows", type=Path, default=Path("experiments/blind-audio-w01-rows.tsv"))
    args = ap.parse_args()
    all_rows = load_rows(args.rows)
    print(f"Loaded {len(all_rows)} derived rapid-opening rows from {args.rows}")

    def sel(col, stream, cond="primary"):
        return [r for r in all_rows if r["collection"] == col and r["stream"] == stream and r["cond"] == cond]

    s08_1ch = summarize_collection("S08 Hawaii HELD-OUT (1ch primary)", sel("S08", "1ch", "primary"))
    s08_6ch = summarize_collection("S08 Hawaii HELD-OUT (6ch bearing-separated)", sel("S08", "6ch", "primary"))
    s62_1ch = summarize_collection("S62R Dominica HELD-OUT (1ch primary)", sel("S62R", "1ch", "primary"))
    s285_rows = sel("S285P", "1ch", "primary")
    if s285_rows:
        summarize_collection("S285P California Current HELD-OUT (1ch primary)", s285_rows)
    dev_rows = sel("S08_DEV", "6ch", "dev_far_groups")
    if dev_rows:
        summarize_collection("S08 DEV 2017-07-19 (far-groups reference, NOT holdout)", dev_rows)

    print("\n==================== CROSS-OCEAN TRANSFER (end) ====================")
    tr_08_62 = run_transfer(sel("S08", "1ch"), sel("S62R", "1ch"), outcome="end")
    tr_62_08 = run_transfer(sel("S62R", "1ch"), sel("S08", "1ch"), outcome="end")
    for nm, tr in (("S08 -> S62R", tr_08_62), ("S62R -> S08", tr_62_08)):
        if tr:
            print(f"  [{nm}] n={tr['n_trains']} opp={tr['n_opp']} cl={tr['n_clusters']} " + " ".join(f"{m}={tr['losses'][m]:.4f}" for m in MODELS))
            for k in ("R_count-R_gap", "R_count-W_elapsed", "R_elapsed-W_elapsed", "R_gap-W_gap"):
                print(f"    {k:18s}: {fmt_contrast(tr['contrasts'][k])}")
    for outcome in ("h06", "h10", "h15"):
        tr_a = run_transfer(sel("S08", "1ch"), sel("S62R", "1ch"), outcome=outcome)
        tr_b = run_transfer(sel("S62R", "1ch"), sel("S08", "1ch"), outcome=outcome)
        if tr_a and tr_b:
            print(f"  [Transfer {outcome}] S08->S62R R_count-R_gap={tr_a['contrasts']['R_count-R_gap']['gain']:+.5f}, R_gap-W_gap={tr_a['contrasts']['R_gap-W_gap']['gain']:+.5f} | "
                  f"S62R->S08 R_count-R_gap={tr_b['contrasts']['R_count-R_gap']['gain']:+.5f}, R_gap-W_gap={tr_b['contrasts']['R_gap-W_gap']['gain']:+.5f}")

    threshold_sweep("S08-1ch", sel("S08", "1ch"))
    threshold_sweep("S62R-1ch", sel("S62R", "1ch"))
    if s08_6ch:
        threshold_sweep("S08-6ch", sel("S08", "6ch"))

    print("\n==================== DETECTOR & BOUNDARY SENSITIVITIES ====================")
    for cond in ("thr8", "thr15", "ref25", "tend060", "tend150", "tend200"):
        for col, st in (("S08", "1ch"), ("S62R", "1ch")):
            sub = sel(col, st, cond)
            if not sub:
                continue
            loco = run_loco(sub, outcome="end")
            mp12 = matched_peer_test(sub, outcome="end", min_len=12)
            if loco:
                c_ng = loco["contrasts"]["R_count-R_gap"]
                c_th = loco["contrasts"]["R_gap-W_gap"]
                print(
                    f"  {col:4s} {cond:7s}: n={len(sub):3d} cl={loco['n_clusters']:2d} "
                    f"R_count-R_gap={c_ng['gain']:+.4f} CI=[{c_ng['ci_lo']:+.4f},{c_ng['ci_hi']:+.4f}] "
                    f"R_gap-W_gap={c_th['gain']:+.4f} CI=[{c_th['ci_lo']:+.4f},{c_th['ci_hi']:+.4f}] | "
                    f"mp>=12 {mp12['matched_hits']}/{mp12['matched']} vs {mp12['expected']:.2f}"
                )

    evaluate_verdicts(s08_1ch, s62_1ch, s08_6ch, tr_08_62, tr_62_08)


if __name__ == "__main__":
    main()
