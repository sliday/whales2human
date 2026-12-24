"""Task T36 (next_voice_is_other): logistic Brier forecast of next coda speaker identity."""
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
        a["pre_turn_5s"],
        a["depth_pred"],
        a["vsp_pre5"],
        a["b_clicks_1s"],
        a["other_15s"],
        a["wearer_15s"],
        a["bout_60s"],
        a["prior_ac"],
    ]


def run(root: Path) -> dict:
    """Run Task T36 on primary development and held-out later tags."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = core.DEV_PRIMARY + core.LATER_PRIMARY
    sensors = {t: core.load_sensor(root, t) for t in tags}

    dev_rows = [
        a for a in core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed)
        if a["next_is_other"] is not None
    ]
    later_rows = [
        a for a in core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed)
        if a["next_is_other"] is not None
    ]

    res = core.run_logistic_task(
        task_id="T36",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=_get_base,
        get_extra=lambda a: float(a["cue"]),
        get_y=lambda a: a["next_is_other"],
        expected_sign=0,
        min_brier_gain=0.002,
        min_rel=0.01,
        n_rot=50000,
        seed=202636,
    )
    res["name"] = "next_voice_is_other"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T36 (next_voice_is_other).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t36.json",
        help="Output JSON path.",
    )
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']} ({res['name']}): {res['verdict']} | "
        f"n_dev={res['n_dev']} (y1={res['n_cue1']}) | "
        f"dev_gain={res.get('dev_gain')} ({res.get('dev_rel_pct')}%) | "
        f"p_rot={res.get('p_rot')} | later={res.get('later_gain')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
