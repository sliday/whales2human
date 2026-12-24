# Plan: Does opening tempo predict closing slowdown universally across Pacific clans and Dominica?

- **Owner:** `@lebedevilya` (with Antigravity)
- **Status:** Frozen plan before scoring (exploratory reanalysis of `S01` and `S02`; not independent biological replication).
- **Parent / motivation:** Related to [W01](../../discoveries/closing.md), [T-46](../../theories/failed/clan-shared-ending.md), and [T-719](../../theories/failed/tempo-scale.md). W01 detects phrase-final slowdowns in rapid sequences (`>=9` clicks). A key rival explanation is that closing slowdowns are a universal speed-dependent motor constraint (faster opening click rates produce larger relative final-gap slowdowns everywhere) rather than clan-specific rhythmic structure.

## Scope, sources and hygiene

- **Sources (SHA-256 verified against `experiments/inputs.sha256`):**
  - [S02](../../SOURCES.md#s02-pacific-codas): `S02/pacific_coda_data.csv` (Hersh et al., Pacific v2).
  - [S01](../../SOURCES.md#s01-dominica-dialogues): `S01/sperm-whale-dialogues.csv` (Sharma et al., Project CETI / DSWP).
- **Eligibility and quality screen:**
  - `nClicks >= 6` (so at least 5 gaps: 3 opening gaps `ICI1..ICI3`, 1+ interior gaps, and `ICI_last`).
  - Every `ICI1..ICI_{k-1} > 0.015 s` (matching [T-719](../../theories/failed/tempo-scale.md) to exclude sub-15 ms artifacts).
  - In `S02`: valid `YYYY-MM-DD` calendar date and named `clan_name` (exclude `#N/A` or blank).
  - In `S01`: parse calendar date from `REC` deployment prefix using the launch date map (7 `DEV` dates for cross-ocean training).
  - **Deduplication:** Within each `(date, nClicks)` (and within each `clan_name` in `S02`), drop any later row whose every `ICI_i` is within `0.002 s` of an already retained row.

## Variables, prediction time and competing explanations

- **Opening tempo (known at click 4):** `x_open = log(median(ICI1, ICI2, ICI3))`.
- **Closing slowdown target (observed at coda end):** `y = log(ICI_{k-1} / median(ICI_1..k-2))`.
- **Competing explanations:**
  1. **Universal speed-dependent motor constraint:** Faster openings (`smaller x_open`) systematically produce larger relative final-gap slowdowns (`larger y`) in *every* supported clan and ocean — i.e., negative partial slope on `x_open` controlling for `nClicks`, and consistent out-of-sample MAE reduction over `nClicks` alone.
  2. **Clan-specific rhythmic convention:** The sign or out-of-sample predictive value of `x_open` differs across Pacific clans, contradicting a universal speed-driven mechanical law.

## Evaluation protocol and decision gates

- **Supported clans in `S02`:** Any named clan with `>= 5` valid calendar dates, `>= 2` survey years, and `>= 50` deduplicated `nClicks >= 6` codas.
- **Within-clan cross-validation (LOYO):** Leave-one-year-out OLS regression (with intercept):
  - Baseline: `y ~ 1 + nClicks`
  - Augmented: `y ~ 1 + nClicks + x_open`
  - Score: **equal-date MAE** on held-out years; gain `G = MAE(baseline) - MAE(augmented)`.
- **Within-date shuffle control:** 499 shuffles of `x_open` within `(date, nClicks)` on the held-out test rows (fixed seed `2026`, fitted LOYO models held fixed).
- **Cross-ocean transfer:** Fit on `S01` 7 `DEV` dates (`nClicks >= 6`), apply frozen coefficients to every supported `S02` clan.
- **Pass criteria for the universal speed-dependent motor hypothesis (ALL required in EVERY supported `S02` clan):**
  1. Mean LOYO slope on `x_open` is `< 0`.
  2. Equal-date MAE gain `G >= 0.01`.
  3. Gain stays `> 0` under every single-year omission in that clan.
  4. Observed `G` exceeds the 95th percentile of the 499 within-`(date, nClicks)` shuffles.
- **Failure rule:** If supported clans disagree in slope sign or fail the gates, retire the universal speed-dependent motor hypothesis and report the per-clan heterogeneity and cross-ocean transfer results.
- **Independent check:** A standalone `check.py` re-parses `S01` and `S02` without importing `score.py` and verifies every clan count, slope, and equal-date MAE gain.
