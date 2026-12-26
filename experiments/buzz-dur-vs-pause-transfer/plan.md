# Frozen Plan · Out-of-Time (`CETI 2024`) & Out-of-Ocean (`Azores sw17_196a`) Test of Opposing Buzz-Duration vs. Post-Buzz-Pause Speed Effects

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/buzz-dur-vs-pause-transfer`
**Stage:** Stage 3 (within-whale foraging kinematics; zero listener claim)
**Status:** Frozen before any outcome scoring.

## Closest result, shared encounters, and distinguishing predictions

- **Closest prior work:** Our sibling branch [`research/s590z-buzz-braking-regimes`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-braking-regimes) (`5c73f5760`) tested `total_gap = buzz_duration_s + post_buzz_pause_s` on `S590Z` DSWP `2014–2018` (`20` individuals, `3,453` buzzes) and uncovered **two opposing `p = 0.0001` effects on `avg_speed_3d_m_s`** in guard `G3` (never yet tested on `CETI 2024` or any other ocean!):
  - **Longer buzzes (`buzz_duration_s > 5.0 s` vs `<= 5.0 s`):** **`+0.0924 m/s`** (**`19/19` individuals positive**, `p = 0.0001`).
  - **Longer post-buzz pauses (`post_buzz_pause_s > 3.0 s` vs `<= 3.0 s`):** **`−0.0644 m/s`** (**`18/20` individuals negative**, `p = 0.0001`).
  - Related work: [T-590](../../theories/current/tempo-pause.md) (`#590`) predicted `post_buzz_pause_s` from `median_click_rate_hz`, not 3D speed differences across `buzz_duration_s` and `post_buzz_pause_s` cutoffs.
- **Independent test targets (zero overlap with DSWP `2014–2018` training sample):**
  1. **Out-of-time `2024` Project CETI (`S590Z` `ceti2024/buzz_features.csv`):** **`10` unit IDs**, **`227` buzzes** with finite `buzz_duration_s`, `post_buzz_pause_s`, and `speed_3d_mps` (never scored for the `G3` `buzz_dur` vs `post_pause` split in `5c73f5760`!).
  2. **Out-of-ocean Azores `sw17_196a` (`S744A` + `S-AZORES-ECHO`, CC0 1.0):** **`24` dives**, **`100` buzzes** (`25 Hz` depth/pitch; `buzz_dur <= 5.0 s`: `28`, `> 5.0 s`: `72`).
- **Distinguishing predictions (fixed verbatim from DSWP `5c73f5760`):**
  - **`OPPOSING_EFFECTS_CONFIRMED`:** on `CETI 2024` (`10` units), `d_speed3d(buzz_dur > 5 − <= 5) > 0` (`p_exact <= 0.05`) **AND** `d_speed3d(post_pause > 3 − <= 3) < 0` (`p_exact <= 0.05`).
  - **`PARTIAL_TRANSFER`:** both point in the predicted opposing signs (`buzz_dur > 0` AND `post_pause < 0`), with one passing `p_exact <= 0.05` (or `>= 7/10` units in the predicted direction for both).
  - **`NOT_CONFIRMED`:** otherwise.

## Blinded inventory and SHA-256 checksums (zero `CETI 2024` or Azores outcomes for these splits seen)

- `S590Z` `ceti2024/buzz_features.csv`: SHA-256 `1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27` (`10` units; `buzz_dur <= 5.0 s`: **`104`**, `> 5.0 s`: **`123`**; `post_pause <= 3.0 s`: **`97`**, `> 3.0 s`: **`130`**).
- `S744A` `sw17_196a_data.mat`: SHA-256 `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`.
- `S-AZORES-ECHO` `sw17_196a_dive.mat`: SHA-256 `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6` (`24` dives, `100` buzzes with next `CLreg` in `[0, 60] s`; `buzz_dur <= 5.0 s`: **`28`**, `> 5.0 s`: **`72`**; `post_pause <= 3.0 s`: **`91`**, `> 3.0 s`: **`9`** — underpowered, reported descriptively only).

## Whole method (fixed before scoring)

### 1. Primary test: `CETI 2024` (`10` units, exact `2^N` sign-flip test)

