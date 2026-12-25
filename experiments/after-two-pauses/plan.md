# Frozen plan · What happens *after* T-1767's announced vs. abrupt bottom-of-dive pauses?

2026-12-25 · @sliday with Gemini · Frozen before inspecting any post-pause counts or outcomes

## Question, closest studies and shared data

Closest studies:
- [T-1767](../../theories/current/late-click.md) ([`experiments/late-click/plan-4.md`](../late-click/plan-4.md), [`bottom.py`](../late-click/bottom.py)) showed that at the bottom of a dive, **announced** pauses (last gap 5–40% longer than the prior five-gap median) follow longer click series (`+13.1%`, 97.5% CI `+7.1%` to `+20.6%`), show less body turning before the last click (`−11.6%`, `−16.4%` to `−5.6%`) and are shorter (`−14.7%`, `−18.4%` to `−9.8%`) than **abrupt** pauses (last gap within ±2%). T-1767's fifth plan did not support air-only refills as the separator, leaving open what differs between the two pause types.
- [Two kinds of pause on one Azores whale](../../theories/current/azores-two-pauses.md) (branch `research/azores-two-pauses` on `sw17_196a`) was undecided on series length and pitch movement (120 announced vs 14 abrupt bottom pauses) and found no evidence that prey echoes triggered abrupt pauses.

