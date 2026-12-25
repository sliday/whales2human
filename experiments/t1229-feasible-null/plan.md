# Schedule-calibrated feasible-null replacement for T-1229's `same_minute()` test

**Date:** 2026-12-25 · **Owner:** `@sliday` with Gemini · **Branch:** `research/t1229-feasible-null`
**Status:** Frozen before running (simulation and test-design verification only — **zero real-date rescoring**).

## Closest result, shared encounters, and distinguishing observation

- **Closest prior work:** Our contributor-branch calibration [`research/t1229-feasible-power`](https://github.com/sliday/whales2human/tree/research/t1229-feasible-power) (`a6a7b78cf`, follow-up to [T-1229](../../theories/current/companion-stop.md), `#1229`, `#2896`, [`experiments/companion-stop/review.md`](../companion-stop/review.md)) discovered that `same_minute()` carries a constant negative null bias under feasible 480 s-gap schedules (`−0.41 min` `all`, `−0.83 min` `3–15 min`), inflating nominal `p ≤ 0.05` false alarms to `9.4%` (`matched-7`, independent `check.py` `10.2%`) and `20.5%` (`N = 40`) in the `3–15 min` band (and `15.2%` at `N = 40` for `all`). Raw dive length showed the same bias (`−0.69 min`, `FA = 8.8%`).
- **Shared templates / zero real rescoring:** Uses the same seven `S429C` `MEASURED` paired-tag date templates (`sw02_254`, `sw14_119`, `sw15_061`, `sw15_078`, `sw15_091`, `sw18_140`, `sw21_215`) strictly as dive-schedule templates to generate synthetic feasible worlds. **Zero observed real-date scores or p-values are computed or printed.**
- **What this tests:**
  1. **Diagnosis:** Is the `−0.41 min` / `−0.83 min` null bias driven by **tight-slot confounding** (`slot_room = (next_start - start - 480) / 60` is smaller for the stopped dive than for the listener's other dives alive at the same minute)?
  2. **Fix:** Does centering and scoring `same_minute()` directly against **`R_null = 499` feasible 480 s-gap schedule draws** (from the same date templates, keeping `same_minute()` as the test statistic) eliminate the bias and restore the nominal 5% false-alarm rate across `matched-7`, `N = 15`, `N = 20`, AND `N = 40` for both `all` and `3–15 min`?
  3. **Exact calibrated power:** Under this properly calibrated 5% test (no ad-hoc `p_05` cutoff), how many new paired-tag dates `N_dates` are needed for ≥80% power, and does `raw_len` match or beat `forecast_adj`?

## Whole method (fixed before running)

### 1. Feasible worlds and independent null pools

- Input: `S429C` `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
- Reuse `companion_stop.reference(clicks)` (`pool`, `bias` fixed) and exact `fitted()` 480 s-gap shuffle (sharing one order across `sw15_078c`'s two clock-break groups; asserting `start[slot] + length[order[slot]] <= start[slot + 1] - 480.0 + 1e-6` on every free slot).
- Build **two completely disjoint null pools** per template date so the "observed" null world never appears in its own reference distribution:
  - `W_obs = 1,000` feasible worlds per date (`np.random.default_rng(3101)`).
  - `W_ref = 1,000` feasible worlds per date (`np.random.default_rng(3202)`).
- On every world, compute `same_minute()` date mean `s` for `(band, metric)` where `band in {"all", "3_15m", "outside"}` and `metric in {"forecast_adj", "raw_len"}` (exact algebra matching `checks.same_minute()`). Also record the **uncalibrated** random-alive-dive null vector `drawn[499]` for direct side-by-side comparison.
- **Slot-room diagnostic (null pool):** for every qualifying stop on every `W_obs` world, compute `slot_room = (next_start - start - 480.0) / 60.0` (minutes) for finite-next-start slots (excluding the last dive of a tag) and evaluate the exact `same_minute()` gap `gap_room` (stopped dive's slot room minus mean slot room of other alive eligible dives with finite next start). Also record `slot_room` correlation with `length` across each tag's free slots.

### 2. Feasible-null test statistic and calibration check

- For each multi-date trial of `N_dates` templates (`d_1, ..., d_N`):
  - Pick one world `w_i` per slot `i` from `W_obs` (or `W_plant` in power trials) → observed mean `s_obs = mean(s[d_i, w_i])` over dates with `>= 1` qualifying case.
  - Draw `R_null = 499` reference multi-date means `s_ref[r] = mean(s[d_i, u_{i,r}])` sampling `u_{i,r}` uniformly from template `d_i`'s disjoint `W_ref` pool (over the same subset of dates with `>= 1` case in draw `r`, omitting empty slots in `r`).
  - Centered effect: `eff_feas = s_obs - mean(s_ref)`.
  - One-sided lower-tail p-value: `p_feas = (1 + count(s_ref <= s_obs)) / (1 + R_null)`.
- Run `T_trials = 2,000` trials for `matched-7` and for `N_dates in {7, 15, 20, 40}` (sampling templates with replacement).
- **Calibration verdict** (for each `(band, metric, N)`): **well-calibrated** if 95% Wilson CI of `P(p_feas <= 0.05)` lies within `[0.025, 0.075]`; **anti-conservative** if lower bound `> 0.075`; **conservative** if upper bound `< 0.025`; else **borderline**.

### 3. Exact calibrated power (`p_feas <= 0.05`, zero ad-hoc cutoff)

- Generate `W_plant = 1,000` planted feasible worlds per date per scenario (`seed = 33000 + scenario_idx`), strictly preserving `stop_time + 15 <= new_end <= old_end` (480 s feasibility asserted on every cut):
  - **Model A (prompt stop, `stop + Uniform(15, 120) s`):** `10%` (`all`), `20%` (`all`, `3_15m`), `30%` (`all`, `3_15m`).
  - **Model B (early-ascent shift):** `1.5 min` at `100%` (`all`, `3_15m`), `3.0 min` at `100%` (`all`, `3_15m`).
- Evaluate `T_trials = 2,000` trials at `N_dates in {7, 10, 14, 20, 25, 30, 35, 45, 60, 80, 100}` using `R_null = 499` draws from `W_ref` (disjoint null pool). Report smallest `N_dates` achieving `>= 80%` power at exact nominal `p_feas <= 0.05` (with 95% Wilson CI) for **both** `forecast_adj` and `raw_len`.

## Verification and limits

- **Zero real-date rescoring.**
- **Unit tests (`test_score.py`):** verify disjoint-pool `feasible_null` algebra returns `p_feas ~ Uniform(0, 1)` under identical pools, detects planted negative shifts, verifies `slot_room` calculation, and enforces 480 s feasibility.
- **Independent checker (`check.py`, zero imports from `score.py`):** fresh seed (`W_obs = W_ref = 400`/date, `T = 1,000` trials) confirming `N = 20` and `N = 40` `3_15m` calibration (`p_feas <= 0.05` vs `p_orig <= 0.05`) and `N = 20 A_20% all` power agree within Monte Carlo SE.
- **No discovery or progress-bar change:** simulation and methodology only. Templates inherit the 7 `S429C` `MEASURED` dates' dive density and group sizes.

## Coding note (2026-12-25, before final scoring)

Caught two issues on an initial pre-check run (before writing any report or final tables) and added one mechanism diagnostic:

1. **`outside` band predicate fix (`score.py`):** Replaced `if (gap < near or gap >= far) if invert else not (gap >= near and gap < far): continue` (which inverted `outside` and duplicated `3_15m`) with `in_band = (gap >= near) and (gap < far); if in_band if invert else not in_band: continue`.
2. **Per-trial leave-one-out disjoint calibration (`W_pool = 2,000`):** In the initial static two-pool run (`W_obs = W_ref = 1,000` in `score.py`, `W = 400` in `check.py`), reusing two fixed pools across `T` trials at `N = 40` created a fixed finite-pool mean offset `mean(obs_pool) - mean(ref_pool)` that does not shrink with `N` (`score.py` `N = 40 3_15m FA = 0.035`, `eff_feas = +0.184 min`; `check.py` `FA = 0.074`). Replace static two-pool calibration with one `W_pool = 2,000` null pool per date (`W_pool = 800` in `check.py`), drawing for each trial `t` and date slot `i` an observed world `o_w[i]` uniformly from `0..W_pool - 1` and `R_null = 499` reference draws `r_w[:, i]` uniformly from `{0..W_pool - 1} \ {o_w[i]}` (`u = rng.integers(0, W_pool - 1, size=(r_null, n)); r_w = u + (u >= o_w[None, :])`). Every observed world remains strictly disjoint from its reference distribution while eliminating static between-pool offset (`E[eff_feas] = 0` at every `N`). Keep `W_plant = 1,000` planted worlds tested against the full independent `W_pool = 2,000` null pool for TEST 3 power.
3. **Mechanism diagnostic extension:** Keep the pre-registered uncapped `slot_room_gap`, and add two diagnostics on the same templates: (a) `capped_room_gap` using `min(slot_room, max_free_len_min)` (preventing multi-hour inter-bout gaps from swamping tight-slot differences), and (b) an unconstrained uniform shuffle of `free` slots (`W_uncon = 500`/date, ignoring the 480 s gap) plus per-date null means (`all` and `3_15m`), to separate 480 s feasibility crowding from `same_minute()`/window-boundary conditioning.
