"""Task T21 (shallow_dz_10s): overlap_entry predicting 10 s signed depth shift at shallow depth."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def get_base(a: dict) -> list[float] | None:
    """Return baseline feature vector, or None if dz_pre10 is missing."""
    if a["dz_pre10"] is None:
        return None
    return [
        a["dz_pre10"],
        a["depth_pred"],
        a["vsp_pre5"],
        a["pitch_pred"],
        a["pre_turn_5s"],
        a["during_turn_1s"],
        a["b_clicks_1s"],
        a["other_15s"],
        a["wearer_15s"],
        a["prior_ac"],
    ]


def run(root: Path) -> dict:
    """Run Task T21 on primary development and held-out later tags."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    sensors = {t: core.load_sensor(root, t) for t in tags}

    dev_rows = [
        a for a in core.extract_rich_anchors(
            core.DEV_PRIMARY, rows, sensors, disputed,
            spacing_s=core.D10, post_horizon_s=core.D10, pre_horizon_s=core.D11,
        )
        if a["depth_pred"] is not None and a["depth_pred"] <= 20.0
    ]
    later_rows = [
        a for a in core.extract_rich_anchors(
            core.LATER_PRIMARY, rows, sensors, disputed,
            spacing_s=core.D10, post_horizon_s=core.D10, pre_horizon_s=core.D11,
        )
        if a["depth_pred"] is not None and a["depth_pred"] <= 20.0
    ]

    res = core.run_ridge_task(
        task_id="T21",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=get_base,
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: a["dz_post10"],
        get_placebo_base=lambda a: [
            a["depth_b1"],
            a["pitch_b1"],
            a["b_clicks_1s"],
            a["other_15s"],
            a["wearer_15s"],
            a["prior_ac"],
        ],
        get_placebo_y=lambda a: a["dz_pre10"],
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        min_dates_mixed=3,
        min_pos=20,
        min_neg=20,
        seed=202621,
    )
    res["name"] = "shallow_dz_10s"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T21 (shallow_dz_10s).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t21.json",
        help="Output JSON path.",
    )
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']} ({res['name']}): {res['verdict']} | "
        f"n_dev={res['n_dev']} (c1={res['n_cue1']}) | "
        f"dev_gain={res['dev_gain']} ({res['dev_rel_pct']}%) | "
        f"p_rot={res['p_rot']} | placebo={res['placebo_gain']} | "
        f"later={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