Shared data:
- Primary panel: [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, 7,559,858 rows, 150 tags, 17 `tag[:4]` year-prefix blocks: `pm10`, `pm13`, `sw01`, `sw02`, `sw03`, `sw05`, `sw08`, `sw09`, `sw10`, `sw14`, `sw15`, `sw16`, `sw17`, `sw18`, `sw19`, `sw20`, `sw21`). These tags were already examined for *pre-pause* length and pause duration in T-1767; **post-pause pace jumps, vertical speed during the pause and next-train continuation have never been scored on these pauses**.
- Separate out-of-archive single-whale check: [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c) / [S744A](../../SOURCES.md#s744a-azores-click-trains) `sw17_196a_data.mat` (`8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`) and `sw17_196a_dive.mat` (`64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6`), Tønnesen, Oliveira, Johnson and Madsen (2020), CC0.

Distinguishing observation: if announced pauses are routine resets inside steady searching while abrupt pauses mark a shift in behavior or context, then **after** an abrupt pause (even at matched pause duration), the whale should show a **larger change in click pace** across the pause and **faster vertical movement** during the pause.

Scope limit: single-whale biosonar timing only; no caller/recipient assignment, social call or listener claim.

## Exact rules and constants (event selection copied verbatim from `experiments/late-click/bottom.py`)

1. **Per-tag clicks (`clall.txt`):** space-delimited R table with row name in column 0 and columns `"sss"` (float seconds), `"tag"` (string), `"z"` (float depth in m). Drop non-finite `sss`. Sort ascending by `sss` (stable sort) and deduplicate exact `sss` ties keeping the first `z`.
2. **Gaps and usual run:** `g = diff(sss)`. Usual gap: `0.2 <= g <= 2.5` s. `run[i]` is the number of consecutive usual gaps ending at gap index `i` (0 otherwise).
3. **Pause trigger (`e`):** `g[e] >= 3.0` s, `e > 6`, `run[e - 1] >= 21`, and `e + 1 < len(sss)` (so a post-pause click exists).
4. **Dive segmentation and bottom filter (`S429C`):**
   - New dive wherever `g > 300.0` s or `z[1:] < 50.0` m; `top[k] = max(finite z)` within dive containing click `k`.
   - `back = searchsorted(t, t[e] - 20.0)` within the same tag; `speed = abs(z[e] - z[back]) / max(t[e] - t[back], 1.0)`.
   - Keep `e` iff `top[e] >= 300.0`, `z[e] >= 0.8 * top[e]`, `speed < 0.5` m/s, and both `z[e]` and `z[e + 1]` are finite (and `z[back]` is finite).
   - For the separate `sw17_196a` check, use its per-dive `dive_no` (1–27), `diving.max_depth >= 300.0`, and linear interpolation of 25 Hz `depth_data` as in `experiments/azores-two-pauses/plan.md`.
5. **Pause class (`last = log(g[e - 1] / median(g[e - 6 : e - 1]))`):**
   - **Announced (`late`):** `log(1.05) < last < log(1.40)`.
   - **Abrupt (`even`):** `abs(last) < log(1.02)`.
   - **Wide abrupt (`wide`, no-vote sensitivity):** `log(0.95) < last < log(1.02)`.
   - Abstain outside these bands.
6. **Post-pause outcomes (all scored as `announced − abrupt`):**
   - **Primary 1 (`pace_jump`):** requires `e + 5 < len(g)` and all 5 post-pause gaps `g[e + 1 : e + 6]` to be usual (`[0.2, 2.5]` s).
     `pace_jump = abs(log(median(g[e + 1 : e + 6]) / median(g[e - 6 : e - 1])))`.
     (Predicted: `announced − abrupt < 0`.)
   - **Primary 2 (`pause_vspeed`):** requires finite `z[e]` and `z[e + 1]`.
     `pause_vspeed = log(abs(z[e + 1] - z[e]) / g[e] + 1e-3)`.
     Dividing by `g[e]` removes the mechanical effect of longer abrupt pauses covering more vertical distance. (Predicted: `announced − abrupt < 0`.)
   - **Secondary (no vote):**
     - `resume_21`: `1` if at least 21 consecutive usual gaps immediately follow `g[e]` (starting at `g[e + 1]`), else `0` (requiring `e + 21 < len(g)`).
     - `next_length`: `log(next_run)` among pauses where `next_run >= 1` (number of consecutive usual gaps immediately following `g[e]`, before the next non-usual gap or tag end).
     - `signed_pace_shift`: `log(median(g[e + 1 : e + 6]) / median(g[e - 6 : e - 1]))` (same eligibility as `pace_jump`).
7. **Controls (frozen before scoring):**
   - **Pause-duration-matched sensitivity:** Within each tag and metric, sort abrupt pauses ascending by `g[e]` and greedily match each 1-to-1 to the closest-duration unused announced pause with `abs(log(g_ann / g_abr)) <= log(1.20)` (`±20%`). Report `mean(announced) - mean(abrupt)` over matched pairs per tag (`>= 5` pairs required per tag).
   - **10-clicks-earlier placebo:** On the exact same eligible bottom pauses with `e >= 16` (and usual `g[e - 16 : e - 10]`), replace `last` with `log(g[e - 11] / median(g[e - 16 : e - 11]))` and compute the exact same tag-level contrast.
   - **Wide abrupt sensitivity:** Repeat Primaries 1 and 2 replacing `even` with `wide`.

## Aggregation, uncertainty and decision rules

- **Tag-level aggregation (`S429C`):** include a tag in a metric iff it has `>= 5` announced and `>= 5` abrupt eligible pauses for that metric (matching `bottom.py`). Each qualifying tag contributes `mean(announced) − mean(abrupt)` with equal weight per tag.
- **Bootstrap:** resample whole `tag[:4]` year-prefix blocks with replacement **10,000 times** using `random.Random(1767)` (computing the tag-weighted mean of sampled blocks; skip empty draws). Report the **97.5% CI** (`0.0125` and `0.9875` linear-interpolated quantiles), leave-one-block-out range, and count of tags with `< 0` (predicted direction).
- **Adequate support (`S429C`):** `>= 20` qualifying tags across `>= 6` year-prefix blocks and `>= 9,500` defined bootstrap draws. Otherwise `undecided (sparse)`.
- **Primary 1 (`pace_jump`, log-gap units):**
  - **holds** iff upper 97.5% CI `< 0`, mean `<= −0.01`, point estimate is more negative than the 10-clicks-earlier placebo, AND pause-duration-matched mean `< 0`.
  - **fails** iff lower 97.5% CI `> −0.005`.
  - else **undecided**.
- **Primary 2 (`pause_vspeed`, converted via `100 * (exp(x) - 1)`):**
  - **holds** iff upper 97.5% CI `< 0%`, mean `<= −5%`, point estimate is more negative than the 10-clicks-earlier placebo, AND pause-duration-matched mean `< 0%`.
  - **fails** iff lower 97.5% CI `> −5%`.
  - else **undecided**.
- **Out-of-archive `sw17_196a` check:** report dive-cluster 97.5% CI across all classified bottom pauses (single whale, no tag threshold).

## Verification

- `experiments/after-two-pauses/score.py`: primary implementation (`--azores` optional flag for `sw17_196a`).
- `experiments/after-two-pauses/check.py`: independent second implementation without shared helpers.
- `experiments/after-two-pauses/test_score.py`: unit tests covering run counter, bottom filter, pace jump, pause vertical speed, duration matching, 10-back placebo, and bootstrap.
- Report full exclusion counts, block-by-block breakdown, and concrete counterexamples.
