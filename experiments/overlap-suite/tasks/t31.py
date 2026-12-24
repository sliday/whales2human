"""Task T31 (next_b_latency): overlap_entry predicting log latency to wearer B's next coda."""
from __future__ import annotations

import argparse
import json
import math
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
    """Run Task T31 on primary development and held-out later tags."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    sensors = {t: core.load_sensor(root, t) for t in tags}

    kw = dict(spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6)
    dev_rows = [
        a for a in core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed, **kw)
        if a["next_b_lat"] is not None
    ]
    later_rows = [
        a for a in core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed, **kw)
        if a["next_b_lat"] is not None
    ]

    res = core.run_ridge_task(
        task_id="T31",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=_get_base,
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: math.log(0.1 + a["next_b_lat"]),
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        seed=202631,
    )
    res["name"] = "next_b_latency"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T31 (next_b_latency).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t31.json",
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
