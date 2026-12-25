# Frozen plan · Do the shorter next series and slower post-pause pace after announced pauses survive matching prior series length and removing the denominator bias?

2026-12-25 · @sliday with Gemini · Frozen before scoring any matched counts or outcomes

## Question, closest studies and shared data

Closest studies:
- [What happens after T-1767's announced vs. abrupt pauses?](../../theories/current/after-two-pauses.md) (branch `research/after-two-pauses`, commit `37802ebd7`) reported two consistent **secondary (no-vote)** contrasts across `S429C` bottom-of-dive pauses (`4,774` announced vs `1,288` abrupt):
  - **`next_length` (`announced − abrupt`):** `−12.02%` (97.5% block CI `−18.81%` to `−5.19%`, 55−/21+ of 76 tags).
  - **`signed_pace_shift` (`announced − abrupt`):** `+0.0428` log units (`+0.0179` to `+0.0776`, 20−/55+ of 75 tags), defined as `log(median(g[e+1:e+6]) / median(g[e-6:e-1]))`.
- [T-1767](../../theories/current/late-click.md) ([`experiments/late-click/plan-4.md`](../late-click/plan-4.md), [`bottom.py`](../late-click/bottom.py)) showed announced pauses follow **`+13.1%` longer** prior series (`run[e-1]`) and are **`−14.7%` shorter** pauses (`g[e]`) than abrupt pauses.

Shared data:
- Reuses [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) `clall.txt` (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, 7,559,858 rows, 150 tags, 17 `tag[:4]` year-prefix blocks). Because both secondary leads were **discovered on these same `S429C` tags**, this is an **exploratory rival-elimination / sensitivity check**, NOT an independent confirmation. Confirmation requires tagged sperm whales outside `S429C`.
- Single-whale biosonar timing only; no caller/recipient assignment, social call or listener claim.

## Two sharp rival hypotheses tested here

1. **Regression to the mean for `next_length` (`−12.02%`):**
   Because announced pauses follow `+13.1%` longer series (`run[e-1]`), consecutive bouts that oscillate around a typical length would mechanically make `next_length` shorter after announced pauses even if pause type itself carries zero information.
   - **Test:** Within each tag, 1-to-1 greedily match each abrupt pause to the closest unused announced pause within **`±20%` of `run[e-1]`** (and separately **jointly** within `±20%` of `run[e-1]` AND `±20%` of `g[e]`). If regression to the mean explains `next_length`, the difference will collapse near `0%`.
2. **Selection bias on the denominator for `signed_pace_shift` (`+0.0428`):**
   The classification ratio is `g[e-1] / median(g[e-6:e-1])`. Conditionally selecting a *large* ratio (`1.05`–`1.40`) selects pauses where the denominator `median(g[e-6:e-1])` is slightly **smaller (faster)** than normal by chance — artificially inflating `log(med_post / med_pre)` even if post-pause pace `med_post` is completely unchanged!
   - **Test:** Replace the denominator `median(g[e-6:e-1])` with an **unselected earlier baseline** `med_early = median(g[e-16:e-11])` (requiring `e >= 16` and usual gaps `g[e-16:e-11]` and `g[e+1:e+6]`), and also check **raw denominator shift** `log(med_pre / med_early)` (`announced − abrupt`) directly!
     - If selection bias drives `+0.0428`, then `log(med_pre / med_early)` will be **negative** (roughly `−0.04`), while `clean_pace_shift = log(med_post / med_early)` will collapse near **`0`**!
     - If announced pauses truly trigger a slower post-pause pace, `clean_pace_shift` will remain positive (`> 0`).

## Exact rules and constants

Event extraction and bottom-of-dive filter copied verbatim from [`experiments/after-two-pauses/plan.md`](../after-two-pauses/plan.md) / [`experiments/late-click/bottom.py`](../late-click/bottom.py):
1. Per tag in `clall.txt`: drop non-finite `sss`, sort ascending, keep first `z` on exact `sss` ties. `g = diff(sss)`. Usual gap: `[0.2, 2.5] s`.
2. Pause `e`: `g[e] >= 3.0 s`, `e > 6`, `run[e - 1] >= 21`, `e + 1 < len(sss)`.
3. Dive segmentation: new dive wherever `g > 300.0 s` or `z[1:] < 50.0 m`. Bottom keep: `top[e] >= 300.0`, `z[e] >= 0.8 * top[e]`, `abs(z[e] - z[back]) / max(t[e] - t[back], 1.0) < 0.5` (`back = searchsorted(t, t[e] - 20.0)`), finite `z[e]`, `z[e + 1]`, `z[back]`.
4. Classes (`last = log(g[e - 1] / median(g[e - 6 : e - 1]))`):
   - **Announced:** `log(1.05) < last < log(1.40)`.
   - **Abrupt:** `abs(last) < log(1.02)`.
5. **Primary 1 (`next_length_run_matched`):**
   - Outcome: `log(next_run)` where `next_run >= 1` is consecutive usual gaps starting at `g[e + 1]`.
   - Matching: within each tag, sort abrupt pauses ascending by `run[e - 1]`; match each 1-to-1 to the unused announced pause minimizing `abs(log(run_ann / run_abr))`, requiring `<= log(1.20)`.
   - Also compute **jointly matched** (`abs(log(run_ann / run_abr)) <= log(1.20)` AND `abs(log(g_ann / g_abr)) <= log(1.20)`, minimizing sum of both log distances).
   - Also compute **unmatched `next_length`** as a reproduction check against `−12.02%`.
6. **Primary 2 (`clean_pace_shift`):**
   - Require `e >= 16`, `e + 5 < len(g)`, all 5 gaps `g[e - 16 : e - 11]` usual, all 5 gaps `g[e + 1 : e + 6]` usual.
   - `med_early = median(g[e - 16 : e - 11])`, `med_pre = median(g[e - 6 : e - 1])`, `med_post = median(g[e + 1 : e + 6])`.
   - Primary 2: `clean_pace_shift = log(med_post / med_early)`.
   - Diagnostic decomposition (reported alongside, no vote):
     - `denom_bias = log(med_pre / med_early)` (measures whether selecting a late ratio picks an unusually fast denominator!).
     - `orig_pace_shift = log(med_post / med_pre)` on the same subset.
     - `last_vs_early = log(g[e - 1] / med_early)` (verifies whether the final gap itself is genuinely longer against the unselected baseline).
7. **Aggregation & uncertainty:**
   - Tag-level equal weight across tags with `>= 5` pairs (for matched tests) or `>= 5` announced AND `>= 5` abrupt pauses (for unmatched/clean tests).
   - 10,000 bootstrap draws (`random.Random(1767)`) resampling whole `tag[:4]` year-prefix blocks with replacement; **97.5% CI** (`0.0125` and `0.9875` quantiles), leave-one-block-out range, and `−/+` tag counts.
8. **Decision rules (exploratory rival checks, frozen before scoring):**
   - Adequate support: `>= 20` qualifying tags across `>= 6` blocks and `>= 9,500` defined draws.
   - **Primary 1 (`next_length_run_matched`):** **survives matching** iff upper 97.5% CI `< 0%`, mean `<= −5%`, AND joint-matched mean `< 0%`; **explained by prior length** iff lower 97.5% CI `> −5%`; else **undecided**.
   - **Primary 2 (`clean_pace_shift`):** **survives denominator fix** iff lower 97.5% CI `> 0`, mean `>= +0.02`; **explained by denominator bias** iff upper 97.5% CI `< +0.02`; else **undecided**.

## Verification

- `experiments/next-length-matched/score.py`: primary implementation.
- `experiments/next-length-matched/check.py`: independent second implementation without shared helpers.
- `experiments/next-length-matched/test_score.py`: unit tests covering run-length matching, joint matching, clean pace shift, denominator bias decomposition, and bootstrap.
