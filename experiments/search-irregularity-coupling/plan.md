# Plan: Does a companion's irregular echolocation clicking predict irregularity in a paired whale's next 30 seconds?

**Status:** Frozen before computing any irregularity correlation or forecast error on `S429C`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/search-irregularity-coupling`

## Closest result, shared encounters, and distinguishing observation

Closest results are [T-429 (`next_click.py`)](../../theories/failed/next-click.md) and [T-775](../../theories/failed/pace-transfer.md) (mean/median click pace transfer across paired tags), [T-568](https://github.com/DenisSergeevitch/whales2human/pull/568) (uneven search clicks on 4 dates), and [T-1712](../../theories/current/course-error.md) / [T-1896](../../theories/failed/delaware-braking.md) (irregular clicks predicting vertical course). All 8 paired deployment dates (`2014-04-29`, `2015-03-02`, `2015-03-19`, `2015-03-31`, `2015-04-01`, `2018-05-20`, `2019-08-29`, `2021-08-03`) are reused from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), so this test is **exploratory**. The distinguishing observation is whether companion A's **within-bin search-click irregularity** (`IQR(ln(ICI))` over 30 s, capturing target-locking / prey-tracking modulation) reduces leave-one-date-out MSE when forecasting companion B's **next 30-second irregularity** (`irr(B, t+1)`), strictly after removing all cross-tag shared clicks (`<= 0.15` s), beyond B's own prior irregularity, median pace, depth, and vertical speed, and beating both a circular time-shift null and a future-bin placebo (`irr(A, t+1)`).

## Competing explanations

1. **Foraging-mode / prey-tracking contagion (listener hypothesis):** When companion A shifts from steady cruising clicks (`low IQR(ln ICI)`) to irregular prey-tracking clicks (`high IQR(ln ICI)`), listener B hears the change and shifts its own search clicking toward higher irregularity in the next 30 s (`beta_A > 0`), beating circular time shifts and the concurrent/future bin `A_{t+1}`.
2. **Shared dive phase / prey patch (strongest rival):** Two whales diving together encounter the same foraging layer at the same time. Under this rival, `irr(A, t)` adds nothing beyond B's own prior state (`irr(B, t)`, pace, depth, vertical speed), or `irr(A, t+1)` (concurrent with the target!) predicts `irr(B, t+1)` at least as strongly as `irr(A, t)`.

## Pinned input and pair clocks

- **S429C** (`clall.txt`, Marques et al. 2024 supplement `f35af43` / multi-site tag teams): SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` (kept outside Git, verified before scoring).
- **Verified `EXACT` inter-tag offsets** from [`experiments/next_click.py`](../next_click.py) (seconds added to second tag to align with first):
  - `2014-04-29`: `sw14_119a` / `sw14_119b` (+1870.17)
  - `2015-03-02`: `sw15_061b` / `sw15_061c` (+3833.84)
  - `2015-03-19`: `sw15_078a` / `sw15_078b` (+1224.22), `sw15_078a` / `sw15_078c` (+2466.84, `078c < 16346.25`), `sw15_078c` / `sw15_078d` (+586.55, `078c > 16346.25`) — all pooled under one date `2015-03-19`
  - `2015-03-31`: `sw15_090a` / `sw15_090b` (+1449.72)
  - `2015-04-01`: `sw15_091a` / `sw15_091b` (+2011.47)
  - `2018-05-20`: `sw18_140a` / `sw18_140b` (+2093.46)
  - `2019-08-29`: `sw19_241a` / `sw19_241b` (+4230.11)
  - `2021-08-03`: `sw21_215a` / `sw21_215b` (+13570.05)

## Shared-click screen and bin definitions

