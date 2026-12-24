# Plan · Does fixed-ms timing tolerance generalize beyond Regular even calls in the Pacific?

Frozen before scoring any residual scatter or error-model likelihood on `S02`. Owner `@lebedevilya`.

## Question

[T-1427](../../theories/current/weber.md) found that in even calls (`max(mean_gap)/min(mean_gap) < 1.3`, 5–10 clicks), as-marked click-timing scatter is closer to a fixed number of milliseconds than to a fixed percentage (`beta_marked` excludes 1) in Dominica and in the Pacific **Regular (`REG`)** clan, which supplied 6,147 of 6,391 Pacific calls. Excluding `REG`, `T-1427` had only 244 calls and gave `beta_marked = +0.63 (+0.12 to +1.17)`, leaving the other six Pacific clans (`FP`, `SH`, `RI`, `SI`, `PO`, `PALI`) and all uneven rhythmic codas untested.

We test whether the practical as-marked rule from `T-1427` — **fixed-millisecond error tolerance beats fixed-percentage (Weber `beta = 1`) tolerance** — holds across **all 7 Pacific clans**, specifically in the **6 non-Regular clans** and in **uneven rhythmic codas**, without claiming a biological inner-clock verdict (since marking error on `S02` is unknown and cannot be separated from whale variance without sub-ms audio re-marking).

## Data and eligibility

- **Dataset:** [S02](../../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv` (SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, stored outside git).
- **Hygiene:** valid `YYYY-MM-DD` date, non-empty `clan_name` (`!= #N/A`), non-empty `coda_type`, `nclicks` in `5..10`, all `nclicks - 1` inter-click intervals finite and `>= 15 ms` (`0.015 s`), and exact/near-duplicate removal (`<= 2 ms` max gap diff within `(date, clan, nclicks)`).
- **Group definition:** `(date, clan_name, coda_type, nclicks)` with `>= 8` calls.
- **Even vs. Uneven partition:** a group is **even** if `max(mean_gap_k) / min(mean_gap_k) < 1.3`, and **uneven** otherwise (matching `T-1427`'s exact threshold).

## Residual definition (avoids short-gap division bias)

Within each group `g`, for each call `i` with gap vector `g_{i,1..m}` (`m = nclicks - 1`):
1. Compute the leave-one-call-out group mean gap template `G_{k,-i}` for each position `k = 1..m`.
2. Compute the call's duration scale `s_i = sum_k g_{i,k} / sum_k G_{k,-i}`.
3. Predicted gap at position `k`: `p_{i,k} = s_i * G_{k,-i}` (in ms).
4. As-marked timing residual: `r_{i,k} = g_{i,k} - p_{i,k}` (in ms).

Note that `sum_k r_{i,k} = 0` per call (`m - 1` degrees of freedom), so we scale squared residuals by `m / (m - 1)` when computing per-gap RMS (`rms_ms(g) = sqrt((m / (m - 1)) * mean_{i,k} r_{i,k}^2)`). Unlike dividing by `G_k`, this never inflates short-gap ms errors in uneven rhythms.

## Pre-registered primary tests

1. **Out-of-sample tolerance benchmark (leave-one-date-out Gaussian NLL, per gap):**
   Within each clan (requiring `>= 5` qualifying dates), evaluate three Gaussian error models `r_{i,k} ~ N(0, sigma^2)` strictly out-of-sample on held-out dates (parameters fit by MLE on training dates):
   - **`M_ms` (fixed-ms, `beta = 0`):** `sigma = sigma_0`
   - **`M_pct` (fixed-%, Weber `beta = 1`):** `sigma = c * p_{i,k}`
   - **`M_fit` (fitted power-law):** `sigma = a * (p_{i,k} / 200 ms)^beta`
   Primary comparison: **`delta_NLL = NLL(M_pct) - NLL(M_ms)`** (positive means fixed-ms beats fixed-%). Report both overall, Regular vs. Non-Regular (6 clans), Even vs. Uneven, and each individual clan, plus date-cluster bootstrap 95% CIs (999 resamples, seed `2026`).

2. **Between-group `beta_marked` slope:**
   Weighted OLS (weighted by calls) of `ln(rms_ms(g))` on `ln(mean_gap_ms(g))` with `nclicks` fixed effects, with 999 date-cluster bootstrap 95% CIs, reported separately for:
   - All 7 clans
   - `REG` alone
   - **Non-Regular (6 clans combined)**
   - Even vs. Uneven groups
   - Each clan with `>= 5` qualifying dates

3. **Within-group across-gap-position check (uneven groups only):**
   For each uneven group and gap position `k`, compute `rms_ms(g, k)` and regress `ln(rms_ms(g, k))` on `ln(G_{g,k})` with group fixed effects (testing whether longer gaps *inside the same uneven coda* have proportionally larger ms scatter than shorter gaps, with 999 date-cluster bootstrap 95% CIs).

## Pre-registered decision rule

- **Fixed-ms generalizes beyond Regular:** In the **6 non-Regular clans combined**, `M_ms` beats `M_pct` (`delta_NLL > 0` with date-bootstrap 95% CI excluding 0), `beta_marked` excludes 1 (`upper 95% CI < 1`), AND `M_ms` beats `M_pct` in at least 4 of the 6 non-Regular clans individually.
- **Fixed-% (proportional) beats fixed-ms outside Regular:** In the 6 non-Regular clans combined, `M_pct` beats `M_ms` (`delta_NLL < 0` with 95% CI excluding 0) and `beta_marked` excludes 0 (`lower 95% CI > 0`).
- **Mixed / regime-dependent / negative for a single universal tolerance:** Otherwise (e.g. if clans or even/uneven rhythms split, or if `M_pct` beats `M_ms` in non-Regular / uneven codas).

## Robustness & verification

- Repeat `beta_marked` using outlier-resistant `MAD` (`1.4826 * median(|r_{i,k}|)`) instead of `RMS`.
- Independent verifier `check.py` (stdlib-only) recomputes core sample counts, `delta_NLL`, and `beta_marked` independently from `S02` and asserts agreement.
