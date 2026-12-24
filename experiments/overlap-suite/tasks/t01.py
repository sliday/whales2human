"""Task T01 (b_enters_a): test prior_ac predicting 5 s post-cue 3D turn."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def run(root: Path) -> dict:
    """Run Task T01 on primary development and held-out later tags."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = core.DEV_PRIMARY + core.LATER_PRIMARY
    sensors = {t: core.load_sensor(root, t) for t in tags}

    dev_rows = core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed)
    later_rows = core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed)

    res = core.run_ridge_task(
        task_id="T01",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: a["base10"][:-1],
        get_cue=lambda a: float(a["prior_ac"]),
        get_y=lambda a: a["post_turn_5s"],
        get_placebo_base=lambda a: [
            a["depth_b1"],
            a["vsp_b1_5"],
            a["abs_pitch_b1"],
            a["b_clicks_1s"],
            a["other_15s"],
            a["wearer_15s"],
        ],
        get_placebo_y=lambda a: a["pre_turn_5s"],
        expected_sign=0,
        min_gain=0.005,
        min_rel=0.01,
        seed=202601,
    )
    res["name"] = "b_enters_a"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T01 (b_enters_a).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t01.json",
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
