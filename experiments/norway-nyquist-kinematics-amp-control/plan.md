# Does Calm-Gliding Nyquist (`f = 0.5`) Alternation Replicate Across 28 Norwegian Whales, and Does Click-Amplitude Parity Mediate It?

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-nyquist-kinematics-amp-control`
**Stage:** Stage 3 (within-whale biosonar / rapid-click kinematics & amplitude mediation test; zero listener claim; derived summaries only; CSV + MAT clicks only, zero R objects; no discovery or progress-bar change)
**Parent work:**
- [`research/azores-nyquist-mechanism`](https://github.com/sliday/whales2human/tree/research/azores-nyquist-mechanism) (`8900c88f48`): on Azores `sw17_196a` (`N = 1`, `26` dives, lacking click-level amplitudes), the quadratic-detrended **Nyquist (`f = 0.5`) spike (`S_8 - S_7`)** strengthened during calm, steady gliding (`CLbz60` `log_pitch_rate` `beta = -0.3096 [-0.6760, -0.0865], p = 0.001`; `abs_vspeed` `-0.6191 [-1.3155, -0.1212], p = 0.008`), while `S_2` stayed flat (`p >= 0.33`).
- [`research/norway-azores-t2513-nyquist-spectrum`](https://github.com/sliday/whales2human/tree/research/norway-azores-t2513-nyquist-spectrum) (`93265044bb`) and [`T-2513`](../../theories/current/buzz-phase-continuity.md) (`S243C`, `28` tags, `23` days).

## Question & Competing Explanations

Pairing `S101B` buzz-level kinematics (`IsojunnoMiller_2018_btab.csv` — NEVER loading `.Rd`) with `S243C` click-level timing and amplitude/energy marks (`51,449 / 51,474 = 99.95%` exact window match across `28` tags, `23` days) answers two questions left open by Azores `sw17_196a`:
1. **Cross-ocean replication (Axis A):** Does lower `pitch_var` (calmer body motion) also increase `nyquist_spike = S_8 - S_7` within days across `28` Norwegian whales?
2. **Amplitude mediation (Axis B):** If calm gliding raises `nyquist_spike`, is it **mediated by click-amplitude alternation (`m_amp`)** (consistent with a locked high-SNR direct-plus-echo/trigger geometry) or **amplitude-independent** (surviving 5-fold run-CV `6×6` binned additive-ms control and inside `FLAT_015`, `m_amp <= 0.15 dB`)?

## Prior Inspection Disclosure

Reused exploratory deployments (`S101B × S243C`, `28` tags, `23` days). Overall `S243C` Nyquist spikes and amplitude-stratum means were already seen in Iteration 56. Blinded availability check only verified `Data_Sheet_1.ZIP` SHA-256, CSV headers, `3,711` finite `btab.csv` rows across `29` IDs, and the exact midpoint-interval match rate (`51,449 / 51,474 = 99.95%`, `28` tags). **Unseen before freezing this plan:** every kinematic slope against `nyquist_spike_raw`, `nyquist_spike_cv6x6`, `nyquist_spike_flat015`, `m_amp`, and `s2_raw`, and all `buzztype` means.

## Inputs & Checksums (verified before scoring)

| Source ID | File | SHA-256 | Role |
| --- | --- | --- | --- |
| [S101B](../../SOURCES.md#s101b-buzz-tables) | `Data_Sheet_1.ZIP` (`IsojunnoMiller_2018_btab.csv` only; `.Rd` never loaded) | `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5` | `ind`, `sfromtot`, `duration`, `pitch_var`, `head_var`, `odba_rms`, `vspeed_mean`, `depth_mean`, `buzztype` |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_2.zip` | `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` | `sfromtot`, `ppeak`, `sel90`, `clipped` |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_3.zip` | `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4` | `sfromtot`, `ppeak`, `sel90`, `clipped` |

Credit: Saana Isojunno & Patrick J. O. Miller (2018), *Frontiers in Ecology and Evolution*, doi:10.3389/fevo.2018.00200 (Mark Johnson, Peter Madsen, 3S crews). Derived summaries only; zero raw rows redistributed. `SEED = 20261224`.

## Method (frozen before scoring)

1. **Exact `T-2513` windowing & tag groups:** `gaps in (0, 0.200] s`, `>= 73` marks, `>= 3.0 s`, `0.500 s` edge trim, non-overlapping `34`-mark / `33`-gap tiles, `clipped == 0` & finite `ppeak`/`sel90`, all `33` gaps in `[0.012, 0.100] s`. `ECHO_4 = {sw09_142a, sw09_153a, sw09_160a, sw16_136a}`, `OTHER_24 = ALL_28 \ ECHO_4`.
2. **Exact buzz matching:** Load `IsojunnoMiller_2018_btab.csv` rows with finite `sfromtot`, `duration`, and `pitch_var`. Sort intervals `[sfromtot, sfromtot + duration]` per `ind`. Match each window midpoint `tm = 0.5 * (t_w0 + t_w1)` to the containing interval with exact `ind == tag` (`searchsorted(..., side="right") - 1`). Unmatched windows are excluded (`25 / 51,474`).
3. **Covariates (`5`) & strata:**
   - `log_pitch_var = log(pitch_var + 1e-4)`
   - `log_head_var = log(head_var + 1e-4)`
   - `log_odba = log(odba_rms)`
   - `abs_vspeed = |vspeed_mean|`
   - `depth_km = depth_mean / 1000.0`
   - `buzztype` strata: `shallow-sparse`, `deep`, `mid-active`, `deep-descent` (report `nyquist_spike_raw`, `nyquist_spike_cv6x6`, `m_amp`, `s2_raw`).
4. **Outcomes (`5`):**
   - `nyquist_spike_raw`: exact Iteration 56 quadratic-detrended `S_8 - S_7` (`Q16_QUAD`, `f_k = k/16`, `f_8 = 0.5`).
   - `nyquist_spike_cv6x6`: exact 5-fold run-grouped CV `6×6` lead+trail additive-ms amplitude/energy residualization (ridge `1e-6`, clamp `>= 1e-4 s`) computed separately inside `ALL_28` and `OTHER_24`.
   - `nyquist_spike_flat015`: `nyquist_spike_raw` restricted to `m_amp <= 0.15 dB`.
   - `m_amp = max(parity_level(ppeak), parity_level(sel90))` (direct mediation test, dB).
   - `s2_raw`: quadratic-detrended `S_2` (`f = 0.125`, decoupling control).
5. **Inference (`SEED = 20261224`):** Exact `T-2513` day/tag/run/window weighting (days with `>= 10` runs and `>= 20` windows inside each subset). Within-day weighted mean-centered OLS slope `beta`. `2,000` day-cluster bootstraps (`day_ci95`, `p_boot_2s`), `LOYO` (across 6 field years), and `LODO` ranges, reported for `ALL_28` and `OTHER_24`.

## Frozen Verdicts (`ALL_28`, `log_pitch_var` within-day slope)

- **Axis A (cross-ocean replication):**
  - `REPLICATES_CALM_GLIDE_NYQUIST`: `beta_raw <= -0.05` AND `day_ci95_hi < 0` AND `max(LOYO) < 0`.
  - `OPPOSED_IN_NORWAY`: `beta_raw >= +0.05` AND `day_ci95_lo > 0` AND `min(LOYO) > 0`.
  - `NOT_REPLICATED_IN_NORWAY`: otherwise.
- **Axis B (amplitude mediation):**
  - `AMPLITUDE_MEDIATED`: Axis A is `REPLICATES_CALM_GLIDE_NYQUIST` AND `m_amp` slope has `day_ci95_hi < 0` AND (`cv6x6` attenuates `|beta_raw|` by `>= 50%` OR `FLAT_015` `day_ci95` spans `0`).
  - `AMPLITUDE_INDEPENDENT`: Axis A is `REPLICATES_CALM_GLIDE_NYQUIST` AND `beta_cv6x6 <= -0.05` with `day_ci95_hi < 0` AND `FLAT_015` `beta <= -0.03` with `day_ci95_hi < 0`.
  - `NOT_APPLICABLE_OR_MIXED`: otherwise.

## Verification

1. `test_score.py`: 4 synthetic unit tests (exact interval matching, amplitude-mediated synthetic plant attenuating under `cv6x6` and vanishing in `FLAT_015`, amplitude-independent kinematic plant surviving `cv6x6` + `FLAT_015`, and within-day slope recovery with opposite between-day confound).
2. `check.py`: independent verifier (zero imports from `score.py`, `np.linalg.lstsq`, explicit cosine/sine DFT sums, dense `72`-col Gram CV, scalar loops) matching `n_matched_all28`, `all28_nyq_raw_mean`, `all28_pitch_beta_raw`, `all28_pitch_beta_cv6x6`, `all28_pitch_beta_flat015`, `all28_pitch_beta_mamp`, `all28_vspeed_beta_raw`, `all28_odba_beta_raw`, and `other24_pitch_beta_raw` to `< 1e-9`.
