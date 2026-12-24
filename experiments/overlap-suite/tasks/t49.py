"""Task T49 (mde_dz_10s): empirical MDE power curve for 10 s signed depth shift."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import random
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402

DELTAS_M = [0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0]


def get_base(a: dict) -> list[float] | None:
    """Return 10-feature causal depth baseline, or None if missing."""
    if a["dz_pre10"] is None or a["dz_post10"] is None:
        return None
    return [a["dz_pre10"], a["depth_pred"], a["vsp_pre5"], a["pitch_pred"],
            a["pre_turn_5s"], a["during_turn_1s"], a["b_clicks_1s"],
            a["other_15s"], a["wearer_15s"], a["prior_ac"]]


def rotate_within_tag(vec: list[float], by_tag: dict[str, list[int]], rng: random.Random) -> list[float]:
    """Return a within-tag cyclic rotation of vec."""
    out = vec[:]
    for idxs in by_tag.values():
        m = len(idxs)
        if m > 1:
            sh = rng.randrange(1, m)
            orig = [vec[k] for k in idxs]
            for pos, k in enumerate(idxs):
                out[k] = orig[(pos + sh) % m]
    return out


def interpolate_mde_80(curve: list[dict]) -> float | None:
    """Linearly interpolate the 80% power threshold in meters."""
    if curve and curve[0]["power"] >= 0.80:
        return round(curve[0]["delta_m"], 4)
    for lo, hi in zip(curve, curve[1:]):
        if lo["power"] < 0.80 <= hi["power"]:
            return round(lo["delta_m"] + (0.80 - lo["power"]) / (hi["power"] - lo["power"]) * (hi["delta_m"] - lo["delta_m"]), 4)
    return None


def run(root: Path, n_draws: int = 40, n_rot_inner: int = 100, seed: int = 202649) -> dict:
    """Run Task T49 empirical MDE power simulation on 10s-spaced DEV_PRIMARY anchors."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    sensors = {t: core.load_sensor(root, t) for t in core.DEV_PRIMARY}
    anchors = [a for a in core.extract_rich_anchors(
        core.DEV_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D10, post_horizon_s=core.D10, pre_horizon_s=core.D11,
    ) if get_base(a) is not None]
    xb = [get_base(a) for a in anchors]
    y0 = [float(a["dz_post10"]) for a in anchors]
    dates = [a["date"] for a in anchors]
    cues = [float(a["cue"]) for a in anchors]
    by_tag: dict[str, list[int]] = defaultdict(list)
    for i, a in enumerate(anchors):
        by_tag[a["tag"]].append(i)
    rng = random.Random(seed)
    rot_cues = [rotate_within_tag(cues, by_tag, rng) for _ in range(n_draws)]
    jk_idx = [[i for i, d in enumerate(dates) if d != dd] for dd in sorted(set(dates))]

    curve = []
    for dm in DELTAS_M:
        n_pass = n_g1 = n_g2 = n_g3 = n_g4 = 0
        rel_sum = 0.0
        for r_idx, rc in enumerate(rot_cues):
            y_sim = [y0[i] + dm * rc[i] for i in range(len(anchors))]
            fast = core.FastRidgeLODO(xb, y_sim, dates, lam=10.0)
            eq_gain, _, fold_betas = fast.eval_cue(rc)
            rel = eq_gain / fast.eq_base if fast.eq_base > 0 else 0.0
            rel_sum += rel
            g1 = rel >= 0.01
            g2 = sum(1 for b in fold_betas.values() if b > 0) >= 5
            g3 = min(core.FastRidgeLODO([xb[i] for i in s], [y_sim[i] for i in s], [dates[i] for i in s], lam=10.0).eval_cue([rc[i] for i in s])[0] for s in jk_idx) > 0.0
            rrng = random.Random(seed * 100 + r_idx)
            ge = sum(1 for _ in range(n_rot_inner) if fast.eval_cue(rotate_within_tag(rc, by_tag, rrng))[0] >= eq_gain - 1e-15)
            g4 = ((1 + ge) / (n_rot_inner + 1)) < 0.05
            n_g1 += int(g1); n_g2 += int(g2); n_g3 += int(g3); n_g4 += int(g4)
            n_pass += int(g1 and g2 and g3 and g4)
        curve.append({
            "delta_m": dm, "power": round(n_pass / n_draws, 4), "n_pass": n_pass, "n_draws": n_draws,
            "g1_pass": n_g1, "g2_pass": n_g2, "g3_pass": n_g3, "g4_pass": n_g4,
            "mean_rel_pct": round(100.0 * rel_sum / n_draws, 3),
        })
    return {
        "task_id": "T49", "name": "mde_dz_10s", "verdict": "POWER_BOUND",
        "n_dev": len(anchors), "mde_80_m": interpolate_mde_80(curve),
        "power_curve": curve, "p_rot": None, "dev_gain": None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T49 (mde_dz_10s).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument("--out", type=Path, default=SUITE_DIR / "results" / "t49.json", help="Output JSON path.")
    args = parser.parse_args(argv)
    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    pts = ", ".join(f"{c['delta_m']}m:{c['power']:.2f}" for c in res["power_curve"])
    print(f"{res['task_id']} ({res['name']}): {res['verdict']} | n_dev={res['n_dev']} | mde_80_m={res['mde_80_m']} | {pts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
