"""Task T27 (gliding_turn_5s): overlap_entry predicting 5 s 3D turn in gliding wearers."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core


def _filter_gliding(anchors: list[dict]) -> list[dict]:
    return [a for a in anchors if a["odba_pre5"] is not None and a["odba_pre5"] <= 0.08]


def run(root: Path) -> dict:
    """Load data, filter gliding 5 s anchors on dev/later, and evaluate T27."""
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    sensors = {t: core.load_sensor(root, t) for t in tags}

    kw = dict(spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6)
    dev_rows = _filter_gliding(core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed, **kw))
    later_rows = _filter_gliding(core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed, **kw))

    res = core.run_ridge_task(
        task_id="T27",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: a["base10"],
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: a["post_turn_5s"],
        get_placebo_base=lambda a: [
            a["depth_b1"],
            a["vsp_b1_5"],
            a["abs_pitch_b1"],
            a["b_clicks_1s"],
            a["other_15s"],
            a["wearer_15s"],
            a["prior_ac"],
        ],
        get_placebo_y=lambda a: a["pre_turn_5s"],
        expected_sign=0,
        min_gain=0.005,
        min_rel=0.01,
        min_dates_mixed=3,
        min_pos=20,
        min_neg=20,
        seed=202627,
    )
    res["name"] = "gliding_turn_5s"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T27 (gliding_turn_5s).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t27.json",
        help="Output JSON path.",
    )
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']} ({res['name']}): {res['verdict']} | "
        f"n_dev={res['n_dev']} (c1={res['n_cue1']}, c0={res['n_cue0']}, mixed={res['mixed_dates']}) | "
        f"dev_gain={res['dev_gain']} ({res['dev_rel_pct']}%) | p_rot={res['p_rot']} | "
        f"placebo={res['placebo_gain']} | later={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
