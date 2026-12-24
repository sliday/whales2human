"""Task T47 (mde_turn_5s): empirical MDE power curve for 5 s post-cue 3D turn."""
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
import core  # noqa: E402

DELTAS = [2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0]
N_DRAWS = 40
N_ROT = 100


def _cyclic_rotate(vec: list[float], by_tag: dict[str, list[int]], rng: random.Random) -> list[float]:
    out = vec[:]
    for idxs in by_tag.values():
        m = len(idxs)
        if m > 1:
            sh = rng.randrange(1, m)
            orig = [vec[k] for k in idxs]
            for pos, k in enumerate(idxs):
                out[k] = orig[(pos + sh) % m]
    return out


def run(root: Path, seed: int = 202647) -> dict:
    """Simulate 40 null cyclic-rotated cues and inject synthetic 5 s turn effects."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    sensors = {t: core.load_sensor(root, t) for t in core.DEV_PRIMARY}
    dev = core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed)

    n_dev = len(dev)
    base_xs = [a["base10"] for a in dev]
    thetas = [a["theta_post5"] for a in dev]
    dates = [a["date"] for a in dev]
    uniq_dates = sorted(set(dates))
    cues = [float(a["cue"]) for a in dev]

    by_tag: dict[str, list[int]] = defaultdict(list)
    for i, a in enumerate(dev):
        by_tag[a["tag"]].append(i)

    rng = random.Random(seed)
    rot_draws = [_cyclic_rotate(cues, by_tag, rng) for _ in range(N_DRAWS)]

    power_curve = []
    for delta_deg in DELTAS:
        ca = cb = cc = cd = call = 0
        gains = []
        for rc in rot_draws:
            ys_sim = [math.log1p(thetas[i] + delta_deg * rc[i]) for i in range(n_dev)]
            fast = core.FastRidgeLODO(base_xs, ys_sim, dates, lam=10.0)
            eq_gain, _, fold_betas = fast.eval_cue(rc)
            rel_gain = eq_gain / fast.eq_base if fast.eq_base > 0 else 0.0
            gains.append(eq_gain)

            ga = eq_gain >= 0.005 and rel_gain >= 0.01
            gb = sum(1 for b in fold_betas.values() if b > 0.0) >= 5

            jk_min = math.inf
            for drop_d in uniq_dates:
                sub = [i for i, d in enumerate(dates) if d != drop_d]
                fj = core.FastRidgeLODO(
                    [base_xs[i] for i in sub], [ys_sim[i] for i in sub], [dates[i] for i in sub], lam=10.0
                )
                gj, _, _ = fj.eval_cue([rc[i] for i in sub])
                if gj < jk_min:
                    jk_min = gj
            gc = jk_min > 0.0

            ge = 0
            for _ in range(N_ROT):
                rg, _, _ = fast.eval_cue(_cyclic_rotate(rc, by_tag, rng))
                if rg >= eq_gain - 1e-15:
                    ge += 1
            gd = (1 + ge) / (N_ROT + 1) < 0.05

            ca += int(ga)
            cb += int(gb)
            cc += int(gc)
            cd += int(gd)
            call += int(ga and gb and gc and gd)

        power_curve.append({
            "delta_deg": delta_deg,
            "n_draws": N_DRAWS,
            "power_all": round(call / N_DRAWS, 4),
            "power_gain": round(ca / N_DRAWS, 4),
            "power_folds": round(cb / N_DRAWS, 4),
            "power_jackknife": round(cc / N_DRAWS, 4),
            "power_rot": round(cd / N_DRAWS, 4),
            "mean_gain": round(sum(gains) / N_DRAWS, 6),
        })

    mde_80 = None
    for idx, pt in enumerate(power_curve):
        if pt["power_all"] >= 0.80:
            if idx == 0:
                mde_80 = pt["delta_deg"]
            else:
                prev = power_curve[idx - 1]
                dp = pt["power_all"] - prev["power_all"]
                if dp > 0.0:
                    mde_80 = round(prev["delta_deg"] + ((0.80 - prev["power_all"]) / dp) * (pt["delta_deg"] - prev["delta_deg"]), 3)
                else:
                    mde_80 = pt["delta_deg"]
            break

    return {
        "task_id": "T47",
        "name": "mde_turn_5s",
        "verdict": "POWER_BOUND",
        "n_dev": n_dev,
        "n_draws": N_DRAWS,
        "n_rot": N_ROT,
        "mde_80_deg": mde_80,
        "power_curve": power_curve,
        "p_rot": None,
        "dev_gain": None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T47 (mde_turn_5s).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument("--out", type=Path, default=SUITE_DIR / "results" / "t47.json", help="Output JSON path.")
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(f"{res['task_id']} ({res['name']}): {res['verdict']} | n_dev={res['n_dev']} | mde_80_deg={res['mde_80_deg']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
