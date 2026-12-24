"""Frozen T-451 attraction transfer to May 2018.

python3 -I experiments/click_attraction.py DATA_DIR --gate
python3 -I experiments/click_attraction.py DATA_DIR --details

Requires xlrd for the S04 workbooks. The unchanged T-451 scorer is loaded by
path and supplies its training parser, selection, moments and ridge solver.
"""
import argparse
import csv
import hashlib
import math
import runpy
from itertools import product
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import median

CA = runpy.run_path(str(Path(__file__).with_name("click_avoid.py")))
DATES = {"sw140b": "2018-05-20", "sw143a": "2018-05-23"}
DISPUTED = {"sw140b_Coda_27", "sw143a_Coda_8"}
MANIFEST = Path(__file__).with_name("inputs.sha256")


def hashes():
    return {name: h for h, name in map(str.split, MANIFEST.read_text().splitlines())}


def checked(root, name, hs):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != hs[name]:
        raise ValueError(f"Unexpected input: {name}")
    return path


def training(root, hs):
    rows, _ = CA["load"](root, {"S19A/dswp-2014-2016-retagged-maor-2025.csv": hs["S19A/dswp-2014-2016-retagged-maor-2025.csv"],
                                "S01/DominicaCodas.csv": hs["S01/DominicaCodas.csv"]})
    flagged = CA["flag_duplicates"](rows)
    echoes = CA["flag_echoes"](rows)
    _, cases, tags, _ = CA["select"](rows, flagged, echoes)
    return rows, cases, tags


def ns(v):
    return round(Decimal(str(v)) * 10**9)


def may_rows(root, hs):
    import xlrd
    rows, skipped = [], Counter()
    uid = 0
    for name in sorted(n for n in hs if n.startswith("S04/")):
        rec = Path(name).stem
        sheet = xlrd.open_workbook(str(checked(root, name, hs))).sheet_by_index(0)
        if "" in sheet.col_values(1)[1:]:
            skipped["no_role"] += sheet.nrows - 1
            continue
        if rec in DISPUTED:
            skipped[rec] += sheet.nrows - 1
            continue
        view = rec[:6]
        date = DATES.get(view)
        if date is None:
            continue
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            times = [Fraction(ns(t), 10**9) for t in row[4:] if t != ""]
            if not times:
                skipped["no_clicks"] += 1
                continue
            gaps = [b - a for a, b in zip(times, times[1:])]
            uid += 1
            r = CA["make_row"](uid, rec, len(times), gaps, times[0], 1 if row[1] == 1 else 0, date)
            r.update(source_line=i + 1, view=view, worksheet=name)
            rows.append(r)
    return rows, skipped


def may_duplicates(rows):
    out = set()
    by_date = defaultdict(list)
    for r in rows:
        by_date[r["tdate"]].append(r)
    for group in by_date.values():
        for a in group:
            if a["focal"] != 1:
                continue
            for b in group:
                if a["view"] != b["view"] and CA["same_gaps"](a, b):
                    out.update((a["line"], b["line"]))
    return out


def clean(cases, byline):
    kept, removed = [], Counter()
    for c in cases:
        target = byline[c["line"]]
        cue = byline.get(c["cue_line"])
        if c["near"] > 0 and cue is not None and CA["shared_clicks"](target, cue, c["t0"]) >= 2:
            removed["shared_clicks"] += 1
        elif any(g <= Fraction(1, 1000) for g in target["gaps"]) or \
                (cue is not None and any(g <= Fraction(1, 1000) for g in cue["gaps"])):
            removed["tiny_gap"] += 1
        else:
            kept.append(c)
    return kept, removed


def fit(cases):
    mo = CA["Moments"](cases, [c["y"] for c in cases])
    result = {}
    for model, cols in CA["MODELS"].items():
        w, mean, sd = CA["fit_m"](mo, len(cols))
        result[model] = CA["raw_coef"](w, mean, sd)
    return result


