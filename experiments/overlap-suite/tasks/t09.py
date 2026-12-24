"""Overlap-suite Task T09 (a_smaller_ipi): smaller body-size proxy overlap."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core


def get_cue(a: dict) -> float | None:
    """Return 1.0 if cue==1 and ipi_signed <= -0.15 ms, None if cue==1 lacks IPI, else 0.0."""
    if a["cue"] == 1 and a["ipi_signed"] is None:
        return None
    if a["cue"] == 1 and a["ipi_signed"] <= -0.15:
        return 1.0
    return 0.0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T09 (a_smaller_ipi).")
    parser.add_argument("data_root", type=Path, help="Path to read-only inputs root.")
    parser.add_argument("--out", type=Path, default=SUITE_DIR / "results" / "t09.json",
                        help="Output JSON path.")
    args = parser.parse_args(argv)

    rows = core.load_s19a(args.data_root)
    disputed = core.find_disputed(rows)
    tags = core.DEV_PRIMARY + core.LATER_PRIMARY
    sensors = {t: core.load_sensor(args.data_root, t) for t in tags}

    dev_rows = core.extract_rich_anchors(
        core.DEV_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )
    later_rows = core.extract_rich_anchors(
        core.LATER_PRIMARY, rows, sensors, disputed,
        spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
    )

    res = core.run_ridge_task(
        task_id="T09",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: a["base10"],
        get_cue=get_cue,
        get_y=lambda a: a["post_turn_5s"],
        get_placebo_base=lambda a: a["base10"][3:],
        get_placebo_y=lambda a: a["pre_turn_5s"],
        expected_sign=0,
        min_gain=0.005,
        min_rel=0.01,
        seed=202609,
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(
        f"{res['task_id']} ({res['verdict']}): n_dev={res['n_dev']} "
        f"(c1={res['n_cue1']}, c0={res['n_cue0']}, mixed={res['mixed_dates']}), "
        f"dev_gain={res['dev_gain']}, p_rot={res['p_rot']}, "
        f"placebo_gain={res['placebo_gain']}, later_gain={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
