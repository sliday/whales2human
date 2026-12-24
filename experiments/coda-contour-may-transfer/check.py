"""Independent pure-Python (stdlib + xlrd only) checker for T-2441.

Built directly from experiments/coda-contour-may-transfer/plan.md without
importing score.py, numpy, or pandas. Solves frozen S19A ridge normal equations
via Gaussian elimination and scores the 27 SHA-256-verified May 2018 S04 workbooks.

Run from repo root:
  python3 -I experiments/coda-contour-may-transfer/check.py --data-dir "$D"
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import xlrd

EXPECTED_TRAIN_SHA256 = {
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
    return sum(u * (y - ym) for u, y in zip(us, ys)) / sum(u * u for u in us)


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


def fit_ridge_py(rows: list[dict], keys: list[str], lam: float = 1.0):
    n = len(rows)
    p = len(keys)
    mus = [sum(r[k] for r in rows) / n for k in keys]
    sds = []
    for j, k in enumerate(keys):
        s = math.sqrt(sum((r[k] - mus[j]) ** 2 for r in rows) / n)
        sds.append(s if s > 1e-12 else 1.0)
    AtA = [[0.0] * (p + 1) for _ in range(p + 1)]
    Aty = [0.0] * (p + 1)
    for r in rows:
        z = [1.0] + [(r[k] - mus[j]) / sds[j] for j, k in enumerate(keys)]
        y = r["s_Bnext"]
        for i in range(p + 1):
            Aty[i] += z[i] * y
            for j in range(p + 1):
                AtA[i][j] += z[i] * z[j]
    for i in range(1, p + 1):
        AtA[i][i] += lam
    return mus, sds, solve_linear(AtA, Aty)


def pred_py(row: dict, keys: list[str], mus, sds, beta) -> float:
    z = [1.0] + [(row[k] - mus[j]) / sds[j] for j, k in enumerate(keys)]
    return sum(b * zv for b, zv in zip(beta, z))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--repo-root", type=Path, default=Path("."))
    ap.add_argument("--compare-json", type=Path)
    args = ap.parse_args()

    for name, digest in EXPECTED_TRAIN_SHA256.items():
        check_sha(args.data_dir / name, digest)

    # Load S19A clean training triples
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
            vs = row.get(f"ICI{k}", "").strip()
            if not vs or vs.lower() == "nan" or float(vs) <= 0.005:
                ok = False
                break
            icis.append(float(vs))
        if not ok:
            continue
        parsed.append({
            "row_id": row_num, "tag": tag, "date": tag_dates[tag], "t0": float(t_s),
            "focal": int(float(f_s)), "n": n, "icis": icis, "dur": sum(icis),
            "mean_ici": sum(icis) / len(icis), "slope": slope_log_ici(icis), "is_dup": False,
        })

    by_dn: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, p in enumerate(parsed):
        by_dn[(p["date"], p["n"])].append(idx)
    for idxs in by_dn.values():
        for a_i in range(len(idxs)):
            i = idxs[a_i]
            for b_i in range(a_i + 1, len(idxs)):
                j = idxs[b_i]
                if parsed[i]["tag"] != parsed[j]["tag"] and max(abs(x - y) for x, y in zip(parsed[i]["icis"], parsed[j]["icis"])) <= 0.002:
                    parsed[i]["is_dup"] = True
                    parsed[j]["is_dup"] = True

    by_tag: dict[str, list[dict]] = defaultdict(list)
    for p in parsed:
        by_tag[p["tag"]].append(p)

    train = []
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
            if bp["is_dup"] or a["is_dup"] or bn["is_dup"]:
                continue
            train.append({
                "s_Bprev": bp["slope"], "s_A": a["slope"], "s_Bnext": bn["slope"],
                "log_mean_ici_Bprev": math.log(bp["mean_ici"]), "log_n_Bprev": math.log(bp["n"]), "log_dt": math.log(dt),
            })

    base_k = ["s_Bprev", "log_mean_ici_Bprev", "log_n_Bprev", "log_dt"]
    m0 = fit_ridge_py(train, base_k)
    m1 = fit_ridge_py(train, base_k + ["s_A"])

    # Load and SHA-verify 27 launch S04 workbooks
    manifest = {}
    for line in (args.repo_root / "experiments" / "inputs.sha256").read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) == 2 and parts[1].endswith(".xls"):
            manifest[Path(parts[1]).name] = parts[0].lower()

    by_date_se0: dict[str, list[float]] = defaultdict(list)
    by_date_se1: dict[str, list[float]] = defaultdict(list)
    n_test = 0
    for name in sorted(manifest.keys()):
        p = args.data_dir / "S04" / name
        check_sha(p, manifest[name])
        tag = name.split("_")[0]
        date = "2018-05-20" if tag in ("sw140a", "sw140b") else "2018-05-23"
        wb = xlrd.open_workbook(str(p))
        sh = wb.sheet_by_index(0)
        rows = []
        for r in range(1, sh.nrows):
            try:
                n = int(float(sh.cell_value(r, 0)))
                foc = int(float(sh.cell_value(r, 1)))
            except (ValueError, TypeError):
                continue
            if n < 4 or n > 40 or foc not in (0, 1):
                continue
            toas = []
            ok = True
            for k in range(n):
                if 4 + k >= sh.ncols:
                    ok = False
                    break
                try:
                    toas.append(float(sh.cell_value(r, 4 + k)))
                except (ValueError, TypeError):
                    ok = False
                    break
            if not ok or len(toas) != n:
                continue
            icis = [toas[k + 1] - toas[k] for k in range(n - 1)]
            if any(g <= 0.005 for g in icis):
                continue
            rows.append({"row_id": r + 1, "t0": toas[0], "tend": toas[-1], "focal": foc, "n": n, "mean_ici": sum(icis) / len(icis), "slope": slope_log_ici(icis)})
        rows.sort(key=lambda x: (x["t0"], x["row_id"]))
        f1 = [x for x in rows if x["focal"] == 1]
        f0 = [x for x in rows if x["focal"] == 0]
        for i in range(1, len(f1)):
            bp, bn = f1[i - 1], f1[i]
            dt = bn["t0"] - bp["t0"]
            if dt <= 0.0 or dt > 20.0:
                continue
            cands = [a for a in f0 if a["t0"] > bp["t0"] and a["tend"] <= bn["t0"]]
            if not cands:
                continue
            a = cands[-1]
            rec = {"s_Bprev": bp["slope"], "s_A": a["slope"], "s_Bnext": bn["slope"], "log_mean_ici_Bprev": math.log(bp["mean_ici"]), "log_n_Bprev": math.log(bp["n"]), "log_dt": math.log(dt)}
            e0 = (bn["slope"] - pred_py(rec, base_k, *m0)) ** 2
            e1 = (bn["slope"] - pred_py(rec, base_k + ["s_A"], *m1)) ** 2
            by_date_se0[date].append(e0)
            by_date_se1[date].append(e1)
            n_test += 1

    dates = sorted(by_date_se0.keys())
    m0_eq = sum(sum(by_date_se0[d]) / len(by_date_se0[d]) for d in dates) / len(dates)
    m1_eq = sum(sum(by_date_se1[d]) / len(by_date_se1[d]) for d in dates) / len(dates)
    dmse_eq = m0_eq - m1_eq
    print(f"CHECKER train={len(train)}, test={n_test} ({len(dates)} dates), beta_A={m1[2][-1]:+.6f}, eq_dMSE={dmse_eq:+.8f}")

    if args.compare_json:
        ref = json.loads(args.compare_json.read_text(encoding="utf-8"))
        assert len(train) == ref["train_n"]
        assert n_test == ref["primary"]["n"]
        assert abs(m1[2][-1] - ref["frozen_beta_m1"][-1]) < 1e-9
        assert abs(dmse_eq - ref["primary"]["dmse"]) < 1e-9
        print("INDEPENDENT_CHECK PASS (exact agreement < 1e-9)")


if __name__ == "__main__":
    main()
