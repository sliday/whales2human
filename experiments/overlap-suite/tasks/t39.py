"""Task T39 (rev_depth_vspeed): reverse-causality test of pre-cue depth and vertical speed predicting overlap."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def run(root: Path) -> dict:
    """Run Task T39 on primary development and held-out later tags."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    sensors = {t: core.load_sensor(root, t) for t in tags}

    dev_rows = core.extract_rich_anchors(
        core.DEV_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )
    later_rows = core.extract_rich_anchors(
        core.LATER_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )

    res = core.run_logistic_task(
        task_id="T39",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: [
            a["other_15s"],
            a["wearer_15s"],
            a["bout_60s"],
            a["prior_ac"],
            a["b_clicks_1s"],
        ],
        get_extra=lambda a: [a["depth_b1"], a["vsp_b1_5"]],
        get_y=lambda a: a["cue"],
        expected_sign=0,
        min_brier_gain=0.002,
        min_rel=0.01,
        n_rot=1000,
        seed=202639,
    )
    res["name"] = "rev_depth_vspeed"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T39 (rev_depth_vspeed).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t39.json",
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
        f"p_rot={res['p_rot']} | later={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
