"""Fast (<1 s) offline forecast-table replay for T-1444 (S09 3D feeding-buzz approach).

Recomputes every reported score, control, uncertainty interval, sign-flip p-value,
sensitivity subset, and frozen verdict solely from experiments/s09-buzz-approach-rows.tsv
using only the Python standard library (zero downloads, zero external packages).
"""

from __future__ import annotations

import argparse
import csv
import math
import random
from collections import defaultdict
from pathlib import Path


def mean(vals: list[float]) -> float:
    return sum(vals) / len(vals)


def percentile(vals: list[float], p: float) -> float:
    s = sorted(vals)
    pos = (len(s) - 1) * (p / 100.0)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    w = pos - lo
    return s[lo] * (1.0 - w) + s[hi] * w


def sign_flip_p(vals: list[float]) -> float:
    n = len(vals)
    if n == 0:
        return 1.0
    obs = mean(vals)
    if n <= 16:
        ge = 0
        tot = 1 << n
        for m in range(tot):
            s = sum(vals[i] if (m & (1 << i)) else -vals[i] for i in range(n))
            if s / n >= obs - 1e-12:
                ge += 1
        return ge / tot
    rng = random.Random(20261222)
    ge = 0
    for _ in range(20000):
        s = sum(v if rng.random() < 0.5 else -v for v in vals)
        if s / n >= obs - 1e-12:
            ge += 1
    return (1 + ge) / 20001


