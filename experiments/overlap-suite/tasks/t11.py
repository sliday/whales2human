"""Task T11 (jerk_2s_peak): overlap_entry predicting peak 2 s triaxial jerk."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core


def _get_base(a: dict) -> list[float] | None:
    if a["jerk_pre2"] is None:
        return None
    return [
        math.log(0.01 + a["jerk_pre2"]),
        a["pre_turn_5s"],
        a["during_turn_1s"],
        a["depth_pred"],
        a["vsp_pre5"],
        abs(a["pitch_pred"]),
        a["b_clicks_1s"],
        a["other_15s"],
        a["wearer_15s"],
        a["prior_ac"],
    ]


def run(root: Path) -> dict:
    """Load data, extract primary dev/later anchors, and evaluate T11."""
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    sensors = {t: core.load_sensor(root, t) for t in tags}

    dev_rows = core.extract_rich_anchors(
        core.DEV_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )
    later_rows = core.extract_rich_anchors(
        core.LATER_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )

    res = core.run_ridge_task(
        task_id="T11",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=_get_base,
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: math.log(0.01 + a["jerk_post2"]) if a["jerk_post2"] is not None else None,
        get_placebo_base=lambda a: [
            a["depth_b1"], a["vsp_b1_5"], a["abs_pitch_b1"],
            a["b_clicks_1s"], a["other_15s"], a["wearer_15s"], a["prior_ac"],
        ],
        get_placebo_y=lambda a: math.log(0.01 + a["jerk_pre2"]) if a["jerk_pre2"] is not None else None,
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        seed=202611,
    )
    res["task_name"] = "jerk_2s_peak"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite task T11 (jerk_2s_peak).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t11.json",
        help="Output JSON path.",
    )
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']} ({res['task_name']}): {res['verdict']} | "
        f"n_dev={res['n_dev']} (c1={res['n_cue1']}, c0={res['n_cue0']}, mixed={res['mixed_dates']}) | "
        f"dev_gain={res['dev_gain']} ({res['dev_rel_pct']}%) | p_rot={res['p_rot']} | "
        f"placebo={res['placebo_gain']} | later={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
