# T-2445 · Does a hunting sperm whale swim straighter when another whale clicks beside it?

**Inconclusive (no evidence of straighter swimming in company; original tables carry a known double-projection speed fault, and on the corrected `#2272` tables neither `dv_sq` nor reversals reach significance).** Across **98 within-whale tracks on 31 station-days** in the faulty double-projected ADEON window tables (`2017–2018` in **60 s** windows and `2019–2020` in **30 s** windows; see [rank-spacing.md](rank-spacing.md), "The distances were wrong"), hunting sperm whales did not reverse direction less often when another whale clicked beside them (`P2_rev = +0.0609`, 95% CI **−0.1159 to +0.2380**, two-sided *p* = .519; on `error <= 0.15` m/s pairs: **−0.0112**, *p* = .915). Under the frozen verdict criteria, "Not supported (bounded null)" requires the pooled 95% CI on P2 to lie within `±0.15`; because the upper bound reaches `+0.2380`, an increase in reversals of 15 percentage points or more is not excluded (though a decrease of 15+ points is excluded), making the frozen verdict **inconclusive**. On unfiltered `P1_dv_sq` in the faulty tables (mixing 60 s and 30 s steps), company pairs were higher by `+1.1016` m²/s² (95% CI +0.2974 to +1.9347, *p* = .0129), which caused `score.py` line 197—checking only the *sign* of `P1_low_err` (`+0.0657 > 0`), not its magnitude or significance—to print `SUPPORTED_EXPLORATORY`, even though `error <= 0.15` m/s (`44` tracks / `25` days) dropped `P1_dv_sq` to `+0.0657` m²/s² (*p* = .798). **Dated note (2026-12-24, corrected `#2272` tables):** On the corrected tables without the double-projection fault, `P1_dv_sq` is `+0.956` (`+0.06` to `+1.93`, *p* = .056, `99` tracks on `32` station-days, no longer passing `.025`), low-error `P1_dv_sq` flips sign to `−0.017` (*p* = .96, so `score.py` would no longer give `SUPPORTED_EXPLORATORY`), and reversals are `+0.050` (`−0.121` to `+0.222`, *p* = .59). The verdict remains **inconclusive**.

