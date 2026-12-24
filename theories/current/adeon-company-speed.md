# T-2443 · Does a hunting sperm whale change its sideways speed when another whale clicks beside it?

**Inconclusive: no detectable change in sideways speed.** Across **323 within-whale tracks on 52 station-days** in two ADEON seasons (`2017–2018` in **60 s** windows and `2019–2020` in **30 s** windows), comparing the *same* hunting whale inside the *same* recording during windows with another usable whale track (`n_active >= 2`, company) versus windows with no other usable track (`n_active == 1`, solo), noise-debiased squared sideways speed (`speed^2 - error^2`) changed by **−0.1859 m²/s²** (95% CI −0.4847 to +0.0699, two-sided *p* = .215). On high-precision windows (`error <= 0.15` m/s, 237 tracks on 45 station-days), absolute sideways speed changed by **−0.0395 m/s** (95% CI **−0.1490 to +0.0630 m/s**, *p* = .485). The two seasons also had opposite signs (`2017–2018`: −0.1162 m/s, *p* = .199; `2019–2020`: +0.0219 m/s, *p* = .763). Because the pooled 95% CI extends outside the pre-registered `±0.10` m/s band—and because excluding solo windows that fall inside gaps of another whale's track shifts the P2 interval to **−0.1359 to +0.0936 m/s**—the frozen verdict is **inconclusive**. Moreover, `|speed|` measures only the single-lander sideways projection (`|U·sin(heading − bearing)|`), so a heading turn can mimic or hide a change in true swimming speed.

