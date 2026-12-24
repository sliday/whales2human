#!/usr/bin/env python3
"""Offline forecast verifier for T-1030 from experiments/pace-coupling-windows.tsv.

Verifies the SHA-256 of the committed 36-window derived table against
experiments/pace-coupling-archives.sha256, checks every row's arithmetic
(y == b3 - b2 and da == clip(a2 - a1, -0.5, 0.5)), and replays all reported
Cycle-1 and Cycle-2 LODO ridge, persistence, shift-permutation, future-A
placebo, well-constrained causal, and post-hoc combined metrics using the
untouched frozen scoring functions in pace_coupling.py, pace_coupling_check.py,
pace_coupling_v2.py, and pace_coupling_v2_check.py.

Requires no audio downloads. Runs in < 1 second with NumPy and SciPy (plus
h5py if also importing the frozen HDF5-enabled primary scripts).
"""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parent
TSV_PATH = EXP_DIR / "pace-coupling-windows.tsv"
ARCHIVES_SHA_PATH = EXP_DIR / "pace-coupling-archives.sha256"


def load_sibling(name):
    spec = importlib.util.spec_from_file_location(name, EXP_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def verify_tsv_checksum():
    expected = None
    for line in ARCHIVES_SHA_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        dig, rel = line.split(None, 1)
        if rel.strip() == "experiments/pace-coupling-windows.tsv":
            expected = dig.strip()
            break
    if expected is None:
        raise ValueError("Missing experiments/pace-coupling-windows.tsv entry in pace-coupling-archives.sha256")
    actual = hashlib.sha256(TSV_PATH.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"Checksum mismatch for {TSV_PATH.name}: expected {expected}, got {actual}")
    return actual


def parse_opt_float(s):
    return None if s == "" else float(s)


def load_rows():
    c1_p, c1_c, c2_p, c2_c = [], [], [], []
    with TSV_PATH.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            b1, b2, b3 = float(r["b1"]), float(r["b2"]), float(r["b3"])
            a1, a2 = float(r["a1"]), float(r["a2"])
            da_raw, da, y = float(r["da_raw"]), float(r["da"]), float(r["y"])
            if abs((b3 - b2) - y) > 1e-12:
                raise ValueError(f"y mismatch on {r['date']} t0={r['t0']}")
            if abs((a2 - a1) - da_raw) > 1e-12:
                raise ValueError(f"da_raw mismatch on {r['date']} t0={r['t0']}")
            clipped = max(-0.5, min(0.5, da_raw))
            if abs(clipped - da) > 1e-12:
                raise ValueError(f"da clip mismatch on {r['date']} t0={r['t0']}")

            da_fut = parse_opt_float(r["da_fut"])
            da_fut_raw = parse_opt_float(r["da_fut_raw"])
            dc_trf = float(r["dcausal_trf_s"])
            dc_lbfgs = float(r["dcausal_lbfgs_s"])

            base = {
                "date": r["date"],
                "ref": r["ref"],
                "t0": int(r["t0"]),
                "b1": b1,
                "b2": b2,
                "b3": b3,
                "y": y,
                "db_prev": b2 - b1,
                "a1": a1,
                "a2": a2,
                "da_raw": da_raw,
                "da": da,
                "da_fut_raw": da_fut_raw,
                "da_fut": da_fut,
                "sep_ms": float(r["sep_ms"]),
                "res_a_ms": float(r["res_a_ms"]),
                "res_b_ms": float(r["res_b_ms"]),
            }
            pr = dict(base, tid_a=int(r["tid_a"]), tid_b=int(r["tid_b"]), dcausal_s=dc_trf)
            cr = dict(base, tid_a=int(r["tid_a_check"]), tid_b=int(r["tid_b_check"]), dcausal_s=dc_lbfgs)
            if int(r["cycle"]) == 1:
                c1_p.append(pr)
                c1_c.append(cr)
            elif int(r["cycle"]) == 2:
                c2_p.append(pr)
                c2_c.append(cr)
            else:
                raise ValueError(f"Unexpected cycle: {r['cycle']}")
    return c1_p, c1_c, c2_p, c2_c


def main():
    sha = verify_tsv_checksum()
    c1_p, c1_c, c2_p, c2_c = load_rows()
    assert len(c1_p) == 26 and len(c2_p) == 10

    p1c = load_sibling("pace_coupling_check")
    p2c = load_sibling("pace_coupling_v2_check")
    ev1_c = p1c.score_independent(c1_c)
    ev2_c = p2c.score_v2_ind(c2_c)

    out = {
        "tsv_sha256": sha,
        "counts": {"cycle1_rows": len(c1_p), "cycle2_rows": len(c2_p)},
        "cycle1_independent": ev1_c,
        "cycle2_independent": ev2_c,
    }

    try:
        p1 = load_sibling("pace_coupling")
        p2 = load_sibling("pace_coupling_v2")
    except ModuleNotFoundError as exc:
        out["primary_note"] = f"Skipped importing HDF5-enabled primary scripts ({exc}); independent checkers verified."
    else:
        ev1_p = p1.evaluate_suite(c1_p, run_perm=True)
        ev2_p = p2.evaluate_suite_v2(c2_p, run_perm=True)
        for k in ("mse0", "mse1", "saving"):
            assert abs(ev1_p[k] - ev1_c[k]) < 1e-12, f"C1 {k} mismatch"
            assert abs(ev2_p[k] - ev2_c[k]) < 1e-12, f"C2 {k} mismatch"
        assert ev1_p["p_shift"] == ev1_c["p_shift"]
        assert ev2_p["p_shift"] == ev2_c["p_shift"]
        assert ev1_p["wins"] == ev1_c["wins"]
        assert ev2_p["wins_all"] == ev2_c["wins_all"]

        well_causal = [
            a for a, b in zip(c2_p, c2_c)
            if max(a["dcausal_s"], b["dcausal_s"]) <= 4.0 and abs(a["dcausal_s"] - b["dcausal_s"]) <= 1.0
        ]
        ev_wc = p2.evaluate_suite_v2(well_causal, run_perm=False)
        ev_comb = p2.evaluate_suite_v2(c1_p + c2_p, run_perm=True)

        strip = lambda d: {k: v for k, v in d.items() if k not in ("preds0", "preds1")}
        out["cycle1_primary"] = strip(ev1_p)
        out["cycle2_primary"] = strip(ev2_p)
        out["cycle2_well_causal"] = {
            k: ev_wc[k] for k in ("n_dates", "n_rows", "mse_pers", "mse_pers_pos", "mse0", "mse1", "saving", "median_slope")
        }
        out["posthoc_combined_8dates"] = {
            k: ev_comb[k] for k in (
                "n_dates", "n_rows", "mse_pers", "mse_pers_pos", "mse0", "mse1",
                "saving", "rel_saving", "wins_all", "ci_saving_95", "p_shift", "p_shift_pers_pos",
            )
        }

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
