"""Task T22 (deep_dz_10s): deep-anchor (depth_pred > 20 m) 10 s signed depth shift."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def get_base(a: dict) -> list[float] | None:
    """Return 11-feature iter07 causal baseline, or None if vsp_pre10 is missing."""
    if a["vsp_pre10"] is None:
        return None
    return [
        a["depth_pred"],
        a["vsp_pre5"],
        a["vsp_pre10"],
        a["depth_pred"] - a["depth_b1"],
        a["pitch_pred"],
        abs(a["pitch_pred"]),
        a["pre_turn_5s"],
        a["b_clicks_1s"],
        a["other_15s"],
        a["wearer_15s"],
        a["prior_ac"],
    ]


def get_placebo_base(a: dict) -> list[float]:
    """Return the 8 non-vspeed baseline features for the pre-cue placebo test."""
    return [
        a["depth_pred"],
        a["pitch_pred"],
        abs(a["pitch_pred"]),
        a["pre_turn_5s"],
        a["b_clicks_1s"],
        a["other_15s"],
        a["wearer_15s"],
        a["prior_ac"],
    ]


def run(root: Path) -> dict:
    """Load data, extract 10 s spaced deep anchors (>20 m), and evaluate T22."""
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.LATER_PRIMARY))
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    sensors = {t: core.load_sensor(root, t) for t in tags}

    kw = dict(spacing_s=core.D10, post_horizon_s=core.D10, pre_horizon_s=core.D11)
    dev_rows = [
        a for a in core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed, **kw)
        if a["depth_pred"] > 20.0
    ]
    later_rows = [
        a for a in core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed, **kw)
        if a["depth_pred"] > 20.0
    ]

    res = core.run_ridge_task(
        task_id="T22",
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=get_base,
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: a["dz_post10"],
        get_placebo_base=get_placebo_base,
        get_placebo_y=lambda a: a["dz_pre10"],
        expected_sign=0,
        min_gain=0.0,
        min_rel=0.01,
        min_dates_mixed=3,
        min_pos=20,
        min_neg=20,
        n_rot=50000,
        seed=202622,
    )
    res["name"] = "deep_dz_10s"
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T22 (deep_dz_10s).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument("--out", type=Path, default=SUITE_DIR / "results" / "t22.json", help="Output JSON path.")
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"{res['task_id']} ({res['name']}): {res['verdict']} | "
        f"n_dev={res['n_dev']} (c1={res['n_cue1']}) | "
        f"dev_gain={res['dev_gain']} ({res['dev_rel_pct']}%) | "
        f"p_rot={res['p_rot']} | placebo={res['placebo_gain']} | "
        f"later={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
