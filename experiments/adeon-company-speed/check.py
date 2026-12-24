"""Independent pure-Python (stdlib-only) checker for T-2443.

Built directly from experiments/adeon-company-speed/plan.md without importing
score.py, numpy, or pandas. Verifies LF-normalized SHA-256 digests, track counts,
station-day counts, and P1/P2/D1 station-day means to < 1e-9.

Run from repo root:
  python3 -I experiments/adeon-company-speed/check.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

EXPECTED_LF_SHA256 = {
    "season-windows.csv": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8",
    "heading-windows.csv": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
}


def check_sha_lf(path: Path, expected: str) -> None:
    got = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if got != expected:
        raise ValueError(f"SHA mismatch for {path.name}: {got} vs {expected}")


def load_rows(path: Path, season: str) -> list[dict]:
    check_sha_lf(path, EXPECTED_LF_SHA256[path.name])
    rows = []
    whales_in_win: dict[tuple[str, str], set[str]] = defaultdict(set)
    with path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            sd = r["station_day"].strip()
            if sd.startswith("chb"):
                continue
            spd = float(r["speed"])
            err = float(r["error"])
            rec = r["recording"].strip()
            win = r["window"].strip()
            wh = r["whale"].strip()
            whales_in_win[(rec, win)].add(wh)
            rows.append({
                "season": season,
                "sd": sd,
                "rec": rec,
                "win": win,
                "wh": wh,
                "abs_speed": abs(spd),
                "v_sq": spd * spd - err * err,
                "err": err,
            })
    for r in rows:
        r["n_active"] = len(whales_in_win[(r["rec"], r["win"])])
    return rows


def summarize(rows: list[dict], key: str, max_err: float | None = None) -> tuple[int, int, float]:
    by_trk: dict[tuple[str, str, str, str], tuple[list[float], list[float]]] = defaultdict(lambda: ([], []))
    for r in rows:
        if max_err is not None and r["err"] > max_err:
            continue
        solo, comp = by_trk[(r["season"], r["sd"], r["rec"], r["wh"])]
        if r["n_active"] == 1:
            solo.append(r[key])
        else:
            comp.append(r[key])

    by_day: dict[tuple[str, str], list[float]] = defaultdict(list)
    n_tracks = 0
    for (season, sd, _, _), (solo, comp) in by_trk.items():
        if solo and comp:
            by_day[(season, sd)].append(sum(comp) / len(comp) - sum(solo) / len(solo))
            n_tracks += 1

    day_means = [sum(v) / len(v) for v in by_day.values()]
    return n_tracks, len(day_means), sum(day_means) / len(day_means)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", type=Path, default=Path("."))
    ap.add_argument("--compare-json", type=Path)
    args = ap.parse_args()

    adeon = args.repo_root / "experiments" / "adeon"
    rows = load_rows(adeon / "season-windows.csv", "2017-2018") + load_rows(adeon / "heading-windows.csv", "2019-2020")

    n1, d1, m1 = summarize(rows, "v_sq")
    n2, d2, m2 = summarize(rows, "abs_speed", max_err=0.15)
    ne, de, me = summarize(rows, "err")
    print(f"CHECKER P1_v_sq: n={n1} ({d1}d), mean={m1:+.8f}")
    print(f"CHECKER P2_abs_speed_low_err: n={n2} ({d2}d), mean={m2:+.8f}")
    print(f"CHECKER D1_error: n={ne} ({de}d), mean={me:+.8f}")

    if args.compare_json:
        ref = json.loads(args.compare_json.read_text(encoding="utf-8"))["pooled"]
        assert n1 == ref["P1_v_sq"]["n_tracks"] and d1 == ref["P1_v_sq"]["n_days"]
        assert abs(m1 - ref["P1_v_sq"]["mean"]) < 1e-9
        assert n2 == ref["P2_abs_speed_low_err"]["n_tracks"] and d2 == ref["P2_abs_speed_low_err"]["n_days"]
        assert abs(m2 - ref["P2_abs_speed_low_err"]["mean"]) < 1e-9
        assert abs(me - ref["D1_error"]["mean"]) < 1e-9
        print("INDEPENDENT_CHECK PASS (exact agreement < 1e-9)")


if __name__ == "__main__":
    main()