def local_shift(c, byline, stream):
    target = byline[c["line"]]
    k, t0 = c["k"], c["t0"]
    clicks = target["clicks"]
    previous = clicks[k] - clicks[k - 1]
    shifts = []
    for r in stream:
        if r["line"] == target["line"] or r["focal"] != 1 or len(r["clicks"]) <= k + 1:
            continue
        u = r["clicks"][k + 1]
        if not (t0 - 60 <= u <= t0):
            continue
        p = r["clicks"][k] - r["clicks"][k - 1]
        if abs(p - previous) * 5 <= previous:
            shifts.append(float((r["clicks"][k + 1] - r["clicks"][k]) - p))
    return 1000 * median(shifts) if len(shifts) >= 3 else 0.0


def predict(c, fits, model, common=0.0):
    a, b = fits[model]
    return common + CA["predict"](c, a, b, CA["MODELS"][model])


def date_means(cases, values):
    return {d: sum(v for c, v in zip(cases, values) if c["date"] == d) /
            sum(c["date"] == d for c in cases) for d in sorted({c["date"] for c in cases})}


def mse(cases, fits, common=None):
    common = common or [0.0] * len(cases)
    losses = {}
    for model in CA["MODELS"]:
        values = [(c["y"] - predict(c, fits, model, s)) ** 2 for c, s in zip(cases, common)]
        per = date_means(cases, values)
        losses[model] = (sum(per.values()) / len(per), per)
    return losses


def sign_contrast(cases):
    per = {}
    for d in ["all"] + sorted({c["date"] for c in cases}):
        sub = cases if d == "all" else [c for c in cases if c["date"] == d]
        pos = [c["y"] for c in sub if c["x"] > 0]
        neg = [c["y"] for c in sub if c["x"] < 0]
        per[d] = (sum(neg) / len(neg) - sum(pos) / len(pos)) if pos and neg else None
    return per


def alignment_p(cases, fits):
    per = defaultdict(float)
    for c in cases:
        if c["x"]:
            r = c["y"] - predict(c, fits, "M0")
            per[(c["tag"], c["line"])] += r * c["x"]
    vals = [v for v in per.values() if v]
    obs = sum(vals)
    hits = sum(sum(s * v for s, v in zip(signs, vals)) <= obs + 1e-9
               for signs in product((-1, 1), repeat=len(vals)))
    return obs, hits / 2**len(vals)


