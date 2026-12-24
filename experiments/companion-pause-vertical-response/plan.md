# Plan: Does a companion's foraging pause / buzz silence predict a paired whale's next 30-second vertical movement?

**Status:** Frozen before computing any vertical-response correlation or forecast error on `S429C`.
**Owner:** @kviz781
**Date:** 2026-12-24
**Branch:** `research/companion-pause-vertical-response`

## Closest result, shared encounters, and distinguishing observation

Closest results are [T-2446](https://github.com/DenisSergeevitch/whales2human/pull/2446) (companion search-click irregularity failed concurrent/future placebos on the same 8 paired `S429C` dates), [T-2454](https://github.com/DenisSergeevitch/whales2human/pull/2454) (companion vertical velocity added no gain to listener click pace on the same 8 dates), [T-1804](../../theories/failed/social-brake.md) (companion late click did not forecast abrupt listener pauses), and [T-1896](../../theories/failed/delaware-braking.md) (vertical travel after irregular spacing on two Delaware dates). All 8 paired deployment dates (`2014-04-29`, `2015-03-02`, `2015-03-19`, `2015-03-31`, `2015-04-01`, `2018-05-20`, `2019-08-29`, `2021-08-03`) are reused from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), so this test is **exploratory** (retrospective reuse, not independent biological replication). The distinguishing observation is whether companion A's **echolocation pause / buzz-silence cue** in 30-second bin `k` (`pause_A(k)` = fraction of inter-click time in bin `k` spent in gaps `>= 5.0 s`, which in `S429C` `clall.txt` captures foraging buzzes and search-train pauses) improves out-of-date LODO forecasts of listener B's **next 30-second vertical maneuver (`|dz_B(k+1) - dz_B(k)|`, primary P1)** or **signed vertical velocity (`dz_B(k+1)`, secondary P2)**, using `experiments/next_click.py`'s exact-run shared-click filter (avoiding the `±0.15 s` click-thinning fault exposed in `T-2454`), strictly beyond B's own prior kinematics and click pace, and beating both a circular time-shift null and concurrent/strictly-future placebos (`pause_A(k+1)`, `pause_A(k+2)`).

## Competing explanations

1. **Foraging-cue eavesdropping (listener response hypothesis):** When companion A pauses regular clicking (typically entering a feeding buzz, `pause_A(k) > 0`), listener B hears the foraging event and alters its vertical trajectory in the next 30 seconds (`P1`: larger vertical speed change `|dz_B(k+1) - dz_B(k)|` or vertical adjustment `P2`), reducing LODO forecast MSE beyond B's own prior state and beating both circular time shifts and the strictly-future placebo `pause_A(k+2)`.
2. **Independent foraging / shared prey layer (strongest rival):** Two whales diving in the same prey layer either do not respond vertically to each other's pauses (`ΔMSE <= 0`, bounded null) or co-vary symmetrically through shared habitat/dive phase, in which case concurrent `pause_A(k+1)` or strictly-future `pause_A(k+2)` predicts B's vertical movement at least as strongly as past `pause_A(k)`.

## Pinned input, pair clocks, and exact-run shared-click screen

- **S429C** (`clall.txt`, Marques et al. 2024 supplement `f35af43` / multi-site tag teams): SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` (kept outside Git, verified before scoring).
- **Verified `EXACT` inter-tag offsets** copied from [`experiments/next_click.py`](../next_click.py) (seconds added to second tag to align with first):
  - `2014-04-29`: `sw14_119a` / `sw14_119b` (`+1870.17`)
  - `2015-03-02`: `sw15_061b` / `sw15_061c` (`+3833.84`)
  - `2015-03-19`: `sw15_078a` / `sw15_078b` (`+1224.22`), `sw15_078a` / `sw15_078c` (`+2466.84`, `078c < 16346.25`), `sw15_078c` / `sw15_078d` (`+586.55`, `078c > 16346.25`) — pooled under one date `2015-03-19`
  - `2015-03-31`: `sw15_090a` / `sw15_090b` (`+1449.72`)
  - `2015-04-01`: `sw15_091a` / `sw15_091b` (`+2011.47`)
  - `2018-05-20`: `sw18_140a` / `sw18_140b` (`+2093.46`)
  - `2019-08-29`: `sw19_241a` / `sw19_241b` (`+4230.11`)
  - `2021-08-03`: `sw21_215a` / `sw21_215b` (`+13570.05`)
- **Exact-run shared-click screen** (copied from `shared()` in `experiments/next_click.py`, offline whole-recording filter):
  1. Deduplicate identical timestamps per tag (`np.unique` on `sss`, keeping corresponding `z`).
  2. Align second tag onto first tag's clock using the offset above.
  3. Remove clicks of tag 1 that belong to a run of `>= 4` consecutive inter-click gaps matched on tag 2 within `tol = 0.002 s` and absolute start offset `< 2.5 s` (search steps `-9..+9` around `searchsorted`), and symmetrically remove matched-run clicks of tag 2. This removes cross-tag echo/duplicate trains without the ~36% accidental click thinning caused by `±0.15 s` nearest-click deletion.

## Bin definitions and endpoints

1. Set the overlap span `[t0, t1] = [max(t_start1, t_start2), min(t_end1, t_end2)]` from the retained click streams *after* exact-run shared-click removal, and partition into non-overlapping `30.0 s` bins `k = 0, 1, ..., floor((t1 - t0) / 30) - 1`.
2. A bin `k` is **valid for kinematic target/history (listener B)** if it contains `>= 6` retained clicks, finite depths `z`, span `t[-1] - t[0] >= 10.0 s`, and `>= 4` regular gaps in `[0.25, 2.50] s`. Compute:
   - `dz = (z[-1] - z[0]) / (t[-1] - t[0])` (m/s, positive = descending),
   - `med_z = median(z)` (m),
   - `med_log_ici = median(ln(g_reg))`,
   - `pause_frac = sum(g[g >= 5.0]) / 30.0` (fraction of bin `k` spent in `>= 5.0 s` silences among consecutive clicks inside bin `k`; `0.0` if no gap `>= 5.0 s`).
3. A bin `k` is **valid for companion cue (sender A)** if it contains `>= 2` retained clicks (so A is actively present in bin `k`, allowing long `>= 5.0 s` pauses/buzzes inside the 30 s bin without discarding pause-rich bins!) and finite `z`. Compute:
   - `pause_A = min(1.0, sum(g[g >= 5.0]) / 30.0)` (also record binary `has_pause_A = 1` if any `g >= 5.0 s` in bin `k`, else `0`, and `dz_A` when span `>= 10.0 s`).
4. For both directions (`A -> B` and `B -> A`), retain every bin `k` where `A` is valid at `k`, `B` is valid at `k`, and `B` is valid at `k + 1`.
   - **Primary endpoint P1 (vertical maneuver magnitude):** `y1 = |dz_B(k+1) - dz_B(k)|` (m/s).
   - **Secondary endpoint P2 (signed vertical velocity):** `y2 = dz_B(k+1)` (m/s).

## Forecast models, uncertainty, and controls

Leave-One-Date-Out (LODO) ridge regression (`lambda = 1.0`, features standardized on training dates only, unpenalized intercept):
- **M0 (listener history):** intercept + `dz_B(k)` + `abs(dz_B(k))` + `med_z_B(k)` + `med_log_ici_B(k)` + `pause_B(k)`.
- **M1 (full):** M0 + `pause_A(k)`.
- **Primary score:** Equal-date mean MSE reduction `ΔMSE = mean_d(MSE_M0,d - MSE_M1,d)` and relative gain `ΔMSE / mean_d(MSE_M0,d)`.
- **Uncertainty & significance:** Exact one-sided date sign-flip permutation test (`2^8 = 256` flips, `α = 0.025` for P1) and 10,000-resample date-cluster bootstrap 95% CI (seed `20261224`).
- **Pre-specified controls:**
  1. **Circular time-shift null (500 shifts, seed `20261224`):** Circularly shift each `(pair_id, direction)`'s `pause_A(k)` series by a random offset of at least `10` bins (`>= 5` min), preserving autocorrelation while breaking real-time synchrony.
  2. **Concurrent placebo (`pause_A(k+1)`):** On matched opportunities where `A` is also valid at `k + 1`, compare `ΔMSE(pause_A(k))` against `ΔMSE(pause_A(k+1))`.
  3. **Strictly-future placebo (`pause_A(k+2)`):** On matched opportunities where `A` is also valid at `k + 2`, compare `ΔMSE(pause_A(k))` against `ΔMSE(pause_A(k+2))`.
  4. **Binary cue guard (`has_pause_A(k)`):** Replace continuous `pause_A(k)` with binary `has_pause_A(k)`.
  5. **Dominant-date deletion:** Drop `2019-08-29` (Norway) and report leave-one-date-out across all 8 dates.

## Frozen verdict criteria

- **Supported (exploratory):** P1 has `ΔMSE > 0`, exact one-sided `p <= 0.025`, consistent sign of `beta_A` in `>= 7/8` folds, positive without `2019-08-29`, beats circular-shift null (`p_shift <= 0.05`), AND beats the strictly-future placebo (`ΔMSE(A_k) > ΔMSE(A_{k+2})`) on the matched `k+2` subset.
- **Not supported (failed prediction):** Fails any gate above AND either `ΔMSE <= 0`, the 95% bootstrap upper bound on relative MSE gain is `< 1.0%`, or it is beaten by the circular-shift / future placebo.
- **Inconclusive:** Neither supported nor bounded below 1.0%.

## Verification

Write a primary scorer (`experiments/companion-pause-vertical-response/score.py`, NumPy/pandas) with `--self-test` (planted vertical maneuver after companion pause gives `ΔMSE > 0.05`, `p < 0.01`, `8/8` folds) and a completely independent pure-Python stdlib checker (`experiments/companion-pause-vertical-response/check.py`, zero shared code, no NumPy/pandas) verifying SHA-256, opportunity count, LODO `ΔMSE`, and exact `p` for P1 and P2 to `< 1e-9`.
