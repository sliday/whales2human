#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for T-2631 (cross-ocean-gap-elasticity).

Zero NumPy, zero pandas, zero SciPy, zero shared code with score.py.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

PINS = {
    "S02": ("pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("med.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S03": ("s03_galapagos_2023.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
    "S19A": ("S19A.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}
BAD = {"", "NA", "N/A", "#N/A", "NAN", "NONE", "NOISE", "*NOISE*"}
DRE_YMD = re.compile(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})")
DRE_C = re.compile(r"^(\d{4})(\d{2})(\d{2})$")
DRE_DMY = re.compile(r"^(\d{1,2})[-/](\d{1,2})[-/](\d{4})")


def sha256_f(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def ndate(s: str) -> str:
    t = s.strip()
    m = DRE_YMD.match(t)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"{y:04d}-{mo:02d}-{d:02d}" if (1950 <= y <= 2030 and 1 <= mo <= 12 and 1 <= d <= 31) else ""
    m = DRE_C.match(t)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"{y:04d}-{mo:02d}-{d:02d}" if (1950 <= y <= 2030 and 1 <= mo <= 12 and 1 <= d <= 31) else ""
    m = DRE_DMY.match(t)
    if m:
        a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"{y:04d}-{a:02d}-{b:02d}" if (1950 <= y <= 2030 and 1 <= a <= 31 and 1 <= b <= 31) else ""
    return ""


def ctype_ok(s: str) -> str:
    t = s.strip()
    return "" if (t.upper() in BAD or "NOISE" in t.upper()) else t


def get_icis(r: dict[str, str], max_k: int, exact_m: int | None) -> list[float] | None:
    out = []
    if exact_m is not None:
        for j in range(1, exact_m + 1):
            raw = r.get(f"ICI{j}", "").strip()
            if not raw:
                return None
            try:
                v = float(raw)
            except ValueError:
                return None
            if not (math.isfinite(v) and v > 0.0):
                return None
            out.append(v)
        return out
    for j in range(1, max_k + 1):
        raw = r.get(f"ICI{j}", "").strip()
        if not raw:
            break
        try:
            v = float(raw)
        except ValueError:
            break
        if not (math.isfinite(v) and v > 0.0):
            break
        out.append(v)
    return out if len(out) >= 4 else None


def cell_betas(mat: list[list[float]]) -> tuple[float, float, float] | None:
    n = len(mat)
    m = len(mat[0])
    rsums = [sum(row) for row in mat]
    betas = []
    for j in range(m):
        ys = [row[j] for row in mat]
        ts = [(rsums[i] - ys[i]) / (m - 1.0) for i in range(n)]
        mt = sum(ts) / n
        my = sum(ys) / n
        vt = sum((t - mt) ** 2 for t in ts)
        if vt <= 1e-12:
            return None
        cov = sum((ts[i] - mt) * (ys[i] - my) for i in range(n))
        betas.append(cov / vt)
    return betas[0], sum(betas[1:-1]) / (m - 2), betas[-1]


def score_pure(records: list[tuple[str, str, str, list[float]]]) -> tuple[int, int, int, float, float, float, float, float]:
    cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for dt, grp, ct, logs in records:
        cells[(dt, grp, ct, len(logs))].append(logs)
    by_d: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    ncells = 0
    ncodas = 0
    for (dt, grp, ct, m), mat in sorted(cells.items()):
        if len(mat) < 10:
            continue
        el = cell_betas(mat)
        if el is None:
            continue
        by_d[dt].append(el)
        ncells += 1
        ncodas += len(mat)
    dates = sorted(by_d.keys())
    bf = sum(sum(x[0] for x in by_d[d]) / len(by_d[d]) for d in dates) / len(dates)
    bi = sum(sum(x[1] for x in by_d[d]) / len(by_d[d]) for d in dates) / len(dates)
    bl = sum(sum(x[2] for x in by_d[d]) / len(by_d[d]) for d in dates) / len(dates)
    return ncells, len(dates), ncodas, bf, bi, bl, bl - bi, bf - bi


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()
    prim = json.loads(args.primary_json.read_text(encoding="utf-8"))

    # Load S01 date map once for S19A
    s01_dmap = {}
    with (args.data_dir / PINS["S01"][0]).open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            cid, dt = r.get("codaNUM2018", "").strip(), ndate(r.get("Date", ""))
            if cid and dt:
                s01_dmap[cid] = dt

    max_diff = 0.0
    for key in ["S02", "S782M", "S01", "S03", "S19A"]:
        fn, sha = PINS[key]
        p = args.data_dir / fn
        assert sha256_f(p) == sha
        recs = []
        if key == "S02":
            with p.open("r", encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    dt, grp, ct = ndate(r.get("date", "")), r.get("clan_name", "").strip(), ctype_ok(r.get("coda_type", ""))
                    if not dt or not grp or grp.upper() in BAD or not ct:
                        continue
                    try:
                        nc = int(float(r.get("nclicks", "0")))
                    except ValueError:
                        continue
                    if nc < 5:
                        continue
                    ic = get_icis(r, 40, nc - 1)
                    if ic:
                        recs.append((dt, grp, ct, [math.log(v) for v in ic]))
        elif key == "S782M":
            with p.open("r", encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    dt, ct = ndate(r.get("date", "")), ctype_ok(r.get("codatype", ""))
                    if not dt or not ct:
                        continue
                    try:
                        nc = int(float(r.get("nclicks", "0")))
                    except ValueError:
                        continue
                    if nc < 5:
                        continue
                    ic = get_icis(r, 20, nc - 1)
                    if ic:
                        recs.append((dt, dt, ct, [math.log(v) for v in ic]))
        elif key == "S01":
            with p.open("r", encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    dt, grp, ct = ndate(r.get("Date", "")), r.get("Unit", "").strip() or ndate(r.get("Date", "")), ctype_ok(r.get("CodaType", ""))
                    if not dt or not ct:
                        continue
                    try:
                        nc = int(float(r.get("nClicks", "0")))
                    except ValueError:
                        continue
                    if nc < 5:
                        continue
                    ic = get_icis(r, 20, nc - 1)
                    if ic:
                        recs.append((dt, grp, ct, [math.log(v) for v in ic]))
        elif key == "S03":
            with p.open("r", encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    dt = ndate(r.get("date", ""))
                    if not dt:
                        continue
                    ic = get_icis(r, 25, None)
                    if ic:
                        recs.append((dt, dt, f"n{len(ic)+1}", [math.log(v) for v in ic]))
        elif key == "S19A":
            raw = []
            td: dict[str, Counter] = defaultdict(Counter)
            with p.open("r", encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    if r.get("Focal", "").strip() not in ("1", "1.0"):
                        continue
                    tag, ct = r.get("Tag", "").strip(), ctype_ok(r.get("guy_coda_type", ""))
                    if not tag or not ct:
                        continue
                    dt = s01_dmap.get(r.get("codaNUM2018", "").strip(), "")
                    if dt:
                        td[tag][dt] += 1
                    ic = get_icis(r, 40, None)
                    if ic:
                        raw.append((tag, dt, ct, ic))
            md = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
            dated = [(dt or md.get(tag, ""), len(ic), tag, ct, ic) for tag, dt, ct, ic in raw if (dt or md.get(tag, ""))]
            dated.sort(key=lambda x: (x[0], x[1], x[2]))
            kept: dict[tuple[str, int], list[tuple[str, list[float]]]] = defaultdict(list)
            for dt, m, tag, ct, ic in dated:
                if any(pt != tag and max(abs(a - b) for a, b in zip(pic, ic)) <= 0.002 for pt, pic in kept[(dt, m)]):
                    continue
                kept[(dt, m)].append((tag, ic))
                recs.append((dt, tag, ct, [math.log(v) for v in ic]))

        nc, nd, nco, bf, bi, bl, dl, df = score_pure(recs)
        ref = prim["cohorts"][key]["all"]
        assert (nc, nd, nco) == (ref["n_cells"], ref["n_dates"], ref["n_codas"]), (key, (nc, nd, nco), ref)
        max_diff = max(
            max_diff,
            abs(bf - ref["beta_first"]),
            abs(bi - ref["beta_interior"]),
            abs(bl - ref["beta_last"]),
            abs(dl - ref["diff_last"]),
            abs(df - ref["diff_first"]),
        )
    assert max_diff < 1e-9, f"Mismatch: {max_diff}"
    print(f"INDEPENDENT_CHECK PASS (5 catalogues, max_abs_diff={max_diff:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
