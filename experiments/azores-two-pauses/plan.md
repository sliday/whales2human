# Frozen plan · Do T-1767's two kinds of pause hold on the Azores whale, and do prey echoes separate them?

2026-12-25 · @sliday with Gemini · Frozen before scoring any pause counts or outcomes

## Question, closest study and shared encounters

Closest result: [T-1767](../../theories/current/late-click.md), fourth plan ([`experiments/late-click/plan-4.md`](../late-click/plan-4.md), [`bottom.py`](../late-click/bottom.py), [`move.py`](../late-click/move.py)). On `S429C` and `S06` tags off Dominica and elsewhere, pauses at the bottom of a dive that were **announced** by a late last click (5–40% longer than the prior five-gap median) followed **longer series** (+13.1%, 97.5% CI +7.1 to +20.6%, 53/76 tags), showed **less turning** before the last click (−11.6%, −16.4 to −5.6%, 17/20 tags) and were **shorter pauses** (−14.7%, −18.4 to −9.8%, 63/76 tags) than **abrupt** pauses (last gap within ±2%). Item 2 of T-1767's "What to test next" asks for the fourth plan on new whales outside `S429C`/`S06`.

Shared encounter: `sw17_196a` (Tønnesen, Oliveira, Johnson and Madsen 2020, Dryad/Zenodo 3981161, CC0) is the **same single whale** already used in T-1767's second plan (for the late-click pause ratio alone: 5.7×, 429 pauses) and in prior buzz/echo studies (`T-1400`, `T-2279`, `T-2473`, `T-2580`, etc.). It has **never** been scored for T-1767's fourth-plan bottom-of-dive comparison (series length, body movement, pause duration) or for whether prey echoes or feeding buzzes distinguish abrupt from announced pauses.

Distinguishing observation: if T-1767's two pause types reflect a real difference in how a hunting whale ends a search train, announced pauses at the bottom of `sw17_196a`'s dives will follow longer series and show less pitch-change movement than abrupt pauses. **Strongest rival:** abrupt pauses might be triggered by prey echoes or feeding attempts (e.g., cutting off a regular train right after detecting prey), rather than being a distinct non-echo stop. Checking `sw17_196a_echo.mat` (`prey_midtime`) and `echo_per_click` in the 5 s before the last click (against shifted windows 15–10 s and 65–60 s earlier), plus excluding buzz-overlapping pauses, separates the prey-echo rival from the two-pause pattern.

Scope limit: all 27 dives come from **one whale** off the Azores. Dives are correlated clusters, not independent animals. This tests within-whale transfer outside `S429C`/`S06` (not population transfer, and no listener or social call is involved).

## Inputs and checksums (verified before scoring)