2026-12-24 · inconclusive (exploratory reuse on ADEON) · @kviz781 with Antigravity (Gemini) · [#2445](https://github.com/DenisSergeevitch/whales2human/pull/2445) · [frozen plan](../../experiments/adeon-company-straightness/plan.md) committed before scoring in [`23e2c26e9`](https://github.com/kviz781/whales2human/commit/23e2c26e914562e3eb71d94080f3bce3e12e43e0) (with dated deviation note on 60 s vs 30 s windows) · [scorer](../../experiments/adeon-company-straightness/score.py) · [independent stdlib checker](../../experiments/adeon-company-straightness/check.py) · [replay](../../experiments/README.md#t-2445--hunting-whale-course-straightness-alone-vs-in-company).

## Primary result (within-track, equal station-day weight; faulty double-projected tables)

Both committed ADEON tables on this branch (`experiments/adeon/season-windows.csv`, **60 s** windows, and `experiments/adeon/heading-windows.csv`, **30 s** windows; excluding `chb*` a priori) were LF-SHA-256 verified before scoring. **Known table fault:** in both tables the horizontal range was projected a second time, making some whales come out too slow (see [rank-spacing.md](rank-spacing.md), "The distances were wrong"; corrected tables are in [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272)). Because `2017–2018` uses 60 s windows (`experiments/adeon/season.py` lines 6 and 14) while `2019–2020` uses 30 s windows, the pooled P1 and P2 estimates also mix two time scales (a deviation from the plan's "30-second" wording).

| Metric (company-company minus solo-solo, faulty tables) | Pooled (60 s + 30 s) | 2017–2018 (60 s) | 2019–2020 (30 s) |
| --- | --- | --- | --- |
| **P1 · `dv_sq` (all errors, m²/s²)** | +1.1016 (+0.2974 to +1.9347, *p* = .0129, 98 trk / 31 d) | +1.5656 (*p* = .078, 27 trk / 12 d) | +0.8085 (*p* = .110, 71 trk / 19 d) |
| **P1 · `dv_sq`, `error <= 0.15` m/s (guard)** | **+0.0657** (−0.4082 to +0.5379, ***p* = .798**, 44 trk / 25 d) | +0.0931 (*p* = .790, 15 trk / 9 d) | +0.0502 (*p* = .883, 29 trk / 16 d) |
| **P2 · Well-resolved reversals `rev`** | **+0.0609** (−0.1159 to +0.2380, ***p* = .519**, 74 trk / 28 d) | +0.2104 (*p* = .315, 16 trk / 9 d) | −0.0099 (*p* = .927, 58 trk / 19 d) |
| **P2 · Reversals, `error <= 0.15` m/s (guard)** | **−0.0112** (−0.2003 to +0.1923, ***p* = .915**, 36 trk / 23 d) | +0.0458 (*p* = .877, 11 trk / 7 d) | −0.0361 (*p* = .745, 25 trk / 16 d) |
| P1 · Bearing separation `>= 15°` | +1.0760 (*p* = .072, 65 trk / 23 d) | +1.8032 (*p* = .685) | +0.8740 (*p* = .073) |
| P2 · Bearing separation `>= 15°` | +0.0422 (*p* = .626, 51 trk / 21 d) | +0.2407 (*p* = .507) | +0.0091 (*p* = .922) |
| **Planned busiest-station-day guard** (drop `ble20180910`, `ble20200608`) | P1 `+1.2448` (*p* = .0067); P2 `+0.0712` (*p* = .4821) | — | — |

In the busiest-station-day guard, two 2019–2020 station-days tie at 10 tracks; `score.py` drops `ble20200608` (alongside `ble20180910` in 2017–2018).

## Dated note (2026-12-24): corrected `#2272` tables

Running the unchanged plan on the corrected ADEON window tables from [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272) (fixing the double horizontal-range projection documented in [rank-spacing.md](rank-spacing.md)):

- **`P1_dv_sq` (all errors):** `+0.956` m²/s² (95% CI `+0.06` to `+1.93`), ***p* = .056**, `99` tracks on `32` station-days — no longer passes the planned `.025` threshold.
- **`P1_dv_sq` (`error <= 0.15` m/s):** **`−0.017`** m²/s², ***p* = .96** — the sign flips negative, so `score.py`'s sign rule would no longer produce `SUPPORTED_EXPLORATORY`.
- **`P2_rev` (well-resolved reversals):** **`+0.050`** (95% CI `−0.121` to `+0.222`), ***p* = .59** — verdict remains **inconclusive** under the frozen `±0.15` bound.

## Post hoc error checks: rise is not robust to the error cut, cause unknown

In `score.py` line 197, `low_ok = (rall[low_k]["mean"] * pa["mean"]) > 0` checks only the *sign* of `P1_low_err` (`+0.0657 > 0`), so the script prints `VERDICT: SUPPORTED_EXPLORATORY` even though `P1_low_err` is indistinguishable from zero (*p* = .798). Post hoc within-track checks show that an error-stratum composition imbalance does **not** explain the unfiltered `+1.1016` m²/s² rise:
- **Within-track high-error pair share (`error > 0.15` m/s, same 98 tracks / 31 days):** company minus solo is **−0.0382** (95% CI −0.1772 to +0.0857, *p* = .581), slightly *lower* in company, which predicts roughly −0.10 rather than +1.10.
- **Within-track high-error-only `dv_sq` (`48` tracks / `17` days):** company minus solo is **+1.2944** m²/s² (95% CI −0.2382 to +3.0225, *p* = .161).
- **Low-error-only `dv_sq` (`44` tracks / `25` days):** **+0.0657** m²/s² (*p* = .798).

Thus, the unfiltered `+1.10` m²/s² rise is **not robust to the `error <= 0.15` m/s cut**, and its cause is unknown (e.g. unmeasured errors in high-error windows or track-subset differences). Under the frozen rules, with P2's 95% CI (`−0.1159 to +0.2380`) exceeding `±0.15`, the verdict is **inconclusive**.

## Independent verification

An independent pure-Python stdlib checker ([`check.py`](../../experiments/adeon-company-straightness/check.py), zero shared code, no NumPy/pandas) verified both LF-SHA-256 digests and reproduced the exact track counts (98 / 74), station-day counts (31 / 28), and P1/P2 means (`+1.10156544`, `+0.06090316`) to `< 1e-9`.

## Limits and next decisive test

- **Mixed time scales:** `2017–2018` uses 60 s windows and `2019–2020` uses 30 s windows; pooled P1 mixes both scales.
- **Unresolved upper bound on reversals:** A drop of 15+ percentage points in reversals in company is excluded, but an increase of 15+ points is not.
- **Next decisive test:** Multi-site 3D-localized arrays or paired biologging tags with calibrated heading/turn-rate sensors across 60+ encounters, plus raw-click checks on high-error tracks to test whether mixed clicks drive high-error `dv_sq`.

## Sources

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive): reused via committed derived tables `experiments/adeon/season-windows.csv` (60 s windows, LF SHA-256 `824d28ca...`) and `experiments/adeon/heading-windows.csv` (30 s windows, LF SHA-256 `e9d147c5...`), originally built by `@abarsegov` in [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) and [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522).