def report(cases, fits, label, byline=None, common=None, details=False):
    print(f"\n{label}: retained {len(cases)}, near {sum(c['near'] > 0 for c in cases)}")
    for d in sorted({c["date"] for c in cases}):
        sub = [c for c in cases if c["date"] == d]
        print(f"  {d}: n {len(sub)}, near {sum(c['near'] > 0 for c in sub)}, "
              f"near codas {len({(c['tag'], c['line']) for c in sub if c['near'] > 0})}")
    contrast = sign_contrast(cases)
    losses = mse(cases, fits)
    print("  sign contrast (x<0 mean y minus x>0 mean y): " +
          ", ".join(f"{d} {v:+.6f}" if v is not None else f"{d} --" for d, v in contrast.items()))
    print("  equal-date MSE: " + "; ".join(
        f"{m} {losses[m][0]:.6f} (" + ", ".join(f"{d} {v:.6f}" for d, v in losses[m][1].items()) + ")"
        for m in CA["MODELS"]))
    S, p = alignment_p(cases, fits)
    print(f"  fixed-M0 alignment S {S:+.6f}; attraction tail p {p:.5f}")
    if details:
        print("  tag sheet_row k delta_ms x y M0 M1")
        for c in sorted((c for c in cases if c["near"] > 0), key=lambda c: (c["tag"], c["line"], c["k"])):
            print(f"  {c['tag']} {byline[c['line']]['source_line']} {c['k']} "
                  f"{1000 * float(c['delta']):+.6f} {c['x']:+.6f} {c['y']:+.6f} "
                  f"{predict(c, fits, 'M0'):+.6f} {predict(c, fits, 'M1'):+.6f}")
    if common is not None:
        adjusted = mse(cases, fits, common)
        print(f"  frozen local-pace control: shifts applied {sum(s != 0 for s in common)}/{len(cases)}; "
              + "; ".join(f"{m} {adjusted[m][0]:.6f}" for m in CA["MODELS"]))
        clipped = [max(-40.0, min(40.0, s)) for s in common]
        posthoc = mse(cases, fits, clipped)
        print(f"  post-hoc clipped local-pace control: {sum(abs(s) > 40 for s in common)}/"
              f"{sum(s != 0 for s in common)} shifts outside +/-40 ms, min {min(common):.6f} ms; "
              + "; ".join(f"{m} {posthoc[m][0]:.6f}" for m in CA["MODELS"]))
    return contrast, losses, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()
    root, hs = Path(args.root), hashes()
    tr_rows, tr_cases, _ = training(root, hs)
    tr_byline = {r["line"]: r for r in tr_rows}
    tr_clean, tr_removed = clean(tr_cases, tr_byline)
    fits = fit(tr_clean)
    raw_x = fits["M1"][1][-1]
    print(f"Training: {len(tr_cases)} -> {len(tr_clean)} after quality screen; "
          f"removed {dict(tr_removed)}; frozen raw x coefficient {raw_x:+.9f} ms/unit")

    all_may, skipped = may_rows(root, hs)
    dup = may_duplicates(all_may)
    primary = [r for r in all_may if r["view"] in DATES]
    echoes = CA["flag_echoes"](primary)
    _, raw_cases, tags, _ = CA["select"](primary, dup, echoes)
    byline = {r["line"]: r for r in primary}
    cases, removed = clean(raw_cases, byline)
    print(f"May rows {len(all_may)} ({len(primary)} primary), skipped {dict(skipped)}, "
          f"duplicate rows {len(dup)}, echo rows {len(echoes)}")
    print(f"May opportunities: {len(raw_cases)} -> {len(cases)} after quality screen; removed {dict(removed)}")
    for d in sorted(DATES.values()):
        sub = [c for c in cases if c["date"] == d]
        near = [c for c in sub if c["near"] > 0]
        print(f"  {d}: retained {len(sub)}, near {len(near)}, near wearer codas "
              f"{len({(c['tag'], c['line']) for c in near})}")
    if args.gate:
        return
    streams = {t: list(group) for t, group in tags.items()}
    common = [local_shift(c, byline, streams[c["tag"]]) for c in cases]
    contrast, losses, p = report(cases, fits, "PRIMARY", byline, common, args.details)
    gain = losses["M0"][0] - losses["M1"][0]
    per_gain = {d: losses["M0"][1][d] - losses["M1"][1][d] for d in losses["M0"][1]}
    near_by_date = {d: sum(c["near"] > 0 and c["date"] == d for c in cases) for d in DATES.values()}
    codas_by_date = {d: len({(c["tag"], c["line"]) for c in cases if c["date"] == d and c["near"] > 0})
                     for d in DATES.values()}
    coverage = (sum(near_by_date.values()) >= 30 and min(near_by_date.values()) >= 10
                and min(codas_by_date.values()) >= 5)
    g1 = contrast["all"] is not None and contrast["all"] > 0 and all(
        contrast[d] is not None and contrast[d] > 0 for d in DATES.values())
    g2 = gain > 0 and all(v > 0 for v in per_gain.values())
    g3 = p <= .05
    adjusted = mse(cases, fits, common)
    g4 = adjusted["M0"][0] > adjusted["M1"][0]
    print(f"Gates: coverage {coverage}; G1 {g1}; G2 {g2}; G3 {g3}; G4 {g4}")
    if coverage and (contrast["all"] is None or contrast["all"] <= 0 or gain <= 0):
        verdict = "failed transfer"
    elif coverage and g1 and g2 and g3 and g4:
        verdict = "attraction supported (two-date exploratory transfer)"
    else:
        verdict = "inconclusive"
    print(f"VERDICT: {verdict}")

    report(raw_cases, fits, "Uncleaned sensitivity")
    for w, label in ((Fraction(15, 1000), "W=15 ms"), (Fraction(40, 1000), "W=40 ms")):
        _, cc, _, _ = CA["select"](primary, dup, echoes, w)
        cc, _ = clean(cc, byline)
        report(cc, fits, label)
    report([c for c in cases if c["k"] >= 2 and abs(c["dr"]) <= CA["STEADY"]], fits, "Steady rhythm")
    report([c for c in cases if not CA["masked"](c, tags[c["tag"]])], fits, "Masking-prone outcomes removed")


if __name__ == "__main__":
    main()
