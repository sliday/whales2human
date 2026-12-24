"""Task T18 (straightness_10s): overlap_entry predicting 10 s heading straightness."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def get_base(a: dict) -> list[float] | None:
    """Return 10-feature baseline vector for straight_10s, or None if pre-cue missing."""
    if a["straight_pre10"] is None:
        return None
    return [
        a["straight_pre10"],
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
    """Load data, extract primary dev/later anchors, and evaluate T18."""
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    sensors = {t: core.load_sensor(root, t) for t in tags}

    dev_rows = core.extract_rich_anchors(
        core.DEV_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D10, post_horizon_s=core.D10, pre_horizon_s=core.D11,
    )
    later_rows = core.extract_rich_anchors(
        core.LATER_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D10, post_horizon_s=core.D10, pre_horizon_s=core.D11,
    )

    res = core.run_ridge_task(
        task_id="T18",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=get_base,
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: a["straight_10s"],
        get_placebo_base=lambda a: [
            a["depth_b1"],
            a["vsp_b1_5"],
            a["abs_pitch_b1"],
            a["b_clicks_1s"],
            a["other_15s"],
            a["wearer_15s"],
            a["prior_ac"],
        ],
        get_placebo_y=lambda a: a["straight_pre10"],
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        n_rot=25000,
        seed=202618,
    )
    res["task_name"] = "straightness_10s"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T18 (straightness_10s).")
    parser.add_argument("root", type=Path, help="Path to verified inputs root")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t18.json",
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
