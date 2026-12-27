# Quadratic-Detrended Nyquist (`f = 0.5`) Spectrum Across Norway (`S243C`) and Azores (`sw17_196a`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-azores-t2513-nyquist-spectrum`
**Stage:** Stage 3 (within-whale biosonar / rapid-click timing spectrum; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Parent work:**
- [`T-2513`](../../theories/current/buzz-phase-continuity.md) (`S243C`, `51,474`w / `28`t / `23`d, linear detrend).
- [`research/norway-azores-t2513-lag-decomposition`](https://github.com/sliday/whales2human/tree/research/norway-azores-t2513-lag-decomposition) (`7951f381b3`): `S243C AMP > 0.50 dB` (`2,835`w) showed textbook period-2 lags (`[-0.236, +0.096, -0.221, +0.018, -0.206, +0.007]`), `S243C FLAT_015` (`35,857`w) turned negative on all cross-half phase metrics (`primary = -0.0238`) while keeping `lag_contrast = +0.0181`, and Azores `sw17_196a CLbz` (`1,608`w / `26`d) showed positive `lag_contrast = +0.04935` and `sign_nodz = +0.1060` **with non-period-2 lags (`[+0.160, +0.127, -0.174, -0.165, -0.299, -0.243]`)**.

## Question & Competing Explanations

Once **quadratic** (parabolic) slow ICI curvature is removed from each 16-gap half of `log(gaps)`, does a **sharp Nyquist (`f = 0.5` cycles/click) period-2 spectral spike** (`S_8 - S_7`, normalized relative to the `G4` timestamp-jitter baseline!) exist in:
1. `S243C` after 5-fold run-CV `6×6` binned additive-ms amplitude control (`OTHER_24 cv6x6`, `ALL_28 cv6x6`, and `FLAT_015`)?
2. Azores `sw17_196a` (`CLbz`, `CLbz60`, `near_bottom`, `off_bottom`)?

Competing explanations:
- **Slow curvature leakage:** Quadratic detrending collapses `AZ CLbz` `lag_contrast` and leaves no Nyquist spike (`S_8 - S_7 <= null + 0.05`); spectral power concentrates at low frequencies (`S_1, S_2`).
- **Genuine period-2 spectral line (`f = 0.5`):** `S_8 - S_7` spikes well above the jitter null (`>= null + 0.15`, `p <= 0.01`, `ci95_lo > null`) after quadratic detrending (and in `S243C`, survives `6×6` CV amplitude control).
- **Amplitude-coupled period-2 only:** Sharp Nyquist spike appears strongly in `S243C AMP > 0.50 dB`, weakens/vanishes in `FLAT_015` / `cv6x6`, and is absent in `AZ CLbz`.

## Prior Inspection Disclosure

All three input files are reused (exploratory follow-up; zero new encounters). Linear-detrended `T-2513` metrics and `r1..r6` lags were already observed in `research/norway-azores-t2513-lag-decomposition`. **Unseen before freezing this plan:** quadratic-detrended `primary`, `cross_half_prod`, `lag_contrast`, full `8`-bin DFT power density `S_1..S_8`, and the neighbor-referenced Nyquist spike `S_8 - S_7` on either `S243C` or `sw17_196a`.

## Inputs & Checksums (verified before scoring)

| Source ID | File | SHA-256 | Role |
| --- | --- | --- | --- |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_2.zip` | `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` | Northern Norway tags (`sfromtot`, `ppeak`, `sel90`, `clipped`) |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_3.zip` | `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4` | Northern Norway tags (`sfromtot`, `ppeak`, `sel90`, `clipped`) |
| [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [S744A](../../SOURCES.md#s744a-azores-click-trains) | `sw17_196a_buzz.mat` | `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2` | Azores `CLbz` & `CLbz60` click times, `dive_no`, `bottom_dist` |

Credits: Isojunno & Miller (2018), *Front. Ecol. Evol.* (`S243C`); Tønnesen, Oliveira, Johnson & Madsen (2020), *Biol. Lett.* / Dryad v1 CC0 1.0 (`S-AZORES-ECHO` / `S744A`). Derived summaries only; zero raw rows redistributed. `SEED = 20261224`.

## Method (frozen before scoring)

1. **Exact `T-2513` windowing:** identical to Iteration 55 (`gaps in (0, 0.200] s`, `>= 73` marks, `>= 3.0 s`, `0.500 s` edge trim, non-overlapping `34`-mark / `33`-gap tiles, all gaps in `[0.012, 0.100] s`, disjoint halves `0..15` and `17..32`). `ECHO_4 = {sw09_142a, sw09_153a, sw09_160a, sw16_136a}`, `OTHER_24 = ALL_28 \ ECHO_4`, `FLAT_015 = max(parity_level(ppeak), parity_level(sel90)) <= 0.15 dB`, `AMP_GT_050 = m_amp > 0.50 dB`.
2. **Detrending:**
   - Linear (`Q16_LIN`): `[1, x]`, `x = np.linspace(-1, 1, 16)`.
   - Quadratic (`Q16_QUAD`): `[1, x, x^2]`.
3. **Per-window metrics (`13` values, averaged across halves for spectral/lag quantities):**
   - `lin_lag_contrast`: exact `T-2513` `(r2 - 4*r3 + 6*r4 - 4*r5 + r6)/16` after linear detrending.
   - `quad_primary`: exact `T-2513` `sign_h1 * sign_h2` (dead-zone `0.005`) after quadratic detrending.
   - `quad_cross_prod`: `(d1 * d2) / (4.0 * sqrt(v1 * v2)) in [-1, +1]` after quadratic detrending.
   - `quad_lag_contrast`: exact `T-2513` `(r2 - 4*r3 + 6*r4 - 4*r5 + r6)/16` after quadratic detrending.
   - `S_1 .. S_8` (quadratic-detrended normalized DFT power density): for `X = rfft(r_quad)`, `P = |X[1:]|^2` (`k = 1..8`, `f_k = k/16`, `f_8 = 0.5` Nyquist), `denom = 2*sum(P[:7]) + P[7]`, `S_k = 15 * P_k / denom` (zero if `denom <= 1e-20`). Under flat white noise `E[S_k] = 1.0` for all `k = 1..8`.
   - `nyquist_spike = S_8 - S_7` (self-calibrating against smooth colored/jitter noise; compared directly to `G4` `unchanged` jitter baseline `null_spike`!).
4. **5-fold run-CV `6×6` binned additive-ms amplitude control (`S243C`):** exact Iteration 55 implementation (groups runs `(tag, start)` round-robin mod 5; `6`-bin even quantile edges on training folds only; `72` lead+trail `p_c × s_c` indicators; ridge `1e-6`; clamp `g_adj >= 1e-4`).
5. **Extended `G4` calibration (`2,000` valid sequences each, `SEED = 20261224`):**
   - `unchanged` (jitter `±1 ms`), `white_noise` (`exp(N(0, 0.04))` multiplicative white noise — expects `S_k ≈ 1.0` and `|nyquist_spike| <= 0.15`), `slow_curve` (jitter + `exp(0.08 * sin(2*pi*i/16 + phi))` — expects `nyquist_spike <= null_spike + 0.15`), `alternating` (`exp(±0.12)` — expects `nyquist_spike >= 10.0`), and `period4` (`exp(0.12 * cos(pi*i/2 + phi))` — expects `S_4 >= 8.0` and `nyquist_spike <= 0.15`).
6. **Aggregation & inference:**
   - `S243C`: exact `T-2513` day/tag/run/window hierarchy (`>= 10` runs and `>= 20` windows per day), `10,000` field-year bootstraps (`95%` CI), `LOYO`, `LODO`, and `999` run-wise random sign flips around `null_spike` for `nyquist_spike_excess = nyquist_spike - null_spike` (`p_excess_upper`).
   - `sw17_196a`: dive/run/window hierarchy, `2,000` dive bootstraps (`95%` CI), `LODO`, and `999` run-wise random sign flips around `null_spike`.

## Frozen Verdicts

- **Axis A (`S243C OTHER_24 cv6x6`, `nyquist_spike_excess = nyquist_spike - null_spike`):**
  - `NYQUIST_SPIKE_SURVIVES_CV`: `excess >= +0.15` AND `ci95_lo > 0` AND `p_excess_upper <= 0.01` AND `min(LOYO) > 0`.
  - `NO_NYQUIST_SPIKE_AFTER_CV`: `excess <= +0.05` OR `p_excess_upper > 0.05` OR `ci95_lo <= 0`.
  - `NYQUIST_SPIKE_MARGINAL`: otherwise.
- **Axis B (`AZ CLbz`, `nyquist_spike_excess = nyquist_spike - null_spike`):**
  - `AZ_NYQUIST_SPIKE_PRESENT`: `excess >= +0.15` AND `ci95_lo > 0` AND `p_excess_upper <= 0.01`.
  - `AZ_CURVATURE_ONLY_NO_SPIKE`: `excess <= +0.05` OR `p_excess_upper > 0.05` OR `ci95_lo <= 0`.
  - `AZ_NYQUIST_MARGINAL`: otherwise.

## Verification

1. `test_score.py`: 4 synthetic unit tests (`white_noise` flat `S_k ≈ 1.0`, `slow_curve` low-freq power without Nyquist spike, `alternating` `S_8 > 12`, `period4` `S_4 > 10` without Nyquist spike).
2. `check.py`: independent verifier (zero imports from `score.py`, `np.linalg.lstsq`, explicit DFT cosine/sine sum without `rfft`, scalar loops) matching `s243c_all_lin_lag`, `s243c_all_quad_lag`, `s243c_all_nyq_spike`, `s243c_amp050_nyq_spike`, `s243c_other_cv_nyq_spike`, `az_clbz_quad_lag`, `az_clbz_s8`, and `az_clbz_nyq_spike` to `< 1e-9`.

## Pre-Scoring Note (2026-12-27, before scoring real data)

For interior DFT bins `k = 1..7` (`2` degrees of freedom in `denom = 2 * sum(P_1..7) + P_8`), the theoretical maximum power density is `15 / 2 = 7.5` (unlike Nyquist `k = 8`, which has `1` df and max `15.0`). Therefore the `period4` calibration gate for `S_4` is `>= 6.0` (observed `7.25` vs max `7.50`), and the `slow_curve` unit test checks `s1 > 1.0` after quadratic detrending removes most of the 1-cycle sweep. Zero real-data scores were computed before this note.
