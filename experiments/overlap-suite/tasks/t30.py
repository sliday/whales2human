"""Task T30 (turn_15s_adversarial): adversarial audit of Iter 02's 15 s negative-slope hint."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SUITE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SUITE_DIR))
import core  # noqa: E402


def _get_base(a: dict) -> list[float] | None:
    if a["pre_turn_15s"] is None:
        return None
    return [a["pre_turn_15s"]] + a["base10"]


def _eval(task_id: str, dev_rows: list[dict], later_rows: list[dict]) -> dict:
    return core.run_ridge_task(
        task_id=task_id,
        dev_rows=dev_rows,
        later_rows=later_rows,
        get_base=_get_base,
        get_cue=lambda a: float(a["cue"]),
        get_y=lambda a: a["post_turn_15s"],
        get_placebo_base=lambda a: [
            a["depth_b1"], a["vsp_b1_5"], a["abs_pitch_b1"],
            a["b_clicks_1s"], a["other_15s"], a["wearer_15s"], a["prior_ac"],
        ],
        get_placebo_y=lambda a: a["pre_turn_15s"],
        expected_sign=-1,
        min_gain=0.005,
        min_rel=0.01,
        seed=202630,
    )


def run(root: Path) -> dict:
    """Run Task T30 primary DEV_ALT check and four DEV_PRIMARY / later-tag audits."""
    rows = core.load_s19a(root)
    disputed = core.find_disputed(rows)
    tags = list(dict.fromkeys(core.DEV_PRIMARY + core.DEV_ALT + core.LATER_PRIMARY + core.LATER_ALT))
    sensors = {t: core.load_sensor(root, t) for t in tags}
    kw = dict(spacing_s=core.D15, post_horizon_s=core.D15, pre_horizon_s=core.D16)

    dev_primary = core.extract_rich_anchors(core.DEV_PRIMARY, rows, sensors, disputed, **kw)
    dev_alt = core.extract_rich_anchors(core.DEV_ALT, rows, sensors, disputed, **kw)
    later_primary = core.extract_rich_anchors(core.LATER_PRIMARY, rows, sensors, disputed, **kw)
    later_alt = core.extract_rich_anchors(core.LATER_ALT, rows, sensors, disputed, **kw)

    res = _eval("T30", dev_alt, later_primary)
    res["name"] = "turn_15s_adversarial"
    ipi_dev = [a for a in dev_primary if a["cue"] == 0 or (a["ipi_signed"] is not None and abs(a["ipi_signed"]) >= 0.15)]
    clean_dev = [a for a in dev_primary if a["prior_ac"] == 0.0]
    later_no115b = [a for a in later_primary if a["tag"] != "sw115b"]
    res["audits"] = {
        "ipi_distinct_dev_primary": _eval("T30_ipi_distinct", ipi_dev, later_primary),
        "clean_entry_dev_primary": _eval("T30_clean_entry", clean_dev, later_primary),
        "later_primary_excl_sw115b": _eval("T30_later_no_sw115b", dev_primary, later_no115b),
        "later_alt": _eval("T30_later_alt", dev_primary, later_alt),
    }
    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run overlap-suite Task T30 (turn_15s_adversarial).")
    parser.add_argument("root", type=Path, help="Inputs root directory.")
    parser.add_argument("--out", type=Path, default=SUITE_DIR / "results" / "t30.json", help="Output JSON path.")
    args = parser.parse_args(argv)

    res = run(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(
        f"{res['task_id']} ({res['name']}): {res['verdict']} | n_dev={res['n_dev']} (c1={res['n_cue1']}) | "
        f"dev_gain={res['dev_gain']} ({res['dev_rel_pct']}%) | p_rot={res['p_rot']} | "
        f"placebo={res['placebo_gain']} | later={res['later_gain']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