def fval(s: str) -> float:
    try:
        v = float(s)
        return v
    except ValueError:
        return float("nan")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tsv",
        type=Path,
        default=Path(__file__).with_name("s09-buzz-approach-rows.tsv"),
    )
    args = parser.parse_args()
    with args.tsv.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))

    buzz = [r for r in rows if r["kind"] == "buzz"]
    ctrl = [r for r in rows if r["kind"] == "nonbuzz"]

    # Validate row-level invariants and arithmetic
    seen = set()
    max_arith_err = 0.0
    for r in rows:
        key = (r["date"], r["kind"], r["track_a"], r["track_b"], r["t_buzz"])
        if key in seen:
            raise AssertionError(f"Duplicate row key: {key}")
        seen.add(key)
        assert float(r["ag_max"]) <= 5.0 + 1e-6, f"ag_max violation: {r['ag_max']}"
        assert float(r["rm_max"]) <= 0.5 + 1e-6, f"rm_max violation: {r['rm_max']}"
        assert 10.0 <= float(r["z_a"]) <= 450.0
        assert 10.0 <= float(r["z_b0"]) <= 450.0
        assert 10.0 <= float(r["z_b_post"]) <= 450.0
        assert float(r["sig_xy_max"]) <= 50.0 + 1e-6
        assert float(r["sig_z_max"]) <= 60.0 + 1e-6
        assert float(r["spd_pre"]) <= 4.5 + 1e-6
        assert float(r["spd_post"]) <= 4.5 + 1e-6
        assert 100.0 <= float(r["dist_ab"]) <= 3000.0
        assert 20.0 <= float(r["dt_post"]) <= 60.0
        assert float(r["dt_pre"]) >= 15.0 - 1e-6
        dv_chk = float(r["v_close_post"]) - float(r["v_close_pre"])
        max_arith_err = max(max_arith_err, abs(dv_chk - float(r["dv_close"])))

    assert max_arith_err <= 2e-6, f"Arithmetic error {max_arith_err}"
    print(f"Rows verified: total={len(rows)} buzz={len(buzz)} nonbuzz={len(ctrl)} max_arith_err={max_arith_err:.2e}")

    by_d = defaultdict(list)
    for r in buzz:
        by_d[r["date"]].append(r)
    by_dc = defaultdict(list)
    for r in ctrl:
        by_dc[r["date"]].append(r)

    qual = sorted(d for d, rs in by_d.items() if len(rs) >= 2)
    print(f"Buzz dates: {len(by_d)} total | Qualifying (>=2 events): {len(qual)} | Non-buzz dates: {len(by_dc)}")
    for d in sorted(by_d):
        rs = by_d[d]
        dm = mean([float(x["dv_close"]) for x in rs])
        dm_xy = mean([float(x["dv_close_xy"]) for x in rs])
        print(f"  {d}: n={len(rs):2d} dv_close={dm:+.4f} m/s dv_close_xy={dm_xy:+.4f} m/s 4/4={sum(int(x['is_4of4']) for x in rs)}")

    if qual:
        dmeans = [mean([float(x["dv_close"]) for x in by_d[d]]) for d in qual]
        eq_mean = mean(dmeans)
        pos_frac = sum(v > 0 for v in dmeans) / len(dmeans)
        p_flip = sign_flip_p(dmeans)
        rng = random.Random(20261222)
        boots = [mean(rng.choices(dmeans, k=len(dmeans))) for _ in range(10000)]
        ci_lo, ci_hi = percentile(boots, 2.5), percentile(boots, 97.5)
        lodo = [mean(dmeans[:i] + dmeans[i + 1 :]) for i in range(len(dmeans))] if len(dmeans) > 1 else [eq_mean]
        print(f"Primary equal-date mean dv_close: {eq_mean:+.4f} m/s (95% boot CI [{ci_lo:+.4f}, {ci_hi:+.4f}]), pos={pos_frac:.2%}, sign-flip p={p_flip:.4f}, LODO=[{min(lodo):+.4f}, {max(lodo):+.4f}]")

        sh = [
            mean([float(x["dv_close"]) - fval(x["dv_close_shift_mean"]) for x in by_d[d] if math.isfinite(fval(x["dv_close_shift_mean"]))])
            for d in qual
            if any(math.isfinite(fval(x["dv_close_shift_mean"])) for x in by_d[d])
        ]
        if sh:
            print(f"Shifted-time diff ({len(sh)} dates): {mean(sh):+.4f} m/s, p={sign_flip_p(sh):.4f}")
        sw = [
            mean([float(x["dv_close"]) - fval(x["dv_close_swap_mean"]) for x in by_d[d] if math.isfinite(fval(x["dv_close_swap_mean"]))])
            for d in qual
            if any(math.isfinite(fval(x["dv_close_swap_mean"])) for x in by_d[d])
        ]
        if sw:
            print(f"Swapped-date diff ({len(sw)} dates): {mean(sw):+.4f} m/s, p={sign_flip_p(sw):.4f}")
        pl = [
            mean([fval(x["dv_close_placebo"]) for x in by_d[d] if math.isfinite(fval(x["dv_close_placebo"]))])
            for d in qual
            if any(math.isfinite(fval(x["dv_close_placebo"])) for x in by_d[d])
        ]
        if pl:
            print(f"Pre-buzz placebo ({len(pl)} dates): {mean(pl):+.4f} m/s")
    else:
        eq_mean, ci_hi, p_flip, pos_frac = float("nan"), float("nan"), 1.0, 0.0

    if buzz:
        print(f"All buzz pooled (n={len(buzz)}): dv_close={mean([float(x['dv_close']) for x in buzz]):+.4f} dv_close_xy={mean([float(x['dv_close_xy']) for x in buzz]):+.4f} dz_err={mean([float(x['dz_err']) for x in buzz]):+.2f} m")
        dcos = [fval(x["dcos_xy"]) for x in buzz if math.isfinite(fval(x["dcos_xy"]))]
        if dcos:
            print(f"  dcos_xy (n={len(dcos)}): {mean(dcos):+.4f}")
        # Sensitivity subsets
        for label, pred in [
            ("4/4-only", lambda x: int(x["is_4of4"]) == 1),
            ("ICI<0.15", lambda x: fval(x["med_ici"]) < 0.15),
            ("strict_geom", lambda x: int(x["strict_geom"]) == 1),
            ("min_base>=300m (no 2023-12-24)", lambda x: x["date"] != "2023-12-24"),
        ]:
            sub = [x for x in buzz if pred(x)]
            if sub:
                sd = defaultdict(list)
                for x in sub:
                    sd[x["date"]].append(float(x["dv_close"]))
                print(f"  subset [{label}]: n={len(sub)} dates={len(sd)} pooled={mean([float(x['dv_close']) for x in sub]):+.4f} eq-date={mean([mean(v) for v in sd.values()]):+.4f}")
            else:
                print(f"  subset [{label}]: n=0")
    if ctrl:
        cdm = mean([mean([float(x["dv_close"]) for x in rs]) for rs in by_dc.values()])
        print(f"Matched non-buzz control (n={len(ctrl)}, {len(by_dc)} dates): eq-date={cdm:+.4f} m/s")

    if len(buzz) < 25 or len(qual) < 4:
        print("REPLAY VERDICT: INCONCLUSIVE (underpowered)")
    else:
        c_eq = mean([mean([float(x["dv_close"]) for x in rs]) for rs in by_dc.values()]) if by_dc else 0.0
        if eq_mean <= 0.0 or ci_hi < 0.10 or eq_mean <= c_eq:
            print("REPLAY VERDICT: FAILED (check LODO RMSE gate in primary script)")
        elif eq_mean >= 0.10 and p_flip <= 0.05 and pos_frac >= 0.75:
            print("REPLAY VERDICT: CANDIDATE_SUPPORTED (check shifted, swapped, placebo, LODO RMSE gates)")
        else:
            print("REPLAY VERDICT: INCONCLUSIVE")

    # Verify per-date summary, 17 buzz candidates, and 15 rejected pairs if present alongside rows TSV
    base_dir = args.tsv.parent
    dates_path = base_dir / "s09-buzz-approach-dates.tsv"
    cands_path = base_dir / "s09-buzz-candidates.tsv"
    pairs_path = base_dir / "s09-buzz-rejected-pairs.tsv"
    if dates_path.exists() and cands_path.exists() and pairs_path.exists():
        d_rows = [r for r in csv.DictReader(dates_path.open(), delimiter="\t") if r["split"] == "heldout"]
        c_rows = list(csv.DictReader(cands_path.open(), delimiter="\t"))
        p_rows = list(csv.DictReader(pairs_path.open(), delimiter="\t"))
        tot_min = sum((float(r["s_end"]) - float(r["s_start"])) / 60.0 for r in d_rows)
        tot_tracks = sum(int(r["n_tracks"]) for r in d_rows)
        tot_buzz = sum(int(r["n_buzz_raw"]) for r in d_rows)
        tot_4of4 = sum(int(r["n_buzz_4of4"]) for r in d_rows)
        assert len(c_rows) == tot_buzz, f"Candidate count {len(c_rows)} != dates sum {tot_buzz}"
        assert sum(int(r["is_4of4"]) for r in c_rows) == tot_4of4, "4/4 buzz count mismatch"
        assert sum(int(r["n_overlapping_b"]) for r in c_rows) == len(p_rows), "Overlapping pair count mismatch"
        for pr in p_rows:
            assert pr["primary_reject_stage"] != "ok" and pr["all_failed_gates"] not in ("", "none"), f"Unrejected pair {pr['pair_id']}"
        print(
            f"Auxiliary tables verified: heldout_dates={len(d_rows)} ({tot_min:.1f} min, {tot_tracks} tracks) | "
            f"buzz_candidates={len(c_rows)} (4/4={tot_4of4}) | rejected_pairs={len(p_rows)} (0 passing)"
        )


if __name__ == "__main__":
    main()
