# Frozen Plan · Residual-Profile Surrogate Test of Coda Tempo-Rhythm Coupling (`S02`, `S782M`, `S01`, `S19A`)

- **Branch:** `research/residual-profile-tempo-coupling`
- **Stage:** Stage 2 (coda-structure tempo-to-shape coupling; zero listener claim)
- **Sources:** All four pinned CSVs verified by SHA-256 at runtime (no source rows committed to Git):
  - [S02](../../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv` (`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`)
  - [S782M](../../SOURCES.md#s782m-mediterranean-dialects) `med.csv` (`67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`)
  - [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (`53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`)
  - [S19A](../../SOURCES.md#s19a-retagged-deployment) `S19A.csv` (`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, overlaps `S01` 2014–2016)
- **Motivation:** In [PR #2578](https://github.com/DenisSergeevitch/whales2human/pull/2578), independent review (`@siriusfreak`) showed that independently permuting gap columns destroys *all* cross-gap dependence (shared tempo variance and tempo-independent shape covariance), so a no-coupling surrogate fires the column-shuffle gate. Here we test tempo-rhythm coupling directly against the **residual-profile permutation null**: inside each `(date, group_key, coda_type)` cell, each coda keeps its exact log-tempo `T_i = mean(ln ICI_i)` while its centered residual log-profile `R_i = ln(ICI_i) - T_i` is randomly permuted across codas in the cell. This preserves the **exact** marginal tempo distribution AND the **exact** multivariate shape covariance (subtypes, rubato, caller mixtures), breaking *only* the link between tempo and rhythm shape (`E[rho_null] = 0`).

## 1. Eligibility, Grouping, and Rhythm Classification (Frozen)

1. Keep codas with `nClicks >= 4` (`m = nClicks - 1 >= 3` positive finite gaps `ICI_1..ICI_m`), valid normalized date, and non-empty `coda_type` excluding `*NOISE*`/`NOISE`/`#N/A`/`NA`.
2. Cells `(date, group_key, coda_type)` with `n >= 10` codas (same gap count `m` within cell):
   - `S02`: `group_key = clan_name`, `coda_type = coda_type`.
   - `S782M`: `group_key = date`, `coda_type = codatype`.
   - `S01`: `group_key = Unit` (or `date` if empty), `coda_type = CodaType`.
   - `S19A`: `Focal in ('1', '1.0')`, matched to `S01` modal tag date, cross-tag deduplicated within `(date, m)` at `max|ICI_a - ICI_b| <= 0.002 s` (keep lexicographically first tag), `group_key = Tag`, `coda_type = guy_coda_type`.
3. **Even vs uneven class:** Sample SD `SD(ln ICI)` (`ddof = 1`, with a `ddof = 0` sensitivity explicitly reported). A `coda_type` is `even` if its catalogue-wide median `SD(ln ICI) < 0.25`, else `uneven`; held fixed under the `min_ICI > 0.050 s` guard.

## 2. Test Statistic and Residual-Profile Permutation Null (Frozen)

- Within each cell `c`, compute `T_i = mean(L_i)` and `S_i = SD(L_i, ddof=1)` (note `S_i = SD(R_i, ddof=1)` depends ONLY on the residual profile `R_i = L_i - T_i`, so permuting `R_i` across codas in cell `c` is mathematically equivalent to permuting `S_i` against `T_i` within cell `c`!).
- Compute within-cell Spearman `rho_c = spearman(T, S)`, then aggregate to **equal-date mean `obs_mean_rho`** (average cells within each date, then average across dates).
- **Primary null (1,000 residual-profile permutations, seed `20261224`):** In each permutation `k`, independently permute the residual profiles `R` (equivalently `S`) across codas inside every cell and recompute the equal-date mean `rho_null[k]`. Report `null_mean`, `null_sd`, `delta_rho = obs_mean_rho - null_mean`, two-sided `p_perm = (1 + count(|rho_null - null_mean| >= |delta_rho|)) / 1001`, AND a **date-level two-sided sign-flip `p_date`** (`10,000` flips for `D > 16`, exact if `D <= 16`) + 95% date-bootstrap CI (`2,000` resamples) so inference also accounts for date-level variability!

## 3. Guards and Verification (Frozen)

1. **`min_ICI > 0.050 s` short-gap guard** on all cohorts (and `S01` uneven excluding `1+1+3`).
2. **`ddof = 0` sensitivity** on `S02`, `S782M`, `S01`, `S19A` uneven.
3. **`IQR(ln ICI)` guard** (explicitly using linear quantiles).
4. **No-coupling surrogate negative control in `--self-test`:** Verify that a realistic no-coupling surrogate (correlated shape covariance + independent tempo) gives `p_perm > 0.10` and `|delta_rho| < 0.05` (does NOT fire the gate!), while planted tempo-shape coupling gives `p_perm < 0.01`.
5. **Independent pure-Python stdlib `check.py`:** Zero shared code, reproducing exact cell/date/coda counts and `obs_mean_rho` across all 4 catalogues to `< 1e-9`.

## 4. Decision Rules (Frozen)

Evaluated on **uneven codas** across the 3 independent ocean catalogues (`S02`, `S782M`, `S01`):
- **`COUPLED_CROSS_OCEAN`:** At least `2/3` ocean catalogues pass BOTH `p_perm <= 0.0125`, `p_date <= 0.0125`, `|delta_rho| >= 0.05`, AND survive `min_ICI > 0.050 s` (`p_perm <= 0.025`, `p_date <= 0.025`, same sign).
- **`UNCOUPLED_OR_NULL`:** Zero ocean catalogues pass the primary gate.
- **`PARTIAL_OR_MIXED`:** Otherwise (e.g., exactly 1 ocean catalogue passes).
