# Plan: Within published Pacific coda types, does the raw final gap scale proportionally with opening tempo?

- **Owner:** `@lebedevilya` (with Antigravity)
- **Status:** Frozen plan before scoring (exploratory retrospective within-type analysis of `S02`; not independent biological replication).
- **Parent / motivation:** Direct follow-up to [#1291](https://github.com/DenisSergeevitch/whales2human/pull/1291) (open) (which showed ratio targets inherit denominator tempo scaling and raw clan contrasts reflect type mixtures) and [T-719](../../theories/failed/tempo-scale.md) (which compared fixed, square-root, and proportional exponents on extreme-paired 5-click codas). Here we model the **raw final gap `log(ICI_last)`** directly (zero shared gaps and no ratio denominator) across all multi-click codas (`nClicks >= 5`) within published Pacific `coda_type`s.

## Scope, source and hygiene

- **Source:** [S02](../../SOURCES.md#s02-pacific-codas) (`S02/pacific_coda_data.csv`, Hersh et al., Pacific v2, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`).
- **Eligibility:**
  - Named `clan_name` (exclude blank/`#N/A`), valid `YYYY-MM-DD` calendar date, non-empty `coda_type` (exclude `#N/A`), `nclicks >= 5` (so `ICI1..ICI3` is strictly disjoint from `ICI_last = ICI_{k-1}`).
  - Every `ICI1..ICI_{k-1} > 0.015 s`.
  - **Deduplication:** Within `(clan_name, date, nclicks)`, drop any later row whose every `ICI_i` is within `0.002 s` of an already retained row.
  - **Supported `(clan, coda_type)` panels:** Keep each `(clan_name, coda_type)` with `>= 50` deduplicated codas, `>= 5` valid calendar dates, and `>= 2` survey years.

## Variables and competing models (retrospective within published coda type)

- **Opening tempo (disjoint from target):** `x = log(median(ICI1, ICI2, ICI3))`.
- **Target (raw final gap, no denominator):** `y = log(ICI_{k-1})`.
- Note: Conditioning on published `coda_type` is retrospective (type labels use completed codas). No click-4 online forecast claim is made.
- **Four competing models evaluated by leave-one-year-out (LOYO) within each `(clan, coda_type)`:**
  - `M0` (Fixed final gap, `beta = 0`): `y_hat = mean_train(y)`.
  - `M0.5` (Square-root scaling, `beta = 0.5`): `y_hat = mean_train(y) + 0.5 * (x - mean_train(x))`.
  - `M1` (Proportional scaling, `beta = 1.0`): `y_hat = mean_train(y) + 1.0 * (x - mean_train(x))`.
  - `M_fit` (LOYO OLS slope `beta_hat`): `y_hat = mean_train(y) + beta_hat * (x - mean_train(x))`.

## Primary score, decision gates and controls

- **Primary score:** Equal-date MAE of `y = log(ICI_{k-1})` within each supported `(clan, coda_type)`, then averaged equally across supported `(clan, coda_type)` panels (and summarized per clan).
- **Primary hypothesis tested:** Proportional scaling (`M1`, `beta = 1.0`) beats both fixed (`M0`) and square-root (`M0.5`) scaling by `>= 0.01` equal-panel MAE.
- **Pass criteria for proportional scaling (`M1`):**
  1. `M1` beats `M0` by `>= 0.01` equal-panel MAE AND beats `M0.5` by `>= 0.01` equal-panel MAE.
  2. `M1` beats `M0.5` on at least 75% of supported `(clan, coda_type)` panels.
  3. `M1` beats `M0` and `M0.5` under every leave-one-clan-out omission.
  4. `M_fit` gain over `M0` exceeds the 95th percentile of 499 within-`(clan, coda_type, date)` shuffles of `x` (seed `2026`, fitted LOYO slopes held fixed).
- **Failure rule:** Retire proportional scaling (`M1`) if any gate fails; report the winning exponent (`M0`, `M0.5`, `M1`, or `M_fit`), the distribution of within-type LOYO slopes across all supported panels and clans (including `PO`), and the 499-shuffle null.
- **Independent check:** Standalone `check.py` re-parses `S02` without importing `score.py` and independently verifies all panel counts, equal-panel MAEs for `M0`/`M0.5`/`M1`/`M_fit`, per-clan summaries, leave-one-clan-out bounds, and the 499-shuffle null (`p95` and upper tail).
