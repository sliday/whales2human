"""Fast (~5 s) offline forecast replay from experiments/quorum-descent-rows.tsv.

Reproduces all model scores, date-equal LODO CV metrics, date-cluster bootstrap CIs,
date-stratified permutations, cross-date session swaps, future-quorum and past-dive
mirror controls, secondary pulse-interval-cluster predictors, and the shallow vs deep
cohort split directly from the committed derived scalar table without re-downloading
S06 or S19A archives.

Usage:
  python3 -I experiments/quorum_descent_replay_table.py
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

SEED = 20261222
RIDGE = 5.0
M0_RATE = ["log1p_n_nw", "nw_rate_min", "log1p_n_own", "own_called_60s"]
M0_KIN = [
    "depth_m",
    "v_speed_60s",
    "v_speed_10s",
    "pitch_mean_10s",
    "cos_roll_10s",
    "sin_roll_10s",
    "roll_std_10s",
    "min_since_deep",
]
M0_ALL = M0_RATE + M0_KIN
M0_COMPACT = ["log1p_n_nw", "log1p_n_own", "depth_m", "v_speed_60s", "pitch_mean_10s", "roll_std_10s"]


def load_rows(path: Path) -> list[dict]:
    out = []
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            row = {k: v for k, v in r.items()}
            for k in (
                "anchor_line",
                "is_dev",
                "post_skip",
                "shallow",
                "not_descending",
                "y_dive",
                "y_past",
                "past_covered",
                "n_nw",
                "n_own",
                "own_called_60s",
                "v_ipi",
                "v_gt272",
                "v_tol15",
                "v_tol20",
                "o_overlap",
                "fut_n_nw",
                "fut_v_ipi",
            ):
                row[k] = int(r[k])
            for k in (
                "t0",
                "span_s",
                "nw_rate_min",
                "log2_v_ipi",
                "log2_1p_v_gt272",
                "v_pair",
                "log2_fut_v",
                "depth_m",
                "v_speed_60s",
                "v_speed_10s",
                "pitch_mean_10s",
                "cos_roll_10s",
                "sin_roll_10s",
                "roll_std_10s",
                "min_since_deep",
            ):
                row[k] = float(r[k])
            row["log1p_n_nw"] = math.log1p(row["n_nw"])
            row["log1p_n_own"] = math.log1p(row["n_own"])
            row["y_long"] = int(r["y_long"]) if r["y_long"] != "" else None
            out.append(row)
    return out


def _fit_std(Z: np.ndarray, y: np.ndarray, w: np.ndarray, lam: float, pen_diag: np.ndarray, eye: np.ndarray) -> np.ndarray:
    b = np.zeros(Z.shape[1])
    for _ in range(50):
        eta = Z @ b
        np.clip(eta, -30.0, 30.0, out=eta)
        p = 1.0 / (1.0 + np.exp(-eta))
        g = Z.T @ (w * (p - y)) + pen_diag * b
        W = w * p * (1.0 - p)
        H = (Z * W[:, None]).T @ Z + eye
        step = np.linalg.solve(H, g)
        b -= step
        if float(np.max(np.abs(step))) < 1e-10:
            break
    return b


def prep_folds(X0: np.ndarray, y: np.ndarray, dates: np.ndarray, lam: float = RIDGE) -> tuple[list[tuple], np.ndarray, np.ndarray, np.ndarray, list[str]]:
    uniq = sorted(set(dates.tolist()))
    d_idx = [np.flatnonzero(dates == d) for d in uniq]
    p0 = np.empty(len(y))
    folds = []
    p0_cols = X0.shape[1]
    pen0 = np.full(p0_cols + 1, lam)
    pen0[0] = 0.0
    eye0 = np.diag(pen0 + 1e-10)
    eye0[0, 0] = 1e-10
    pen1 = np.full(p0_cols + 2, lam)
    pen1[0] = 0.0
    eye1 = np.diag(pen1 + 1e-10)
    eye1[0, 0] = 1e-10
    for idx_te in d_idx:
        mask = np.ones(len(y), dtype=bool)
        mask[idx_te] = False
        idx_tr = np.flatnonzero(mask)
        ytr = y[idx_tr]
        if len(set(ytr.tolist())) < 2:
            pv = float(np.mean(ytr))
            p0[idx_te] = pv
            folds.append((idx_tr, idx_te, None, None, None, None, pv, pen1, eye1))
            continue
        tr_dates = dates[idx_tr].tolist()
        cnt = Counter(tr_dates)
        nd = len(cnt)
        sw = np.array([1.0 / (nd * cnt[dt]) for dt in tr_dates])
        w = sw * (len(idx_tr) / sw.sum())
        wsum = w.sum()
        Xtr = X0[idx_tr]
        mu = (w[:, None] * Xtr).sum(axis=0) / wsum
        sd = np.sqrt(np.maximum((w[:, None] * (Xtr - mu) ** 2).sum(axis=0) / wsum, 0.0))
        sd[sd < 1e-12] = 1.0
        Ztr0 = np.empty((len(idx_tr), p0_cols + 1))
        Ztr0[:, 0] = 1.0
        Ztr0[:, 1:] = (Xtr - mu) / sd
        Zte0 = np.empty((len(idx_te), p0_cols + 1))
        Zte0[:, 0] = 1.0
        Zte0[:, 1:] = (X0[idx_te] - mu) / sd
        b0 = _fit_std(Ztr0, ytr, w, lam, pen0, eye0)
        p0[idx_te] = 1.0 / (1.0 + np.exp(-np.clip(Zte0 @ b0, -30.0, 30.0)))
        folds.append((idx_tr, idx_te, Ztr0, Zte0, ytr, w, None, pen1, eye1))
    p0c = np.clip(p0, 1e-6, 1.0 - 1e-6)
    ll0 = -(y * np.log(p0c) + (1.0 - y) * np.log(1.0 - p0c))
    br0 = (y - p0c) ** 2
    return folds, ll0, br0, d_idx, uniq


def eval_add_col(folds: list[tuple], ll0: np.ndarray, br0: np.ndarray, d_idx: list[np.ndarray], uniq: list[str], y: np.ndarray, v: np.ndarray, lam: float = RIDGE, want_details: bool = False) -> float | dict:
    p1 = np.empty(len(y))
    pos_folds = 0
    for idx_tr, idx_te, Ztr0, Zte0, ytr, w, const_pv, pen1, eye1 in folds:
        if Ztr0 is None:
            p1[idx_te] = const_pv
            continue
        vtr = v[idx_tr]
        wsum = w.sum()
        mv = float(np.dot(w, vtr) / wsum)
        sv = math.sqrt(max(float(np.dot(w, (vtr - mv) ** 2) / wsum), 0.0))
        if sv < 1e-12:
            sv = 1.0
        Ztr1 = np.empty((len(idx_tr), Ztr0.shape[1] + 1))
        Ztr1[:, :-1] = Ztr0
        Ztr1[:, -1] = (vtr - mv) / sv
        Zte1 = np.empty((len(idx_te), Zte0.shape[1] + 1))
        Zte1[:, :-1] = Zte0
        Zte1[:, -1] = (v[idx_te] - mv) / sv
        b1 = _fit_std(Ztr1, ytr, w, lam, pen1, eye1)
        if b1[-1] > 0.0:
            pos_folds += 1
        p1[idx_te] = 1.0 / (1.0 + np.exp(-np.clip(Zte1 @ b1, -30.0, 30.0)))
    np.clip(p1, 1e-6, 1.0 - 1e-6, out=p1)
    ll1 = -(y * np.log(p1) + (1.0 - y) * np.log(1.0 - p1))
    d_ll_vals = [float((ll0[ix] - ll1[ix]).mean()) for ix in d_idx]
    mean_dll = sum(d_ll_vals) / len(d_ll_vals)
    if not want_details:
        return mean_dll
    br1 = (y - p1) ** 2
    d_br = float(np.mean([(br0[ix] - br1[ix]).mean() for ix in d_idx]))
    return dict(
        ll0=float(np.mean([ll0[ix].mean() for ix in d_idx])),
        ll1=float(np.mean([ll1[ix].mean() for ix in d_idx])),
        d_ll=mean_dll,
        d_br=d_br,
        by_date=dict(zip(uniq, d_ll_vals)),
        pos_folds=pos_folds,
        n_folds=len(folds),
    )


def n_nw_bin(n_nw: int) -> int:
    if n_nw <= 2:
        return 0
    if n_nw <= 5:
        return 1
    if n_nw <= 10:
        return 2
    return 3


def replay_cohort(rows: list[dict], title: str, n_perm: int = 1000, n_swap: int = 200, n_boot: int = 10000) -> None:
    print(f"\n=== {title} ===")
    dates = np.array([r["date"] for r in rows])
    uniq = sorted(set(dates.tolist()))
    y = np.array([float(r["y_dive"]) for r in rows])
    info = [d for d in uniq if len({int(r["v_ipi"] >= 2) for r in rows if r["date"] == d}) == 2]
    X0 = np.array([[r[c] for c in M0_ALL] for r in rows], dtype=float)
    v = np.array([r["log2_v_ipi"] for r in rows], dtype=float)

    folds, ll0, br0, d_idx, uniq = prep_folds(X0, y, dates)
    res = eval_add_col(folds, ll0, br0, d_idx, uniq, y, v, want_details=True)

    dom = max(Counter(dates.tolist()).items(), key=lambda kv: (kv[1], kv[0]))[0]
    m_nd = dates != dom
    f_nd, ll0_nd, br0_nd, di_nd, u_nd = prep_folds(X0[m_nd], y[m_nd], dates[m_nd])
    res_nd = eval_add_col(f_nd, ll0_nd, br0_nd, di_nd, u_nd, y[m_nd], v[m_nd], want_details=True)
    info_pos = sum(res["by_date"][d] > 0 for d in info)
    print(f"n={len(rows)}, dates={len(uniq)}, info_dates={len(info)} ({info_pos} improved), dives={int(y.sum())}/{len(y)}")
    print(f"M0->M1: LL {res['ll0']:.5f} -> {res['ll1']:.5f} (dLL={res['d_ll']:+.5f}, dBrier={res['d_br']:+.5f}), pos_folds={res['pos_folds']}/{res['n_folds']}")
    print(f"leave {dom} out: dLL={res_nd['d_ll']:+.5f}")

    rng = np.random.default_rng(SEED)
    vals = np.array([res["by_date"][d] for d in uniq])
    bm = vals[rng.integers(0, len(uniq), size=(n_boot, len(uniq)))].mean(axis=1)
    print(f"date-bootstrap 95% CI: [{np.quantile(bm, 0.025):+.5f}, {np.quantile(bm, 0.975):+.5f}]")

    for nm, cols in (("M0_rate", M0_RATE), ("M0_kin", M0_KIN), ("M0_compact", M0_COMPACT)):
        Xs = np.array([[r[c] for c in cols] for r in rows], dtype=float)
        fs, l0s, b0s, dis, us = prep_folds(Xs, y, dates)
        print(f"{nm} dLL={eval_add_col(fs, l0s, b0s, dis, us, y, v):+.5f}", end=", " if nm != "M0_compact" else "\n")

    v_fut = np.array([r["log2_fut_v"] for r in rows], dtype=float)
    fut_dll = eval_add_col(folds, ll0, br0, d_idx, uniq, y, v_fut)
    pm = np.array([r["past_covered"] == 1 for r in rows])
    yp = np.array([float(r["y_past"]) for r in rows])
    if pm.sum() >= 15 and len(set(yp[pm].tolist())) == 2:
        fp, l0p, b0p, dip, up = prep_folds(X0[pm], yp[pm], dates[pm])
        past_dll = eval_add_col(fp, l0p, b0p, dip, up, yp[pm], v[pm])
    else:
        past_dll = float("nan")
    print(f"future-quorum dLL={fut_dll:+.5f}, past-dive mirror dLL={past_dll:+.5f}")

    rng_p = np.random.default_rng(SEED + 2)
    strata = defaultdict(list)
    for i, r in enumerate(rows):
        strata[(r["date"], n_nw_bin(r["n_nw"]))].append(i)
    pnull = np.empty(n_perm)
    for k in range(n_perm):
        vp = v.copy()
        for idxs in strata.values():
            if len(idxs) > 1:
                vp[idxs] = rng_p.permutation(v[idxs])
        pnull[k] = eval_add_col(folds, ll0, br0, d_idx, uniq, y, vp)
    print(f"date x N_nw perm ({n_perm}): p={(1 + np.sum(pnull >= res['d_ll'] - 1e-12)) / (1 + n_perm):.4f}, p95={np.quantile(pnull, 0.95):+.5f}")

    rng_s = np.random.default_rng(SEED + 3)
    by_bin = defaultdict(list)
    for i, r in enumerate(rows):
        by_bin[n_nw_bin(r["n_nw"])].append(i)
    pools = [[j for j in by_bin[n_nw_bin(r["n_nw"])] if rows[j]["date"] != r["date"]] or [j for j in range(len(rows)) if rows[j]["date"] != r["date"]] for r in rows]
    snull = np.empty(n_swap)
    for k in range(n_swap):
        vsw = np.array([v[pools[i][int(rng_s.integers(len(pools[i])))]] for i in range(len(rows))])
        snull[k] = eval_add_col(folds, ll0, br0, d_idx, uniq, y, vsw)
    print(f"cross-date swap ({n_swap}): p={(1 + np.sum(snull >= res['d_ll'] - 1e-12)) / (1 + n_swap):.4f}, p95={np.quantile(snull, 0.95):+.5f}")

    for col in ("log2_1p_v_gt272", "o_overlap", "v_pair", "v_tol15", "v_tol20"):
        vf = np.array([r[col] for r in rows], dtype=float)
        if np.std(vf) > 1e-12:
            print(f"  {col:18s}: dLL={eval_add_col(folds, ll0, br0, d_idx, uniq, y, vf):+.5f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv", type=Path, default=Path(__file__).with_name("quorum-descent-rows.tsv"))
    ap.add_argument("--n-perm", type=int, default=1000)
    ap.add_argument("--n-swap", type=int, default=200)
    args = ap.parse_args()
    rows = load_rows(args.tsv)
    sh = [r for r in rows if r["shallow"] == 1]
    nd = [r for r in sh if r["not_descending"] == 1]
    deep = [r for r in rows if r["shallow"] == 0]
    print(
        f"Cohort split (n={len(rows)}): shallow (<20 m)={len(sh)} "
        f"(not_descending={len(nd)}, failing_not_descending={len(sh) - len(nd)}), "
        f"deep (>=20 m)={len(deep)}"
    )
    replay_cohort(sh, "PRIMARY: Shallow pre-decision (depth < 20 m, pulse-interval clusters)", args.n_perm, args.n_swap)
    replay_cohort(rows, "SECONDARY A: All depths (mixed cohort: no forecast gain; not a departure test)", min(args.n_perm, 500), min(args.n_swap, 200))
    if len(nd) >= 20 and len({r["y_dive"] for r in nd}) == 2:
        replay_cohort(nd, "SECONDARY B: Not already descending (<20 m, v10<0.5, pitch>-20)", min(args.n_perm, 500), min(args.n_swap, 200))
    lng = [dict(r, y_dive=r["y_long"]) for r in sh if r["y_long"] is not None]
    if len(lng) >= 20 and len({r["y_dive"] for r in lng}) == 2:
        replay_cohort(lng, "SECONDARY C: Shallow, Y_long (>=20 min below 10 m)", min(args.n_perm, 500), min(args.n_swap, 200))


if __name__ == "__main__":
    main()