All four CC0 files from [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c) / [S744A](../../SOURCES.md#s744a-azores-click-trains) (Zenodo record `3981161`, Tønnesen et al. 2020), stored outside the repository:

| File | Top-level field | SHA-256 |
| --- | --- | --- |
| `sw17_196a_data.mat` | `whale` (27 dives: `dive_no`, `CLclean`, `echo_per_click`, `bottom_dist`, `pitch_per_click`, `buzz_start`, `buzz_end`) | `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004` |
| `sw17_196a_dive.mat` | `diving` (27 dives: `dive_start`, `dive_end`, `max_depth`, `depth_data`, `pitch_data`, `depth_fs = 25 Hz`) | `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6` |
| `sw17_196a_echo.mat` | `echo` (27 dives: `dive_no`, `CLclean`, `prey_midtime`, `prey_dist`, `prey_depth`) | `e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf` |
| `sw17_196a_buzz.mat` | `buzz` (108 buzzes: `dive_no`, `start`, `end`, `duration`, `no_cl`, `depth`) | `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2` |

Only field names, array shapes, and `depth_fs` were inspected before freezing this plan. Zero pause counts, ratios, movement values, or echo statistics were inspected.

## Rules and constants (copied from `experiments/late-click/bottom.py` and `move.py`)

1. **Match dives by `dive_no`** (1–27) across `whale`, `diving` (ordered 1–27; verify `dive_start <= CLclean <= dive_end` on every dive and fail closed on mismatch), `echo`, and `buzz`.
2. **Clicks and gaps per dive:** take finite `CLclean`, sort ascending, deduplicate exact ties keeping the first occurrence (and align `echo_per_click` to the same kept indices). Compute consecutive gaps `g = diff(t)`.
   - Usual gap: `0.2 <= g <= 2.5` s.
   - Consecutive usual run length `run[i]` = number of consecutive usual gaps ending at gap `i` (0 if gap `i` is not usual).
   - Pause candidate index `e` (representing the last click `t[e]` before gap `g[e]`):
     - `g[e] >= 3.0` s
     - `e > 6` (so `g[e - 6] .. g[e - 1]` all exist)
     - `run[e - 1] >= 21` (at least 21 consecutive usual gaps immediately preceding the pause).
   - Track exact exclusion counts at each step (non-finite clicks, duplicates, non-pause gaps, `< 21` usual gaps, `e <= 6`, shallow dive, above 80% max depth, vertical speed `>= 0.5` m/s, missing sensor window, ratio abstention).
3. **Depth and bottom-of-dive filter:**
   - Sample `depth(s)` by linear interpolation of `diving[d].depth_data` on the time axis `dive_start + arange(len(depth_data)) / depth_fs` (25 Hz). Verify `t[e]` lies inside `[dive_start, dive_end]`.
   - `max_depth = diving[d].max_depth` (must be `>= 300.0` m).
   - `back = searchsorted(t, t[e] - 20.0)` within the same dive.
   - `speed = abs(depth(t[e]) - depth(t[back])) / max(t[e] - t[back], 1.0)`.
   - Keep `e` iff `max_depth >= 300.0`, `depth(t[e]) >= 0.8 * max_depth`, and `speed < 0.5` m/s.
4. **Pause classification (`last = log(g[e - 1] / median(g[e - 6 : e - 1]))`):**
   - **Announced (`late`):** `log(1.05) < last < log(1.40)`
   - **Abrupt (`even`):** `abs(last) < log(1.02)`
   - **Wide abrupt (`wide`, no-vote sensitivity):** `log(0.95) < last < log(1.02)`
   - Abstain outside these bands.
5. **Movement proxy (`sw17_196a_dive.mat` has `pitch_data` only; no `roll`, `head`, or `Aw`):**
   - Compute `pitch_rate = concat([0.0], abs(diff(pitch_data))) * depth_fs` (pitch units per second at 25 Hz; replace NaNs with 0 only if absent outside the window — exclude any pause where any sample in `[t[e] - 12, t[e]]` is non-finite or out of `[dive_start, dive_end]`).
   - Match `move.py`'s exact windows and log floor:
     `move_diff = log(mean(pitch_rate in [t[e] - 2, t[e]]) + 1e-4) - log(mean(pitch_rate in [t[e] - 12, t[e] - 6]) + 1e-4)`.
     (Window indexing: `a = round((t[e] + w0 - dive_start) * fs)`, `b = round((t[e] + w1 - dive_start) * fs)`, slicing `[a:b]` with `b > a`, matching `move.py`.)
6. **Metrics (all expressed as `announced - abrupt`; percent diff = `100 * (exp(diff) - 1)` for log metrics):**
   - **Primary 1 (`length`):** `log(run[e - 1])`.
   - **Primary 2 (`pitch_move`):** `move_diff` defined above (proxy for `move.py`'s compass-based turning).
   - **Secondary, no vote (`pause`):** `log(g[e])` (pause duration).
   - **Secondary, no vote (`wide`):** repeat Primary 1, Primary 2, and `pause` replacing `even` with `wide`.
   - **Prey-echo rival (`echo`, from `sw17_196a_echo.mat` and `echo_per_click`):**
     - `prey_5s`: binary indicator `1` if any finite `prey_midtime` lies in `[t[e] - 5.0, t[e]]`, else `0`; also report count.
     - `click_echo_5`: binary indicator `1` if `sum(echo_per_click[e - 4 : e + 1]) > 0`, else `0`; also `echo_per_click[e] > 0`.
     - **Shifted baseline controls:** identical `prey_midtime` indicator and count in `[t[e] - 15.0, t[e] - 10.0]` and `[t[e] - 65.0, t[e] - 60.0]` (skipping any pause where the shifted window starts before `dive_start`).
     - **Echo-free & buzz-free sensitivities:** re-score `length`, `pitch_move`, and `pause` restricted to pauses with (a) `prey_5s == 0`, and (b) no buzz interval `[start, end]` in `sw17_196a_buzz.mat` overlapping `[t[e] - 5.0, t[e] + 5.0]` (also report separately how many announced vs abrupt pauses have a buzz starting during `[t[e], t[e] + g[e]]`).

## Uncertainty and decision criteria

- **Unit and resampling:** Primary estimates pool eligible bottom pauses across dives and resample **whole dives** with replacement **10,000 times** using `random.Random(1767)` (computing `mean(announced) - mean(abrupt)` in each draw; skip draws missing either class and report the count of defined draws). Report the **97.5% interval** (`0.0125` and `0.9875` quantiles, matching T-1767's fourth plan), the **leave-one-dive-out** range, and the **equal-dive mean** across dives that contain at least 1 announced and at least 1 abrupt pause (plus how many dives go the predicted direction).
- **Adequate support:** at least **10 announced** AND **10 abrupt** bottom pauses across at least **5 distinct dives** (and at least **9,500** defined bootstrap draws). Otherwise verdict is **undecided (sparse)**.
- **Primary 1 (`length`):** **holds** if the entire 97.5% CI lies above `0%`; **fails** if the upper 97.5% limit lies below `+5%`; else **undecided**.
- **Primary 2 (`pitch_move`):** **holds** if the entire 97.5% CI lies below `0%` AND the point estimate is `<= −5%`; **fails** if the lower 97.5% limit lies above `−5%`; else **undecided**.
- **Overall (`two kinds of pause`):** **holds** only if both Primary 1 and Primary 2 hold; **fails** if either fails; else **undecided**.
- **Prey-echo rival:** flag **echo-confounded** only if `(abrupt − announced)` in `prey_5s` has its entire 97.5% dive-bootstrap CI above `0` AND exceeds both shifted controls (`[-15, -10] s` and `[-65, -60] s`). Otherwise report the observed difference and CI as not establishing echo triggering.

## Verification

- `experiments/azores-two-pauses/score.py`: primary implementation using NumPy/SciPy (stdlib `random.Random(1767)` for exact reproducibility).
- `experiments/azores-two-pauses/check.py`: independent second implementation written without sharing helper functions with `score.py` (plain Python lists, explicit loop run counter, explicit sorted-list median, matching quantiles and SHA-256 verification).
- `experiments/azores-two-pauses/test_score.py`: stdlib unit tests verifying run counts, bottom filter, ratio boundaries, pitch-rate windows, prey-echo shift controls, buzz overlap, and bootstrap edge cases.
- Report the full dive-by-dive table and explicit counterexamples (shortest announced series, longest abrupt series, calmest abrupt pause, most active announced pause, and any abrupt pause with immediate prey echo or buzz).

## Dated coding note (before any outcomes viewed)

- 2026-12-25: While running schema validation, `echo_per_click` and `prey_midtime` were scalar missing values (`NaN`, shape `(1,)`) on dives 17, 21 and 23. Rather than treating missing echogram annotations as zero echoes, dives 17, 21 and 23 are marked `None` (excluded from all echo comparisons and from the no-echo subset) while remaining eligible for the click-time and pitch-rate metrics (`length`, `pitch_move`, `pause`). Zero pause counts or outcomes had been viewed.
