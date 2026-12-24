#!/usr/bin/env python3
"""Independent pure-Python stdlib checker for T-2463 (S429C ascent vs. descent click pace).

Zero shared code with score.py; uses only Python stdlib (hashlib, json, math,
shlex, statistics) to verify both SHA-256 digests, tag/dive/band counts, and
equal-tag mean delta across all 7 populations and guards to < 1e-9.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shlex
import statistics
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED = {
    "clall": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "tags": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def process_tag(ts: list[float], zs: list[float]):
    if len(ts) < 100:
        return []
    pairs = sorted(zip(ts, zs), key=lambda p: p[0])
    t2, z2 = [], []
    prev_t = None
    for t, z in pairs:
        if prev_t is not None and t <= prev_t:
            continue
        t2.append(t)
        z2.append(z)
        prev_t = t
    if len(t2) < 100:
        return []

    starts = [0]
    for i in range(1, len(t2)):
        if t2[i] - t2[i - 1] >= 480.0:
            starts.append(i)
    starts.append(len(t2))

    dives = []
    for a, b in zip(starts, starts[1:]):
        n = b - a
        if n < 100:
            continue
        td = t2[a:b]
        zd = z2[a:b]
        zmax = max(zd)
        if zmax < 250.0:
            continue
        imax = zd.index(zmax)

        d_ici: dict[int, list[float]] = defaultdict(list)
        d_vz: dict[int, list[float]] = defaultdict(list)
        a_ici: dict[int, list[float]] = defaultdict(list)
        a_vz: dict[int, list[float]] = defaultdict(list)

        for i in range(1, n - 1):
            ici = td[i] - td[i - 1]
            if not (0.20 <= ici <= 2.50):
                continue
            j0 = max(0, i - 5)
            j1 = min(n - 1, i + 5)
            dt = td[j1] - td[j0]
            if dt < 1.0:
                continue
            vz = (zd[j1] - zd[j0]) / dt
            bd = int(zd[i] // 50) * 50
            if bd < 150:
                continue
            if i < imax and vz > 0.30:
                d_ici[bd].append(math.log(ici))
                d_vz[bd].append(abs(vz))
            elif i > imax and vz < -0.30:
                a_ici[bd].append(math.log(ici))
                a_vz[bd].append(abs(vz))

        bands = []
        for bd in sorted(d_ici.keys()):
            if len(d_ici[bd]) >= 10 and len(a_ici[bd]) >= 10:
                delta = statistics.median(a_ici[bd]) - statistics.median(d_ici[bd])
                dvz = statistics.median(a_vz[bd]) - statistics.median(d_vz[bd])
                bands.append((delta, abs(dvz) <= 0.30, (bd + 50) <= 0.75 * zmax))
        if bands:
            dives.append(bands)
    return dives


def summarize(all_dives: dict[str, list], pred):
    tag_means = []
    n_dives = 0
    n_bands = 0
    for tag, dives in sorted(all_dives.items()):
        dmeans = []
        for bands in dives:
            kept = [b[0] for b in bands if pred(b)]
            if kept:
                dmeans.append(sum(kept) / len(kept))
                n_bands += len(kept)
        if dmeans:
            tag_means.append(sum(dmeans) / len(dmeans))
            n_dives += len(dmeans)
    return {
        "n_tags": len(tag_means),
        "n_dives": n_dives,
        "n_bands": n_bands,
        "mean_delta": (sum(tag_means) / len(tag_means)) if tag_means else None,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    pri = json.loads(args.primary_json.read_text(encoding="utf-8"))
    p_cl = args.data_dir / "clall.txt"
    p_tg = args.data_dir / "ListOfTagsUsed.txt"
    assert sha256(p_cl) == EXPECTED["clall"], "clall.txt SHA-256 mismatch"
    assert sha256(p_tg) == EXPECTED["tags"], "ListOfTagsUsed.txt SHA-256 mismatch"

    loc_map = {}
    with p_tg.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            parts = shlex.split(line)
            if len(parts) >= 3:
                loc_map[parts[1]] = parts[2]

    all_dives: dict[str, list] = {}
    cur_tag = None
    ts, zs = [], []
    with p_cl.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag != cur_tag:
                if cur_tag is not None and cur_tag in loc_map and ts:
                    dv = process_tag(ts, zs)
                    if dv:
                        all_dives[cur_tag] = dv
                cur_tag = tag
                ts, zs = [], []
            if tag in loc_map:
                try:
                    t = float(parts[1])
                    z = float(parts[3])
                except ValueError:
                    continue
                ts.append(t)
                zs.append(z)
        if cur_tag is not None and cur_tag in loc_map and ts:
            dv = process_tag(ts, zs)
            if dv:
                all_dives[cur_tag] = dv

    checks = [
        ("primary_all_tags", pri["primary_all_tags"], summarize(all_dives, lambda b: True)),
        ("guard_speed_matched", pri["guard_speed_matched"], summarize(all_dives, lambda b: b[1])),
        ("guard_strict_transit", pri["guard_strict_transit"], summarize(all_dives, lambda b: b[2])),
        ("posthoc_pooled_bottom", pri["posthoc_pooled_bottom"], summarize(all_dives, lambda b: not b[2])),
        ("posthoc_speed_and_transit", pri["posthoc_speed_and_transit"], summarize(all_dives, lambda b: b[1] and b[2])),
    ]
    for loc in sorted(set(loc_map.values())):
        sub = {t: dv for t, dv in all_dives.items() if loc_map[t] == loc}
        checks.append((f"region_all:{loc}", pri["by_region"][loc], summarize(sub, lambda b: True)))
        checks.append((f"region_transit:{loc}", pri["posthoc_by_region_transit"][loc], summarize(sub, lambda b: b[2])))
        checks.append((f"region_bottom:{loc}", pri["posthoc_by_region_bottom"][loc], summarize(sub, lambda b: not b[2])))

    max_diff = 0.0
    for name, p, c in checks:
        assert c["n_tags"] == p["n_tags"], f"{name} n_tags mismatch"
        assert c["n_dives"] == p["n_dives"], f"{name} n_dives mismatch"
        assert c["n_bands"] == p["n_bands"], f"{name} n_bands mismatch"
        diff = abs(c["mean_delta"] - p["mean_delta"])
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, f"{name} mean_delta diff {diff} >= 1e-9"

    print(f"INDEPENDENT_CHECK PASS (max_abs_diff={max_diff:.3e} < 1e-9 across all {len(checks)} checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