Include every row with finite `buzz_duration_s`, `post_buzz_pause_s`, and `speed_3d_mps`.
- **Split A (`buzz_dur`):** `high = (buzz_duration_s > 5.0)`, `low = (buzz_duration_s <= 5.0)`.
- **Split B (`post_pause`):** `high = (post_buzz_pause_s > 3.0)`, `low = (post_buzz_pause_s <= 3.0)`.
- Within each `unit_id` holding `>= 1` low and `>= 1` high event, compute paired `mean(high) − mean(low)` for:
  - **`speed3d` (primary)** = `speed_3d_mps` (m/s)
  - **`vspeed` (secondary)** = `vertical_speed_mps` (m/s)
  - **`roll_deg` (secondary)** = `roll_speed_radps * (180.0 / pi)`
  - **`depth` (secondary)** = `depth_mean_m` (m)
- Also run **`G1` (OLS partial regression check within each unit):** across all `227` events (or pooled with unit fixed effects, unit-clustered SE / unit-level partial slopes? Simple **within-unit residualized** comparison: check `corr(ln(buzz_dur), ln(post_pause))` and compute **event-level and unit-mean** paired effects inside **`2 × 2` cells** so correlation between `buzz_duration_s` and `post_buzz_pause_s` cannot create either effect!).
  - Specifically **`G1`**: fit `speed_3d_mps = alpha_{unit} + beta_b * I(buzz_dur > 5.0) + beta_p * I(post_pause > 3.0)` (unit fixed effects, exact OLS) AND report sign-flip `p` over unit-level residualized estimates (exact `2^N`).

### 2. Out-of-ocean check: Azores `sw17_196a` (`G2`, `24` dives, `100` buzzes)

Using `CLreg` in absolute tag seconds (`offset = dive_start`, `fs = 25 Hz`):
- For each buzz `[buzz_start, buzz_end]` inside `[dive_start, dive_end]` with next `CLreg` in `[0, 60.0] s`, compute:
  - **`v_abs_buzz` (m/s):** mean `|p(i + k1) - p(i - k1)| / (2.0 * k1 / fs)` over `[buzz_start, buzz_end]` (`k1 = 25`, `1.0 s` half-step).
  - **`dpitch_buzz`:** `rms(pitch - ma2(pitch))` over `[buzz_start, buzz_end]` (`W = 51`, `np.convolve`).
  - **`depth_buzz` (m):** mean `p` over `[buzz_start, buzz_end]`.
- Compare `buzz_dur > 5.0` vs `<= 5.0` (dive-clustered paired mean and event-level mean, exact sign-flip `p`). Report `post_pause > 3.0` vs `<= 3.0` (`9` vs `91`) descriptively only.

### 3. Bonus exploratory check: Azores `sw17_196a` ascent vs. descent causal stroke phase (`G3`, no primary vote)

Direct follow-up to Iteration 36's exploratory `G1` leg reversal (`193.7°` ascent vs `22.7°` descent, `Δ = 171°` on Dominica `S06`): on `sw17_196a` non-buzz transit pauses `> 5.00 s` (`15.0 s` active clicking preceding `t_k`, exact `833997fd2` causal harmonic phase on `[t_k - 15.0, t_k]`), report `mean(exp(i * phi_on)) - mean(exp(i * phi_ctrl))` separately for **ascent** vs **descent**! Does Azores show a `~180°` reversal too?

### 4. Inference (seed `20261226`)

Exact `2^N` two-sided sign-flip `p` when `N <= 16` (`10,000` MC flips otherwise), 95% bootstrap CI (`2,000` resamples).

## Frozen decision rules (`CETI 2024` primary `speed3d`)

- **`OPPOSING_EFFECTS_CONFIRMED`:** `d_speed3d(buzz_dur) > 0` (`p <= 0.05`) AND `d_speed3d(post_pause) < 0` (`p <= 0.05`).
- **`PARTIAL_TRANSFER`:** `d_speed3d(buzz_dur) > 0` AND `d_speed3d(post_pause) < 0`, AND (`p <= 0.05` on either OR `>= 70%` of units match predicted sign on both).
- **`NOT_CONFIRMED`:** otherwise.

## Verification and limits

- `test_score.py`: verifies `2 × 2` fixed-effects OLS recovery of planted opposing slopes (`+0.10`, `−0.07`), `buzz_dur`/`post_pause` unit pairing, and Azores `v_abs_buzz` formula.
- `check.py` (zero imports from `score.py`): independent recomputation of `CETI 2024` `buzz_dur` & `post_pause` `speed3d`/`vspeed`, unit-FE OLS slopes `(beta_b, beta_p)`, and Azores `buzz_dur` `v_abs_buzz`/`dpitch_buzz` to `< 1e-9`.
- **No discovery or progress-bar change** (Stage 3 foraging kinematics only; zero listener claim).