2026-12-24 · exploratory (reused ADEON seasons) · @kviz781 with Antigravity (Gemini) · [#2443](https://github.com/DenisSergeevitch/whales2human/pull/2443) · [frozen plan](../../experiments/adeon-company-speed/plan.md) committed before scoring in [`345709dd1`](https://github.com/kviz781/whales2human/commit/345709dd15cd9bb36d72891fa4b9d69b7cdcaf38) (with dated post-review note on 60 s vs 30 s window lengths) · [scorer](../../experiments/adeon-company-speed/score.py) · [independent stdlib checker](../../experiments/adeon-company-speed/check.py) · [replay](../../experiments/README.md#t-2443--hunting-whale-swimming-speed-alone-vs-in-company).

## Primary result (within-track, equal station-day weight)

Both committed ADEON tables (`experiments/adeon/season-windows.csv`, 60 s windows, and `experiments/adeon/heading-windows.csv`, 30 s windows; excluding `chb*` a priori) were LF-SHA-256 verified before scoring. Pooled estimates combine 60 s (`2017–2018`) and 30 s (`2019–2020`) windows. Here, **solo** (`n_active == 1`) means **no other usable track** in that window (not necessarily no other whale present). Exact seeded CIs and permutation *p*-values draw station-days in sorted `(season, station_day)` order.

| Metric (company minus solo) | Pooled (52 d / 323 tracks) | 2017–2018, 60 s (24 d / 115 tracks) | 2019–2020, 30 s (28 d / 208 tracks) |
| --- | --- | --- | --- |
| **P1 · Noise-debiased `v_sq` (m²/s²)** | **−0.1859** (−0.4847 to +0.0699, *p* = .215) | −0.4042 (−0.9688 to +0.0727, *p* = .150) | +0.0011 (−0.2510 to +0.2445, *p* = .992) |
| **P2 · `\|speed\|`, `error <= 0.15` (m/s)** | **−0.0395** (−0.1490 to +0.0630, *p* = .485, 45 d / 237 trk) | −0.1162 (−0.2952 to +0.0374, *p* = .199, 20 d / 85 trk) | +0.0219 (−0.1140 to +0.1536, *p* = .763, 25 d / 152 trk) |
| D1 · Formal bearing-fit `error` (m/s) | −0.0008 (−0.0330 to +0.0361, *p* = .965) | +0.0230 (*p* = .537) | −0.0213 (*p* = .232) |
| Raw `\|speed\|` (all errors, m/s) | −0.0951 (−0.2104 to +0.0139, *p* = .100) | −0.1639 (*p* = .104) | −0.0362 (*p* = .600) |
| P3 · Depth shift (m) | −4.41 (−16.69 to +7.24, *p* = .481) | −9.92 (*p* = .392) | +0.31 (*p* = .961) |

## Pre-specified guards and descriptive transitions

- **Bearing separation `>= 15°`:** P1 = −0.2169 m²/s² (38 d, 203 tracks, *p* = .286); P2 = −0.0823 m/s (35 d, 159 tracks, *p* = .271).
- **Leave-one-station-day-out range:** P1 spans **−0.2232 to −0.0890 m²/s²** across all 52 deletions; P2 spans **−0.0554 to −0.0104 m/s** across all 45 deletions (sign never flips).
- **Without dominant station-days (`ble20180910`, `ble20200706`, dropped together):** P1 = −0.2023 (*p* = .194); P2 = −0.0489 m/s (*p* = .404).
- **P4 · Consecutive transition steps (`Δv_sq`, descriptive only; mixes 60 s steps in 2017–2018 and 30 s steps in 2019–2020):**
  - `solo -> company` onset (`n = 260`): −0.1203 m²/s² (*p* = .384; 2019–2020: −0.0818, *p* = .551).
  - `company -> solo` offset (`n = 249`): +0.2215 m²/s² (*p* = .290; 2019–2020: +0.0013, *p* = .995).
  - `solo -> solo` control (`n = 1,808`): −0.0106 m²/s².
- **Formal bearing-fit error (`D1_error`):** The mean formal standard error of the bearing-slope fit (`error`) was essentially unchanged between company and solo windows (−0.0008 m/s, *p* = .965). Because `error` is only the formal slope-fit standard error (much smaller than window-to-window scatter), this does not establish that company adds no tracking noise.

## Post hoc sensitivity: true-absence solo windows

Because a window row exists only when a track meets quality thresholds (`>= 12` clicks, `>= 8` inliers, range 250–3,500 m, `|speed| <= 3.5` m/s), **200 of 909 solo windows (22.0%)** in eligible tracks fall strictly inside a gap of another whale's track span in the same recording. Splitting solo windows post hoc into true absences (no other track spanning that window) versus gap-only solo windows:

| Post hoc solo subset | P1 `v_sq` (m²/s²) | P2 `\|speed\|`, `error <= 0.15` (m/s) |
| --- | --- | --- |
| **True-absence solo only** (excludes 200 gap windows) | −0.2262 (241 trk / 51 d, *p* = .136) | **−0.0182** (95% CI **−0.1359 to +0.0936**, 181 trk / 44 d, *p* = .764) |
| Gap solo windows only | +0.1017 (127 trk / 26 d, *p* = .637) | +0.0301 (95% CI −0.1072 to +0.1788, 79 trk / 20 d, *p* = .700) |

Removing the gap solo windows moves the P2 upper 95% bound from +0.0630 to **+0.0936 m/s**, confirming that the planned +0.063 m/s bound does not hold under true-absence solo windows and that small speedups or slowdowns remain unresolved.

## Independent verification

An independent pure-Python stdlib checker ([`check.py`](../../experiments/adeon-company-speed/check.py), zero shared code, no NumPy/pandas) verified both LF-normalized SHA-256 digests and reproduced the exact track counts (323 / 237), station-day counts (52 / 45), and P1/P2/D1 station-day means (`−0.18593783`, `−0.03947454`, `−0.00083549`) to `< 1e-9`.

## Limits and next decisive test

- **Sideways projection only:** A single seafloor lander measures only the sideways projection `|U·sin(heading − bearing)|`, not true 3D swimming speed; a heading turn in company can mimic or hide a speed change, and 294 of 323 tracks come from one site (Blake Escarpment).
- **Mixed window lengths:** `2017–2018` uses 60 s windows while `2019–2020` uses 30 s windows, so pooled contrasts mix two temporal resolutions.
- **"Solo" means no other usable track:** Silent companions and other whales temporarily failing window quality thresholds (22% of eligible solo windows) are still labelled solo in the primary definition.
- **Next decisive test:** Multi-site 3D-localized arrays or paired biologging tags (with accelerometer flow-noise speed or dead-reckoning) across 60+ independent encounters to measure true 3D speed and tighten the 95% CI below `±0.05` m/s.

## Sources

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive): reused via committed derived tables `experiments/adeon/season-windows.csv` (60 s windows, LF SHA-256 `824d28ca...`) and `experiments/adeon/heading-windows.csv` (30 s windows, LF SHA-256 `e9d147c5...`), originally built by `@abarsegov` in [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) and [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522).
