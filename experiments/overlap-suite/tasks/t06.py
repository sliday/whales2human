"""Task T06 (a_113_prefix): EC1 1+1+3 opening prefix predicting post_turn_5s."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core


def run(root: Path) -> dict:
    """Load dev/later primary cohorts, extract anchors, and evaluate T06."""
    tags = core.DEV_PRIMARY + core.LATER_PRIMARY
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    sensors = {t: core.load_sensor(root, t) for t in tags}

    dev_rows = core.extract_rich_anchors(
        core.DEV_PRIMARY,
        rows,
        sensors,
        disputed,
        spacing_s=core.D5,
        post_horizon_s=core.D5,
        pre_horizon_s=core.D6,
    )
    later_rows = core.extract_rich_anchors(
        core.LATER_PRIMARY,
        rows,
        sensors,
        disputed,
        spacing_s=core.D5,
        post_horizon_s=core.D5,
        pre_horizon_s=core.D6,
    )

    return core.run_ridge_task(
        task_id="T06",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: a["base10"],
        get_cue=lambda a: float(a["a_113"]),
        get_y=lambda a: a["post_turn_5s"],
        get_placebo_base=lambda a: a["base10"][3:],
        get_placebo_y=lambda a: a["pre_turn_5s"],
        expected_sign=0,
        min_gain=0.005,
        min_rel=0.01,
        seed=202606,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T06 (a_113_prefix).")
    parser.add_argument("inputs_root", type=Path, help="Path to external data root directory")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "results" / "t06.json",
        help="Output JSON path",
    )
    args = parser.parse_args()

    res = run(args.inputs_root.resolve())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']}: {res['verdict']} | n_dev={res['n_dev']} (c1={res['n_cue1']}, c0={res['n_cue0']}) "
        f"| dev_gain={res['dev_gain']} | p_rot={res['p_rot']} "
        f"| placebo_gain={res['placebo_gain']} | later_gain={res['later_gain']}"
    )


if __name__ == "__main__":
    main()
