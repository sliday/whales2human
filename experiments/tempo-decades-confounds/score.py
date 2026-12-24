"""Test T-1421 Pacific location/coda-type confounds (S02) and Dominica within-unit trend (S01).

Standard library only (Python 3.11+). See experiments/tempo-decades-confounds/plan.md.
Usage:
    python3 -I experiments/tempo-decades-confounds/score.py \
        "$D/S02/pacific_coda_data.csv" "$D/S01/DominicaCodas.csv"
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import math
import random
import re
import statistics
from collections import defaultdict
from pathlib import Path

S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
S01_CODAS_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DMY_RE = re.compile(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$")
MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
PERMS = 999
SEED = 2026
UNCLASSIFIED = frozenset({"noise", "-noise", "i", "na", "#n/a", ""})


def verify_sha(path: Path, expected: str, label: str) -> None:
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise SystemExit(f"SHA-256 mismatch for {label} ({path}): got {got}, expected {expected}")


def parse_float(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def is_unclassified(s: str | None) -> bool:
    ct = (s or "").strip().lower()
    return ct in UNCLASSIFIED or ct.endswith("-noise")


def parse_iso_date(s: str) -> tuple[str, int] | None:
    if not ISO_RE.match(s):
        return None
    try:
        d = datetime.date.fromisoformat(s)
        return s, d.year
    except ValueError:
        return None


def parse_s01_date(s: str) -> tuple[str, int] | None:
    s = s.strip()
    iso = parse_iso_date(s)
    if iso is not None:
        return iso
    m = DMY_RE.match(s)
    if m:
        day, mon, yr = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            d = datetime.date(yr, mon, day)
            return d.isoformat(), d.year
        except ValueError:
            return None
    return None


def load_s02(path: Path) -> list[dict]:
    verify_sha(path, S02_SHA, "S02")
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    rows: list[dict] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            clan = (r.get("clan_name") or "").strip()
            ctype = (r.get("coda_type") or "").strip()
            loc = (r.get("loc") or "").strip()
            d_parsed = parse_iso_date((r.get("date") or "").strip())
            if not clan or clan.lower() in {"#n/a", "na"} or is_unclassified(ctype) or d_parsed is None:
                continue
            date_iso, year = d_parsed
            nc_f = parse_float(r.get("nclicks"))
            if nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
                continue
            nc = int(nc_f)
            gaps: list[float] = []
            ok = True
            for k in range(1, nc):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps.append(v)
            if not ok:
                continue
            dkey = (date_iso, clan, nc)
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen[dkey]):
                continue
            seen[dkey].append(gaps)
            rows.append({
                "clan": clan,
                "loc": loc,
                "ctype": ctype,
                "date": date_iso,
                "year": year,
                "ln_dur": math.log(sum(gaps)),
            })
    return rows


def load_s01_codas(path: Path) -> list[dict]:
    verify_sha(path, S01_CODAS_SHA, "S01 DominicaCodas")
    rows: list[dict] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            unit = (r.get("Unit") or "").strip()
            ctype = (r.get("CodaType") or "").strip()
            d_parsed = parse_s01_date(r.get("Date") or "")
            if not unit or unit.lower() in {"na", "#n/a"} or is_unclassified(ctype) or d_parsed is None:
                continue
            date_iso, year = d_parsed
            nc_f = parse_float(r.get("nClicks"))
            if nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
                continue
            nc = int(nc_f)
            gaps: list[float] = []
            ok = True
            for k in range(1, nc):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps.append(v)
            if not ok:
                continue
            rows.append({
                "unit": unit,
                "ctype": ctype,
                "date": date_iso,
                "year": year,
                "ln_dur": math.log(sum(gaps)),
            })
    return rows


def fe_decade_slope(panel_series: dict[object, list[tuple[int, float]]]) -> float:
    """Pooled within-panel OLS slope of y on (year / 10)."""
    num = den = 0.0
    for pts in panel_series.values():
        xs = [yr / 10.0 for yr, _ in pts]
        ys = [y for _, y in pts]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        for x, y in zip(xs, ys):
            dx = x - mx
            num += dx * (y - my)
            den += dx * dx
    return num / den if den > 1e-12 else float("nan")


def fe_decade_ci(panel_series: dict[object, list[tuple[int, float]]]) -> tuple[float, float]:
    """Approximate OLS 95% CI for % change per decade (normal z=1.96, within-panel df)."""
    beta = fe_decade_slope(panel_series)
    sxx = rss = 0.0
    n_obs = 0
    for pts in panel_series.values():
        xs = [yr / 10.0 for yr, _ in pts]
        ys = [y for _, y in pts]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        for x, y in zip(xs, ys):
            dx = x - mx
            dy = y - my
            sxx += dx * dx
            rss += (dy - beta * dx) ** 2
            n_obs += 1
    df = n_obs - len(panel_series) - 1
    if df <= 0 or sxx <= 1e-12:
        return (float("nan"), float("nan"))
    se = math.sqrt((rss / df) / sxx)
    lo = 100.0 * (math.exp(beta - 1.96 * se) - 1.0)
    hi = 100.0 * (math.exp(beta + 1.96 * se) - 1.0)
    return (lo, hi)


def analyze_panels(
    rows: list[dict],
    panel_fn,
    group_fn,
    min_years: int,
    min_span: int,
    use_median: bool = False,
) -> dict | None:
    by_pyd: dict[tuple[object, int, str], list[float]] = defaultdict(list)
    panel_group: dict[object, str] = {}
    for r in rows:
        pk = panel_fn(r)
        if pk is None:
            continue
        by_pyd[(pk, r["year"], r["date"])].append(r["ln_dur"])
        panel_group[pk] = group_fn(r)

    by_py: dict[tuple[object, int], list[float]] = defaultdict(list)
    for (pk, yr, _d), vals in by_pyd.items():
        agg = statistics.median(vals) if use_median else (sum(vals) / len(vals))
        by_py[(pk, yr)].append(agg)

    raw_panels: dict[object, list[tuple[int, float]]] = defaultdict(list)
    for (pk, yr), dvals in sorted(by_py.items()):
        agg_y = statistics.median(dvals) if use_median else (sum(dvals) / len(dvals))
        raw_panels[pk].append((yr, agg_y))

    panels = {
        pk: pts
        for pk, pts in sorted(raw_panels.items())
        if len(pts) >= min_years and (pts[-1][0] - pts[0][0]) >= min_span
    }
    if not panels:
        return None

    obs_beta = fe_decade_slope(panels)
    pct_dec = 100.0 * (math.exp(obs_beta) - 1.0)
    ci_lo, ci_hi = fe_decade_ci(panels)

    rng = random.Random(SEED)
    ge_count = 0
    for _ in range(PERMS):
        perm_panels = {}
        for pk, pts in panels.items():
            yrs = [yr for yr, _ in pts]
            ys = [y for _, y in pts]
            rng.shuffle(yrs)
            perm_panels[pk] = list(zip(yrs, ys))
        b = fe_decade_slope(perm_panels)
        if abs(b) >= abs(obs_beta) - 1e-12:
            ge_count += 1
    p_val = (ge_count + 1) / (PERMS + 1)

    groups = sorted({panel_group[pk] for pk in panels})
    logo: dict[str, float] = {}
    for g in groups:
        sub = {pk: pts for pk, pts in panels.items() if panel_group[pk] != g}
        if sub:
            b = fe_decade_slope(sub)
            logo[g] = 100.0 * (math.exp(b) - 1.0)

    all_yrs = [yr for pts in panels.values() for yr, _ in pts]
    return {
        "panels": len(panels),
        "panel_keys": list(panels.keys()),
        "panel_years": sum(len(pts) for pts in panels.values()),
        "year_min": min(all_yrs),
        "year_max": max(all_yrs),
        "pct_per_decade": pct_dec,
        "ci_95": (ci_lo, ci_hi),
        "p_perm": p_val,
        "logo": logo,
    }


def fmt(name: str, r_mean: dict | None, r_med: dict | None) -> str:
    if r_mean is None:
        return f"{name:28s} | NO QUALIFYING PANELS"
    logo_vals = list(r_mean["logo"].values())
    logo_str = f"[{min(logo_vals):+.2f}%, {max(logo_vals):+.2f}%]" if logo_vals else "n/a"
    med_str = f"{r_med['pct_per_decade']:+.2f}% (p={r_med['p_perm']:.3f})" if r_med else "n/a"
    lo, hi = r_mean["ci_95"]
    return (
        f"{name:28s} | pan={r_mean['panels']:3d} py={r_mean['panel_years']:3d} "
        f"({r_mean['year_min']}-{r_mean['year_max']}) | "
        f"mean={r_mean['pct_per_decade']:+.2f}%/dec [{lo:+.2f}%, {hi:+.2f}%] (p={r_mean['p_perm']:.3f}) | "
        f"med={med_str} | LOGO={logo_str}"
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("s02_csv", type=Path)
    ap.add_argument("s01_codas_csv", type=Path)
    args = ap.parse_args()

    s02 = load_s02(args.s02_csv)
    s01 = load_s01_codas(args.s01_codas_csv)
    print(f"Loaded S02 kept rows={len(s02)}, S01 DominicaCodas kept rows={len(s01)}\n")

    configs_s02 = [
        ("S02: (clan)", lambda r: r["clan"], lambda r: r["clan"], s02),
        ("S02: (clan, type)", lambda r: (r["clan"], r["ctype"]), lambda r: r["clan"], s02),
        ("S02: (clan, loc)", lambda r: (r["clan"], r["loc"]) if r["loc"] else None, lambda r: r["clan"], s02),
        ("S02: (clan, loc, type)", lambda r: (r["clan"], r["loc"], r["ctype"]) if r["loc"] else None, lambda r: r["clan"], s02),
        ("S02 GAL-only: (clan, type)", lambda r: (r["clan"], r["ctype"]) if r["loc"] == "GAL" else None, lambda r: r["clan"], s02),
        ("S02>=2000: (clan, type)", lambda r: (r["clan"], r["ctype"]), lambda r: r["clan"], [r for r in s02 if r["year"] >= 2000]),
        ("S02>=2000: (clan, loc, type)", lambda r: (r["clan"], r["loc"], r["ctype"]) if r["loc"] else None, lambda r: r["clan"], [r for r in s02 if r["year"] >= 2000]),
    ]
    print("=== TEST A: PACIFIC S02 (min 3 years, >= 5-year span) ===")
    for name, pfn, gfn, subset in configs_s02:
        rm = analyze_panels(subset, pfn, gfn, min_years=3, min_span=5, use_median=False)
        rd = analyze_panels(subset, pfn, gfn, min_years=3, min_span=5, use_median=True)
        print(fmt(name, rm, rd))
        if rm and name in {"S02: (clan, loc)", "S02: (clan, loc, type)"}:
            locs = sorted({pk[1] for pk in rm["panel_keys"]})
            print(f"  distinct loc in {name}: {locs}")
        if rm and name == "S02: (clan, loc, type)":
            print("  LOGO by clan:", {k: f"{v:+.2f}%" for k, v in rm["logo"].items()})

    configs_s01 = [
        ("S01: 1+1+3 pooled", lambda r: "1+1+3" if r["ctype"] == "1+1+3" else None, lambda r: r["unit"], s01),
        ("S01: (Unit) on 1+1+3", lambda r: r["unit"] if r["ctype"] == "1+1+3" else None, lambda r: r["unit"], s01),
        ("S01: (Unit, CodaType)", lambda r: (r["unit"], r["ctype"]), lambda r: r["unit"], s01),
    ]
    print("\n=== TEST B: DOMINICA S01 DominicaCodas.csv (min 3 years, >= 4-year span) ===")
    for name, pfn, gfn, subset in configs_s01:
        rm = analyze_panels(subset, pfn, gfn, min_years=3, min_span=4, use_median=False)
        rd = analyze_panels(subset, pfn, gfn, min_years=3, min_span=4, use_median=True)
        print(fmt(name, rm, rd))
        if rm and name in {"S01: (Unit) on 1+1+3", "S01: (Unit, CodaType)"}:
            print("  LOGO by unit:", {k: f"{v:+.2f}%" for k, v in rm["logo"].items()})


if __name__ == "__main__":
    main()
