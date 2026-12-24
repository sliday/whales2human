"""Task T33 (next_b_click_shift): overlap_entry predicting click-count shift in next wearer coda."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def _get_base(a: dict) -> list[float]:
    return [
        a["b_clicks_1s"],
        a["pre_turn_5s"],
        a["depth_pred"],
        a["other_15s"],
        a["wearer_15s"],
        a["bout_60s"],
        a["prior_ac"],
    ]


def run(root: Path) -> dict:
    """Run Task T33 on primary development and held-out later tags."""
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

    res = core.run_ridge_task(
        task_id="T33",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=_get_base,
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: a["next_b_nc_diff"],
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        seed=202633,
    )
    res["name"] = "next_b_click_shift"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T33 (next_b_click_shift).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t33.json",
        help="Output JSON path.",
    )
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']} ({res['name']}): {res['verdict']} | "
        f"n_dev={res['n_dev']} (c1={res['n_cue1']}, c0={res['n_cue0']}, mixed={res['mixed_dates']}) | "
        f"dev_gain={res['dev_gain']} ({res['dev_rel_pct']}%) | "
        f"p_rot={res['p_rot']} | placebo={res['placebo_gain']} | "
        f"later={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
