# Plan · Does the Pacific −4%/decade tempo trend survive region and coda-type controls, or appear within Dominica units?

Frozen before comparing any duration with year on `S02` or `S01/DominicaCodas.csv`. Owner `@lebedevilya`. Exploratory reanalysis on reused catalogues (per `AGENTS.md`).

## Question

[T-1421](../../theories/current/tempo-decades.md) found no common multi-decade tempo creep across five series (`p = .14`), while noting two nominal leads near `−4%` per decade: Pacific inside seven clans (`−4.4% [−8.4 to −0.3]/decade`, `p = .037`, 60 clan-years, 1978–2017) and Caribbean `1+1+3` (`−4.3% [−8.6 to +0.2]/decade`, `p = .062`). `T-1421` explicitly flagged two confounds:
1. *"In the Pacific many clans were recorded in different places in different decades."*
2. *"Follow known units. If the same unit makes `1+1+3` shorter in later years, units met by chance cannot be the reason."*

We test both confounds directly:
- **Test A (Pacific `S02`):** Does a negative duration trend (`% per decade`) persist within **`(clan_name, coda_type)`** panels, within **`(clan_name, loc, coda_type)`** panels (controlling for geographic location AND coda type), and in the **post-2000 subset** (`year >= 2000`, reducing analog-tape influence)?
- **Test B (Dominica `S01/DominicaCodas.csv`):** Within the **same social `Unit`** (for `1+1+3` specifically, and across all `(Unit, CodaType)` panels), does call duration shrink over years?

## Data and hygiene

- **`S02`:** `pacific_coda_data.csv` (SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`). Exclude rows with missing/`#N/A` `clan_name` or `coda_type`, invalid ISO calendar `date` (validated via `date.fromisoformat`), `nclicks < 3`, or any ICI `< 15 ms` / non-finite, and remove `<= 2 ms` near-duplicates within `(date, clan_name, nclicks)`. Call duration = `sum(ICI_1..ICI_{n-1})` (positive, in seconds).
- **`S01`:** `DominicaCodas.csv` (SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`). Exclude rows with missing `Date`, missing/`NA` `Unit`, unclassified `CodaType` (`*-NOISE`, `NOISE`, `i`, empty), `nClicks < 3`, or any ICI `< 15 ms` / non-finite. Call duration = `sum(ICI_1..ICI_{n-1})`. Note `SOURCES.md` order warning: `DominicaCodas.csv` rows are not time-ordered within a date, which does not affect date-level mean `log(duration)`.

## Statistical measure (matching T-1421's equal-date-per-year unit)

1. For each panel `p` and each `year` in `p`, compute the **date-equal mean** of `ln(duration)` across qualifying dates in that `(panel, year)` (each date counts once, then each `(panel, year)` counts once, matching `T-1421`).
2. A panel qualifies if it spans **`>= 3` distinct years** and **`>= 5` years** from first to last year (for `S01` Dominica `2005–2018`, **`>= 3` distinct years** and **`>= 4` years** span).
3. Pooled fixed-effects OLS slope `beta` of `mean_ln_duration` on `year / 10` (demeaned within each panel `p`), reported as **`% change per decade = 100 * (exp(beta) - 1)`**.
4. **Two-sided permutation p-value (`999` permutations, seed `2026`):** permute years randomly *within each panel* (preserving panel means and year sets, matching `T-1421`), plus **leave-one-clan-out / leave-one-unit-out** stability and **median-based** robustness check (using date medians instead of date means).

## Pre-registered decision rule

- **Pacific trend survives region + coda-type controls:** In `(clan_name, loc, coda_type)` panels, the pooled decade slope is negative (`< 0`), two-sided within-panel permutation `p < 0.05`, the median-based check has the same negative sign, and the negative sign survives leaving out every single clan.
- **Dominica within-unit trend:** In `(Unit, CodaType)` panels (and `1+1+3` within `Unit`), same criterion: negative slope, permutation `p < 0.05`, same sign on medians, and survives leave-one-unit-out.
- **Not shown / confounded:** Otherwise (e.g., if controlling for `loc` or `coda_type` attenuates the Pacific trend toward zero / `p >= 0.05`, or if `S01` within-unit spans are too short or noisy to distinguish `−4%/decade` from zero).

## Verification

Independent stdlib-only verifier `check.py` recomputes panel counts, `(clan, coda_type)`, `(clan, loc, coda_type)`, post-2000, and `S01` within-unit slopes and permutation p-values from the raw CSVs and asserts exact agreement.
