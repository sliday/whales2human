"""Independent verifier for experiments/tempo-decades-confounds (stdlib only).

Recomputes kept row counts, pooled within-panel decade % changes, and LOGO
sign checks from S02 and S01 DominicaCodas.csv without importing score.py.

Usage:
    python3 -I experiments/tempo-decades-confounds/check.py \
        "$D/S02/pacific_coda_data.csv" "$D/S01/DominicaCodas.csv"
"""
from __future__ import annotations

import csv
import datetime
import hashlib
import math
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
S01_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DMY_RE = re.compile(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$")
UNCLASS = frozenset({"noise", "-noise", "i", "na", "#n/a", ""})


def bad_type(s: str | None) -> bool:
    c = (s or "").strip().lower()
    return c in UNCLASS or c.endswith("-noise")


def fe_beta(panel_pts: dict[object, list[tuple[int, float]]]) -> float:
    num = den = 0.0
    for pts in panel_pts.values():
        xs = [yr / 10.0 for yr, _ in pts]
        ys = [y for _, y in pts]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        for x, y in zip(xs, ys):
            dx = x - mx
            num += dx * (y - my)
            den += dx * dx
    return num / den


def fe_pct(panel_pts: dict[object, list[tuple[int, float]]]) -> float:
    return 100.0 * (math.exp(fe_beta(panel_pts)) - 1.0)


def perm_p(panel_pts: dict[object, list[tuple[int, float]]], seed: int, draws: int = 999) -> float:
    obs = abs(fe_beta(panel_pts))
    rng = random.Random(seed)
    ge = 0
    ordered = sorted(panel_pts.items())
    for _ in range(draws):
        perm = {}
        for pk, pts in ordered:
            yrs = [yr for yr, _ in pts]
            ys = [y for _, y in pts]
            rng.shuffle(yrs)
            perm[pk] = list(zip(yrs, ys))
        if abs(fe_beta(perm)) >= obs - 1e-12:
            ge += 1
    return (ge + 1) / (draws + 1)


def build_panels(rows: list[tuple[object, int, str, float]], min_yrs: int, min_span: int) -> dict[object, list[tuple[int, float]]]:
    by_pyd: dict[tuple[object, int, str], list[float]] = defaultdict(list)
    for pk, yr, dt, y in rows:
        by_pyd[(pk, yr, dt)].append(y)
    by_py: dict[tuple[object, int], list[float]] = defaultdict(list)
    for (pk, yr, _), vs in by_pyd.items():
        by_py[(pk, yr)].append(sum(vs) / len(vs))
    raw: dict[object, list[tuple[int, float]]] = defaultdict(list)
    for (pk, yr), vs in sorted(by_py.items()):
        raw[pk].append((yr, sum(vs) / len(vs)))
    return {
        pk: pts for pk, pts in raw.items()
        if len(pts) >= min_yrs and (pts[-1][0] - pts[0][0]) >= min_span
    }


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: check.py <pacific_coda_data.csv> <DominicaCodas.csv>")
    p2, p1 = Path(sys.argv[1]), Path(sys.argv[2])
    assert hashlib.sha256(p2.read_bytes()).hexdigest() == S02_SHA
    assert hashlib.sha256(p1.read_bytes()).hexdigest() == S01_SHA

    # Load S02
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    s02 = []
    with p2.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            clan = (r.get("clan_name") or "").strip()
            ctype = (r.get("coda_type") or "").strip()
            loc = (r.get("loc") or "").strip()
            ds = (r.get("date") or "").strip()
            if not clan or clan.lower() in {"#n/a", "na"} or bad_type(ctype) or not ISO_RE.match(ds):
                continue
            try:
                yr = datetime.date.fromisoformat(ds).year
                nc_f = float((r.get("nclicks") or "").strip())
            except ValueError:
                continue
            if not math.isfinite(nc_f) or int(nc_f) != nc_f or int(nc_f) < 3:
                continue
            nc = int(nc_f)
            gaps = []
            for k in range(1, nc):
                try:
                    v = float((r.get(f"ICI{k}") or "").strip())
                except ValueError:
                    gaps = []
                    break
                if not math.isfinite(v) or v < 0.015:
                    gaps = []
                    break
                gaps.append(v)
            if len(gaps) != nc - 1:
                continue
            key = (ds, clan, nc)
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= 0.002 for prev in seen[key]):
                continue
            seen[key].append(gaps)
            s02.append((clan, loc, ctype, yr, ds, math.log(sum(gaps))))
    assert len(s02) == 21686, len(s02)

    p_clan = build_panels([(c, yr, ds, y) for c, _, _, yr, ds, y in s02], 3, 5)
    p_ct = build_panels([((c, ct), yr, ds, y) for c, _, ct, yr, ds, y in s02], 3, 5)
    p_cl = build_panels([((c, loc), yr, ds, y) for c, loc, _, yr, ds, y in s02 if loc], 3, 5)
    p_clt = build_panels([((c, loc, ct), yr, ds, y) for c, loc, ct, yr, ds, y in s02 if loc], 3, 5)
    p_gal_ct = build_panels([((c, ct), yr, ds, y) for c, loc, ct, yr, ds, y in s02 if loc == "GAL"], 3, 5)
    p_post2k_ct = build_panels([((c, ct), yr, ds, y) for c, _, ct, yr, ds, y in s02 if yr >= 2000], 3, 5)
    p_post2k_clt = build_panels([((c, loc, ct), yr, ds, y) for c, loc, ct, yr, ds, y in s02 if loc and yr >= 2000], 3, 5)

    assert len(p_clan) == 7 and sum(len(v) for v in p_clan.values()) == 60
    assert abs(fe_pct(p_clan) - (-4.51)) < 0.02, fe_pct(p_clan)
    assert len(p_ct) == 277 and sum(len(v) for v in p_ct.values()) == 1530
    assert abs(fe_pct(p_ct) - (-3.04)) < 0.02, fe_pct(p_ct)
    assert len(p_cl) == 5 and sum(len(v) for v in p_cl.values()) == 22
    assert sorted({pk[1] for pk in p_cl}) == ["GAL"]
    assert len(p_clt) == 106 and sum(len(v) for v in p_clt.values()) == 400
    assert sorted({pk[1] for pk in p_clt}) == ["GAL"]
    clt_pct = fe_pct(p_clt)
    assert abs(clt_pct - 1.28) < 0.02, clt_pct
    assert abs(fe_pct(p_gal_ct) - clt_pct) < 1e-9  # exact same rows without loc
    for drop_c in sorted({pk[0] for pk in p_clt}):
        assert fe_pct({pk: v for pk, v in p_clt.items() if pk[0] != drop_c}) > 0.0
    p_clt_2026 = perm_p(p_clt, seed=2026)
    p_clt_indep = perm_p(p_clt, seed=99)
    assert abs(p_clt_2026 - 0.295) < 0.005, p_clt_2026
    assert p_clt_indep > 0.20, p_clt_indep

    # Post-2000 checks promised in plan.md
    assert len(p_post2k_ct) == 145 and sum(len(v) for v in p_post2k_ct.values()) == 683
    assert abs(fe_pct(p_post2k_ct) - (-4.02)) < 0.02, fe_pct(p_post2k_ct)
    assert len(p_post2k_clt) == 13 and sum(len(v) for v in p_post2k_clt.values()) == 39
    assert abs(fe_pct(p_post2k_clt) - (-6.99)) < 0.02, fe_pct(p_post2k_clt)

    # Load S01 DominicaCodas (both dd/mm/yyyy and dd-mm-yyyy)
    s01 = []
    with p1.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            u = (r.get("Unit") or "").strip()
            ct = (r.get("CodaType") or "").strip()
            ds = (r.get("Date") or "").strip()
            if not u or u.lower() in {"na", "#n/a"} or bad_type(ct):
                continue
            m = DMY_RE.match(ds)
            if m:
                try:
                    d = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
                except ValueError:
                    continue
            elif ISO_RE.match(ds):
                try:
                    d = datetime.date.fromisoformat(ds)
                except ValueError:
                    continue
            else:
                continue
            try:
                nc_f = float((r.get("nClicks") or "").strip())
            except ValueError:
                continue
            if not math.isfinite(nc_f) or int(nc_f) != nc_f or int(nc_f) < 3:
                continue
            nc = int(nc_f)
            gaps = []
            for k in range(1, nc):
                try:
                    v = float((r.get(f"ICI{k}") or "").strip())
                except ValueError:
                    gaps = []
                    break
                if not math.isfinite(v) or v < 0.015:
                    gaps = []
                    break
                gaps.append(v)
            if len(gaps) != nc - 1:
                continue
            s01.append((u, ct, d.year, d.isoformat(), math.log(sum(gaps))))
    assert len(s01) == 8106, len(s01)

    p_u113 = build_panels([(u, yr, ds, y) for u, ct, yr, ds, y in s01 if ct == "1+1+3"], 3, 4)
    p_uct = build_panels([((u, ct), yr, ds, y) for u, ct, yr, ds, y in s01], 3, 4)
    assert len(p_u113) == 5 and sum(len(v) for v in p_u113.values()) == 22
    u113_pct = fe_pct(p_u113)
    assert abs(u113_pct - 13.28) < 0.02, u113_pct
    p_u113_2026 = perm_p(p_u113, seed=2026)
    p_u113_indep = perm_p(p_u113, seed=99)
    assert abs(p_u113_2026 - 0.184) < 0.005, p_u113_2026
    assert p_u113_indep > 0.10, p_u113_indep
    assert len(p_uct) == 43 and sum(len(v) for v in p_uct.values()) == 165
    uct_pct = fe_pct(p_uct)
    assert abs(uct_pct - 13.27) < 0.02, uct_pct

    print(
        f"CHECK PASS: S02 (clan,loc,type) [GAL only]={clt_pct:+.2f}%/dec (p={p_clt_2026:.3f}, indep={p_clt_indep:.3f}, 106 panels); "
        f"post-2000={fe_pct(p_post2k_ct):+.2f}%/{fe_pct(p_post2k_clt):+.2f}%; "
        f"S01 (8,106 rows) (Unit) 1+1+3={u113_pct:+.2f}%/dec (p={p_u113_2026:.3f}, 22 unit-yrs), "
        f"(Unit,CodaType)={uct_pct:+.2f}%/dec (43 panels, 165 py)."
    )


if __name__ == "__main__":
    main()
