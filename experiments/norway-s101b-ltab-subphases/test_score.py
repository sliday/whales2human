#!/usr/bin/env python3
"""Synthetic unit tests for norway-s101b-ltab-subphases/score.py."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402


def _make_pair_rows(
    ind: str,
    t: float,
    ramp_n: int,
    plat_n: int,
    term_n: int,
    pause: float,
    ibi_prev: float | None,
    depth: float,
    rmax: float = 50.0,
    repc: float = 2.0,
    odba: float = 2.0,
    vs: float = 0.2,
    pv: float = 0.03,
    hv: float = 0.05,
    filt: str = "TRUE",
) -> tuple[dict[str, str], list[dict[str, str]], float]:
    dur = (ramp_n + plat_n + term_n) * 0.5
    brow = {
        "ind": ind,
        "sfromtot": repr(t),
        "duration": repr(dur),
        "IBI": "NA" if ibi_prev is None else repr(ibi_prev),
        "pausedurl": repr(pause),
        "rMax": repr(rmax),
        "repChange": repr(repc),
        "odba_rms": repr(odba),
        "vspeed_mean": repr(vs),
        "pitch_var": repr(pv),
        "head_var": repr(hv),
        "depth_mean": repr(depth),
        "filtBool1": filt,
        "buzztype": "deep",
    }
    rates = [10.0] * ramp_n + [50.0] * plat_n + [15.0] * term_n
    lrows = []
    for i, r in enumerate(rates):
        lrows.append({
            "ind": ind,
            "sfromtot": repr(t + i * 0.5),
            "duration": "0.5",
            "clickrate": repr(r),
        })
    return brow, lrows, dur


class TestLtabSubphases(unittest.TestCase):
    def test_exact_subphase_partition(self) -> None:
        segs = [(i * 0.5, 0.5, r) for i, r in enumerate([10.0, 20.0, 50.0, 48.0, 50.0, 25.0, 10.0])]
        sp = score.split_subphases(segs, frac=0.70, anchor="p90")
        self.assertIsNotNone(sp)
        self.assertAlmostEqual(sp["ramp_s"], 1.0, places=12)
        self.assertAlmostEqual(sp["plat_s"], 1.5, places=12)
        self.assertAlmostEqual(sp["term_s"], 1.0, places=12)
        self.assertAlmostEqual(sp["seg_dur_sum"], 3.5, places=12)

    def test_q1_partial_compensation_and_fpe_identity(self) -> None:
        rng = np.random.default_rng(11)
        brows, lrows = [], []
        for g in range(12):
            ind = f"sw17_{100 + g:03d}a"
            t = 100.0
            prev_ibi = None
            for k in range(30):
                rn = int(rng.integers(2, 8))
                pn = int(rng.integers(4, 14))
                tn = int(rng.integers(2, 10))
                pause = 8.0 + 0.25 * (pn * 0.5) - 0.30 * (tn * 0.5)
                if k > 0:
                    prev_ibi = 30.0
                    t = float(brows[-1]["sfromtot"]) + float(brows[-1]["duration"]) + float(brows[-1]["pausedurl"]) + prev_ibi
                b, ls, _ = _make_pair_rows(
                    ind, t, rn, pn, tn, pause, prev_ibi,
                    depth=float(rng.uniform(200.0, 900.0)),
                    rmax=float(rng.uniform(25.0, 75.0)),
                    repc=float(rng.uniform(0.0, 6.0)),
                    odba=float(rng.uniform(1.0, 4.0)),
                    vs=float(rng.uniform(-1.0, 1.0)),
                    pv=float(rng.uniform(0.01, 0.15)),
                    hv=float(rng.uniform(0.01, 0.15)),
                )
                brows.append(b)
                lrows.extend(ls)
        pairs, _ = score.build_dataset(brows, lrows)
        q1p = score.fit_fe_ols(pairs, score.Q1_COLS, "pausedurl", "ind", "ind_eq", do_bootstrap=False, do_loio=False)
        q1f = score.fit_fe_ols(pairs, score.Q1_COLS, "from_plat_end", "ind", "ind_eq", do_bootstrap=False, do_loio=False)
        self.assertAlmostEqual(q1p["beta"]["term_s"], -0.30, places=10)
        self.assertAlmostEqual(q1p["beta"]["plat_s"], 0.25, places=10)
        self.assertAlmostEqual(q1f["beta"]["term_s"] - q1p["beta"]["term_s"], 1.0, places=12)

    def test_q2_extensive_vs_intensive_split(self) -> None:
        rng = np.random.default_rng(23)
        brows, lrows = [], []
        for g in range(12):
            ind = f"sw16_{120 + g:03d}a"
            t = 100.0
            prev_ibi = None
            for k in range(36):
                rn = int(rng.integers(2, 6))
                pn = int(rng.integers(2, 16))
                tn = int(rng.integers(2, 6))
                # High plat forces positive pause; positive pause duration is constant 5.0 s
                pause = 5.0 if pn >= 9 else 0.0
                if k > 0:
                    prev_ibi = 25.0
                    t = float(brows[-1]["sfromtot"]) + float(brows[-1]["duration"]) + float(brows[-1]["pausedurl"]) + prev_ibi
                b, ls, _ = _make_pair_rows(
                    ind, t, rn, pn, tn, pause, prev_ibi,
                    depth=float(rng.uniform(200.0, 900.0)),
                    rmax=float(rng.uniform(25.0, 75.0)),
                    repc=float(rng.uniform(0.0, 6.0)),
                    odba=float(rng.uniform(1.0, 4.0)),
                    vs=float(rng.uniform(-1.0, 1.0)),
                    pv=float(rng.uniform(0.01, 0.15)),
                    hv=float(rng.uniform(0.01, 0.15)),
                )
                brows.append(b)
                lrows.extend(ls)
        pairs, _ = score.build_dataset(brows, lrows)
        q2h = score.fit_fe_ols(pairs, score.Q2_COLS, "has_pause", "ind", "ind_eq")
        q2p = score.fit_fe_ols([p for p in pairs if p["log_pause_pos"] is not None], score.Q2_COLS, "log_pause_pos", "ind", "ind_eq")
        self.assertGreater(q2h["dep_ci95"]["log1p_plat"][0], 0.3)
        self.assertAlmostEqual(q2p["beta"]["log1p_plat"], 0.0, places=10)

    def test_q3_dive_state_artifact_detection(self) -> None:
        rng = np.random.default_rng(31)
        brows, lrows = [], []
        for g in range(12):
            ind = f"sw09_{140 + g:03d}a"
            t = 100.0
            prev_ibi = None
            for d in range(5):
                dive_pn = int(rng.integers(3, 18))
                for k in range(8):
                    pn = max(2, int(dive_pn + rng.integers(-1, 2)))
                    if brows:
                        prev_ibi = 900.0 if k == 0 else 25.0
                        t = float(brows[-1]["sfromtot"]) + float(brows[-1]["duration"]) + float(brows[-1]["pausedurl"]) + prev_ibi
                    b, ls, _ = _make_pair_rows(
                        ind, t, 3, pn, 3, 2.0, prev_ibi,
                        depth=float(rng.uniform(200.0, 900.0)),
                        rmax=float(rng.uniform(25.0, 75.0)),
                        repc=float(rng.uniform(0.0, 6.0)),
                        odba=float(rng.uniform(1.0, 4.0)),
                        vs=float(rng.uniform(-1.0, 1.0)),
                        pv=float(rng.uniform(0.01, 0.15)),
                        hv=float(rng.uniform(0.01, 0.15)),
                    )
                    brows.append(b)
                    lrows.extend(ls)
        pairs, _ = score.build_dataset(brows, lrows)
        q3r = score.prepare_q3_sample(pairs)
        ri = score.fit_fe_ols(q3r, score.Q3_DUR_COLS, "z_log_dur_n", "ind", "ind_eq")
        rd = score.fit_fe_ols(q3r, score.Q3_DUR_COLS, "z_log_dur_n", "dive_id", "ind_eq")
        self.assertGreater(ri["dep_ci95"]["z_log_dur_k"][0], 0.5)
        self.assertLess(rd["beta"]["z_log_dur_k"], 0.0)


if __name__ == "__main__":
    unittest.main()
