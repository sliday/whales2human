# Continuous lateness dose-response and final-gap specificity for next series length

**Date:** 2026-12-25 · **Owner:** `@sliday` with Gemini · **Branch:** `research/lateness-dose-response`
**Status:** Frozen before scoring (exploratory dose-response check on reused `S429C` tags; directional out-of-archive check on `sw17_196a`).

## Closest result, shared encounters, and distinguishing observation

- **Closest prior work:** Our contributor-branch checks [`research/buzz-or-pause-after`](https://github.com/sliday/whales2human/tree/research/buzz-or-pause-after) (`9fb6b6eda`), [`research/dive-stage-next-length`](https://github.com/sliday/whales2human/tree/research/dive-stage-next-length) (`cf967c332`), and [`research/next-length-matched`](https://github.com/sliday/whales2human/tree/research/next-length-matched) (`5a6daa227`), following [T-1767](../../theories/current/late-click.md) (`@boris-timofeenko`, `#1767`). Those compared only two discrete lateness bins (`1.05 < r < 1.40` vs `|log r| < log(1.02)`) and found pause-terminated next series were `−14.07%` shorter (`−9.69%` after matching both `run_pre` and `g_pause`).
- **Shared encounters / prior viewing:** Reuses the same `S429C` tags (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `7,559,858` rows, `150` tags, `17` `tag[:4]` blocks; Marques et al. and original tagging teams) — **exploratory, not independent confirmation**. Secondary directional check uses `sw17_196a` (Azores 2017, `S744A` / `S-AZORES-ECHO`, Zenodo `3981161`, cached `.mat` files, no vote).
- **Strongest competing explanations:**
  1. **Threshold / binning artifact:** the `−14.07%` / `−9.69%` difference only appears at `1.05–1.40` vs `±2%` and does not scale monotonically across the full lateness range.
  2. **General pre-pause irregularity (not final-gap specific, or symmetric `|ll|`):** either the penultimate gap `g[e-2]` predicts shorter `next_run` just as strongly as the final gap `g[e-1]`, or *both* early (`r < 0.98`) and late (`r > 1.05`) gaps precede shorter next series (a `V`-shape in `|log r|`).
- **Distinguishing observation:** A genuine continuous final-gap lateness signal yields (a) a negative partial slope `beta_last_adj` of `log(next_run)` on `log(g[e-1]/med_pre)` controlling for `log(run_pre)` and `log(g_pause)`, and (b) a more negative slope for the final gap `ll_last` than for the penultimate gap `ll_prev` (`beta_last - beta_prev < 0`).

## Whole method (fixed before scoring)

### 1. Event definitions (`S429C`, bottom-of-dive pauses across ALL lateness values)

- Input: `clall.txt` (SHA-256 verified). Drop non-finite `sss`, sort per tag by `sss`, keep first row for duplicate `sss`.
- Gaps `g = diff(t)`. Usual clicking: `0.2 <= g <= 2.5 s`. Pause: `g[e] >= 3.0 s`.
- Require `e > 7` (so `g[e-7:e-2]` exists for the penultimate-gap placebo), `e + 1 < len(t)`, `runs[e-1] >= 21`.
- Dive split: `new_dive = (g > 300.0) | (z[1:] < 50.0)`, `did = [0, *cumsum(new_dive)]`.
- Bottom of dive: `dmax >= 300.0 m`, `z[e]` and `z[e+1]` finite, `z[e] >= 0.8 * dmax`, `|vspeed| < 0.5 m/s` over `[t[e]-20, t[e]]`.
- Forward usual run `nr >= 1`, `next_len = log(nr)`, `end_idx = e + 1 + nr`:
  - `end_kind = "record_end"` if `end_idx >= len(g)`, `"buzz"` if `g[end_idx] < 0.2`, `"pause"` if `g[end_idx] > 2.5`.
- Lateness ratios:
  - `r_last = g[e-1] / median(g[e-6:e-1])`, `ll_last = log(r_last)`.
  - `r_prev = g[e-2] / median(g[e-7:e-2])`, `ll_prev = log(r_prev)`.

### 2. Two primary tests (`S429C`, pause-terminated `end_kind == "pause"`, Bonferroni 97.5% block CIs)

- Fit OLS **within each tag** (requiring `>= 20` events and a non-singular design matrix, `det/cond` checked via least-squares `np.linalg.lstsq`):
  - **Primary 1 (`beta_last_adj`):** model `next_len ~ 1 + ll_last + log(run_pre) + log(g_pause)` restricted to `|ll_last| <= log(2.0)`. Outcome = coefficient on `ll_last`.
  - **Primary 2 (`beta_last_minus_prev`):** model `next_len ~ 1 + ll_last + ll_prev + log(run_pre) + log(g_pause)` restricted to `|ll_last| <= log(2.0)` AND `|ll_prev| <= log(2.0)`. Outcome = `coef(ll_last) - coef(ll_prev)`.
- Unweighted mean across qualifying tags; `10,000` cluster-bootstrap draws over `tag[:4]` blocks (`random.Random(1767)`), two-sided Bonferroni 97.5% quantiles `[0.0125, 0.9875]`, LODO range, tag sign counts. Support floor: `>= 20` tags, `>= 6` blocks, `>= 9,500` defined draws; otherwise `undecided (sparse)`.
- **Decision rules:**
  - **Primary 1:** `continuous negative dose-response` if CI upper `< 0` AND est `<= −0.10`; `no -0.10 dose-response` if CI lower `> −0.10`; else `undecided`.
  - **Primary 2:** `final-gap specific` if CI upper `< 0` AND est `<= −0.10`; `not final-gap specific` if CI lower `> −0.10`; else `undecided`.

### 3. No-vote diagnostics and sensitivities

1. **6-bin dose-response profile** (pause-terminated `end_kind == "pause"`, tag-averaged `next_len − mean_even` for tags with `>= 5` events in `even` and `>= 1` in the target bin): `early` (`r < 0.98`), `even` ref (`0.98 <= r <= 1.02`), `mild_late` (`1.02 < r <= 1.05`), `announced` (`1.05 < r < 1.40`), `very_late` (`1.40 <= r <= 2.00`), `extreme_late` (`r > 2.00`).
2. **Symmetric jitter vs. signed lateness:** within-tag OLS `next_len ~ 1 + ll_last + |ll_last| + log(run_pre) + log(g_pause)` (`|ll_last| <= log(2.0)`), reporting both `coef(ll_last)` and `coef(|ll_last|)`.
3. Joint coefficients `coef(log(run_pre))` and `coef(log(g_pause))` from Primary 1, plus `coef(ll_last)` and `coef(ll_prev)` separately from Primary 2.
4. **All-endings sensitivity** (`end_kind != "record_end"`, including buzzes) for Primary 1 and Primary 2.
5. **Unrestricted `ll_last`** sensitivity (no `log(2.0)` trim) for Primary 1.
6. **Out-of-archive `sw17_196a`** (Azores 2017, `1` whale, no vote): `beta_last_adj`, `beta_last_minus_prev`, and pooled 6-bin medians for `end_kind == "pause"`.

## Units, verification, and limits

- Single-whale biosonar timing only; no caller/recipient assignment, no listener claim, no discovery/progress-bar change.
- Verify with unit tests (`test_score.py`) covering `ll_last` / `ll_prev` indexing, exact multivariate OLS recovery (signed vs. `|ll|` vs. `ll_prev` null), and trimming, plus an independent plain-Python checker (`check.py`) with zero imports from `score.py` implementing Gaussian elimination OLS and matching both primary tests identically.
