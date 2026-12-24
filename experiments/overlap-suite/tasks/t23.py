"""Task T23 (depth_x_overlap_interaction): cue * depth_pred on 10 s depth shift."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def get_base(a: dict) -> list[float] | None:
    """Return baseline features including main-effect cue, or None if dz_pre10 is missing."""
    if a["dz_pre10"] is None:
        return None
    return [
        a["dz_pre10"],
        a["depth_pred"],
        a["vsp_pre5"],
        a["pitch_pred"],
        a["pre_turn_5s"],
        a["during_turn_1s"],
        a["b_clicks_1s"],
        a["other_15s"],
        a["wearer_15s"],
        a["prior_ac"],
        float(a["cue"]),
    ]


def get_cue(a: dict) -> float:
    """Return overlap_entry * depth_pred interaction term."""
    return float(a["cue"]) * a["depth_pred"]


def get_placebo_base(a: dict) -> list[float]:
    """Return pre-cue placebo baseline features including main-effect cue."""
    return [
        a["depth_b1"],
        a["pitch_b1"],
        a["b_clicks_1s"],
        a["other_15s"],
        a["wearer_15s"],
        a["prior_ac"],
        float(a["cue"]),
    ]


def run(root: Path) -> dict:
    """Run Task T23 on DEV_PRIMARY, LATER_PRIMARY, and DEV_ALT."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY + core.DEV_ALT))
    sensors = {t: core.load_sensor(root, t) for t in tags}

    kw = dict(spacing_s=core.D10, post_horizon_s=core.D10, pre_horizon_s=core.D11)
    dev_rows = core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed, **kw)
    later_rows = core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed, **kw)
    alt_rows = core.extract_rich_anchors(core.DEV_ALT, rows, sensors, disputed, **kw)

    task_kw = dict(
        get_base=get_base,
        get_cue=get_cue,
        get_y=lambda a: a["dz_post10"],
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        seed=202623,
    )
    res = core.run_ridge_task(
        task_id="T23",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_placebo_base=get_placebo_base,
        get_placebo_y=lambda a: a["dz_pre10"],
        **task_kw,
    )
    alt_res = core.run_ridge_task(
        task_id="T23_ALT",
        dev_rows=alt_rows,
        later_rows=[],
        **task_kw,
    )
    res["name"] = "depth_x_overlap_interaction"
    res["alt_gain"] = alt_res["dev_gain"]
    res["alt_beta"] = alt_res["full_beta"]
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T23 (depth_x_overlap_interaction).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument(
        "--out",
        type=Path,
        default=SUITE_DIR / "results" / "t23.json",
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
        f"later={res['later_gain']} | alt_gain={res['alt_gain']} (beta={res['alt_beta']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
