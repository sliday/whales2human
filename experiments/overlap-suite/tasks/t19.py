"""Task T19 (odba_burst_ratio): overlap_entry predicting 5 s locomotor burst ratio."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core


def get_base(a: dict) -> list[float] | None:
    """Return 10-feature pre-cue baseline, or None if odba_pre5 is unavailable."""
    if a["odba_pre5"] is None:
        return None
    return [
        math.log(0.01 + a["odba_pre5"]),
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


def get_y(a: dict) -> float | None:
    """Return log-transformed 5 s locomotor burst ratio, or None if missing."""
    return math.log(0.1 + a["odba_post_burst"]) if a["odba_post_burst"] is not None else None


def get_placebo_y(a: dict) -> float | None:
    """Return pre-cue log ODBA placebo outcome."""
    return math.log(0.01 + a["odba_pre5"]) if a["odba_pre5"] is not None else None


def run(root: Path) -> dict:
    """Load data, extract primary dev/later anchors, and evaluate T19."""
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
        task_id="T19",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=get_base,
        get_cue=lambda a: float(a["cue"]),
        get_y=get_y,
        get_placebo_base=lambda a: [
            a["depth_b1"], a["vsp_b1_5"], a["abs_pitch_b1"],
            a["b_clicks_1s"], a["other_15s"], a["wearer_15s"], a["prior_ac"],
        ],
        get_placebo_y=get_placebo_y,
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        seed=202619,
    )
    res["task_name"] = "odba_burst_ratio"
    return res


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run overlap-suite task T19 (odba_burst_ratio).")
    parser.add_argument("root", type=Path, help="Path to verified inputs root")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "results" / "t19.json",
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


if __name__ == "__main__":
    main()
