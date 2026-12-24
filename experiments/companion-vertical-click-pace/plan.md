# Plan: Does a companion's vertical velocity predict a paired whale's next 30-second echolocation click pace?

**Status:** Frozen before computing any vertical-velocity-to-click-pace correlation or forecast error on `S429C`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/companion-vertical-click-pace`

## Closest result, shared encounters, and distinguishing observation

Closest results are [T-227](../../theories/failed/vertical-pace.md) / [T-1581](https://github.com/DenisSergeevitch/whales2human/pull/1581) (the reverse direction: whether clicks predict the other whale's vertical travel), [T-2003](https://github.com/DenisSergeevitch/whales2human/pull/2003) (dive-level shared hunting pace explained partly by shared depth), and [T-2446](https://github.com/DenisSergeevitch/whales2human/pull/2446) (cross-whale search-click irregularity coupling on these same 8 paired `S429C` dates, where concurrent/future placebos crushed the past cue). All 8 paired dates (`2014-04-29`, `2015-03-02`, `2015-03-19`, `2015-03-31`, `2015-04-01`, `2018-05-20`, `2019-08-29`, `2021-08-03`) are reused from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), so this test is **exploratory**. The distinguishing observation is using companion A's **pressure-derived vertical velocity** (`dz_A(k)` in m/s — which cannot acoustically bleed across hydrophones into B's click intervals) to forecast listener B's **next 30-second median log inter-click interval** (`med_log_ici(B, k+1)`), beyond B's own prior click pace, irregularity, depth, and vertical speed, and requiring `dz_A(k)` to beat both a 500-shift circular null and a **strictly-future** placebo `dz_A(k+2)` (30–60 s after `B_{k+1}`).

## Competing explanations

1. **Acoustic-spatial tracking of a diving/rising companion (listener hypothesis):** If listener B tracks a companion's vertical movement (via Doppler, echo-depth cues, or acoustic intensity changes) and adjusts its own biosonar range/click pace in anticipation, `dz_A(k)` reduces LODO MSE for `med_log_ici(B, k+1)` beyond B's own state, beats circular shifts (`p_shift <= 0.05`), and beats the strictly-future placebo `dz_A(k+2)`.
2. **Shared dive phase / no directed response (strongest rival):** Two whales diving together share a dive cycle, so either `dz_A(k)` adds nothing beyond B's own depth, vertical speed, and prior pace, or the strictly-future bin `dz_A(k+2)` predicts `med_log_ici(B, k+1)` at least as strongly as the past bin `dz_A(k)`.

## Pinned input, pair clocks, and bin rules

- **S429C** (`clall.txt`, Marques et al. 2024 supplement `f35af43`): SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` (outside Git, verified before scoring).
- **Exact 10 pairs across 8 dates** and `sw15_078c` `SKIP = 16346.25` s identical to [T-2446](https://github.com/DenisSergeevitch/whales2human/pull/2446) (`experiments/next_click.py` `EXACT` offsets).
- Deduplicate timestamps per tag, align tag 2 to tag 1's clock, remove all clicks within `<= 0.15` s of a click on the paired tag, and partition overlap into `30.0` s bins requiring `>= 8` clicks, `>= 6` regular ICIs in `[0.25, 2.50]` s, and finite `z`.
- Per valid bin: `med_log_ici = median(ln(g))`, `irr = P75(ln(g)) - P25(ln(g))`, `med_z = median(z)`, `dz = (z[-1] - z[0]) / (t[-1] - t[0])`.
- Retain all directed `(A_k, B_k -> B_{k+1})` opportunities (`n = 6,958` across 8 dates).

## Forecast models, uncertainty, and controls

Leave-One-Date-Out (LODO) ridge regression (`lambda = 1.0`, features standardized on training dates only, unpenalized intercept):
- **M0 (listener history):** intercept + `med_log_ici(B, k)` + `irr(B, k)` + `med_z(B, k)` + `dz(B, k)`.
- **M1 (full):** M0 + `dz(A, k)`.
- **Primary score:** Equal-date mean MSE reduction `ΔMSE = mean_d(MSE_M0,d - MSE_M1,d)` and relative gain `ΔMSE / mean_d(MSE_M0,d)`.
- **Uncertainty & significance:** Exact one-sided date sign-flip permutation test (`2^8 = 256` flips, `α = 0.025`) and 10,000-resample date-cluster bootstrap 95% CI (seed `20261224`).
- **Pre-specified controls:**
  1. Circular time-shift null (500 shifts `>= 10` bins / `>= 5` min per pair-direction, seed `20261224`).
  2. **Strictly-future placebo (`dz(A, k+2)`):** On the matched subset where `A` is also valid at `k + 2`, compare `ΔMSE(dz_A,k)` vs `ΔMSE(dz_A,k+2)` (also report concurrent `dz(A, k+1)` for completeness).
  3. Dominant-date deletion (`2019-08-29`, Norway).

## Frozen verdict criteria

- **Supported (exploratory):** `ΔMSE > 0`, exact `p <= 0.025`, `>= 7/8` folds with consistent sign on `beta_A`, positive without `2019-08-29`, `p_shift <= 0.05`, AND `ΔMSE(dz_A,k) > ΔMSE(dz_A,k+2)` on the matched strictly-future subset.
- **Not supported (failed prediction):** Fails any gate above AND (95% upper bound on relative gain `< 2.0%` or `ΔMSE <= 0` or beaten by shift/future placebo).
- **Inconclusive:** Otherwise.

## Verification

Write primary scorer (`experiments/companion-vertical-click-pace/score.py`, NumPy/pandas) with `--self-test` and an independent pure-Python stdlib checker (`experiments/companion-vertical-click-pace/check.py`, zero shared code) verifying SHA-256, `n = 6,958`, LODO `ΔMSE`, and exact `p` to `< 1e-9`.