1. Deduplicate identical timestamps per tag (`np.unique` on `sss`, keeping corresponding `z`).
2. Align second tag onto first tag's clock using the offset above.
3. **Strict cross-tag shared-click screen:** Remove any click on tag 1 that lies within `<= 0.15` s of any click on tag 2, and symmetrically remove any click on tag 2 within `<= 0.15` s of any click on tag 1.
4. Partition the overlap span `[max(t_start1, t_start2), min(t_end1, t_end2)]` into non-overlapping `30.0` s bins `k = 0, 1, ...`.
5. A bin `k` is **valid** for a whale if it contains `>= 8` retained clicks, `>= 6` consecutive intervals `g` in `[0.25, 2.50]` s, and finite depths `z`. For each valid bin, compute:
   - `irr = P75(ln(g)) - P25(ln(g))` (interquartile range of log regular ICIs, using linear percentile interpolation),
   - `med_log_ici = median(ln(g))`,
   - `med_z = median(z)`,
   - `dz = (z[-1] - z[0]) / (t[-1] - t[0])` (m/s).
6. For both directions (`A -> B` and `B -> A`), retain every bin `k` where `A` is valid at `k`, `B` is valid at `k`, and `B` is valid at `k + 1`. Blinded pre-scoring counts yield **6,943 directed opportunities across 8 dates**.

## Forecast models, uncertainty, and controls

Leave-One-Date-Out (LODO) ridge regression (`lambda = 1.0`, features standardized on training dates only, unpenalized intercept):
- **M0 (listener history):** intercept + `irr(B, k)` + `med_log_ici(B, k)` + `med_z(B, k)` + `dz(B, k)`.
- **M1 (full):** M0 + `irr(A, k)`.
- **Primary score:** Equal-date mean MSE reduction `ΔMSE = mean_d(MSE_M0,d - MSE_M1,d)` and relative gain `ΔMSE / mean_d(MSE_M0,d)`.
- **Uncertainty & significance:** Exact one-sided date sign-flip permutation test (`2^8 = 256` flips, `α = 0.025`) and 10,000-resample date-cluster bootstrap 95% CI (seed `20261224`).
- **Pre-specified controls:**
  1. **Circular time-shift null (500 shifts, seed `20261224`):** Circularly shift each pair's `irr(A, k)` series by a random offset of at least `10` bins (`>= 5` min) within its valid bins, preserving autocorrelation while breaking real-time synchrony.
  2. **Future/concurrent placebo (`irr(A, k+1)`):** On the matched subset where `A` is also valid at `k + 1`, compare `ΔMSE(A_k)` against `ΔMSE(A_{k+1})`.
  3. **Dominant-date deletion:** Drop `2019-08-29` (Norway, 2,046 opportunities) and report leave-one-date-out across all 8 dates.

## Frozen verdict criteria

- **Supported (exploratory):** `ΔMSE > 0`, exact `p <= 0.025`, positive `beta_A` in `>= 7/8` folds, positive without `2019-08-29`, beats circular-shift null (`p_shift <= 0.05`), AND `ΔMSE(A_k) > ΔMSE(A_{k+1})` on the matched future-bin subset.
- **Not supported (failed prediction):** Fails any gate above AND the 95% date-bootstrap upper bound on relative MSE gain is `< 2.0%` (or `ΔMSE <= 0` or beaten by the shift/future placebo).
- **Inconclusive:** Neither supported nor bounded below 2.0%.

## Verification

Write a primary scorer (`experiments/search-irregularity-coupling/score.py`, NumPy/pandas) with `--self-test` and a completely independent pure-Python stdlib checker (`experiments/search-irregularity-coupling/check.py`, zero shared code, no NumPy/pandas) verifying SHA-256, directed opportunity count (`6,943`), LODO `ΔMSE`, and exact `p` to `< 1e-9`.

## Dated post-review note (2026-12-24)

- **Opportunity count (`6,943` vs `6,958`):** The blinded pre-scoring count (`6,943`) set the 30 s overlap limits `[t0, t1]` from the aligned click streams *before* shared-click removal, whereas `score.py` and `check.py` set `[t0, t1]` *after* shared-click removal (`6,958` opportunities). Both variants are now reported in `score.py`: pre-filter limits give primary `+2.24%` (*p* = .00391) and matched past `+2.43%` vs concurrent `+24.16%`, so the verdict (`NOT_SUPPORTED`) is unchanged.
- **Offline filter note:** The `±0.15` s cross-tag shared-click screen is an offline whole-recording filter (not strictly prediction-time causal at bin boundaries).
- **Post hoc addition:** Committed the strictly-future `A_{k+2}` check (`n = 6,575`) to `score.py` as post hoc.
