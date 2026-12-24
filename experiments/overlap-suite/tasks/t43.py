"""Task T43 (pair_yaw_conv_5s): synchronized two-tag 5 s horizontal heading convergence."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def _eval_pair_yaw_conv_5s(
    task_id: str,
    dev_rows: list[dict],
    later_rows: list[dict],
    n_rot: int = 25000,
) -> dict:
    """Evaluate overlap cue -> 5 s paired yaw convergence with pre-cue placebo."""
    return core.run_ridge_task(
        task_id=task_id,
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=lambda a: a["base_pair"],
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: a["d_yaw_post5"],
        get_placebo_base=lambda a: [
            a["base_pair"][0],
            a["base_pair"][3],
            a["base_pair"][5],
            a["base_pair"][6],
            a["base_pair"][7],
            a["base_pair"][8],
            a["base_pair"][9],
        ],
        get_placebo_y=lambda a: a["d_yaw_pre5"],
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        min_dates_mixed=3,
        min_pos=20,
        min_neg=20,
        n_rot=n_rot,
        seed=202643,
    )


def run(root: Path) -> dict:
    """Run Task T43 across all 5 paired dates (yaw_ok) plus 3-dev -> 2-later transfer."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = sorted({t for _, tx, ty in core.SYNC_PAIRS for t in (tx, ty)})
    sensors = {t: core.load_sensor(root, t) for t in tags}

    all_pairs = [
        a for a in core.extract_paired_anchors(
            rows, sensors, disputed, spacing_s=core.D5, post_horizon_s=core.D5
        )
        if a["yaw_ok"] is True
    ]
    res = _eval_pair_yaw_conv_5s("T43", all_pairs, [])
    res["name"] = "pair_yaw_conv_5s"

    dev3 = [a for a in all_pairs if a["date"].startswith(("2014-", "2015-03-"))]
    later2 = [a for a in all_pairs if a["date"].startswith(("2015-04-", "2016-"))]
    split_res = _eval_pair_yaw_conv_5s("T43_split_3_2", dev3, later2, n_rot=0)
    res["split_3_2_later_gain"] = split_res["later_gain"]
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T43 (pair_yaw_conv_5s).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t43.json",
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
        f"p_rot={res['p_rot']} | placebo={res['placebo_gain']} | "
        f"split_3_2_later_gain={res['split_3_2_later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
