"""Independent pure-Python (stdlib-only) checker for T-2445.

Built directly from experiments/adeon-company-straightness/plan.md without
importing score.py, numpy, or pandas. Verifies LF-SHA-256 digests, track counts,
station-day counts, and P1/P2 station-day means to < 1e-9.

Run from repo root:
  python3 -I experiments/adeon-company-straightness/check.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

EXPECTED_LF_SHA256 = {
    "season-windows.csv": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8",
    "heading-windows.csv": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
}


def check_sha_lf(path: Path, expected: str) -> None:
    got = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if got != expected:
        raise ValueError(f"SHA mismatch for {path.name}")


def load_pairs(path: Path, season: str) -> list[dict]:
    check_sha_lf(path, EXPECTED_LF_SHA256[path.name])
    rows = []
    whales_in_win: dict[tuple[str, int], set[str]] = defaultdict(set)
    with path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            sd = r["station_day"].strip()
            if sd.startswith("chb"):
                continue
            rec = r["recording"].strip()
            win = int(r["window"])
            wh = r["whale"].strip()
            whales_in_win[(rec, win)].add(wh)
            rows.append((sd, rec, wh, win, float(r["speed"]), float(r["error"])))

    by_trk: dict[tuple[str, str, str], list[tuple[int, float, float, int]]] = defaultdict(list)
    for sd, rec, wh, win, sp, er in rows:
        na = len(whales_in_win[(rec, win)])
        by_trk[(sd, rec, wh)].append((win, sp, er, na))

    pairs = []
    for (sd, rec, wh), seq in by_trk.items():
        seq.sort(key=lambda x: x[0])
        for i in range(1, len(seq)):
            w0, s0, e0, n0 = seq[i - 1]
            w1, s1, e1, n1 = seq[i]
            if w1 != w0 + 1:
                continue
            if n0 == 1 and n1 == 1:
                st = "solo"
            elif n0 >= 2 and n1 >= 2:
                st = "comp"
            else:
                continue
            dv_sq = (s1 - s0) ** 2 - (e1 * e1 + e0 * e0)
            rev = (1.0 if s1 * s0 < 0.0 else 0.0) if (abs(s0) > 2.0 * e0 and abs(s1) > 2.0 * e1) else None
            pairs.append({"season": season, "sd": sd, "rec": rec, "wh": wh, "st": st, "dv_sq": dv_sq, "rev": rev})
    return pairs


def summarize(pairs: list[dict], key: str) -> tuple[int, int, float]:
    by_trk: dict[tuple[str, str, str, str], tuple[list[float], list[float]]] = defaultdict(lambda: ([], []))
    for p in pairs:
        v = p[key]
        if v is None:
            continue
        solo, comp = by_trk[(p["season"], p["sd"], p["rec"], p["wh"])]
        (solo if p["st"] == "solo" else comp).append(v)

    by_day: dict[tuple[str, str], list[float]] = defaultdict(list)
    n_trk = 0
    for (season, sd, _, _), (solo, comp) in by_trk.items():
        if solo and comp:
            by_day[(season, sd)].append(sum(comp) / len(comp) - sum(solo) / len(solo))
            n_trk += 1
    dvals = [sum(v) / len(v) for v in by_day.values()]
    return n_trk, len(dvals), sum(dvals) / len(dvals)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", type=Path, default=Path("."))
    ap.add_argument("--compare-json", type=Path)
    args = ap.parse_args()

    adeon = args.repo_root / "experiments" / "adeon"
    pairs = load_pairs(adeon / "season-windows.csv", "2017-2018") + load_pairs(adeon / "heading-windows.csv", "2019-2020")

    n1, d1, m1 = summarize(pairs, "dv_sq")
    n2, d2, m2 = summarize(pairs, "rev")
    print(f"CHECKER P1_dv_sq: n={n1} ({d1}d), mean={m1:+.8f}")
    print(f"CHECKER P2_rev:   n={n2} ({d2}d), mean={m2:+.8f}")

    if args.compare_json:
        ref = json.loads(args.compare_json.read_text(encoding="utf-8"))["pooled"]
        assert n1 == ref["P1_dv_sq"]["n_tracks"] and d1 == ref["P1_dv_sq"]["n_days"]
        assert abs(m1 - ref["P1_dv_sq"]["mean"]) < 1e-9
        assert n2 == ref["P2_rev"]["n_tracks"] and d2 == ref["P2_rev"]["n_days"]
        assert abs(m2 - ref["P2_rev"]["mean"]) < 1e-9
        print("INDEPENDENT_CHECK PASS (exact agreement < 1e-9)")


if __name__ == "__main__":
    main()
