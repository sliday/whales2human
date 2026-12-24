"""Task T13 (arc_10s): test overlap_entry predicting 10 s cumulative 3D angular path length."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core


def run(root: Path) -> dict:
    """Load data, extract 10 s spaced anchors, and evaluate T13."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = core.DEV_PRIMARY + core.LATER_PRIMARY
    sensors = {t: core.load_sensor(root, t) for t in tags}

    kw = dict(spacing_s=core.D10, post_horizon_s=core.D10, pre_horizon_s=core.D11)
    dev_rows = core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed, **kw)
    later_rows = core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed, **kw)

    res = core.run_ridge_task(
        task_id="T13",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: None if a["arc_pre10"] is None else [
            math.log1p(a["arc_pre10"]),
            a["pre_turn_5s"],
            a["during_turn_1s"],
            a["depth_pred"],
            a["vsp_pre5"],
            abs(a["pitch_pred"]),
            a["b_clicks_1s"],
            a["other_15s"],
            a["wearer_15s"],
            a["prior_ac"],
        ],
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: math.log1p(a["arc_post10"]) if a["arc_post10"] is not None else None,
        get_placebo_base=lambda a: [
            a["depth_b1"],
            a["vsp_b1_5"],
            a["abs_pitch_b1"],
            a["b_clicks_1s"],
            a["other_15s"],
            a["wearer_15s"],
            a["prior_ac"],
        ],
        get_placebo_y=lambda a: math.log1p(a["arc_pre10"]) if a["arc_pre10"] is not None else None,
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        seed=202613,
    )
    res["name"] = "arc_10s"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T13 (arc_10s).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t13.json",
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
