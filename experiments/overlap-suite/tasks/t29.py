"""Task T29 (banked_turn_5s): overlap_entry predicting 5 s 3D turn on banked vs upright wearers."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def _eval_turn_5s(task_id: str, dev_rows: list[dict], later_rows: list[dict]) -> dict:
    """Evaluate overlap_entry -> post_turn_5s with base10 and pre_turn_5s placebo."""
    return core.run_ridge_task(
        task_id=task_id,
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: a["base10"],
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: a["post_turn_5s"],
        get_placebo_base=lambda a: [
            a["depth_b1"],
            a["vsp_b1_5"],
            a["abs_pitch_b1"],
            a["b_clicks_1s"],
            a["other_15s"],
            a["wearer_15s"],
            a["prior_ac"],
        ],
        get_placebo_y=lambda a: a["pre_turn_5s"],
        expected_sign=0,
        min_gain=0.005,
        min_rel=0.01,
        min_dates_mixed=3,
        min_pos=20,
        min_neg=20,
        seed=202629,
    )


def run(root: Path) -> dict:
    """Run Task T29 on primary development and held-out later tags."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    sensors = {t: core.load_sensor(root, t) for t in tags}

    dev_all = core.extract_rich_anchors(
        core.DEV_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )
    later_all = core.extract_rich_anchors(
        core.LATER_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )

    banked_dev = [a for a in dev_all if a["abs_roll_pred"] is not None and a["abs_roll_pred"] >= 30.0]
    banked_later = [a for a in later_all if a["abs_roll_pred"] is not None and a["abs_roll_pred"] >= 30.0]
    upright_dev = [a for a in dev_all if a["abs_roll_pred"] is not None and a["abs_roll_pred"] < 30.0]
    upright_later = [a for a in later_all if a["abs_roll_pred"] is not None and a["abs_roll_pred"] < 30.0]

    res = _eval_turn_5s("T29", banked_dev, banked_later)
    res["name"] = "banked_turn_5s"
    res["upright_sub"] = _eval_turn_5s("T29_upright", upright_dev, upright_later)
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T29 (banked_turn_5s).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t29.json",
        help="Output JSON path.",
    )
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    up = res["upright_sub"]
    print(
        f"{res['task_id']} ({res['name']}): {res['verdict']} | "
        f"n_dev={res['n_dev']} (c1={res['n_cue1']}) | "
        f"dev_gain={res['dev_gain']} ({res['dev_rel_pct']}%) | "
        f"p_rot={res['p_rot']} | placebo={res['placebo_gain']} | "
        f"later={res['later_gain']} | upright_gain={up['dev_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
