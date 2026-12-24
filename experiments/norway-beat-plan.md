# Independent multi-channel array test of the #1171 2 ms click-beat lead

@svetamorag (with Antigravity agent) · PR TBD · 22 December 2026 · Parent: [T-1171 Side by side](../theories/current/side-by-side.md) / [T02](../theories/current/shared-rhythm.md) · **frozen before any two whales were paired at the same time on any of the six scored encounters**

## Question

[T-1171](../theories/current/side-by-side.md) (`beat_pace.py`) tested whether foraging sperm whales recorded on NOAA's 2017 Hawaiian towed array ([S08](../SOURCES.md#s08-hawaiian-array)) shift each other's single-click timing (**beat**) or 10-second click pace (**follow**, **converge**). Following (`+0.014 ± 0.011`, p = 0.19) and converging (`−0.009 ± 0.006`, p = 0.15) were too small to forecast, while a 2.2 ms beat lead passed the frozen test (`+4.9 ± 2.1 ms²`, p = 0.010) but depended on one pair-minute (1.8 of 4.9 ms²) and dropped to p = 0.083 when track ends were excluded. T-1171 named the decisive next step: run the unchanged statistical scorer on an independent multi-channel array with a large, steady foraging group.

This plan freezes an independent replication across six multi-hour Arctic winter foraging encounters on calibrated 4-channel 3D tetrahedral drifting buoys in Northern Norway ([S09 WhaleSonic](../SOURCES.md#s09-whalesonic), 2023–2024, CC BY 4.0), using T-1171's `beat_pace.py` statistical engine verbatim.

## Archive audit: why S09 tetrahedral buoys

Before choosing data we audited all publicly downloadable multi-channel passive acoustic archives for sperm whales (checking channel count, geometry, continuous coverage, and overlap with T-1171 and open PR #1255):

1. **NOAA NCEI cloud buckets (`noaa-passive-bioacoustic`, `noaa-pifsc-bioacoustic`) and DCLDE/regional surveys:** No second public continuous multi-channel horizontal towed-array sperm whale survey (HICEAS 2023, WHICEAS 2020, CalCurCEAS, AMAPPS, PICEAS, MACS) is hosted as open raw audio on NCEI cloud/HTTPS. DCLDE 2011 (`wsnc-js16`) contains dolphins only; DCLDE 2013/2024/2027 cover baleen/orca; DCLDE 2015/2018, SEFSC GoMex, NEFSC, MBARC, and PIFSC PIPAN/gliders are single-channel recorders. ADEON bottom landers are already tested in open PR #1255 (`@abarsegov`) and are excluded to avoid duplication.
2. **Unseen S08 HICEAS 2017 encounters (`10.25921/e12p-gj65`):** All four close large-group encounters (`2017-07-16`, `2017-07-31`, `2017-09-18`, `2017-10-28`) were spent by T-1171. Probing 16 other 2017 sperm whale detections across *Reuben Lasker* (`1705`) and *Oscar Elton Sette* (`1706`) confirmed T-1171's note: distant groups (11–17 km, e.g. `2017-09-04`, `2017-07-18/19`) collapse into single bearing bins (0 regular whale-minutes), and closer detections yield 0–2 concurrent tracks.
3. **SWFSC CCES 2018 & PASCAL 2016 (`noaa-passive-bioacoustic/swfsc`):** CCES drifting recorders run a 2-in-20 minute duty cycle (incompatible with continuous 60 s beat windows and 2–10 min shifted-pair nulls, and already audited in `beam-pace-plan.md`). Continuous PASCAL vertical 10 m drifting pairs (`P23`, `P24`) yielded sparse concurrent tracks (max 2 whales at once, 6 whale-minutes in 20 min) with vertical-angle degeneracy for side-by-side whales at similar depths.
4. **BOEM/WHOI NGoMexPAM SHRU (`boem_ngomexpam`):** 4-channel 100 m vertical array at 9.765625 kHz in Mississippi Canyon shipping lanes; blind probe of `SHRU_2018_0522_225558.flac` (3.82 h) was dominated by downward ship cavitation (0 regular sperm whale tracks).
5. **S06 Dominica vertical array, S431I (Irish ObSERVE), S432C (Spanish CODA):** S06 has only 29.8 min total with channel 2 dead; S431I and S432C contain published figures only, no downloadable raw audio.
6. **S09 WhaleSonic (`10.3929/ethz-b-000722140`, ETH Zurich, CC BY 4.0):** Provides both 7-channel shallow seafloor hydrophones (`BottomHydrophones`, 42 m coastal depth, sparse tracks on dev hour `2023-12-15 21:00–22:00`: 40 whale-minutes, median crowd 1) and 4-channel calibrated **drifting tetrahedral buoy arrays** (`Recordings/*.hdf5`, 100 kHz, 24-bit, GPS-locked `<1 µs` UTC, ~0.5 m equilateral tetrahedral aperture) deployed directly over deep-basin foraging sperm whale groups in Kvænangen and Reisafjord, Northern Norway (~70°N).

S09 tetrahedral buoys test T-1171 on a completely independent ocean (Arctic Norway vs tropical Hawaii), population (foraging winter males vs tropical social groups), recording year (2023–2024 vs 2017), and array geometry (3D tetrahedral direction with zero left-right cone ambiguity and `<1 µs` simultaneous single-ADC inter-channel timing).

## Data, split and prior-use audit

Encounters were selected strictly from the field log (`Recordings/recording_overview.xlsx`, high-density or dominant sperm whale deep-basin deployments `>= 60 min` with complete 4-channel `Rec-B` coverage verified from HDF5 metadata) before examining any held-out audio. One 50-minute recording (`2023-12-15`, previously used for development in #29) served strictly to develop and freeze the 3D click detector and Kalman tracker and is excluded from the held-out score.

| Date | HDF5 recording (`Rec-B`, 4 ch, 100 kHz) | Official HDF5 SHA-256 (first 16 hex) | Minutes | Extracted clicks | Use | Prior PR overlap |
| --- | --- | --- | ---: | ---: | --- | --- |
| 2023-12-15 | `2023-12-15--21-24-43--00-50-34.hdf5` | `c8599ac13e059055` | 50 | 22,453 | **development only** | #29 (dev, min 0–1) |
| **2023-12-01** | `2023-12-01--01-20-59--02-08-58.hdf5` | `547f5a55ebd78337` | 128 | 83,005 | **scored** | #29 (pace, min 0–3 only; 97.7% untouched) |
| **2023-12-19** | `2023-12-19--21-55-13--01-42-19.hdf5` | `7b5d85bd830bd8f3` | 102 | 66,621 | **scored** | #70 (bottom witness, min 4.8–24.8; 80.4% untouched) |
| **2023-12-24** | `2023-12-24--23-05-40--01-02-52.hdf5` | `961e0fc0b51db784` | 62 | 28,010 | **scored** | #29 (pace, min 0–3 only; 95.2% untouched) |
| **2023-12-29** | `2023-12-29--17-12-53--01-55-12.hdf5` | `98d05915c2fcf7a8` | 115 | 67,972 | **scored** | #68 (arrival order, min 8–10 only; 98.3% untouched) |
| **2024-01-01** | `2024-01-01--19-25-53--01-14-21.hdf5` | `43a0bd21351d371f` | 74 | 43,832 | **scored** | **0% (100% untouched; #29 used earlier 17:01 file)** |
| **2024-01-11** | `2024-01-11--08-00-48--04-35-27.hdf5` | `862dba21b0255a67` | 275 | 171,745 | **scored** | #29 (pace, min 0–3 only; 98.9% untouched) |

- **Zero beat overlap:** None of these six recordings (756 held-out minutes, 461,185 clicks) has ever been tested for T-1171's single-click beat or 10 s `beat_pace.py` pace regressions. Over 95.9% of held-out minutes were never read by any prior PR; a pre-registered sensitivity (`--posthoc`) re-scores after excluding every minute touched by #29, #68, or #70.
- **Exact checksums:** Full SHA-256 hashes of all 7 extracted click tables (`S09K/{DATE}.npy`) and all 28 added-recording synthetic control tables (`S09K/mix/{DATE}-{13,17,21,25}.npy`) are pinned in [`norway-beat.sha256`](norway-beat.sha256).
- **Known before freezing:** Everything on the development encounter `2023-12-15` (including real-time dev score: beat `+26.04` vs null `+8.81 ± 13.52`, z `+1.27`, p `0.104`; follow `+0.060`, p `0.382`; converge `+0.033`, p `0.181`; added-recording dev control beat `−1.53` vs `+13.20 ± 16.15`, z `−0.91`, p `0.801`). On the six held-out encounters: ONLY click tables, single-whale `--gate` summaries, and `--power 100` (using exclusively shifted pairs 2 to 10 minutes apart). **Not computed before freezing:** any real-time (`move = 0`) pair statistic on any of the six held-out encounters.

## Detector and 3D direction tracker (frozen)

Implemented in [`norway_beat_clicks.py`](norway_beat_clicks.py) and [`norway_beat.py`](norway_beat.py):

1. **Click detection (per 60 s minute with 2 s overlap pad on each side):** 4th-order Butterworth bandpass 3–18 kHz on all four channels (`Tetra-A`, `Tetra-B`, `Tetra-C`, `Tetra-Top`) at native 100 kHz. Compute 0.3 ms RMS envelope (`30` samples) on `Tetra-A` and running 1.0 s background median (step 0.1 s). Take local RMS maxima over ±5 ms (`1001` samples) with `SNR >= 3.5`.
2. **Species filter:** Drop clicks whose 20–45 kHz energy exceeds 35% of combined (3–18 + 20–45 kHz) energy on `Tetra-A` (parallel to T-1171's high-frequency dolphin/orca filter).
3. **3D tetrahedral direction:** Cross-correlate a 2.4 ms reference window (`±120` samples) on `Tetra-A` against ±32 samples (`±0.32 ms`) on `Tetra-B`, `Tetra-C`, and `Tetra-Top` with parabolic sub-sample interpolation. Require normalized correlation `>= 0.60` on all three pairs and physical tetrahedral vector norm `15.5 <= ||v|| <= 22.5` samples for `v = [0, d_B, d_C, d_Top] - mean` (physical 0.5 m sphere sits at `||v|| ≈ 19.0` samples at 100 kHz). Click time `t` is the parabolic sub-sample log-RMS peak on `Tetra-A` alone (single ADC clock, `<1 µs` UTC precision).
4. **3D Kalman tracking (direction alone, never timing/ICI):** Exact 3D vector analogue of `beat_pace.follow()` on `v` (`Q = 0.50 samples/s^1.5`, `R = 0.20 samples`, `SIGMAS = 4.0`, `CAP = 2.5 samples`, `FORGET = 12.0 s`, `LEAST = 18` clicks). Two tracks `A` and `B` are paired only when their mean 3D direction separation `||v_A - v_B|| >= APART = 5.0 samples` (`2 × CAP`, ≈15° in 3D space).

## Unchanged T-1171 statistical scorer and decision rules

[`norway_beat.py`](norway_beat.py) imports [`beat_pace.py`](beat_pace.py) verbatim and leaves every statistical parameter and estimator unchanged:

- **Repeat & regularity:** Drop repeats `<= 30 ms`. Regular intervals lie within ±25% of the local 11-interval median in `(0.3, 2.0) s`.
- **Echo rejection:** Pairs where 10 of 12 intervals of `A` repeat `B`'s within `1.5 ms` at any lag up to ±25 clicks (`beat_pace.copy`) are excluded.
- **Beat:** Adjacent log-interval changes `ln(x[k]/x[k-1])` in 60 s windows with `>= 15` changes, MAD-normalized (`u > 0.4%`), clipped at ±4 SD, excluding clicks within `15 ms` of a click of `A` (at `k-1, k, k+1`). Squared first harmonic `|X'e|²` minus lag-0..6 autocorrelation expectation, converted to `ms²` amplitude squared via `2 Σ (score − expected)/u² ÷ Σ ||XX'||²/u⁴`.
- **Pace (`follow`, `converge`):** Log median regular interval per 10 s bin (`>= 5` clicks), changes `<= 0.3`, encounter-centred. OLS slope of `B`'s next change on `A`'s last change (**follow**) or `A`'s pace (**converge**), controlling for `B`'s own last change and pace.
- **Null comparison:** 999 random encounter-wise shifts of `A` by 2 to 10 minutes (`MOVES = (12, 60)` bins, either sign, `SEED = 20261222`). One-sided tail for **beat**, two-sided for **follow** and **converge**, add-one p-value. Three primary questions -> **`p <= 0.0167`** (`0.05 / 3`).
- **Frozen readings (identical to `beat-pace-plan.md`):**
  - **found:** `p <= 0.0167` AND no encounter points the opposite way by `>= 1 SD`. For **beat**, counts only if the added-recording synthetic control (`--control`) shows no spurious beat.
  - **too small to forecast:** `p > 0.0167` AND 95% upper bound `<= 3.0 ms` (beat), `<= 0.05` (follow), or `<= 0.03` (converge).
  - **undetermined:** anything else.
- **Reported outside the primary reading:** beat with nearest neighbour in 3D direction only, simultaneous 10 s slope (**together**), leave-one-encounter-out **forecast gain**, per-encounter breakdowns, added-recording synthetic control (`+13, +17, +21, +25 min`), fixed-lag echo check (`common_lag`), concentration / leave-one-pair-minute-out / capped information, leave-one-encounter-out, strict track ends (dropping first/last 5 intervals), `v_Top >= 0` (strictly below buoy), 30 ms coincidence margin, 8.0-sample (~24°) direction margin, exclusion of all prior-PR minutes, and independent zero-shared-code recount (`norway_beat_check.py`).

## Blind gate and planted-effect power before scoring

Measured on the six held-out encounters using `--power 100 --procs 12` (zero real-time pairs):

| Encounter | Clicks | Tracks | Whale-minutes | Crowd (med, max) | Median ICI (s) | Adjacent change SD `u` (ms, Q1–Q3) |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| 2023-12-01 | 83,005 | 1,126 | 569 | 4, 9 | 0.737 | 31.0 (21.6–44.4) |
| 2023-12-19 | 66,621 | 723 | 189 | 2, 7 | 0.694 | 35.5 (23.8–45.9) |
| 2023-12-24 | 28,010 | 314 | 96 | 1, 5 | 0.833 | 36.8 (26.0–54.2) |
| 2023-12-29 | 67,972 | 854 | 444 | 4, 9 | 0.741 | 35.6 (24.4–51.2) |
| 2024-01-01 | 43,832 | 552 | 220 | 3, 7 | 0.729 | 31.5 (20.2–55.6) |
| 2024-01-11 | 171,745 | 1,584 | 1,046 | 4, 10 | 0.635 | 24.8 (18.3–32.6) |
| **Total (6 dates)** | **461,185** | **5,153** | **2,564** | **up to 10** | — | — |

999 shifted-time null baseline (pooled):
- **Beat:** `+6.6616 ± 1.9948 ms²` (tighter than T-1171's `±2.0639 ms²`)
- **Follow:** `+0.0027 ± 0.0114`
- **Converge:** `+0.0047 ± 0.0065`

Planted-effect sensitivity (`--power 100`, share passing `p <= 0.0167`):

| Planted effect (from every whale heard) | Power at `p <= 0.0167` | T-1171 reference power |
| --- | --- | --- |
| Beat: 1.0, 1.5, **2.0, 2.5, 3.0**, 4.0 ms | 6%, 22%, **59%, 89%, 99%**, 100% | 6%, 22%, 33%, 64%, 79%, 100% |
| Follow: 0.02, 0.03, **0.04, 0.06** | 14%, 34%, **67%, 98%** | 18%, 60%, 94%, 98% |
| Converge: 0.01, **0.02, 0.03**, 0.04 | 31%, **77%, 99%**, 100% | 23%, 86%, 100%, 100% |

The six held-out Arctic encounters exceed T-1171's beat sensitivity at every tested push size (59% at 2.0 ms, 89% at 2.5 ms, 99% at 3.0 ms) and clear the power gate for a decisive replication.

## Limits known in advance

- Distances between whales are unknown on a single buoy, so a short-range effect could be diluted by distant whales (partially addressed by the nearest-in-direction secondary check).
- A track is one continuous 3D direction, not a permanent individual ID; buoy yaw or silent gaps split tracks.
- Like T-1171, the first harmonic is sensitive to phase-dependent pushes whose propagation delay changes slowly over a 60 s window; transient fixed-latency responses independent of A's cycle phase would be attenuated.
- Acoustic timing on passive buoys cannot distinguish direct hearing from shared prey/environment for 10 s pace coupling (which is why follow/converge alone cannot prove listening).
