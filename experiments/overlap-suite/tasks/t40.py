"""Task T40 (rev_roll_odba): reverse-causality test of pre-cue roll change and ODBA predicting overlap_entry."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def run(root: Path) -> dict:
    """Run Task T40 on standard 5 s anchors where roll_pre5 and odba_pre5 are available."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    sensors = {t: core.load_sensor(root, t) for t in tags}

    kw = dict(spacing_s=core.D5, post_horizon_s=core.D5, pre_horizon_s=core.D6)
    dev_all = core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed, **kw)
    later_all = core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed, **kw)

    dev_rows = [
        a for a in dev_all
        if a["roll_pre5"] is not None and a["odba_pre5"] is not None
    ]
    later_rows = [
        a for a in later_all
        if a["roll_pre5"] is not None and a["odba_pre5"] is not None
    ]

    res = core.run_logistic_task(
        task_id="T40",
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
            a["b_clicks_1s"],
        ],
        get_extra=lambda a: [
            math.log1p(a["roll_pre5"]),
            math.log(0.01 + a["odba_pre5"]),
        ],
        get_y=lambda a: a["cue"],
        expected_sign=0,
        min_brier_gain=0.002,
        min_rel=0.01,
        n_rot=1000,
        seed=202640,
    )
    res["name"] = "rev_roll_odba"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T40 (rev_roll_odba).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t40.json",
        help="Output JSON path.",
    )
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']} ({res['name']}): {res['verdict']} | "
        f"n_dev={res['n_dev']} (c1={res['n_cue1']}, c0={res['n_cue0']}, mixed={res['mixed_dates']}) | "
        f"dev_gain={res['dev_gain']} ({res['dev_rel_pct']}%) | "
        f"p_rot={res['p_rot']} | later={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
