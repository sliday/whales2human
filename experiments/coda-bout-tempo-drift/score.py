#!/usr/bin/env python3
"""Within-bout coda tempo drift and inter-coda gap coupling on single wearers (S19A).

Implements experiments/coda-bout-tempo-drift/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

SHA_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SHA_S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
NOISE_TYPES = {"", "NOISE", "*NOISE*", "#N/A", "NA", "NAN"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_date_s01(raw: str) -> str | None:
    s = (raw or "").strip()
    if not s:
        return None
    sep = "-" if "-" in s else "/"
    p = s.split(sep)
    if len(p) == 3 and all(x.isdigit() for x in p):
        if len(p[0]) == 4:
            y, m, d = map(int, p)
        else:
            a, b, y = map(int, p)
            if y < 100:
                y += 2000 if y < 70 else 1900
            m, d = (a, b) if (b > 12 and a <= 12) else (b, a)
        if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{m:02d}-{d:02d}"
    return None


def valid_ctype(raw: str) -> str | None:
    s = (raw or "").strip()
    if not s or s.upper() in NOISE_TYPES or "NOISE" in s.upper():
        return None
    return s


def load_s19a_focal(data_dir: Path) -> list[dict]:
    p_s19a = data_dir / "S19A.csv"
    p_s01 = data_dir / "DominicaCodas.csv"
    if sha256_file(p_s19a) != SHA_S19A:
        raise ValueError("SHA-256 mismatch for S19A.csv")
    if sha256_file(p_s01) != SHA_S01:
        raise ValueError("SHA-256 mismatch for DominicaCodas.csv")

    cnum_to_date: dict[str, str] = {}
    with p_s01.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            dt = norm_date_s01(row.get("Date", ""))
            cn = (row.get("codaNUM2018", "") or "").strip()
            if dt and cn:
                cnum_to_date[cn] = dt

    raw = []
    tag_dates: dict[str, Counter] = defaultdict(Counter)
    with p_s19a.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if (row.get("Focal", "") or "").strip() not in ("1", "1.0"):
                continue
            tag = (row.get("Tag", "") or "").strip()
            cn = (row.get("codaNUM2018", "") or "").strip()
            if tag and cn in cnum_to_date:
                tag_dates[tag][cnum_to_date[cn]] += 1
            ct = valid_ctype(row.get("guy_coda_type", ""))
            if not tag or not ct:
                continue
            try:
                tsto = float((row.get("TsTo", "") or "").strip())
            except ValueError:
                continue
            if not math.isfinite(tsto):
                continue
            icis = []
            for k in range(1, 41):
                sv = (row.get(f"ICI{k}", "") or "").strip()
                if not sv:
                    break
                try:
                    v = float(sv)
                except ValueError:
                    break
                if not math.isfinite(v) or v <= 0.0:
                    break
                icis.append(v)
            if len(icis) < 2:
                continue
            raw.append({
                "tag": tag,
                "tsto": tsto,
                "ctype": ct,
                "icis": icis,
                "m": len(icis),
                "tempo": float(np.mean(np.log(np.asarray(icis, dtype=np.float64)))),
            })

    modal = {t: cnt.most_common(1)[0][0] for t, cnt in tag_dates.items() if cnt}
    dated = []
    for rec in raw:
        dt = modal.get(rec["tag"])
        if dt:
            rec["date"] = dt
            dated.append(rec)

    # Cross-tag deduplication within (date, m) at max|ICI_a - ICI_b| <= 0.002 s:
    # exclude BOTH copies whenever two different tags claim the same coda.
    dated.sort(key=lambda r: (r["date"], r["m"], r["tag"], r["tsto"]))
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, rec in enumerate(dated):
        by_dm[(rec["date"], rec["m"])].append(idx)
    contested = [False] * len(dated)
    for idxs in by_dm.values():
        k = len(idxs)
        for a_i in range(k):
            ia = idxs[a_i]
            ra = dated[ia]
            for b_i in range(a_i + 1, k):
                ib = idxs[b_i]
                rb = dated[ib]
                if ra["tag"] == rb["tag"]:
                    continue
                if max(abs(x - y) for x, y in zip(ra["icis"], rb["icis"])) <= 0.002:
                    contested[ia] = True
                    contested[ib] = True
    deduped = [rec for idx, rec in enumerate(dated) if not contested[idx]]
    return deduped


def segment_bouts(
    records: list[dict],
    max_dt: float = 30.0,
    min_len: int = 5,
    exclude_ctypes: set[str] | None = None,
) -> list[dict]:
    by_tag: dict[str, list[dict]] = defaultdict(list)
    for r in records:
        if exclude_ctypes and r["ctype"] in exclude_ctypes:
            continue
        by_tag[r["tag"]].append(r)

    bouts = []
    bid = 0
    for tag in sorted(by_tag):
        recs = sorted(by_tag[tag], key=lambda x: x["tsto"])
        cur = [recs[0]]
        for r in recs[1:]:
            dt = r["tsto"] - cur[-1]["tsto"]
            if r["ctype"] == cur[-1]["ctype"] and 0.0 < dt <= max_dt:
                cur.append(r)
            else:
                if len(cur) >= min_len:
                    bouts.append({"id": bid, "date": cur[0]["date"], "tag": tag, "ctype": cur[0]["ctype"], "codas": cur})
                    bid += 1
                cur = [r]
        if len(cur) >= min_len:
            bouts.append({"id": bid, "date": cur[0]["date"], "tag": tag, "ctype": cur[0]["ctype"], "codas": cur})
            bid += 1
    return bouts


def ols_slope(x: np.ndarray, y: np.ndarray) -> float:
    dx = x - x.mean()
    dy = y - y.mean()
    den = float(np.dot(dx, dx))
    return float(np.dot(dx, dy) / den) if den > 0.0 else 0.0


def sign_flip_p(vals: list[float], rng: np.random.Generator, n_flips: int = 10000) -> float:
    d = len(vals)
    if d == 0:
        return 1.0
    obs = abs(sum(vals) / d)
    if d <= 16:
        tot = 1 << d
        cnt = 0
        for mask in range(tot):
            s = 0.0
            for i in range(d):
                s += vals[i] if ((mask >> i) & 1) else -vals[i]
            if abs(s / d) >= obs - 1e-15:
                cnt += 1
        return cnt / tot
    arr = np.asarray(vals, dtype=np.float64)
    signs = rng.choice([-1.0, 1.0], size=(n_flips, d))
    means = np.abs(signs @ arr) / d
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_flips + 1))


def bootstrap_ci(vals: list[float], rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    lo, hi = np.quantile(arr[idx].mean(axis=1), [0.025, 0.975], method="linear")
    return float(lo), float(hi)


def eval_p1_drift(bouts: list[dict], n_perm: int = 1000, seed: int = 20261224) -> dict:
    by_date: dict[str, list[dict]] = defaultdict(list)
    for b in bouts:
        L = len(b["codas"])
        pos = np.linspace(0.0, 1.0, L, dtype=np.float64)
        T = np.asarray([c["tempo"] for c in b["codas"]], dtype=np.float64)
        sl = ols_slope(pos, T)
        by_date[b["date"]].append({"pos": pos, "T": T, "slope": sl})

    dates = sorted(by_date.keys())
    n_dates = len(dates)
    date_means = [float(np.mean([x["slope"] for x in by_date[dt]])) for dt in dates]
    b_date = float(np.mean(date_means))
    pos_dates = sum(1 for v in date_means if v > 0.0)
    neg_dates = sum(1 for v in date_means if v < 0.0)

    rng = np.random.default_rng(seed)
    p_date = sign_flip_p(date_means, rng)
    ci_lo, ci_hi = bootstrap_ci(date_means, rng)

    # 1,000-permutation within-bout order shuffle
    rng_p = np.random.default_rng(seed)
    null_means = np.zeros(n_perm, dtype=np.float64)
    for dt in dates:
        blist = by_date[dt]
        w = 1.0 / (n_dates * len(blist))
        for item in blist:
            pos = item["pos"]
            T = item["T"]
            dx = pos - pos.mean()
            ux = dx / float(np.dot(dx, dx))
            Tc = T - T.mean()
            pvals = np.array([float(np.dot(ux, rng_p.permutation(Tc))) for _ in range(n_perm)], dtype=np.float64)
            null_means += w * pvals

    null_mean = float(null_means.mean())
    p_perm = float((1 + np.sum(np.abs(null_means - null_mean) >= abs(b_date - null_mean) - 1e-15)) / (n_perm + 1))

    return {
        "n_bouts": len(bouts),
        "n_codas": sum(len(b["codas"]) for b in bouts),
        "n_dates": n_dates,
        "b_date": b_date,
        "pos_dates": pos_dates,
        "neg_dates": neg_dates,
        "p_date": p_date,
        "p_perm": p_perm,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
    }


def fit_ridge(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = 1.0):
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0, ddof=1)
    sd_s = np.where(sd > 0.0, sd, 1.0)
    Z_tr = (X_tr - mu) / sd_s
    Z_te = (X_te - mu) / sd_s
    ym = float(y_tr.mean())
    yc = y_tr - ym
    p = Z_tr.shape[1]
    beta = np.linalg.solve(Z_tr.T @ Z_tr + lam * np.eye(p, dtype=np.float64), Z_tr.T @ yc)
    return ym + Z_te @ beta, beta, sd_s


def lodo_p2(trans: list[dict], cue_arr: np.ndarray, lam: float = 1.0) -> dict:
    dates = sorted({r["date"] for r in trans})
    X0 = np.asarray([r["x0"] for r in trans], dtype=np.float64)
    X1 = np.column_stack([X0, cue_arr])
    y = np.asarray([r["y"] for r in trans], dtype=np.float64)
    d_arr = np.asarray([r["date"] for r in trans])

    m0s, m1s, dms, rels, betas = [], [], [], [], []
    se0_all, se1_all = [], []
    for dt in dates:
        te = d_arr == dt
        tr = ~te
        p0, _, _ = fit_ridge(X0[tr], y[tr], X0[te], lam=lam)
        p1, b1, sd1 = fit_ridge(X1[tr], y[tr], X1[te], lam=lam)
        se0 = (y[te] - p0) ** 2
        se1 = (y[te] - p1) ** 2
        m0 = float(se0.mean())
        m1 = float(se1.mean())
        dm = m0 - m1
        rg = 100.0 * dm / m0 if m0 > 0.0 else 0.0
        m0s.append(m0)
        m1s.append(m1)
        dms.append(dm)
        rels.append(rg)
        betas.append(float(b1[-1] / sd1[-1]))
        se0_all.append(se0)
        se1_all.append(se1)

    pm0 = float(np.concatenate(se0_all).mean())
    pm1 = float(np.concatenate(se1_all).mean())
    prel = 100.0 * (pm0 - pm1) / pm0 if pm0 > 0.0 else 0.0
    return {
        "n_trans": len(trans),
        "n_dates": len(dates),
        "eq_mse0": float(np.mean(m0s)),
        "eq_mse1": float(np.mean(m1s)),
        "eq_rel_gain": float(np.mean(rels)),
        "pooled_rel_gain": prel,
        "pos_dates": sum(1 for d in dms if d > 0.0),
        "mean_beta_raw": float(np.mean(betas)),
        "date_dmse": dms,
        "date_rel": rels,
    }


def eval_p2_gap(bouts: list[dict], cue_key: str = "ln_dt", n_shifts: int = 500, seed: int = 20261224) -> dict:
    trans = []
    for b in bouts:
        codas = b["codas"]
        L = len(codas)
        for t in range(1, L - 1):
            dt_prev = codas[t]["tsto"] - codas[t - 1]["tsto"]
            dt_next = codas[t + 1]["tsto"] - codas[t]["tsto"]
            if dt_prev <= 0.0 or dt_next <= 0.0:
                continue
            trans.append({
                "date": b["date"],
                "bout_id": b["id"],
                "x0": [codas[t - 1]["tempo"], t / (L - 1)],
                "y": codas[t]["tempo"] - codas[t - 1]["tempo"],
                "ln_dt": math.log(dt_prev),
                "ln_dt_fut": math.log(dt_next),
            })

    cue = np.asarray([r[cue_key] for r in trans], dtype=np.float64)
    res = lodo_p2(trans, cue, lam=1.0)
    rng = np.random.default_rng(seed)
    res["p_date"] = sign_flip_p(res["date_dmse"], rng)
    res["ci_lo"], res["ci_hi"] = bootstrap_ci(res["date_rel"], rng)

    # 500-shift circular shift within each bout
    b_idxs: dict[int, list[int]] = defaultdict(list)
    for i, r in enumerate(trans):
        b_idxs[r["bout_id"]].append(i)
    groups = [np.asarray(b_idxs[k], dtype=np.int64) for k in sorted(b_idxs)]

    rng_s = np.random.default_rng(seed)
    null_g = np.empty(n_shifts, dtype=np.float64)
    for s in range(n_shifts):
        sh = cue.copy()
        for g in groups:
            if len(g) > 1:
                off = int(rng_s.integers(1, len(g)))
                sh[g] = np.roll(cue[g], off)
        null_g[s] = lodo_p2(trans, sh, lam=1.0)["eq_rel_gain"]
    res["p_shift"] = float((1 + np.sum(null_g >= res["eq_rel_gain"] - 1e-15)) / (n_shifts + 1))
    return res


def decide_verdict(p1: dict, p1_g2: dict, p2: dict, p2_fut: dict) -> tuple[str, bool, bool]:
    same_dir_dates = p1["pos_dates"] if p1["b_date"] > 0 else p1["neg_dates"]
    p1_pass = (
        abs(p1["b_date"]) >= 0.03
        and p1["p_date"] <= 0.01
        and p1["p_perm"] <= 0.01
        and (same_dir_dates / p1["n_dates"]) >= 0.75
        and (p1["b_date"] * p1_g2["b_date"]) > 0.0
        and p1_g2["p_perm"] <= 0.025
    )
    p2_pass = (
        p2["eq_rel_gain"] >= 1.0
        and p2["p_date"] <= 0.01
        and p2["p_shift"] <= 0.01
        and (p2["pos_dates"] / p2["n_dates"]) >= 0.75
        and p2["eq_rel_gain"] > p2_fut["eq_rel_gain"]
    )
    if p1_pass and p2_pass:
        return "BOTH_SUPPORTED", p1_pass, p2_pass
    if p1_pass:
        return "DRIFT_ONLY", p1_pass, p2_pass
    if p2_pass:
        return "GAP_ONLY", p1_pass, p2_pass
    return "NOT_SUPPORTED", p1_pass, p2_pass


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(20261224)
    bouts_null = []
    bouts_pos = []
    bid = 0
    for d in range(10):
        dt = f"2020-01-{d+1:02d}"
        for _ in range(5):
            L = 12
            t_cur = 0.0
            c_n, c_p = [], []
            T_n = -1.5
            T_p = -1.5
            for k in range(L):
                gap = float(rng.uniform(1.0, 15.0))
                t_cur += gap
                T_n = -1.5 + float(rng.normal(0.0, 0.12))
                T_p = -1.5 + 0.20 * (k / (L - 1)) + 0.12 * math.log(gap) + float(rng.normal(0.0, 0.05))
                c_n.append({"tsto": t_cur, "tempo": T_n})
                c_p.append({"tsto": t_cur, "tempo": T_p})
            bouts_null.append({"id": bid, "date": dt, "tag": "t1", "ctype": "5R", "codas": c_n})
            bouts_pos.append({"id": bid, "date": dt, "tag": "t1", "ctype": "5R", "codas": c_p})
            bid += 1

    p1_n = eval_p1_drift(bouts_null, n_perm=200, seed=101)
    p2_n = eval_p2_gap(bouts_null, "ln_dt", n_shifts=100, seed=101)
    p1_p = eval_p1_drift(bouts_pos, n_perm=200, seed=102)
    p2_p = eval_p2_gap(bouts_pos, "ln_dt", n_shifts=100, seed=102)
    p2_pf = eval_p2_gap(bouts_pos, "ln_dt_fut", n_shifts=100, seed=102)
    print(f"  [Null]    P1 b={p1_n['b_date']:+.4f} p_perm={p1_n['p_perm']:.4f} | P2 rel={p2_n['eq_rel_gain']:+.3f}% p_sh={p2_n['p_shift']:.4f}")
    print(f"  [Planted] P1 b={p1_p['b_date']:+.4f} p_perm={p1_p['p_perm']:.4f} | P2 rel={p2_p['eq_rel_gain']:+.3f}% (fut {p2_pf['eq_rel_gain']:+.3f}%) p_sh={p2_p['p_shift']:.4f}")
    assert p1_n["p_perm"] > 0.10 and p2_n["eq_rel_gain"] < 1.0
    assert p1_p["p_perm"] < 0.01 and p2_p["eq_rel_gain"] > 5.0 and p2_p["eq_rel_gain"] > p2_pf["eq_rel_gain"]
    print("Self-test PASSED.")


def fmt_p1(label: str, r: dict) -> str:
    return (
        f"{label:26s} | bouts={r['n_bouts']:3d} codas={r['n_codas']:4d} d={r['n_dates']:2d} | "
        f"b_date={r['b_date']:+.4f} (pos={r['pos_dates']}/{r['n_dates']}) | "
        f"p_d={r['p_date']:.4f} p_perm={r['p_perm']:.4f} CI=[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]"
    )


def fmt_p2(label: str, r: dict) -> str:
    return (
        f"{label:26s} | trans={r['n_trans']:4d} d={r['n_dates']:2d} | "
        f"M0={r['eq_mse0']:.6f} M1={r['eq_mse1']:.6f} | "
        f"rel={r['eq_rel_gain']:+.3f}% (pool {r['pooled_rel_gain']:+.3f}%) "
        f"pos={r['pos_dates']}/{r['n_dates']} | beta={r['mean_beta_raw']:+.4f} | "
        f"p_d={r['p_date']:.4f} p_sh={r['p_shift']:.4f} CI=[{r['ci_lo']:+.3f}%, {r['ci_hi']:+.3f}%]"
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json-out", type=str, default="")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    recs = load_s19a_focal(Path(args.data_dir))
    bouts_all = segment_bouts(recs, max_dt=30.0, min_len=5)
    bouts_g1 = segment_bouts(recs, max_dt=30.0, min_len=5, exclude_ctypes={"1+1+3"})
    bouts_g2 = segment_bouts(recs, max_dt=10.0, min_len=5)

    p1 = eval_p1_drift(bouts_all)
    p1_g1 = eval_p1_drift(bouts_g1)
    p1_g2 = eval_p1_drift(bouts_g2)

    p2 = eval_p2_gap(bouts_all, "ln_dt")
    p2_fut = eval_p2_gap(bouts_all, "ln_dt_fut")
    p2_g1 = eval_p2_gap(bouts_g1, "ln_dt")
    p2_g2 = eval_p2_gap(bouts_g2, "ln_dt")

    verdict, p1_ok, p2_ok = decide_verdict(p1, p1_g2, p2, p2_fut)

    print("=== P1: WITHIN-BOUT TEMPO DRIFT (ln ICI from start to end) ===")
    print(fmt_p1("Primary (dt<=30s, L>=5)", p1))
    print(fmt_p1("Guard G1 (excl 1+1+3)", p1_g1))
    print(fmt_p1("Guard G2 (dt<=10s, L>=5)", p1_g2))

    print("\n=== P2: INTER-CODA GAP ln(dt) -> TEMPO STEP dT (LODO Ridge) ===")
    print(fmt_p2("Primary: ln(dt_t)", p2))
    print(fmt_p2("Placebo: fut ln(dt_{t+1})", p2_fut))
    print(fmt_p2("Guard G1 (excl 1+1+3)", p2_g1))
    print(fmt_p2("Guard G2 (dt<=10s)", p2_g2))

    print(f"\nVERDICT: {verdict} (P1_pass={p1_ok}, P2_pass={p2_ok})")

    out = {
        "p1": p1,
        "p1_g1": p1_g1,
        "p1_g2": p1_g2,
        "p2": p2,
        "p2_fut": p2_fut,
        "p2_g1": p2_g1,
        "p2_g2": p2_g2,
        "verdict": verdict,
        "p1_pass": p1_ok,
        "p2_pass": p2_ok,
    }
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
