"""Independent pure-Python (stdlib-only) checker for T-2434.

Built directly from experiments/coda-contour-contagion/plan.md without
importing score.py, numpy, or pandas. Solves ridge normal equations via
Gaussian elimination with partial pivoting.

Run from repo root:
  python3 -I experiments/coda-contour-contagion/check.py --data-dir "$D"
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED_SHA256 = {
    "S19A.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}


def check_sha(path: Path, expected: str) -> None:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != expected:
        raise ValueError(f"SHA mismatch for {path.name}")


def norm_date(s: str) -> str:
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
    p = s.split("-")
    if len(p[0]) == 4:
        return f"{int(p[0]):04d}-{int(p[1]):02d}-{int(p[2]):02d}"
    return f"{int(p[2]):04d}-{int(p[1]):02d}-{int(p[0]):02d}"


def slope_log_ici(icis: list[float]) -> float:
    m = len(icis)
    ys = [math.log(g) for g in icis]
    ym = sum(ys) / m
    us = [k / (m - 1) - 0.5 for k in range(m)]
    num = sum(u * (y - ym) for u, y in zip(us, ys))
    den = sum(u * u for u in us)
    return num / den


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r == col:
                continue
            f = M[r][col]
            for j in range(col, n + 1):
                M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def ridge_lodo(rows: list[dict], feat_keys: list[str], lam: float = 1.0) -> tuple[dict[str, float], dict[str, float]]:
    dates = sorted({r["date"] for r in rows})
    mse_by_d: dict[str, float] = {}
    last_beta_by_d: dict[str, float] = {}
    p = len(feat_keys)
    for d in dates:
        tr = [r for r in rows if r["date"] != d]
        te = [r for r in rows if r["date"] == d]
        mus = [sum(r[k] for r in tr) / len(tr) for k in feat_keys]
        sds = []
        for j, k in enumerate(feat_keys):
            v = sum((r[k] - mus[j]) ** 2 for r in tr) / len(tr)
            s = math.sqrt(v)
            sds.append(s if s > 1e-12 else 1.0)

        # Normal equations (p+1)x(p+1)
        AtA = [[0.0] * (p + 1) for _ in range(p + 1)]
        Aty = [0.0] * (p + 1)
        for r in tr:
            z = [1.0] + [(r[k] - mus[j]) / sds[j] for j, k in enumerate(feat_keys)]
            y = r["s_Bnext"]
            for i in range(p + 1):
                Aty[i] += z[i] * y
                for j in range(p + 1):
                    AtA[i][j] += z[i] * z[j]
        for i in range(1, p + 1):
            AtA[i][i] += lam
        beta = solve_linear(AtA, Aty)
        last_beta_by_d[d] = beta[-1]

        se = 0.0
        for r in te:
            z = [1.0] + [(r[k] - mus[j]) / sds[j] for j, k in enumerate(feat_keys)]
            pred = sum(b * zv for b, zv in zip(beta, z))
            se += (r["s_Bnext"] - pred) ** 2
        mse_by_d[d] = se / len(te)
    return mse_by_d, last_beta_by_d


def exact_p(vals: list[float]) -> float:
    n = len(vals)
    obs = sum(vals) / n
    hits = 0
    for signs in itertools.product((-1.0, 1.0), repeat=n):
        if sum(v * s for v, s in zip(vals, signs)) / n >= obs - 1e-12:
            hits += 1
    return hits / (1 << n)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--compare-json", type=Path)
    args = ap.parse_args()

    for name, digest in EXPECTED_SHA256.items():
        check_sha(args.data_dir / name, digest)

    coda_date: dict[int, str] = {}
    with (args.data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            c = row.get("codaNUM2018", "").strip()
            if c and c.lower() != "nan":
                coda_date[int(float(c))] = norm_date(row["Date"])

    tag_votes: dict[str, Counter] = defaultdict(Counter)
    raw_rows = []
    with (args.data_dir / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row_num, row in enumerate(csv.DictReader(f), start=2):
            tag = row.get("Tag", "").strip()
            if not tag or tag == "sw133b":
                continue
            c = row.get("codaNUM2018", "").strip()
            if c and c.lower() != "nan":
                ci = int(float(c))
                if ci in coda_date:
                    tag_votes[tag][coda_date[ci]] += 1
            raw_rows.append((row_num, row))

    tag_dates = {t: cnt.most_common(1)[0][0] for t, cnt in tag_votes.items() if cnt}

    parsed = []
    for row_num, row in raw_rows:
        tag = row.get("Tag", "").strip()
        if tag not in tag_dates:
            continue
        t_s, f_s, n_s = row.get("TsTo", "").strip(), row.get("Focal", "").strip(), row.get("nClicks", "").strip()
        if not t_s or not f_s or not n_s or "nan" in (t_s.lower(), f_s.lower(), n_s.lower()):
            continue
        n = int(float(n_s))
        if n < 4 or n > 40:
            continue
        icis = []
        ok = True
        for k in range(1, n):
            v_s = row.get(f"ICI{k}", "").strip()
            if not v_s or v_s.lower() == "nan":
                ok = False
                break
            v = float(v_s)
            if v <= 0.005:
                ok = False
                break
            icis.append(v)
        if not ok:
            continue
        parsed.append({
            "row_id": row_num,
            "tag": tag,
            "date": tag_dates[tag],
            "t0": float(t_s),
            "focal": int(float(f_s)),
            "n": n,
            "icis": icis,
            "dur": sum(icis),
            "mean_ici": sum(icis) / len(icis),
            "slope": slope_log_ici(icis),
            "is_dup": False,
        })

    by_dn: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, p in enumerate(parsed):
        by_dn[(p["date"], p["n"])].append(idx)
    for idxs in by_dn.values():
        for a_i in range(len(idxs)):
            i = idxs[a_i]
            for b_i in range(a_i + 1, len(idxs)):
                j = idxs[b_i]
                if parsed[i]["tag"] == parsed[j]["tag"]:
                    continue
                if max(abs(x - y) for x, y in zip(parsed[i]["icis"], parsed[j]["icis"])) <= 0.002:
                    parsed[i]["is_dup"] = True
                    parsed[j]["is_dup"] = True

    by_tag: dict[str, list[dict]] = defaultdict(list)
    for p in parsed:
        by_tag[p["tag"]].append(p)

    clean = []
    unscreened = 0
    for tag, rows in sorted(by_tag.items()):
        rows.sort(key=lambda x: (x["t0"], x["row_id"]))
        f1 = [r for r in rows if r["focal"] == 1]
        f0 = [r for r in rows if r["focal"] == 0]
        for pos in range(1, len(f1)):
            bp, bn = f1[pos - 1], f1[pos]
            dt = bn["t0"] - bp["t0"]
            if dt <= 0.0 or dt > 20.0:
                continue
            cands = [a for a in f0 if a["t0"] > bp["t0"] and (a["t0"] + a["dur"]) <= bn["t0"]]
            if not cands:
                continue
            a = cands[-1]
            unscreened += 1
            if bp["is_dup"] or a["is_dup"] or bn["is_dup"]:
                continue
            clean.append({
                "date": bp["date"],
                "s_Bprev": bp["slope"],
                "s_A": a["slope"],
                "s_Bnext": bn["slope"],
                "log_mean_ici_Bprev": math.log(bp["mean_ici"]),
                "log_n_Bprev": math.log(bp["n"]),
                "log_dt": math.log(dt),
            })

    base_k = ["s_Bprev", "log_mean_ici_Bprev", "log_n_Bprev", "log_dt"]
    m0, _ = ridge_lodo(clean, base_k)
    m1, b1 = ridge_lodo(clean, base_k + ["s_A"])
    dates = sorted(m0.keys())
    diffs = [m0[d] - m1[d] for d in dates]
    dmse = sum(diffs) / len(diffs)
    p_val = exact_p(diffs)
    pos_b = sum(1 for d in dates if b1[d] > 0)

    print(f"CHECKER clean={len(clean)} (unscreened={unscreened}, dates={len(dates)}), dMSE={dmse:+.8f}, exact_p={p_val:.6f}, pos_beta={pos_b}/{len(dates)}")
    if args.compare_json:
        ref = json.loads(args.compare_json.read_text(encoding="utf-8"))["primary"]
        assert len(clean) == ref["n"], f"n mismatch: {len(clean)} vs {ref['n']}"
        assert abs(dmse - ref["dmse"]) < 1e-9, f"dMSE mismatch: {dmse} vs {ref['dmse']}"
        assert abs(p_val - ref["p_exact"]) < 1e-12, f"p mismatch: {p_val} vs {ref['p_exact']}"
        assert pos_b == ref["pos_beta_folds"], f"pos_beta mismatch: {pos_b} vs {ref['pos_beta_folds']}"
        print("INDEPENDENT_CHECK PASS (exact agreement < 1e-9)")


if __name__ == "__main__":
    main()
