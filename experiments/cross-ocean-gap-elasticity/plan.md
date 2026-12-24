# Frozen Plan · Cross-Ocean Leave-One-Gap-Out Tempo Elasticity (`S02`, `S782M`, `S01`, `S03`, `S19A`)

- **Branch:** `research/cross-ocean-gap-elasticity`
- **Stage:** Stage 2 (coda-structure tempo scaling across 4 global catalogues + single-wearer Dominica tags; zero listener claim)
- **Sources:** All five pinned external CSVs verified by SHA-256 at runtime (no source rows committed to Git):
  - [S02](../../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv` (`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`)
  - [S782M](../../SOURCES.md#s782m-mediterranean-dialects) `med.csv` (`67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`)
  - [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (`53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`)
  - [S03](../../SOURCES.md#s03-galapagos-codas) `s03_galapagos_2023.csv` (`90754a83a42dc994746350c4a3531f3a6d56f9b6f0f0230f3fd6364348573594`)
  - [S19A](../../SOURCES.md#s19a-retagged-deployment) `S19A.csv` (`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, overlaps `S01` 2014–2016)
- **Motivation:** Directly follows [T-2459](../../theories/failed/tempo-rhythm-invariance.md), [T-2462](../../theories/current/s03-tempo-rhythm-transfer.md), and [T-2578](https://github.com/DenisSergeevitch/whales2human/pull/2578). Instead of correlating `tempo` with `SD(ln ICI)` (which suffers from marginal-skew self-inclusion), we measure **leave-one-gap-out tempo elasticity** `beta_j = slope(ln ICI_j ~ mean_{k != j}(ln ICI_k))` inside each `(date, group_key, coda_type)` cell, which has **zero mechanical self-correlation** (`E[beta_j] = 0` under independent gap columns; `beta_j = 1.0` under uniform proportional scaling) and directly tests whether boundary gaps (opening `beta_first`, closing `beta_last`) are stiffer or more elastic than interior gaps (`beta_interior`).

## 1. Eligibility, Deduplication, and Rhythm Classification (Frozen)

1. Keep codas with `nClicks >= 5` (`m = nClicks - 1 >= 4` gaps) where all `m` gaps `ICI_1..ICI_m` are finite and `> 0`, date is valid, and `coda_type` is non-empty and not `*NOISE*` / `NOISE` / `#N/A` / `NA`.
2. **Catalogue-specific grouping (`(date, group_key, coda_type)`):**
   - `S02`: `date` normalized `YYYY-MM-DD`, `group_key = clan`, `coda_type = coda_type` (drop invalid/empty `clan`).
   - `S782M`: `date` from `Date` (`YYYY-MM-DD`), `group_key = date`, `coda_type = CodaType`.
   - `S01`: `date` normalized `/` -> `-`, `group_key = Unit`, `coda_type = CodaType`.
   - `S03`: `date` from `Date` (`YYYY-MM-DD`), `group_key = Clan`, `coda_type = CodaType`.
   - `S19A`: keep `Focal == 1` rows with `S01`-matched date (`codaNUM2018` -> `S01` modal tag date), deduplicate cross-tag copies within same `(date, nClicks)` having `max|ICI_a - ICI_b| <= 0.002 s` (keep lexicographically first tag), `group_key = tag`, `coda_type = guy_coda_type`.
3. **Even vs uneven rhythm class (fixed once from all eligible codas):** Compute per-coda sample SD (`ddof = 1`) of `ln(ICI)`. A `coda_type` within each catalogue is classified as `even` if its median `SD(ln ICI) < 0.25`, else `uneven`. This class assignment is held fixed under the `min_ICI > 0.050 s` guard.
4. Keep `(date, group_key, coda_type)` cells with `n >= 10` codas and non-zero leave-one-gap-out variance (`var(tempo_{-j}) > 1e-12` for all `j`).

## 2. Metrics and Statistical Tests (Frozen)

Within each qualifying cell (`n >= 10`, `m >= 4` gaps), let `L[i, j] = ln(ICI_{i, j})` for coda `i` and gap `j = 0..m-1`. For each gap position `j`:
- Compute leave-one-gap-out tempo `T_{-j}[i] = (sum_k L[i, k] - L[i, j]) / (m - 1)`.
- Compute OLS slope `beta_j = cov(L[:, j], T_{-j}) / var(T_{-j})`.
- Define:
  - `beta_first = beta_0` (opening gap elasticity)
  - `beta_last = beta_{m-1}` (closing gap elasticity)
  - `beta_interior = mean(beta_1 .. beta_{m-2})` (mean interior gap elasticity)
  - **P1 (Primary — Closing vs interior elasticity contrast):** `diff_last = beta_last - beta_interior`
  - **P2 (Secondary — Opening vs interior elasticity contrast):** `diff_first = beta_first - beta_interior`
- Aggregate across qualifying cells by **equal-date mean** (first average cells within each date, then average across dates), reporting 95% date-bootstrap CI (`2,000` resamples, seed `20261224`) and two-sided exact/Monte Carlo date sign-flip `p` (`10,000` flips for `D > 16`, exact if `D <= 16`).

## 3. Falsification, Null, and Guards (Frozen)

1. **Within-cell gap-position shuffle null (`500` shuffles, seed `20261224`):** Independently permute each gap column `j` inside each cell and recompute `beta_first`, `beta_interior`, `beta_last`, `diff_last`, and `diff_first`. Under independent gaps, `E[beta_j] = 0` and `E[diff_last] = 0`; report `p_shuf` for `beta_interior > 0` (confirming real cross-gap tempo coordination) and two-sided `p_shuf` for `diff_last`.
2. **Short-gap guard (`min_ICI > 0.050 s`):** Drop codas with `min(ICI) <= 0.050 s` (holding each `coda_type`'s even/uneven class fixed) and recompute all cohorts (including `S01` uneven excluding `1+1+3`).
3. **`S01` excluding `1+1+3` guard:** Test `S01` uneven with `1+1+3` excluded, both unfiltered and with `min_ICI > 0.050 s`.
4. **Self-test (`--self-test`) & Independent pure-Python stdlib `check.py`:** Zero-shared-code stdlib checker matching eligible cell/date/coda counts and `beta_first`, `beta_interior`, `beta_last`, `diff_last`, `diff_first` across all 5 catalogues to `< 1e-9`.

## 4. Decision Rules (Frozen)

Evaluated on **P1 (`diff_last = beta_last - beta_interior`)** across the 4 independent ocean catalogues (`S02`, `S782M`, `S01`, `S03`):
- **`UNIVERSAL_STIFF_ENDING`:** `diff_last < 0` with date sign-flip `p <= 0.0125` and `|diff_last| >= 0.15` in `>= 3/4` ocean catalogues (all codas) AND surviving `min_ICI > 0.050 s` (`p <= 0.025`, same sign).
- **`ARCHITECTURE_DEPENDENT`:** At least `2/4` ocean catalogues show `|diff_last| >= 0.15` (`p <= 0.0125`, surviving `min_ICI > 0.050 s`), OR even vs uneven codas differ significantly in `diff_last` (`>= 0.15`, `p <= 0.0125`), without a single universal sign across all catalogues.
- **`UNIFORM_OR_NULL`:** Otherwise.
