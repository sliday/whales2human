"""Task T12 (pitch_rms_5s): overlap_entry predicting 5 s pitch oscillation RMS."""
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
    if a["prms_pre5"] is None:
        return None
    return [
        math.log(0.005 + a["prms_pre5"]),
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


def _get_placebo_base(a: dict) -> list[float]:
    return [
        a["depth_b1"],
        a["vsp_b1_5"],
        a["abs_pitch_b1"],
        a["b_clicks_1s"],
        a["other_15s"],
        a["wearer_15s"],
        a["prior_ac"],
    ]


def run(root: Path) -> dict:
    """Load data, extract primary dev/later anchors, and evaluate T12."""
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
        task_id="T12",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=_get_base,
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: math.log(0.005 + a["prms_post5"]) if a["prms_post5"] is not None else None,
        get_placebo_base=_get_placebo_base,
        get_placebo_y=lambda a: math.log(0.005 + a["prms_pre5"]) if a["prms_pre5"] is not None else None,
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        seed=202612,
    )
    res["task_name"] = "pitch_rms_5s"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite task T12 (pitch_rms_5s).")
    parser.add_argument("root", type=Path, help="Path to verified inputs root")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t12.json",
        help="Output JSON path",
    )
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']} ({res['task_name']}): verdict={res['verdict']} "
        f"n_dev={res['n_dev']} (cue1={res['n_cue1']}, cue0={res['n_cue0']}, mixed={res['mixed_dates']}) "
        f"dev_gain={res['dev_gain']} ({res['dev_rel_pct']}%) p_rot={res['p_rot']} "
        f"placebo={res['placebo_gain']} later={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
