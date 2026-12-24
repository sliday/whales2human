"""Task T48 (mde_odba_5s): empirical MDE power curve for 5 s ODBA on 427 DEV_PRIMARY anchors."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import random
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core

DELTAS = [0.005, 0.01, 0.02, 0.03, 0.04, 0.05, 0.075, 0.10]


def _odba_base(a: dict) -> list[float]:
    return [
        math.log(0.01 + a["odba_pre5"]), a["pre_turn_5s"], a["during_turn_1s"],
        a["depth_pred"], a["vsp_pre5"], abs(a["pitch_pred"]),
        a["b_clicks_1s"], a["other_15s"], a["wearer_15s"], a["prior_ac"],
    ]


def _rotate_within_tag(vec: list[float], by_tag: dict[str, list[int]], rng: random.Random) -> list[float]:
    rc = vec[:]
    for idxs in by_tag.values():
        m = len(idxs)
        if m > 1:
            sh = rng.randrange(1, m)
            orig = [vec[k] for k in idxs]
            for pos, k in enumerate(idxs):
                rc[k] = orig[(pos + sh) % m]
    return rc


def _passes_jk_and_rot(
    base_xs: list[list[float]], ys: list[float], dates: list[str], uniq_d: list[str],
    rc: list[float], fast: core.FastRidgeLODO, eq_gain: float,
    by_tag: dict[str, list[int]], rng: random.Random,
) -> tuple[bool, bool]:
    for dd in uniq_d:
        sub_i = [i for i, d in enumerate(dates) if d != dd]
        fj = core.FastRidgeLODO([base_xs[i] for i in sub_i], [ys[i] for i in sub_i],
                                [dates[i] for i in sub_i], lam=10.0)
        g_j, _, _ = fj.eval_cue([rc[i] for i in sub_i])
        if not (math.isfinite(g_j) and g_j > 0.0):
            return False, False
    ge = 0
    for _ in range(100):
        rg, _, _ = fast.eval_cue(_rotate_within_tag(rc, by_tag, rng))
        if rg >= eq_gain - 1e-15:
            ge += 1
            if ge >= 5:
                return True, False
    return True, ((1 + ge) / 101.0) < 0.05


def run(root: Path, n_draws: int = 40, seed: int = 20261222) -> dict:
    """Run T48 empirical MDE power curve for 5 s ODBA across delta_g injections."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    sensors = {t: core.load_sensor(root, t) for t in core.DEV_PRIMARY}
    anchors = core.extract_rich_anchors(
        core.DEV_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )
    dev = [a for a in anchors if a["odba_pre5"] is not None and a["odba_post5"] is not None]
    base_xs = [_odba_base(a) for a in dev]
    dates = [a["date"] for a in dev]
    uniq_d = sorted(set(dates))
    cues = [float(a["cue"]) for a in dev]
    by_tag: dict[str, list[int]] = defaultdict(list)
    for i, a in enumerate(dev):
        by_tag[a["tag"]].append(i)

    rng = random.Random(seed)
    rot_cues = [_rotate_within_tag(cues, by_tag, rng) for _ in range(n_draws)]
    power_curve = []
    for dg in DELTAS:
        n_pass = g1_c = g2_c = g123_c = 0
        gains, rels = [], []
        for rc in rot_cues:
            ys = [math.log(0.01 + a["odba_post5"] + dg * rc[i]) for i, a in enumerate(dev)]
            fast = core.FastRidgeLODO(base_xs, ys, dates, lam=10.0)
            eq_gain, _, fbetas = fast.eval_cue(rc)
            rel = (eq_gain / fast.eq_base) if fast.eq_base > 0 else 0.0
            gains.append(eq_gain)
            rels.append(rel)
            g1 = rel >= 0.01
            g2 = sum(1 for b in fbetas.values() if b > 0) >= 5
            g1_c += int(g1)
            g2_c += int(g2)
            if g1 and g2:
                g3, g4 = _passes_jk_and_rot(base_xs, ys, dates, uniq_d, rc, fast, eq_gain, by_tag, rng)
                g123_c += int(g3)
                n_pass += int(g3 and g4)
        power_curve.append({
            "delta_g": dg, "n_trials": n_draws, "n_pass": n_pass,
            "power": round(n_pass / n_draws, 4),
            "mean_gain": round(sum(gains) / n_draws, 6),
            "mean_rel_pct": round(100.0 * sum(rels) / n_draws, 3),
            "g1_pass": g1_c, "g2_pass": g2_c, "g123_pass": g123_c,
        })

    mde_80 = None
    for i, pt in enumerate(power_curve):
        if pt["power"] >= 0.80:
            if i == 0:
                mde_80 = pt["delta_g"]
            else:
                prev = power_curve[i - 1]
                span = pt["power"] - prev["power"]
                frac = (0.80 - prev["power"]) / span if span > 0 else 0.0
                mde_80 = round(prev["delta_g"] + frac * (pt["delta_g"] - prev["delta_g"]), 5)
            break

    return {
        "task_id": "T48", "task_name": "mde_odba_5s", "verdict": "POWER_BOUND",
        "n_dev": len(dev), "mde_80_g": mde_80, "power_curve": power_curve,
        "p_rot": None, "dev_gain": None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite task T48 (mde_odba_5s).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument("--out", type=Path, default=SUITE_DIR / "results" / "t48.json")
    args = parser.parse_args(argv)
    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    pts = ", ".join(f"{p['delta_g']}g:{p['power']:.2f}" for p in res["power_curve"])
    print(f"T48 (mde_odba_5s): {res['verdict']} | n_dev={res['n_dev']} | mde_80_g={res['mde_80_g']} | {pts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
