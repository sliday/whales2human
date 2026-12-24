# Frozen Plan: Directed (Signed-Bearing) Turn Response to Overlapping Calls

**Track:** `[NEW]` (Option B follow-up to PR `#1272` `overlap-turn`; Stage 4 · Listener)  
**Owner:** `@svetamorag` (autonomous analysis, verification, and audit with Antigravity)  
**Date:** 2026-12-22  
**Status:** Frozen pre-scoring plan (committed before inspecting any post-call heading/turn outcomes on the stereo subset)  
**De-duplication:** Direct directional follow-up to PR `#1272` (`theories/failed/overlap-turn.md`, which ruled out unsigned 3D turn magnitude `>= +3.26°` across 65 tests on Dominica tags `S19A`/`S06` and identified pre-call behavioral steadiness / heading convergence as the dominant confound). Distinct from open PR `#1235` (`@weals-theater`, gap-conditioned return toward A's prior heading on Dominica pairs) and open PR `#1255` (`@abarsegov`, ADEON bottom-lander foraging search-click approach).

---

## 1. Scientific Question & Competing Explanations

When a sperm whale hears an overlapping companion coda (either a companion entering within `[0.01, 1.00] s` of the listener's own coda start, as in PR `#1272`, or the listener joining within `[0.01, 1.00] s` of a companion's coda start, as in `T-737`), does the **signed bearing of the joining caller relative to the listener's body frame** predict a **signed horizontal turn toward (or away from) the caller** over the next 5 seconds, beyond:

1. the listener's own preceding horizontal turn momentum and steadiness (`prior_signed_turn_5s`, `during_signed_turn_1s`, `abs_prior_turn_5s`, depth, pitch), and
2. **pre-call directional convergence** (the rival explanation identified in PR `#1272`: that the listener was *already* turning toward or aligning with the companion before the overlapping call began)?

Unsigned 3D turn magnitude (`PR #1272`) could miss a modest **directed** turn if turning toward a caller on port or starboard is masked when unsigned turns from both sides are pooled with baseline swimming variability. Testing signed turns therefore requires **three simultaneous observables on a common calibrated clock**:

1. **Overlapping calls/codas** with causal onset timestamps (`t_A1`, `t_B1`),
2. **Caller's signed bearing (or calibrated port-vs-starboard half-plane)** relative to the listener at prediction time `t_pred`, and
3. **Listener's continuous horizontal heading trajectory** before (`[t_A1 - 5 s, t_A1]`) and after (`[t_pred, t_pred + 5 s]`) the cue.

---

## 2. Exhaustive Public Archive Feasibility Audit (`whale-data-audit`)

Before selecting an evaluation sample, we audited **18 public sperm whale archives** across `SOURCES.md`, `LOG.md`, `theories/`, DataCite (`api.datacite.org/dois`, 50 + 65 records), and Zenodo (`zenodo.org/api/records`, 25 + 25 records + `zenodo.25462167` / `zenodo.24578501`). All external files downloaded for auditing were kept strictly outside the repository under `/tmp/whales2human-data/option-b/` and verified by SHA-256.

| # | Source ID | Region & Dates | Verified Inventory / Counts | Has Overlapping Codas? | Has Caller-to-Listener Bearing? | Has Listener Heading Trajectory? | Disposition |
| --- | --- | --- | --- | :---: | :---: | :---: | --- |
| 1 | `S07` + `S06` + `S19A` | Dominica, `2015-03-02` (`sw061b`) | **219** verified 120 kHz stereo WAVs (`1204..1422`, 218 joined to `S19A` lines 2–219; **214/218** measured), `sw15_061bprh10.mat` (350,694 10 Hz samples, `A/Aw/M/Mw/pitch/roll/head/p`) | Yes (**20** W→O, **39** O→W in `[0.01,1.0s]`) | **Partial (1D lateral cone, calibrated via `R_tw(t)`!)** | Yes (10 Hz `head`, `pitch`, `roll`) | **ONLY qualifying public subset (1 tag, 1 reused date → exploratory pilot ONLY; cannot confirm)** |
| 2 | `S06` + `S19A` + `S01` (multi-tag pairs) | Dominica, 2014–2016 (27 `prh` MATs, 9 pair dates) | 3,933 `S19A` rows, 27 `S06` v2 `prh` files (`sw14_*`–`sw16_*`) | Yes (121 dev + 25 later spaced in `#1272`) | **No** (inter-tag delay gives scalar range change only, zero relative azimuth; `T-297`, `T-749`) | Yes (10 Hz `prh`) | **Excluded** (no caller bearing) |
| 3 | `S06` v2 vertical array | Dominica, `2018-04-13` | 30 five-channel WAVs (`deployment1_file001..030`) | Yes (array codas) | **No** (vertical line has 360° azimuthal symmetry; bent/uncalibrated geometry in `T-750`/`T-1218`) | **No** (zero temporal overlap with 2014–2016 `S06` tags) | **Excluded** (no tag overlap, no horizontal bearing) |
| 4 | `S05` + `S64D` + `S64C` | Dominica birth, `2023-07-08` | `S05` workbook verified: **5,731** codas across 17 segments, **2,122** overlapping pairs (**2,709** within `[0.01,1.0s]`) | Yes (2,122 pairs) | **No** (single far-field boat hydrophone; caller whale ID not linked to drone whales; `T-88`) | Partial (`S64D` image-frame orientations; guestbook-gated, no drone yaw, missing 1 s audio-to-drone clock alignment; `T-64`) | **Excluded** (unaligned clock + unknown caller ID + guestbook gate + 1 encounter) |
| 5 | `S987A` (AVATARS) | Dominica, `2024-02-29` to `2024-03-04` | All 8 CSVs verified: **15,413** towed-array AoA rows + **12** discrete visual fluke fixes | **No** (0 codas; single-target echolocation AoA) | **No** (boat-to-whale AoA only) | **No** (12 discrete surface photos only) | **Excluded** (no codas, no continuous listener heading) |
| 6 | `S08` (HICEAS 2017) | Hawaii, `2017-07-19` (+ 3 other 2017 encounters) | `experiments/far-groups-codas.csv`: **1,642** detections, **721** codas (**84** overlapping pairs, **89** within 1 s, **43** separated by `>= 5 ms` delay) | Yes (84 pairs) | **No** (1D towed-array cone angle from ship 17–29 km away; groups 7–12+ km apart; L/R ambiguity) | **No** (no whale heading; 5 s turn at >10 km shifts ship bearing `<0.06°` vs `0.5°–2°` noise) | **Excluded** (no listener heading, no relative bearing) |
| 7 | `S09` (WhaleSonic) | Northern Norway, Nov 2023–Jan 2024 | Verified `WhaleSonic_Data_README.md`: 82 drifting-buoy HDF5 (78 h) + 7,488 seafloor FLACs (52 d) | **No** (high-latitude foraging males; no coda catalog) | Partial (multi-buoy localization possible for clicks, no whale body frame) | **No** (zero animal-borne orientation tags) | **Excluded** (no listener heading, no social coda exchange dataset) |
| 8 | `SADEON` / `SAON` | US Atlantic margin (`BLE`, `SAV`, etc.), 2017–2020 | 127 + 33 four-channel 16 kHz FLACs on 50 cm bottom lander (790–900 m depth; `T-1152`) | **No** (deep foraging search clicks; PR `#1255` already covers search clicks) | **No** (single 50 cm lander gives ray only, no range → no caller-to-listener vector) | **No** (no whale body heading) | **Excluded** (no codas, no range, no listener heading) |
| 9 | `S185B` (AUTEC/NUWC) | Bahamas, March 2002 | All 6 files verified: **3,782** 3D track rows (`autec1..5.txt`), **3,348/3,772 (88.8%)** piecewise-linear (`<1 cm` acceleration/s) | **No** (foraging clicks only) | **No** (`0/5` tracks passed H1 echo clock sync in `T-185`) | **No** (10 s linearly interpolated positions, not instantaneous heading) | **Excluded** (no codas, unverified audio sync, piecewise-linear tracks) |
| 10 | `S272S` (Schulz 2007) | Sargasso Sea, `2004-05-14` & `2004-06-17` | Static thesis Table 8.1 (**22** localized codas total, 1 s truncation); audited in `T-1103` | Yes (1–2 pairs) | Static 1-pair geometry only (`275 m` apart) | **No** (29–53 s constant linear course fits only; **0** scorable turn events) | **Excluded** (static thesis table, 0 scorable events) |
| 11 | `S365O` / `S59D` (Oliveira 2016) | Azores, 2010 (`pm10_222a/b`) | Static JASA PDF Figure 1 only | Reported in paper | Stereo AoA in static figure only | **No** (no public WAV, click tables, or `prh` files) | **Excluded** (no public data files) |
| 12 | `S344L` / `S344J` / `S174G` | Gulf of Mexico, `2002-09-11` (`sw02_254a/b/c`) | Static PDF plots (depth + 3 s pairwise scalar distances) | **No** (foraging creaks only) | **No** (scalar distances only; no azimuth) | **No** (depth only; no heading) | **Excluded** (no codas, no bearing, no heading) |
| 13 | `S431I` (Irish tow) | Irish Atlantic Margin, `2015-09-25` | Static PDF PAMGuard bearing plot (8 tracks, 20 min) | **No** (foraging clicks) | **No** (towed-array bearing plot only) | **No** (no raw audio or whale heading) | **Excluded** (static figure, no codas, no heading) |
| 14 | `S432C` (Spanish tow) | Bay of Biscay, `2007-07-19` | Static PDF PAMGuard bearing plot (13 runs, 55 min) | **No** (foraging clicks) | **No** (towed-array bearing plot only) | **No** (no raw audio or whale heading) | **Excluded** (static figure, no codas, no heading) |
| 15 | `S147M` / `S-MAU-APP` / `S1133G` / `S506M` | Mauritius, 2013–2024 | Mission reports, static slides, mono GoPro clips | Reported narratively | **No** (single audio channel; no public 3D tracks) | **No** (no public synchronized trajectory/heading files) | **Excluded** (no public synchronized data) |
| 16 | `S382B` (Bleik stereo) | Northern Norway, `2011-07-23` | 1 stereo 44.1 kHz hull WAV (3 males + orcas) | **No** (slow clicks only; `T-382`) | **No** (uncalibrated hull baseline) | **No** (no whale heading) | **Excluded** (no codas, no heading) |
| 17 | `S04` (May 2018 tags) | Dominica, `2018-05-20` & `2018-05-23` | 27 mono 60 kHz tag sheets (`sw140a/b`, `sw143a`) | Yes | **No** (mono audio, no stereo or array) | **No** (`prh` files not released publicly) | **Excluded** (mono audio, no `prh` files) |
| 18 | 2024–2026 DataCite / Zenodo / CETI sweep | Global (`S682D`, `S492G`, `S147C`, `zenodo.25462167`, `zenodo.24578501`, etc.) | 115 DataCite + 50 Zenodo records audited | Buzz summaries / pinger tests / forehead simulation / vowel reanalysis | **No** (no public wild multi-whale coda+bearing+orientation archive) | **No** | **Excluded** (no qualifying archive exists yet) |

**Structural Finding of Audit:** **Zero** multi-date public sperm whale archives currently contain simultaneous overlapping codas + calibrated caller-to-listener bearings + listener heading trajectories. **Exactly one single-tag, single-date public subset** (`S07` 120 kHz stereo clips `1204–1422` + `S06` `sw15_061bprh10.mat` + `S19A` lines `2–219`, `sw061b` on `2015-03-02`) simultaneously carries all three physical streams on a verified common clock.

---

## 3. Outcome-Blind Acoustic Geometry Calibration (`whale-acoustic-validation`)

Before touching any post-call turn outcomes on `sw061b`, we verified the physical orientation and stereo hydrophone geometry of `sw15_061bprh10.mat` + `S07` clips `1204–1422`:

1. **Whale-Frame Handedness (verified from static gravity, magnetic dip, and depth rate in `sw15_061bprh10.mat`):**
   - `pitch > +0.5 rad` (`n = 43` samples) corresponds to median 10 s depth change **`−12.34 m`** (ascending), confirming **`+x_w` = forward (rostrum)** and **`+z_w` = dorsal (up)** (consistent with upright `Aw_z = +1.00 g` and Northern Hemisphere Dominica magnetic dip `Mw_z ≈ −20 µT < 0`).
   - On level upright samples (`|pitch| < 0.05`, `|roll| < 0.05`, `n = 481`), `head = atan2(-Mw_y, Mw_x)` exactly matches clockwise compass heading (`0 = North`, `+pi/2 = East`): when facing ESE (`head = +1.93 rad`), Earth's horizontal North vector lies to the whale's rear-left (`Mw_x = −10.0 µT`, `Mw_y = −26.0 µT`), proving **`+y_w` = starboard (right)**, **`−y_w` = port (left)**, and **positive heading change `Δhead > 0` = turning RIGHT (starboard)**.
2. **Exact Tag-to-Whale Rotation `R_tw(t)`:**
   - `sw15_061bprh10.mat` provides both tag-frame `(A, M)` and whale-frame `(Aw, Mw)` at 10 Hz (`350,694` samples). Reconstructing `R_tw(t)` via the Triad method satisfies `|R_tw A − Aw| = 0.000000` and `det(R_tw) = +1.000000`.
   - Across the 10 stereo `REC` chunks (`t = 126` to `7,327 s`), the suction-cup tag slipped continuously by **45° in yaw** (`+14.2°` → `−30.7°`) and **26° in roll** (`+12.6°` → `−13.7°`), while pitch relative to the whale shifted only `2.3°` (`−3.4°` → `−5.6°`).
3. **Wearer-Only Lateral Stereo Baseline Calibration:**
   - Using a pure-stdlib 2–45 kHz FFT bandpass + `±3 ms` inter-coda collision mask + ×16 upsampled FFT cross-correlation (`NCC >= 0.7`, `>= 3` clean clicks), **214 of 218** codas are measured (matching `T-914`'s `214/218`).
   - Defining $\tau = t_{\text{ch2}} - t_{\text{ch1}}$ (in µs), the wearer's own codas (`Focal == 1`, originating from the rostrum along whale-frame `+x_w`, whose tag-frame lateral component is $R_{01}(t)$) track $R_{01}(t)$ linearly across the 6 major `REC` chunks (`n >= 5`, 103 wearer codas):
     $$\tau_{\text{wearer}}(t) = \tau_0 + b_y R_{01}(t), \qquad \tau_0 = -0.99\ \mu\text{s},\quad b_y = +18.50\ \mu\text{s}\ (d = 2.77\text{ cm}),\quad R^2 = 0.9582,\ \text{RMSE} = 1.20\ \mu\text{s}.$$
   - Because $b_y > 0$ (as $R_{01}$ increases from `−0.253` to `+0.516`, $\tau_{\text{wearer}}$ increases from `−7.81 µs` to `+8.85 µs`), **Channel 1 sits on the tag's `+y_t` (starboard) side** and **Channel 2 sits on the `−y_t` (port) side**, with physical spacing `d ≈ 2.8 cm` matching standard DTAG-3 lateral hydrophone geometry.
4. **Unambiguous Port-vs-Starboard Half-Plane Dead-Zone Bound:**
   - For an external horizontal caller at bearing $\alpha$ relative to the whale's nose (`+90°` starboard, `−90°` port), $\tau_{\text{ext}} - \tau_0 \approx b_y (R_{01}\cos\alpha + R_{11}\sin\alpha)$. Even with full front-back cone ambiguity ($\cos\alpha \in [-1, +1]$), the sign of $\sin\alpha$ (whether the shortest horizontal turn toward the caller is **starboard `+1`** or **port `−1`**) is **100% unambiguous** whenever:
     $$|\tau_{\text{ext}} - \tau_0| > |R_{01}(t_{A1})| \cdot |b_y| \quad \text{(2D horizontal dead zone)}.$$
   - Accounting additionally for arbitrary 3D elevation ($u_{wz} \in [-1, +1]$) via tag roll $R_{21}(t)$ gives the stricter 3D dead-zone sensitivity:
     $$|\tau_{\text{ext}} - \tau_0| > \bigl(|R_{01}(t_{A1})| + |R_{21}(t_{A1})|\bigr) \cdot |b_y| \quad \text{(3D yaw+roll dead zone)}.$$

---

## 4. Frozen Exploratory Pilot Design on `sw061b` (`2015-03-02`)

> **Mandatory Scope Disclaimer:** `sw061b` (`2015-03-02`) is **one single whale on one reused date** (previously examined for unsigned turns in PR `#1272`). This test is strictly an **exploratory single-tag pilot**. It **cannot** establish biological replication, confirm a Stage 4 listener discovery, or move the translation progress bar.

### 4.1 Strictly Causal Prediction Time & Features
- **Anchor event:** A non-wearer companion coda `A` (`Focal == 0` in `S19A` lines 2–219) joined to its 120 kHz stereo WAV clip in `S07`.
- **Causal prediction time:** $t_{\text{pred}} = t_{A1} + 1.00\text{ s}$.
- **Causal stereo delay $\tau_A^{\text{causal}}$:** Computed using **only** clicks of coda `A` with $t_{\text{click}} \le t_{\text{pred}}$ (with collision masking using only clicks from other rows occurring $\le t_{\text{pred}}$; requiring `>= 3` accepted clicks by $t_{\text{pred}}$). Zero future audio or future annotations enter $\tau_A^{\text{causal}}$.
- **Pre-outcome orientation eligibility:** Require finite `head`, `pitch`, `roll`, `p` over $[t_{A1} - 6\text{ s}, t_{\text{pred}} + 5\text{ s}]$, $|\text{pitch}| < 60^\circ$ at both $t_{A1}$ and $t_{\text{pred}}$, and 1.0 s trailing circular resultant $R \ge 0.90$ at $t_{A1} - 5\text{ s}$, $t_{A1}$, and $t_{\text{pred}}$ (and $t_{\text{pred}} + 5\text{ s}$ for target validity, reported separately if any target drops).
- **Signed lateral cue:**
  - Binary side: $s_A = \text{sign}(\tau_A^{\text{causal}} - \tau_0) \in \{-1, +1\}$ (`+1` = starboard, `−1` = port), restricted to calls clearing the 2D yaw dead zone $|\tau_A^{\text{causal}} - \tau_0| > |R_{01}(t_{A1})| \cdot |b_y|$.
  - Continuous sensitivity cue: $\hat{u}_{wy} = \text{clip}\bigl((\tau_A^{\text{causal}} - \tau_0)/b_y,\ -1,\ +1\bigr)$.
- **Target outcome:** Signed horizontal heading change over `[t_pred, t_pred + 5.0 s]`:
  $$\Delta\psi_{\text{post}} = \text{wrap}_{[-180^\circ, +180^\circ)}\bigl(\bar{h}(t_{\text{pred}} + 5.0\text{ s}) - \bar{h}(t_{\text{pred}})\bigr),$$
  where $\bar{h}(t)$ is the circular mean of the 10 samples in $(t - 1.0\text{ s}, t]$. Positive $\Delta\psi_{\text{post}}$ is a starboard turn.
- **Signed turn toward caller:** $Y_{\text{toward}} = s_A \cdot \Delta\psi_{\text{post}}$ (positive = turned toward caller's half-plane; negative = turned away).

### 4.2 Pre-Specified Panels
1. **Panel 1 (Primary Overlapping Exchanges):** All eligible non-wearer codas `A` participating in a **two-source** (`|\tau_A^{\text{causal}} - \tau_B| > 4.0\ \mu\text{s}`) overlap with a wearer coda `B` within `[0.01, 1.00] s`, broken down as:
   - **Panel 1a (`Wearer→Other`):** Wearer starts at $t_{B1}$, companion `A` enters in $[t_{B1} + 0.01,\ t_{B1} + 1.00\text{ s}]$ (direct signed-bearing analog of PR `#1272`).
   - **Panel 1b (`Other→Wearer`):** Companion `A` starts at $t_{A1}$, wearer joins in $[t_{A1} + 0.01,\ t_{A1} + 1.00\text{ s}]$ (`T-737` overlapping entries).
   - **Panel 1 (Pooled Union):** Unique companion codas `A` in `1a ∪ 1b` (deduplicated by `S19A` line number; note a coda `A` can simultaneously follow one wearer coda and precede another, so union avoids double-counting).
2. **Panel 2 (All Unambiguous Incoming Codas & Overlap Interaction):** All eligible `Focal == 0` codas in `S07` clips `1204–1422` clearing the yaw dead zone (overlapping + non-overlapping), plus an explicit **overlap-specific contrast** comparing mean $Y_{\text{toward}}$ and residualized gain between overlapping (`Panel 1`) and non-overlapping incoming codas.

### 4.3 Baseline, Cue Model, Controls & Sensitivities
- **Baseline `M0`:** Leave-one-`REC`-out (LORO) ridge regression ($\lambda = 10.0$, predictors standardized on training `REC`s only) predicting $\Delta\psi_{\text{post}}$ from 5 strictly pre-`t_pred` covariates:
  1. `prior_signed_turn_5s` = $\text{wrap}(\bar{h}(t_{A1}) - \bar{h}(t_{A1} - 5.0\text{ s}))$,
  2. `during_signed_turn_1s` = $\text{wrap}(\bar{h}(t_{\text{pred}}) - \bar{h}(t_{A1}))$,
  3. `abs_prior_turn_5s` = $|\text{prior\_signed\_turn\_5s}|$,
  4. `depth_m` = $p(t_{\text{pred}})$,
  5. `pitch_deg` = $\text{pitch}(t_{\text{pred}})$ in degrees.
- **Cue Model `M1`:** `M0 + s_A` (ridge $\lambda = 10.0$).
- **Primary Scores:**
  1. LORO MSE gain $\Delta\text{MSE} = \text{MSE}(M_0) - \text{MSE}(M_1)$ (in $\text{deg}^2$; positive favors `M1`), plus LORO MAE gain (in degrees) and pooled full-sample slope $\beta_{\text{side}}$ (in degrees per unit `s_A`).
  2. Mean raw and `M0`-residualized signed turn toward caller: $\bar{Y}_{\text{toward}} = \text{mean}(s_A \cdot \Delta\psi_{\text{post}})$ and $\bar{Y}_{\text{toward,resid}} = \text{mean}(s_A \cdot (\Delta\psi_{\text{post}} - \hat{y}_{M0}))$.
- **Mandatory Controls:**
  1. **Pre-Cue Signed Convergence Placebo:** Predict the wearer's **pre-call** signed turn $\Delta\psi_{\text{pre}}(t_{A1}-5\text{ s}, t_{A1})$ using the *future* caller side $s_A$ (with baseline `M0_pre` using earlier turn $\Delta\psi(t_{A1}-10\text{ s}, t_{A1}-5\text{ s})$, depth, and pitch). Compute both $\bar{Y}_{\text{pre,toward}} = \text{mean}(s_A \cdot \Delta\psi_{\text{pre}})$ and LORO $\Delta\text{MSE}_{\text{pre}}$.
  2. **Within-`REC` Side-Sign Permutation / Cyclic Shift Null (1,000 draws, fixed seed `20261222`):** Permute `s_A` within each `REC` chunk (preserving per-chunk side proportions and temporal clustering of turns). Compute empirical two-sided $p_{\text{toward}}$ on $|\bar{Y}_{\text{toward,resid}}|$ and one-sided $p_{\text{mse}}$ on LORO $\Delta\text{MSE}$.
  3. **Channel-Polarity Flip Control:** Negating `s_A -> -s_A` must negate $\bar{Y}_{\text{toward}}$ and $\beta_{\text{side}}$ exactly and leave LORO $\Delta\text{MSE}$ invariant.
  4. **Empirical Power & Required Multi-Date Sample Size Simulation:** Inject synthetic signed turns $\delta \in \{+2^\circ, +3^\circ, +5^\circ, +8^\circ, +10^\circ, +15^\circ\}$ onto observed `sw061b` turns (`s_A * delta`) to compute the empirical 80%-power MDE on `sw061b`, AND simulate multi-date cluster-level sampling (accounting for within-date correlation) to state the minimum number of independent dates and overlapping events required for a definitive Stage 4 test at 80% power for `±5°` and `±3°`.
- **Planned Sensitivities:**
  1. Strict **3D yaw+roll dead zone** (`|tau - tau_0| > (|R01| + |R21|)|b_y|`),
  2. **5-second spacing** between consecutive anchors,
  3. **Continuous lateral cue** $\hat{u}_{wy}$ instead of binary `s_A`,
  4. **2 s and 10 s horizons** (`[t_pred, t_pred + 2 s]` and `[t_pred, t_pred + 10 s]`),
  5. **Pre-`t_A1` baseline** (drop `during_signed_turn_1s` from `M0`),
  6. **Leave-one-`REC`-out hardware calibration** (fit `(tau_0, b_y)` on the other 5 major `REC` chunks for each held-out `REC`),
  7. **Leave-one-`REC`-out influence** (drop each `REC` chunk in turn).

### 4.4 Frozen Falsification, Pilot, and Inconclusive Gates

- **Gate 1 (Predictive Improvement):** LORO $\Delta\text{MSE} > 0$ AND LORO $\Delta\text{MAE} \ge +0.25^\circ$ on Panel 1.
- **Gate 2 (Permutation Null):** Within-`REC` permutation $p_{\text{mse}} < 0.05$ AND two-sided $p_{\text{toward}} < 0.05$.
- **Gate 3 (Pre-Cue Placebo):** Post-cue $|\bar{Y}_{\text{toward,resid}}| > |\bar{Y}_{\text{pre,toward}}|$ AND post-cue LORO $\Delta\text{MSE} > \Delta\text{MSE}_{\text{pre}}$.
- **Gate 4 (Cross-Chunk Stability):** Same sign of $\beta_{\text{side}}$ in all LORO folds and positive LORO $\Delta\text{MSE}$ after omitting the largest `REC`.
- **Gate 5 (Confirmation Eligibility — Data-Blocked):** Requires $\ge 5$ independent dates and 80% empirical power at `±5°`. Since `sw061b` provides **`n_dates = 1` (reused)**, Gate 5 is structurally unmet regardless of pilot outcome:
  - If Gates 1–4 all pass → verdict is **`EXPLORATORY PILOT LEAD (1 tag, 1 date; data-blocked for confirmation)`** (progress bar unchanged).
  - If any of Gates 1–4 fail and empirical MDE exceeds `5°` → verdict is **`INCONCLUSIVE / UNDERPOWERED SINGLE-TAG PILOT & DATA-BLOCKED`** (progress bar unchanged).
  - If any of Gates 1–4 fail and empirical MDE is `<= 5°` → verdict is **`PILOT NOT SUPPORTED (1 tag, 1 date) & DATA-BLOCKED FOR MULTI-DATE CONFIRMATION`** (progress bar unchanged).

---

## 5. Pinned Inputs & Verification Plan

All inputs are kept strictly outside the repository under an external directory `$D` (here `/tmp/whales2human-data/option-b/`):

- **`S19A`:** `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
- **`S06`:** `sw15_061bprh10.mat`, SHA-256 `3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861`
- **`S07`:** 219 stereo 120 kHz WAVs `1204.wav`–`1422.wav` (218 joined, skipping `1390.wav`), all 219 SHA-256 hashes pinned in `experiments/stereo-caller-label.sha256`
- **Audit-verified external archives:** `S05` workbook (`b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625`), `S987A` 8 CSVs (pinned in `experiments/fluke.py`), `S185B` 6 files (pinned in `experiments/bahamas_echo.py`), `S09` README (`89091c83de1c879d71f7f0b4526c9e43da6f840508d0c6c620d91b113b8bd526`), `S08` `experiments/far-groups-codas.csv`.

**Implementation & Independent Verification:**
1. Primary scorer: `experiments/signed_bearing_overlap.py` (100% Python stdlib, `--selftest` unit + synthetic-recovery + causality-truncation test, full archive audit + calibration + pilot scoring + controls + power simulation).
2. Independent zero-shared-code verifier: `experiments/signed_bearing_overlap_check.py` (separate MAT v5 parser, separate WAV parser, time-domain parabolic cross-correlation instead of FFT, exact `decimal.Decimal` click timestamps, Cholesky ridge solver instead of Gaussian elimination, verifying every count, calibration constant, event row, LORO MSE, pre-cue placebo, and permutation p-value).
