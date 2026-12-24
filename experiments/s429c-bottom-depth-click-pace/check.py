#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for s429c-bottom-depth-click-pace.

Zero shared code with score.py; uses only Python stdlib (no numpy/scipy).
Verifies exact SHA-256 digests, tag/dive/interval counts, and all equal-tag and
equal-region slopes (primary, G1, G2, G3 Spearman) to < 1e-9.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

SHA_C = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_T = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"


def check_sha(p: Path, exp: str) -> None:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != exp:
        raise SystemExit(f"SHA mismatch: {p.name}")


def avg_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    idx = sorted(((i, round(v, 12)) for i, v in enumerate(vals)), key=lambda t: t[1])
    out = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and idx[j + 1][1] == idx[i][1]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            out[idx[k][0]] = r
        i = j + 1
    return out


def ols_py(x: list[float], y: list[float]) -> float:
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    num = 0.0
    den = 0.0
    for a, b in zip(x, y):
        da = a - mx
        num += da * (b - my)
        den += da * da
    return num / den if den > 0.0 else 0.0


def spearman_py(x: list[float], y: list[float]) -> float:
    rx = avg_ranks(x)
    ry = avg_ranks(y)
    n = len(rx)
    mx = sum(rx) / n
    my = sum(ry) / n
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    if vx == 0.0 or vy == 0.0:
        return 0.0
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / math.sqrt(vx * vy)


def extract_py(raw: dict[str, list[tuple[float, float]]], subset: set[str] | None, frac: float, span: float):
    res = {}
    for tag, pts in raw.items():
        if subset is not None and tag not in subset:
            continue
        n = len(pts)
        if n < 35:
            continue
        # Dive IDs and max_z
        d_ids = [0] * n
        d_max = []
        cur_d = 0
        cur_mx = pts[0][1]
        for i in range(1, n):
            if pts[i][0] - pts[i - 1][0] > 600.0:
                d_max.append(cur_mx)
                cur_d += 1
                cur_mx = pts[i][1]
            else:
                if pts[i][1] > cur_mx:
                    cur_mx = pts[i][1]
            d_ids[i] = cur_d
        d_max.append(cur_mx)

        # usual() filter
        kept = []
        for i in range(n):
            gp = 9.0 if i == 0 else (pts[i][0] - pts[i - 1][0])
            gn = 9.0 if i == n - 1 else (pts[i + 1][0] - pts[i][0])
            if gp > 0.2 and gn > 0.2:
                kept.append((pts[i][0], pts[i][1], d_ids[i]))

        dives_map: dict[int, tuple[list[float], list[float]]] = defaultdict(lambda: ([], []))
        for i in range(len(kept) - 1):
            t0, z0, d0 = kept[i]
            t1, z1, d1 = kept[i + 1]
            if d0 != d1 or z0 < 0.0 or z1 < 0.0:
                continue
            ici = t1 - t0
            if not (0.20 < ici <= 2.50):
                continue
            mz = d_max[d0]
            if mz < 200.0:
                continue
            zm = 0.5 * (z0 + z1)
            if zm >= frac * mz:
                xs, ys = dives_map[d0]
                xs.append(zm / 1000.0)
                ys.append(math.log(ici))

        dives = []
        for d0 in sorted(dives_map):
            xs, ys = dives_map[d0]
            if len(xs) >= 30 and (max(xs) - min(xs)) * 1000.0 >= span:
                dives.append((xs, ys))
        if dives:
            res[tag] = dives
    return res


def summarize_py(by_tag, use_spearman: bool = False):
    nt = len(by_tag)
    nd = sum(len(v) for v in by_tag.values())
    ni = sum(len(x) for v in by_tag.values() for x, _ in v)
    tmeans = {}
    for tag, dives in by_tag.items():
        vals = [spearman_py(x, y) if use_spearman else ols_py(x, y) for x, y in dives]
        tmeans[tag] = sum(vals) / len(vals)
    return nt, nd, ni, sum(tmeans.values()) / nt, tmeans


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    d = Path(args.data_dir)
    check_sha(d / "ListOfTagsUsed.txt", SHA_T)
    check_sha(d / "clall.txt", SHA_C)

    meta = {}
    sex_meta = {}
    with (d / "ListOfTagsUsed.txt").open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            p = line.strip().split()
            if len(p) >= 5:
                tg = p[1].strip('"')
                meta[tg] = p[2].strip('"')
                sex_meta[tg] = p[4].strip('"')

    raw: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with (d / "clall.txt").open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) < 4 or p[1] == "NA" or p[3] == "NA":
                continue
            try:
                tv, zv = float(p[1]), float(p[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw[p[2].strip('"')].append((tv, zv))
    for k in raw:
        raw[k].sort(key=lambda x: x[0])

    listed = set(meta.keys())
    d_prim = extract_py(raw, listed, 0.75, 50.0)
    d_g1 = extract_py(raw, listed, 0.85, 30.0)
    d_g2 = extract_py(raw, None, 0.75, 50.0)

    checks = [
        ("primary", summarize_py(d_prim, False), ref["primary"]),
        ("g1_core", summarize_py(d_g1, False), ref["g1_core"]),
        ("g2_all_tags", summarize_py(d_g2, False), ref["g2_all_tags"]),
        ("g3_spearman", summarize_py(d_prim, True), ref["g3_spearman"]),
    ]

    max_diff = 0.0
    for name, (nt, nd, ni, bt, tm), exp in checks:
        assert nt == exp["n_tags"], f"{name} n_tags {nt} != {exp['n_tags']}"
        assert nd == exp["n_dives"], f"{name} n_dives {nd} != {exp['n_dives']}"
        assert ni == exp["n_intervals"], f"{name} n_intervals {ni} != {exp['n_intervals']}"
        diff = abs(bt - exp["b_tag"])
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, f"{name} b_tag diff {diff}"
        if name == "primary":
            reg_b = defaultdict(list)
            for tag, val in tm.items():
                reg_b[meta[tag]].append(val)
            br = sum(sum(v) / len(v) for v in reg_b.values()) / len(reg_b)
            rdiff = abs(br - exp["b_region"])
            max_diff = max(max_diff, rdiff)
            assert rdiff < 1e-9, f"b_region diff {rdiff}"
            # Verify post hoc M+PM vs F diff
            mpm = [val for tag, val in tm.items() if sex_meta.get(tag) in ("M", "PM")]
            fem = [val for tag, val in tm.items() if sex_meta.get(tag) == "F"]
            dmpm = (sum(mpm) / len(mpm)) - (sum(fem) / len(fem))
            sdiff = abs(dmpm - exp["sex_contrast_posthoc_mpm"]["diff_MPM_minus_F"])
            max_diff = max(max_diff, sdiff)
            assert sdiff < 1e-9, f"M+PM diff {sdiff}"

    print(f"check.py PASSED (4 cohorts + equal-region verified, max abs diff = {max_diff:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
