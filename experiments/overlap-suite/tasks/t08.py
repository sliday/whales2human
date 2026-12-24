"""Task T08 (a_larger_ipi): larger body-size proxy overlap predicting 5 s 3D turn."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core


def get_cue(a: dict) -> float | None:
    """Return 1.0 for larger-IPI overlap, 0.0 otherwise, None if cue==1 lacks IPI."""
    if a["cue"] == 1 and a["ipi_signed"] is None:
        return None
    return 1.0 if (a["cue"] == 1 and a["ipi_signed"] >= 0.15) else 0.0


def run(root: Path) -> dict:
    """Load data, extract primary dev/later anchors, and evaluate T08."""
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
        task_id="T08",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: a["base10"],
        get_cue=get_cue,
        get_y=lambda a: a["post_turn_5s"],
        get_placebo_base=lambda a: [
            a["depth_b1"], a["vsp_b1_5"], a["abs_pitch_b1"],
            a["b_clicks_1s"], a["other_15s"], a["wearer_15s"], a["prior_ac"],
        ],
        get_placebo_y=lambda a: a["pre_turn_5s"],
        expected_sign=0,
        min_gain=0.005,
        min_rel=0.01,
        seed=202608,
    )
    res["task_name"] = "a_larger_ipi"
    return res


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run overlap-suite task T08.")
    parser.add_argument("root", type=Path, help="Path to verified inputs root")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "results" / "t08.json",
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
