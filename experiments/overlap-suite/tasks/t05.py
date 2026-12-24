"""Task T05 (a_fewer_clicks): overlapping A emits 1-2 clicks in [t_B1, t_pred] -> post_turn_5s."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core


def run_task(root: Path) -> dict:
    """Load S19A + sensor data and run T05 ridge evaluation."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = core.DEV_PRIMARY + core.LATER_PRIMARY
    sensors = {t: core.load_sensor(root, t) for t in tags}

    kw = dict(spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6)
    dev = core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed, **kw)
    later = core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed, **kw)

    return core.run_ridge_task(
        task_id="T05",
        dev_rows=dev,
        later_rows=later,
        get_base=lambda a: a["base10"],
        get_cue=lambda a: float(a["a_fewer_clk"]),
        get_y=lambda a: a["post_turn_5s"],
        get_placebo_base=lambda a: a["base10"][3:],
        get_placebo_y=lambda a: a["pre_turn_5s"],
        expected_sign=0,
        min_gain=0.005,
        min_rel=0.01,
        seed=202605,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T05 (a_fewer_clicks).")
    parser.add_argument("root", type=Path, help="Path to whales2human inputs directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t05.json",
        help="Output JSON file path.",
    )
    args = parser.parse_args(argv)

    res = run_task(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']}: {res['verdict']} | n_dev={res['n_dev']} (cue1={res['n_cue1']}) | "
        f"dev_gain={res['dev_gain']} ({res['dev_rel_pct']}%) | p_rot={res['p_rot']} | "
        f"placebo={res['placebo_gain']} | later={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
