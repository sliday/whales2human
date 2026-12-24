"""Task T38 (rev_opening_tempo): reverse-causality opening tempo predicting late overlap entry."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def _filter_t38(rows: list[dict]) -> list[dict]:
    """Filter anchors with no early entry (<=0.5 s) and positive opening mean ICI."""
    return [
        a for a in rows
        if a["early_entry_05"] == 0
        and a["b_mean_ici_05"] is not None
        and a["b_mean_ici_05"] > 0
    ]


def run(root: Path) -> dict:
    """Run Task T38 on primary development and held-out later tags."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    sensors = {t: core.load_sensor(root, t) for t in tags}

    dev_rows = _filter_t38(
        core.extract_rich_anchors(
            core.DEV_PRIMARY, rows, sensors, disputed,
            spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
        )
    )
    later_rows = _filter_t38(
        core.extract_rich_anchors(
            core.LATER_PRIMARY, rows, sensors, disputed,
            spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6,
        )
    )

    res = core.run_logistic_task(
        task_id="T38",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: [
            a["depth_b1"],
            a["vsp_b1_5"],
            a["abs_pitch_b1"],
            a["other_15s"],
            a["wearer_15s"],
            a["bout_60s"],
            a["prior_ac"],
        ],
        get_extra=lambda a: math.log(a["b_mean_ici_05"]),
        get_y=lambda a: a["late_entry_05"],
        expected_sign=0,
        min_brier_gain=0.002,
        min_rel=0.01,
        min_dates_mixed=3,
        min_pos=20,
        min_neg=20,
        n_rot=1000,
        seed=202638,
    )
    res["name"] = "rev_opening_tempo"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T38 (rev_opening_tempo).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t38.json",
        help="Output JSON path.",
    )
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']} ({res['name']}): {res['verdict']} | "
        f"n_dev={res['n_dev']} (y1={res['n_cue1']}, y0={res['n_cue0']}, mixed={res.get('mixed_dates')}) | "
        f"dev_gain={res.get('dev_gain')} ({res.get('dev_rel_pct')}%) | "
        f"p_rot={res['p_rot']} | later={res.get('later_gain')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
