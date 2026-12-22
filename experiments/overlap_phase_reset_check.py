"""Independent verification for T-643 (overlap phase-reset test).

Written from experiments/overlap-phase-reset-plan.md without importing
experiments/overlap_phase_reset.py. Uses Decimal timestamps/ICIs for exact
timing comparisons, Householder QR on the augmented ridge matrix for all
observed per-date and transfer fits, and Cholesky factorization for the
within-REC permutation controls.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import random
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

EXPECTED_S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
EXPECTED_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

DEV_MAP = {
    "sw106a": "2014-04-16",
    "sw106b": "2014-04-16",
    "sw114a": "2014-04-24",
    "sw114b": "2014-04-24",
    "sw119a": "2014-04-29",
    "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19",
    "sw078b": "2015-03-19",
    "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
    "sw090b": "2015-03-31",
}

PRI_SET = {"sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"}
ALT_SET = {"sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b"}

REL_GUARD = {
    "sw061b": Decimal("26830"),
    "sw078a": Decimal("35600"),
    "sw085a": Decimal("34260"),
    "sw090b": Decimal("32485"),
    "sw106a": Decimal("30655"),
    "sw106b": Decimal("32175"),
    "sw114b": Decimal("23390"),
    "sw119a": Decimal("33470"),
    "sw119b": Decimal("31620"),
}

TWO_MS = Decimal("0.002")
TWENTY_MS = Decimal("0.02")
THIRTY_S = Decimal("30")
ZERO = Decimal("0")


def verify_hash(path: Path, expected: str) -> None:
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise RuntimeError(f"Hash mismatch on {path}: {got}")


def dec_parse(raw: str) -> Decimal | None:
    s = raw.strip()
    if not s:
        return None
    try:
        d = Decimal(s)
    except InvalidOperation:
        return None
    if not d.is_finite():
        return None
    return d


def read_records(path: Path, mode: str) -> list[dict]:
    verify_hash(path, EXPECTED_S01 if mode == "s01" else EXPECTED_S19A)
    rows: list[dict] = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for line_no, rec in enumerate(csv.DictReader(fh), start=2):
            if mode == "s01":
                tag = rec["REC"].strip()[:6]
                if tag not in DEV_MAP:
                    continue
                date = DEV_MAP[tag]
                wearer = rec["Whale"].strip() == "1"
            else:
                tag = rec["Tag"].strip()
                if tag != "sw103a":
                    continue
                date = "2016-04-12"
                wearer = rec["Focal"].strip() in ("1", "1.0") and rec["Whale"].strip() == "1"

            t0 = dec_parse(rec["TsTo"])
            nc_dec = dec_parse(rec["nClicks"])
            n_clicks = int(nc_dec) if nc_dec is not None else 0
            icis: list[Decimal] = []
            ok = t0 is not None and n_clicks >= 3
            if ok:
                for k in range(1, n_clicks):
                    v = dec_parse(rec.get(f"ICI{k}", ""))
                    if v is None or v <= ZERO:
                        ok = False
                        break
                    icis.append(v)
            dur = sum(icis, ZERO) if ok else None
            if dur is not None and not (Decimal("0.05") <= dur <= Decimal("5.0")):
                ok = False
            clicks = []
            if ok and t0 is not None:
                cur = t0
                clicks.append(cur)
                for g in icis:
                    cur += g
                    clicks.append(cur)
            rows.append(
                {
                    "line": line_no,
                    "date": date,
                    "tag": tag,
                    "rec": rec["REC"].strip(),
                    "wearer": wearer,
                    "n": n_clicks,
                    "t0": t0,
                    "icis": tuple(icis),
                    "dur": dur,
                    "t1": (t0 + dur) if (ok and t0 is not None and dur is not None) else None,
                    "ok": ok,
                    "clicks": clicks,
                }
            )
    return rows


def disputed_lines(rows: list[dict]) -> set[int]:
    bad: set[int] = set()
    buckets: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for r in rows:
        if r["wearer"] and r["ok"]:
            buckets[(r["date"], r["n"])].append(r)
    for grp in buckets.values():
        m = len(grp)
        for i in range(m):
            a = grp[i]
            for j in range(i + 1, m):
                b = grp[j]
                if a["tag"] == b["tag"]:
                    continue
                if all(abs(x - y) < TWO_MS for x, y in zip(a["icis"], b["icis"])):
                    bad.add(a["line"])
                    bad.add(b["line"])
    return bad


def collect_turns(rows: list[dict], tags: set[str], bad: set[int], post_s: str) -> tuple[list[dict], dict[str, int]]:
    win = Decimal(post_s)
    by_rec: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r["tag"] in tags:
            by_rec[r["rec"]].append(r)

    tallies = {
        "candidates": 0,
        "tag_release": 0,
        "invalid_b0": 0,
        "disputed_b0": 0,
        "no_prior_b_prev": 0,
        "no_partner_cue": 0,
        "ambiguous_boundary": 0,
        "response_underway": 0,
        "no_return_b1": 0,
        "kept": 0,
    }
    turns: list[dict] = []

    for rec_name in sorted(by_rec):
        items = sorted(by_rec[rec_name], key=lambda r: (r["t0"] if r["t0"] is not None else Decimal("1e18"), r["line"]))
        others = [r for r in items if (not r["wearer"]) and r["ok"]]
        other_click_times = [ct for r in others for ct in r["clicks"]]
        wearers = [r for r in items if r["wearer"]]

        for pos, b0 in enumerate(wearers):
            tallies["candidates"] += 1
            t_end_ref = b0["t1"] if b0["ok"] else b0["t0"]
            t_cut = (t_end_ref + win) if t_end_ref is not None else None
            if b0["tag"] in REL_GUARD and t_cut is not None and t_cut >= REL_GUARD[b0["tag"]] - THIRTY_S:
                tallies["tag_release"] += 1
                continue
            if not b0["ok"]:
                tallies["invalid_b0"] += 1
                continue
            if b0["line"] in bad:
                tallies["disputed_b0"] += 1
                continue

            b_prev = None
            for k in range(pos - 1, -1, -1):
                if wearers[k]["t0"] is not None and wearers[k]["t0"] < b0["t0"]:
                    b_prev = wearers[k]
                    break
            if b_prev is None or not b_prev["ok"] or b_prev["line"] in bad:
                tallies["no_prior_b_prev"] += 1
                continue
            i_prev = b0["t0"] - b_prev["t0"]
            if not (Decimal("0.2") < i_prev <= Decimal("16.0")) or b0["t0"] < b_prev["t1"]:
                tallies["no_prior_b_prev"] += 1
                continue

            cues = [o for o in others if (b0["t0"] + TWENTY_MS) < o["t0"] <= t_cut]
            if not cues:
                tallies["no_partner_cue"] += 1
                continue
            cue = min(cues, key=lambda o: (o["t0"], o["line"]))

            if any(abs(ct - b0["t0"]) < TWO_MS or abs(ct - b0["t1"]) < TWO_MS for ct in other_click_times):
                tallies["ambiguous_boundary"] += 1
                continue

            if any(w["line"] != b0["line"] and w["t0"] is not None and b0["t0"] < w["t0"] <= t_cut for w in wearers):
                tallies["response_underway"] += 1
                continue

            b1 = None
            for k in range(pos + 1, len(wearers)):
                if wearers[k]["t0"] is not None and wearers[k]["t0"] > t_cut:
                    b1 = wearers[k]
                    break
            if b1 is None or b1["t0"] > b0["t0"] + Decimal("16.0") or b1["line"] in bad:
                tallies["no_return_b1"] += 1
                continue

            rate = sum(1 for r in items if r["t0"] is not None and (b0["t0"] - Decimal("16.0")) <= r["t0"] < b0["t0"])
            active_before = 1 if any(o["t0"] < b0["t0"] < o["t1"] for o in others) else 0
            tallies["kept"] += 1
            turns.append(
                {
                    "date": b0["date"],
                    "rec": b0["rec"],
                    "rows": (b_prev["line"], b0["line"], cue["line"], b1["line"]),
                    "ov": 1 if cue["t0"] < b0["t1"] else 0,
                    "i_prev": float(i_prev),
                    "d_b0": float(b0["dur"]),
                    "n_b0": float(b0["n"]),
                    "rate": float(rate),
                    "act": float(active_before),
                    "lag": float(cue["t0"] - b0["t0"]),
                    "y": math.log10(float(b1["t0"] - t_cut)),
                }
            )
    return turns, tallies


def qr_ridge(x_mat: list[list[float]], y_vec: list[float], lam: float = 1.0) -> tuple[list[float], list[float], list[float]]:
    """Householder QR on augmented ridge system [Z; sqrt(lam)*D]."""
    n = len(x_mat)
    p = len(x_mat[0])
    mu = [sum(r[j] for r in x_mat) / n for j in range(p)]
    sd = []
    for j in range(p):
        v = sum((r[j] - mu[j]) ** 2 for r in x_mat) / n
        sd.append(math.sqrt(v) if v > 1e-18 else 1.0)

    d = p + 1
    m = n + p
    a = [[0.0] * d for _ in range(m)]
    b = [0.0] * m
    for i in range(n):
        a[i][0] = 1.0
        for j in range(p):
            a[i][j + 1] = (x_mat[i][j] - mu[j]) / sd[j]
        b[i] = y_vec[i]
    root_lam = math.sqrt(lam)
    for j in range(p):
        a[n + j][j + 1] = root_lam

    for k in range(d):
        norm_x = math.sqrt(sum(a[i][k] * a[i][k] for i in range(k, m)))
        if norm_x == 0.0:
            continue
        sign = 1.0 if a[k][k] >= 0.0 else -1.0
        u0 = a[k][k] + sign * norm_x
        v = [0.0] * (m - k)
        v[0] = 1.0
        for i in range(k + 1, m):
            v[i - k] = a[i][k] / u0
        beta = 2.0 / sum(val * val for val in v)
        for j in range(k, d):
            dot = sum(v[i - k] * a[i][j] for i in range(k, m))
            for i in range(k, m):
                a[i][j] -= beta * dot * v[i - k]
        dot_b = sum(v[i - k] * b[i] for i in range(k, m))
        for i in range(k, m):
            b[i] -= beta * dot_b * v[i - k]

    coef = [0.0] * d
    for k in range(d - 1, -1, -1):
        s = b[k] - sum(a[k][j] * coef[j] for j in range(k + 1, d))
        coef[k] = s / a[k][k]
    return coef, mu, sd


def cholesky_ridge(x_mat: list[list[float]], y_vec: list[float], lam: float = 1.0) -> tuple[list[float], list[float], list[float]]:
    """Cholesky factorization of Z^T Z + lam*D (used for permutation speed)."""
    n = len(x_mat)
    p = len(x_mat[0])
    mu = [sum(r[j] for r in x_mat) / n for j in range(p)]
    sd = []
    for j in range(p):
        v = sum((r[j] - mu[j]) ** 2 for r in x_mat) / n
        sd.append(math.sqrt(v) if v > 1e-18 else 1.0)
    d = p + 1
    ata = [[0.0] * d for _ in range(d)]
    aty = [0.0] * d
    for row, yi in zip(x_mat, y_vec):
        z = [1.0] + [(row[j] - mu[j]) / sd[j] for j in range(p)]
        for r in range(d):
            aty[r] += z[r] * yi
            for c in range(r + 1):
                ata[r][c] += z[r] * z[c]
    for j in range(1, d):
        ata[j][j] += lam
    # Cholesky L such that L L^T = ata
    lmat = [[0.0] * d for _ in range(d)]
    for i in range(d):
        for j in range(i + 1):
            s = sum(lmat[i][k] * lmat[j][k] for k in range(j))
            if i == j:
                lmat[i][j] = math.sqrt(ata[i][i] - s)
            else:
                lmat[i][j] = (ata[i][j] - s) / lmat[j][j]
    # Forward solve L w = aty
    w = [0.0] * d
    for i in range(d):
        w[i] = (aty[i] - sum(lmat[i][k] * w[k] for k in range(i))) / lmat[i][i]
    # Back solve L^T coef = w
    coef = [0.0] * d
    for i in range(d - 1, -1, -1):
        coef[i] = (w[i] - sum(lmat[k][i] * coef[k] for k in range(i + 1, d))) / lmat[i][i]
    return coef, mu, sd


def apply_ridge(x_mat: list[list[float]], coef: list[float], mu: list[float], sd: list[float]) -> list[float]:
    return [
        coef[0] + sum(coef[j + 1] * (r[j] - mu[j]) / sd[j] for j in range(len(mu)))
        for r in x_mat
    ]


def lodo_score(
    turns: list[dict],
    add_lag: bool = False,
    ov_override: list[int] | None = None,
    use_qr: bool = True,
) -> dict:
    ov = [t["ov"] for t in turns] if ov_override is None else ov_override
    dates = sorted(set(t["date"] for t in turns))
    solver = qr_ridge if use_qr else cholesky_ridge
    per_date = {}
    p_base_err, p_cue_err = [], []

    for d in dates:
        tr_idx = [i for i, t in enumerate(turns) if t["date"] != d]
        te_idx = [i for i, t in enumerate(turns) if t["date"] == d]

        def feat(t: dict) -> list[float]:
            f = [math.log10(t["i_prev"]), t["d_b0"], t["n_b0"], t["rate"], t["act"]]
            if add_lag:
                f.append(t["lag"])
            return f

        xb_tr = [feat(turns[i]) for i in tr_idx]
        xc_tr = [x + [float(ov[i])] for x, i in zip(xb_tr, tr_idx)]
        y_tr = [turns[i]["y"] for i in tr_idx]

        cb, mb, sb = solver(xb_tr, y_tr)
        cc, mc, sc = solver(xc_tr, y_tr)

        xb_te = [feat(turns[i]) for i in te_idx]
        xc_te = [x + [float(ov[i])] for x, i in zip(xb_te, te_idx)]
        pb = apply_ridge(xb_te, cb, mb, sb)
        pc = apply_ridge(xc_te, cc, mc, sc)

        eb = [(p - turns[i]["y"]) ** 2 for p, i in zip(pb, te_idx)]
        ec = [(p - turns[i]["y"]) ** 2 for p, i in zip(pc, te_idx)]
        mb_d = sum(eb) / len(eb)
        mc_d = sum(ec) / len(ec)
        per_date[d] = {
            "n": len(te_idx),
            "ov1": sum(ov[i] for i in te_idx),
            "ov0": sum(1 - ov[i] for i in te_idx),
            "hist": mb_d,
            "cue": mc_d,
            "gain": mb_d - mc_d,
            "slope": cc[-1],
        }
        p_base_err.extend(eb)
        p_cue_err.extend(ec)

    eq_b = sum(v["hist"] for v in per_date.values()) / len(dates)
    eq_c = sum(v["cue"] for v in per_date.values()) / len(dates)
    pl_b = sum(p_base_err) / len(p_base_err)
    pl_c = sum(p_cue_err) / len(p_cue_err)
    return {
        "dates": dates,
        "per_date": per_date,
        "eq_hist": eq_b,
        "eq_cue": eq_c,
        "eq_gain": eq_b - eq_c,
        "pooled_gain": pl_b - pl_c,
    }


def perm_check(turns: list[dict], obs_gain: float, add_lag: bool = False, n_perm: int = 999, seed: int = 20261221) -> tuple[float, int, int, int]:
    rng = random.Random(seed)
    by_rec: dict[str, list[int]] = defaultdict(list)
    for i, t in enumerate(turns):
        by_rec[t["rec"]].append(i)
    movable = [idxs for idxs in by_rec.values() if len(set(turns[i]["ov"] for i in idxs)) == 2]
    base_ov = [t["ov"] for t in turns]
    ge = 1
    for _ in range(n_perm):
        cur = base_ov[:]
        for idxs in movable:
            vals = [base_ov[i] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                cur[i] = v
        r = lodo_score(turns, add_lag=add_lag, ov_override=cur, use_qr=False)
        if r["eq_gain"] >= obs_gain - 1e-15:
            ge += 1
    return ge / (n_perm + 1), ge, len(movable), sum(len(g) for g in movable)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--s01", type=Path, required=True)
    ap.add_argument("--s19a", type=Path, required=True)
    args = ap.parse_args()

    s01 = read_records(args.s01, "s01")
    bad = disputed_lines(s01)
    print(f"Independent Decimal+QR+Cholesky check: S01 rows={len(s01)}, disputed={len(bad)}\n")

    for name, tags, post, lag in [
        ("PRIMARY", PRI_SET, "0.5", False),
        ("SENS1_LAG", PRI_SET, "0.5", True),
        ("SENS2_1.0S", PRI_SET, "1.0", False),
        ("SENS3_ALT", ALT_SET, "0.5", False),
    ]:
        turns, tallies = collect_turns(s01, tags, bad, post)
        res = lodo_score(turns, add_lag=lag, use_qr=True)
        p_val, ge, n_rec, n_mov = perm_check(turns, res["eq_gain"], add_lag=lag)
        n_ov1 = sum(t["ov"] for t in turns)
        print(f"=== {name} ===")
        print(
            f"Exclusions: cand={tallies['candidates']} rel={tallies['tag_release']} "
            f"inv={tallies['invalid_b0']} disp={tallies['disputed_b0']} "
            f"noprev={tallies['no_prior_b_prev']} nocue={tallies['no_partner_cue']} "
            f"bnd={tallies['ambiguous_boundary']} und={tallies['response_underway']} "
            f"noret={tallies['no_return_b1']} kept={tallies['kept']} (ov1={n_ov1}, ov0={len(turns)-n_ov1})"
        )
        print(f"  {'Date':10s} {'N':>4s} {'Ov1':>4s} {'Ov0':>4s} {'HistMSE':>9s} {'CueMSE':>9s} {'Gain':>10s} {'Slope':>9s}")
        for d in res["dates"]:
            v = res["per_date"][d]
            print(
                f"  {d:10s} {v['n']:4d} {v['ov1']:4d} {v['ov0']:4d} "
                f"{v['hist']:9.6f} {v['cue']:9.6f} {v['gain']:+10.6f} {v['slope']:+9.5f}"
            )
        print(
            f"Aggregate: eq_hist={res['eq_hist']:.6f} eq_cue={res['eq_cue']:.6f} "
            f"eq_gain={res['eq_gain']:+.6f} pooled_gain={res['pooled_gain']:+.6f}"
        )
        print(f"Within-REC permutation (999 shuffles): p={p_val:.4f} ({ge}/1000 >= obs), movable={n_mov} in {n_rec} RECs\n")

    # Transfer
    pri_turns, _ = collect_turns(s01, PRI_SET, bad, "0.5")
    s19a = read_records(args.s19a, "s19a")
    tr_turns, tr_tallies = collect_turns(s19a, {"sw103a"}, set(), "0.5")
    xb_tr = [[math.log10(t["i_prev"]), t["d_b0"], t["n_b0"], t["rate"], t["act"]] for t in pri_turns]
    xc_tr = [x + [float(t["ov"])] for x, t in zip(xb_tr, pri_turns)]
    y_tr = [t["y"] for t in pri_turns]
    cb, mb, sb = qr_ridge(xb_tr, y_tr)
    cc, mc, sc = qr_ridge(xc_tr, y_tr)
    xb_te = [[math.log10(t["i_prev"]), t["d_b0"], t["n_b0"], t["rate"], t["act"]] for t in tr_turns]
    xc_te = [x + [float(t["ov"])] for x, t in zip(xb_te, tr_turns)]
    pb = apply_ridge(xb_te, cb, mb, sb)
    pc = apply_ridge(xc_te, cc, mc, sc)
    mb_err = sum((p - t["y"]) ** 2 for p, t in zip(pb, tr_turns)) / len(tr_turns)
    mc_err = sum((p - t["y"]) ** 2 for p, t in zip(pc, tr_turns)) / len(tr_turns)
    print("=== TRANSFER (S19A sw103a) ===")
    print(
        f"Exclusions: cand={tr_tallies['candidates']} noprev={tr_tallies['no_prior_b_prev']} "
        f"nocue={tr_tallies['no_partner_cue']} noret={tr_tallies['no_return_b1']} "
        f"kept={tr_tallies['kept']} (ov1={sum(t['ov'] for t in tr_turns)}, ov0={len(tr_turns)-sum(t['ov'] for t in tr_turns)})"
    )
    print(f"Score: hist={mb_err:.6f} cue={mc_err:.6f} gain={mb_err - mc_err:+.6f} slope={cc[-1]:+.5f}")


if __name__ == "__main__":
    main()
