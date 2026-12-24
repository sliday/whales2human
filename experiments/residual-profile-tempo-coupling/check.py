#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for residual-profile-tempo-coupling.

Zero shared code with score.py; uses only Python stdlib (no numpy/scipy).
Reproduces exact coda/cell/date counts and obs_mean_rho across S02, S782M, S01, S19A
and all guards to < 1e-9.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

DIGESTS = {
    "S02": ("pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("med.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S19A": ("S19A.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}


def check_sha(path: Path, expected: str) -> None:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != expected:
        raise SystemExit(f"SHA mismatch for {path.name}")


def parse_date(s: str, mode: str) -> str | None:
    s = (s or "").strip()
    if not s:
        return None
    if mode == "ymd":
        p = s.split("-")
        if len(p) == 3 and all(x.isdigit() for x in p):
            y, m, d = map(int, p)
            if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{m:02d}-{d:02d}"
        return None
    if mode == "mdy":
        p = s.split("/")
        if len(p) == 3 and all(x.isdigit() for x in p):
            m, d, y = map(int, p)
            if y < 100:
                y += 2000 if y < 70 else 1900
            if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{m:02d}-{d:02d}"
        return None
    if mode == "dmy":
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
    return None


def valid_ctype(s: str) -> str | None:
    t = (s or "").strip()
    u = t.upper()
    if not t or u in {"NOISE", "*NOISE*", "#N/A", "NA", "NAN"} or "NOISE" in u:
        return None
    return t


def linear_quantile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def avg_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    indexed = sorted(((i, round(v, 12)) for i, v in enumerate(vals)), key=lambda t: t[1])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = r
        i = j + 1
    return ranks


def spearman_py(x: list[float], y: list[float]) -> float | None:
    rx = avg_ranks(x)
    ry = avg_ranks(y)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    dx = [a - mx for a in rx]
    dy = [b - my for b in ry]
    vx = sum(a * a for a in dx)
    vy = sum(b * b for b in dy)
    if vx == 0.0 or vy == 0.0:
        return None
    return sum(a * b for a, b in zip(dx, dy)) / math.sqrt(vx * vy)


def spread_py(logs: list[float], metric: str) -> float:
    n = len(logs)
    mu = sum(logs) / n
    if metric == "sd_ddof1":
        return math.sqrt(sum((v - mu) ** 2 for v in logs) / (n - 1))
    if metric == "sd_ddof0":
        return math.sqrt(sum((v - mu) ** 2 for v in logs) / n)
    if metric == "iqr":
        sv = sorted(logs)
        return linear_quantile(sv, 0.75) - linear_quantile(sv, 0.25)
    raise ValueError(metric)


def load_all(data_dir: Path) -> dict[str, list[tuple[str, str, str, list[float]]]]:
    for k, (fn, sha) in DIGESTS.items():
        check_sha(data_dir / fn, sha)

    cats: dict[str, list[tuple[str, str, str, list[float]]]] = {k: [] for k in DIGESTS}
    s782m_clean: list[tuple[str, str, str, list[float]]] = []

    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_date(r.get("date", ""), "ymd")
            ct = valid_ctype(r.get("coda_type", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(r.get("nclicks", "")))
            except ValueError:
                continue
            if nc < 4:
                continue
            icis = []
            ok = True
            for i in range(1, nc):
                s = (r.get(f"ICI{i}", "") or "").strip()
                try:
                    v = float(s)
                except ValueError:
                    ok = False
                    break
                if not math.isfinite(v) or v <= 0.0:
                    ok = False
                    break
                icis.append(v)
            if ok:
                grp = (r.get("clan_name", "") or "").strip() or dt
                cats["S02"].append((dt, grp, ct, icis))

    with (data_dir / "med.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_date(r.get("date", ""), "mdy")
            ct = valid_ctype(r.get("codatype", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(r.get("nclicks", "")))
            except ValueError:
                continue
            if nc < 4:
                continue
            icis = []
            ok = True
            for i in range(1, nc):
                s = (r.get(f"ICI{i}", "") or "").strip()
                try:
                    v = float(s)
                except ValueError:
                    ok = False
                    break
                if not math.isfinite(v) or v <= 0.0:
                    ok = False
                    break
                icis.append(v)
            if ok:
                cats["S782M"].append((dt, dt, ct, icis))
                if (r.get("codacontam", "") or "").strip().lower() == "clean":
                    s782m_clean.append((dt, dt, ct, icis))

    cnum_date: dict[str, str] = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_date(r.get("Date", ""), "dmy")
            cn = (r.get("codaNUM2018", "") or "").strip()
            if dt and cn:
                cnum_date[cn] = dt
            ct = valid_ctype(r.get("CodaType", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(r.get("nClicks", "")))
            except ValueError:
                continue
            if nc < 4:
                continue
            icis = []
            ok = True
            for i in range(1, nc):
                s = (r.get(f"ICI{i}", "") or "").strip()
                try:
                    v = float(s)
                except ValueError:
                    ok = False
                    break
                if not math.isfinite(v) or v <= 0.0:
                    ok = False
                    break
                icis.append(v)
            if ok:
                grp = (r.get("Unit", "") or "").strip() or dt
                cats["S01"].append((dt, grp, ct, icis))

    s19a_tmp = []
    tag_dates: dict[str, Counter] = defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal", "") or "").strip() not in ("1", "1.0"):
                continue
            tag = (r.get("Tag", "") or "").strip()
            cn = (r.get("codaNUM2018", "") or "").strip()
            if tag and cn in cnum_date:
                tag_dates[tag][cnum_date[cn]] += 1
            ct = valid_ctype(r.get("guy_coda_type", ""))
            if not tag or not ct:
                continue
            icis = []
            for i in range(1, 41):
                s = (r.get(f"ICI{i}", "") or "").strip()
                if not s:
                    break
                try:
                    v = float(s)
                except ValueError:
                    break
                if not math.isfinite(v) or v <= 0.0:
                    break
                icis.append(v)
            if len(icis) >= 3:
                s19a_tmp.append((tag, ct, icis))

    modal = {t: c.most_common(1)[0][0] for t, c in tag_dates.items() if c}
    dated = []
    for tag, ct, icis in s19a_tmp:
        dt = modal.get(tag)
        if dt:
            dated.append((dt, len(icis), tag, ct, icis))
    dated.sort(key=lambda x: (x[0], x[1], x[2]))
    kept: dict[tuple[str, int], list[tuple[str, list[float]]]] = defaultdict(list)
    for dt, m, tag, ct, icis in dated:
        dup = False
        for ptag, picis in kept[(dt, m)]:
            if ptag != tag and max(abs(a - b) for a, b in zip(picis, icis)) <= 0.002:
                dup = True
                break
        if not dup:
            kept[(dt, m)].append((tag, icis))
            cats["S19A"].append((dt, tag, ct, icis))
    return cats, s782m_clean


def eval_py(
    recs: list[tuple[str, str, str, list[float]]],
    classes: dict[str, str],
    target: str,
    metric: str = "sd_ddof1",
    min_ici: float | None = None,
    excl: set[str] | None = None,
) -> tuple[int, int, int, float]:
    buckets: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for dt, grp, ct, icis in recs:
        if classes.get(ct) != target:
            continue
        if excl and ct in excl:
            continue
        if min_ici is not None and min(icis) <= min_ici:
            continue
        buckets[(dt, grp, ct, len(icis))].append(icis)

    by_date: dict[str, list[float]] = defaultdict(list)
    n_codas = 0
    n_cells = 0
    for (dt, grp, ct, m), lst in buckets.items():
        if len(lst) < 10:
            continue
        ts = []
        ss = []
        for icis in lst:
            logs = [math.log(v) for v in icis]
            ts.append(sum(logs) / len(logs))
            ss.append(spread_py(logs, metric))
        rho = spearman_py(ts, ss)
        if rho is None:
            continue
        by_date[dt].append(rho)
        n_codas += len(lst)
        n_cells += 1
    if not by_date:
        return (0, 0, 0, math.nan)
    obs = sum(sum(v) / len(v) for v in by_date.values()) / len(by_date)
    return (n_codas, n_cells, len(by_date), obs)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    cats, s782m_clean = load_all(Path(args.data_dir))
    classes = {}
    for k, recs in cats.items():
        by_ct: dict[str, list[float]] = defaultdict(list)
        for _, _, ct, icis in recs:
            logs = [math.log(v) for v in icis]
            by_ct[ct].append(spread_py(logs, "sd_ddof1"))
        classes[k] = {ct: ("even" if statistics.median(v) < 0.25 else "uneven") for ct, v in by_ct.items()}
    by_ct_cl: dict[str, list[float]] = defaultdict(list)
    for _, _, ct, icis in s782m_clean:
        by_ct_cl[ct].append(spread_py([math.log(v) for v in icis], "sd_ddof1"))
    cls_clean = {ct: ("even" if statistics.median(v) < 0.25 else "uneven") for ct, v in by_ct_cl.items()}

    checks = []
    for k in ("S02", "S782M", "S01", "S19A"):
        checks.append(("uneven_primary", k, eval_py(cats[k], classes[k], "uneven", "sd_ddof1"), ref["uneven_primary"][k]))
        checks.append(("even_primary", k, eval_py(cats[k], classes[k], "even", "sd_ddof1"), ref["even_primary"][k]))
        checks.append(("uneven_guard_minici", k, eval_py(cats[k], classes[k], "uneven", "sd_ddof1", 0.050), ref["uneven_guard_minici"][k]))
        checks.append(("even_guard_minici", k, eval_py(cats[k], classes[k], "even", "sd_ddof1", 0.050), ref["even_guard_minici"][k]))
        checks.append(("uneven_ddof0", k, eval_py(cats[k], classes[k], "uneven", "sd_ddof0"), ref["uneven_ddof0"][k]))
        checks.append(("uneven_iqr", k, eval_py(cats[k], classes[k], "uneven", "iqr"), ref["uneven_iqr"][k]))
    checks.append(("s01_uneven_excl_113", "S01", eval_py(cats["S01"], classes["S01"], "uneven", "sd_ddof1", None, {"1+1+3"}), ref["s01_uneven_excl_113"]))
    checks.append(("s01_uneven_excl_113_minici", "S01", eval_py(cats["S01"], classes["S01"], "uneven", "sd_ddof1", 0.050, {"1+1+3"}), ref["s01_uneven_excl_113_minici"]))
    checks.append(("s782m_clean_uneven", "S782M", eval_py(s782m_clean, cls_clean, "uneven", "sd_ddof1"), ref["s782m_clean_uneven"]))
    checks.append(("s782m_clean_uneven_minici", "S782M", eval_py(s782m_clean, cls_clean, "uneven", "sd_ddof1", 0.050), ref["s782m_clean_uneven_minici"]))

    max_diff = 0.0
    for grp, k, got, exp in checks:
        nc, ncell, nd, obs = got
        assert nc == exp["n_codas"], f"{grp}/{k} n_codas: {nc} != {exp['n_codas']}"
        assert ncell == exp["n_cells"], f"{grp}/{k} n_cells: {ncell} != {exp['n_cells']}"
        assert nd == exp["n_dates"], f"{grp}/{k} n_dates: {nd} != {exp['n_dates']}"
        diff = abs(obs - exp["obs_mean_rho"])
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, f"{grp}/{k} obs_mean_rho diff={diff}"

    print(f"check.py PASSED ({len(checks)} cohorts verified, max abs diff = {max_diff:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
