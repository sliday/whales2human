"""Task T04 (a_more_clicks): overlapping A emits strictly more observed clicks than B."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core

TASK_ID = "T04"
TASK_NAME = "a_more_clicks"


def run(root: Path) -> dict:
    """Run T04 ridge LODO evaluation on primary dev and later deployments."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = core.DEV_PRIMARY + core.LATER_PRIMARY
    sensors = {tag: core.load_sensor(root, tag) for tag in tags}

    dev_anchors = core.extract_rich_anchors(
        core.DEV_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )
    later_anchors = core.extract_rich_anchors(
        core.LATER_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )

    res = core.run_ridge_task(
        TASK_ID,
        dev_anchors,
        later_anchors,
        get_base=lambda a: a["base10"],
        get_cue=lambda a: float(a["a_more_clk"]),
        get_y=lambda a: a["post_turn_5s"],
        get_placebo_base=lambda a: a["base10"][3:],
        get_placebo_y=lambda a: a["pre_turn_5s"],
        expected_sign=0,
        min_gain=0.005,
        min_rel=0.01,
        seed=202604,
    )
    res["task_name"] = TASK_NAME
    return res


def main(argv: list[str] | None = None) -> int:
    default_out = Path(__file__).resolve().parents[1] / "results" / "t04.json"
    parser = argparse.ArgumentParser(description=f"{TASK_ID} ({TASK_NAME})")
    parser.add_argument("data_root", type=Path, help="Path to verified inputs root")
    parser.add_argument("--out", type=Path, default=default_out, help="Output JSON path")
    args = parser.parse_args(argv)

    res = run(args.data_root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{TASK_ID} ({TASK_NAME}): verdict={res['verdict']} "
        f"n_dev={res['n_dev']} (cue1={res['n_cue1']}, cue0={res['n_cue0']}, mixed={res['mixed_dates']}) "
        f"dev_gain={res['dev_gain']} p_rot={res['p_rot']} "
        f"placebo_gain={res['placebo_gain']} later_gain={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
