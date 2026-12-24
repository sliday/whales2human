"""Task T37 (next_b_type_switch): overlap_entry predicting coda type switch in next B coda."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def run(root: Path) -> dict:
    """Run Task T37 on primary development and held-out later tags."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    sensors = {t: core.load_sensor(root, t) for t in tags}

    kw = dict(spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6)
    dev_rows = [
        a for a in core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed, **kw)
        if a["next_b_type_switch"] is not None
    ]
    later_rows = [
        a for a in core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed, **kw)
        if a["next_b_type_switch"] is not None
    ]

    res = core.run_logistic_task(
        task_id="T37",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: [
            a["b_clicks_1s"],
            a["pre_turn_5s"],
            a["depth_pred"],
            a["other_15s"],
            a["wearer_15s"],
            a["bout_60s"],
            a["prior_ac"],
        ],
        get_extra=lambda a: float(a["cue"]),
        get_y=lambda a: a["next_b_type_switch"],
        expected_sign=0,
        min_brier_gain=0.002,
        min_rel=0.01,
        n_rot=1000,
        seed=202637,
    )
    res["name"] = "next_b_type_switch"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T37 (next_b_type_switch).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t37.json",
        help="Output JSON path.",
    )
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']} ({res['name']}): {res['verdict']} | "
        f"n_dev={res['n_dev']} (y1={res.get('n_cue1')}, y0={res.get('n_cue0')}, mixed={res.get('mixed_dates')}) | "
        f"dev_gain={res.get('dev_gain')} ({res.get('dev_rel_pct')}%) | "
        f"p_rot={res.get('p_rot')} | later={res.get('later_gain')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
