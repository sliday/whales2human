# Dive stage, depth, and remaining bottom time as rivals for shorter next series and slower post-pause pace

**Date:** 2026-12-25 · **Owner:** `@sliday` with Gemini · **Branch:** `research/dive-stage-next-length`
**Status:** Frozen before scoring (exploratory rival check on reused `S429C` tags; directional out-of-archive check on `sw17_196a`).

## Closest result, shared encounters, and distinguishing observation

- **Closest prior work:** Our contributor-branch check [`research/next-length-matched`](https://github.com/sliday/whales2human/tree/research/next-length-matched) (`5a6daa227`, follow-up to `research/after-two-pauses` `37802ebd7` and [T-1767](../../theories/current/late-click.md) `@boris-timofeenko`, `#1767`) reported on `S429C` bottom-of-dive pauses that **announced** pauses (`last gap 5–40% late`) compared to **abrupt** pauses (`last gap within ±2%`) were followed by:
  1. **16.86% shorter next series** (`−21.77%` to `−9.27%`, `49−/21+` of `70` tags, `12` blocks, `1,046` pairs) when matched on prior series length (`run[e-1] ±20%`), and `−9.28%` (`−15.16%` to `−2.52%`, `58` tags, `787` pairs) when jointly matched on `run[e-1]` and pause duration `g[e]`.
  2. **`+0.0325` slower post-pause pace** (`+0.0116` to `+0.0674`, `24−/51+` of `75` tags, `12` blocks) using the unselected earlier baseline `med_early = median(g[e-16:e-11])`.
- **Shared encounters / prior viewing:** Both findings originated on these exact `S429C` tags (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `7,559,858` rows, `150` tags, `17` `tag[:4]` blocks; Marques et al. and original tagging teams). This is therefore an **exploratory rival check, not independent confirmation**. For the secondary directional check, `sw17_196a` (Azores 2017, `S-AZORES-ECHO` / `S744A`, Zenodo `3981161`, four `.mat` files) is outside `S429C` and was previously used in `T-1767 plan-2` and `after-two-pauses` (`pace_jump`, `pause_vspeed`), but has not been scored for run-matched `next_length` or `clean_pace_shift`.
- **Strongest competing explanations:**
  1. **Hydrostatic pressure / nasal air compression** (Wahlberg 2002; [T-1767 fifth plan](../late-click/plan-5.md)): series shorten with depth `z`. If announced pauses sit deeper than abrupt pauses, the next series would be shorter due to depth alone.
  2. **Dive stage / remaining bottom time:** if announced pauses happen later in the bottom phase (closer to ascent), the next series could simply be truncated by leaving the bottom phase or ending the dive, and the whale could slow down near the end of foraging.
- **Distinguishing observation:** If the shorter next series and slower post-pause pace reflect an intrinsic difference between announced and abrupt pauses rather than depth or dive stage, both effects must persist after within-tag 1-to-1 matching on prior series length (`run[e-1]`), depth (`z[e]`), and bottom-phase position (`bot_frac`), and the next-series shortening must remain negative when restricted to interior bottom-phase series that finish before the whale leaves the bottom zone. If instead dive stage / depth drives them, matching collapses `next_length` toward `0%` (CI above `−5%`) and `clean_pace_shift` toward `0` (CI below `+0.02`).

## Whole method (fixed before scoring)

### 1. Event definitions (`S429C`, copied from `experiments/next-length-matched/score.py` and `T-1767`)

- Input: `clall.txt` (verified SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
- Drop rows with non-finite `sss`. Sort per tag by `sss`; keep the first row for duplicate `sss` (record count `duplicate_sss`).
- Gaps `g = diff(t)`. Usual clicking: `0.2 <= g <= 2.5 s`. Pause: `g[e] >= 3.0 s`.
- Require `e > 6`, `e + 1 < len(t)`, and consecutive usual run `runs[e-1] >= 21`.
- Dive segmentation: `new_dive = (g > 300.0) | (z[1:] < 50.0)`, `did = [0, *cumsum(new_dive)]`.
- Bottom of dive: `dmax = max finite z in dive >= 300.0 m`, `z[e]` and `z[e+1]` finite, `z[e] >= 0.8 * dmax`.
- Vertical speed before pause: `back = searchsorted(t, t[e] - 20.0)`, `z[back]` finite, `abs(z[e] - z[back]) / max(t[e] - t[back], 1.0) < 0.5 m/s`.
- Pause class using `med_pre = median(g[e-6:e-1])`, `last_log = log(g[e-1] / med_pre)`:
  - **Announced:** `log(1.05) < last_log < log(1.40)`.
  - **Abrupt:** `abs(last_log) < log(1.02)`.
  - All other pauses abstain.

### 2. Dive-stage and truncation variables (per dive `d`)

- Let `bottom_idx` be all click indices `i` in dive `d` with finite `z[i] >= 0.8 * dmax`.
- `t_bot_start = t[bottom_idx[0]]`, `t_bot_end = t[bottom_idx[-1]]`.
- `elapsed_bot = t[e] - t_bot_start` (seconds since entering bottom zone; **causal** at pause `e`).
- `rem_bot = t_bot_end - t[e]` (seconds remaining in bottom zone; **non-causal rival variable only**).
- `bot_frac = (t[e] - t_bot_start) / max(t_bot_end - t_bot_start, 1.0)` (in `[0, 1]`; **non-causal rival variable only**).
- `z_norm = z[e] / dmax`.
- Forward usual run `next_run` = count of consecutive usual gaps starting at `e + 1` (requiring `next_run >= 1`, `next_len = log(next_run)`).
- Let `end_click = e + 1 + nr` (index of the click ending the next series).
  - `next_in_bottom = (end_click < bottom_idx[-1])` (true if the entire next series finishes strictly inside the bottom phase).
  - `next_truncated_by_dive = (end_click >= len(t)) or (did[min(end_click, len(t) - 1)] != did[e])`.
  - *Pre-scoring coding note (2026-12-25, caught by unit test before any real data scored):* because `end_click` is the final click *before* the gap terminating the next series, a series ending right before a `> 300 s` surface gap or shallow ascent click has `did[end_click] == did[e]` and `did[end_click + 1] != did[e]`. `score.py` therefore evaluates `next_trunc_dive = (end_click >= len(g)) or (did[end_click + 1] != did[e])` so dive-ending series are properly flagged as truncated. (`next_in_bottom` is unchanged.)
- `clean_shift = log(median(g[e+1:e+6]) / median(g[e-16:e-11]))` when `e >= 16`, `e + 5 < len(g)`, and all five gaps in `g[e-16:e-11]` and all five in `g[e+1:e+6]` lie in `[0.2, 2.5] s`. Also compute `denom_bias = log(med_pre / med_early)` on the same events.

### 3. Primary matching tests (`S429C`, two-sided Bonferroni 97.5% block CIs)

- **Within-tag greedy 1-to-1 3D matcher** on `(run_pre, z_e, bot_frac)`:
  - Tolerances: `|log(run_pre_a / run_pre_b)| <= log(1.25)`, `|z_e_a - z_e_b| <= 75.0 m`, `|bot_frac_a - bot_frac_b| <= 0.15`.
  - Iterate abrupt events sorted by `(run_pre, z_e, bot_frac)`; pair each to the closest unused announced event minimizing:
    `d = |log(run_pre_a / run_pre_b)| / log(1.25) + |z_e_a - z_e_b| / 75.0 + |bot_frac_a - bot_frac_b| / 0.15`.
  - Require `>= 5` matched pairs per tag; tag effect = mean paired difference (`announced − abrupt`).
- **Primary 1 (`next_len_depth_stage_matched`):** outcome `next_len`.
- **Primary 2 (`clean_pace_shift_depth_stage_matched`):** outcome `clean_shift` (restricted to events with valid `clean_shift`).
- **Uncertainty:** unweighted mean across qualifying tags; `10,000` cluster-bootstrap draws resampling `tag[:4]` blocks with replacement (`random.Random(1767)`); 97.5% CI = `[1.25%, 98.75%]` quantiles (linear interpolation); leave-one-block-out (LODO) range; sign count across tags.
- **Support floor:** `>= 20` tags, `>= 6` blocks, `>= 9,500` defined bootstrap draws; otherwise `undecided (sparse)`.
- **Decision rules:**
  - **Primary 1:** `survives dive-stage matching` if CI upper bound `< 0%` AND point estimate `<= −5.0%` AND interior-bottom matched sensitivity (`next_in_bottom == True` for both events) point estimate `< 0%`; `explained by dive stage` if CI lower bound `> −5.0%`; otherwise `undecided`.
  - **Primary 2:** `survives dive-stage matching` if CI lower bound `> 0` AND point estimate `>= +0.02`; `explained by dive stage` if CI upper bound `< +0.02`; otherwise `undecided`.

### 4. No-vote diagnostics and sensitivities

1. **Covariate balance** (tag-averaged `announced − abrupt`, 97.5% block CI): `z_e` (m), `z_norm`, `elapsed_bot` (s), `rem_bot` (s), `bot_frac`, `P(next_in_bottom)`, `P(next_truncated_by_dive)`, `g_pause` (s). Also report post-match residual imbalance for `z_e`, `bot_frac`, `run_pre`, `rem_bot`.
2. **Causal-only 3D match** on `(run_pre ±25%, z_e ±75 m, elapsed_bot ±300 s)` (uses no future dive-end information) for both `next_len` and `clean_shift`.
3. **Interior-bottom subset** (`next_in_bottom == True` for both events): unmatched and 3D-matched `(run_pre ±25%, z_e ±75 m, bot_frac ±0.15)` for `next_len`.
4. **4D match** adding pause duration `|log(g_pause_a / g_pause_b)| <= log(1.25)` to `(run_pre ±25%, z_e ±75 m, bot_frac ±0.15)` for both `next_len` and `clean_shift`.
5. **Tighter tolerance sensitivity:** `run_pre ±20%`, `z_e ±50 m`, `bot_frac ±0.10`.
6. **Within-dive comparison:** dives containing `>= 1` announced and `>= 1` abrupt pause with valid `next_len` (or `clean_shift`), mean `announced − abrupt` per dive, averaged per tag (report both `>= 1` dive/tag and `>= 3` dives/tag).
7. **Out-of-archive Azores directional check (`sw17_196a`, 1 whale, no vote):** load `sw17_196a_data.mat` (`8cd541c1...`) and `sw17_196a_dive.mat` (`64d3215e...`), apply identical pause definitions (`depth_fs = 25 Hz`, `dmax >= 300 m`, `z >= 0.8 * dmax`, `|vspeed| < 0.5 m/s`, `run_pre >= 21`, `g >= 3.0 s`), and report unmatched `next_length`, `run`-matched `next_length` (`±25%`), `clean_pace_shift`, `denom_bias`, and `z_e` / `bot_frac` balance with dive-level bootstrap (`10,000` draws, 95% CI, `random.Random(1767)`). No primary vote because `n = 1` whale and abrupt count is small (`~14`).

## Units, abstentions, and verification

- Single-whale biosonar timing only. No caller/recipient assignment, no listener claim, no progress-bar stage check.
- Report counts at each level: raw clicks, duplicate `sss` dropped, announced/abrupt pauses, qualifying tags, blocks, matched pairs, interior-bottom pairs, and Azores dives.
- Verify with unit tests (`test_score.py`) covering dive segmentation, bottom-phase bounds, truncation flags, greedy 3D matching, and synthetic recovery, plus an independent plain-Python checker (`check.py`) with zero imports from `score.py` that must reproduce Primary 1, Primary 2, and key balances identically.

## What is NOT claimed

Even if both effects survive matching on `run_pre`, `z_e`, `bot_frac`, and `g_pause`, this reused `S429C` check cannot establish confirmation on independent populations, cannot rule out unmeasured prey/echogram state or exact 3D posture/turning inside the bottom phase (since `clall.txt` has no IMU), and cannot infer any communicative function.
