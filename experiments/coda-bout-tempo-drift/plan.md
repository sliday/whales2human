# Frozen Plan · Within-Bout Coda Tempo Drift and Inter-Coda Gap Coupling on Single Wearers (`S19A`)

- **Branch:** `research/coda-bout-tempo-drift`
- **Stage:** Stage 2 (single-wearer within-bout coda tempo dynamics; zero listener claim)
- **Sources:** Pinned CSVs verified by SHA-256 at runtime (never committed to Git):
  - [S19A](../../SOURCES.md#s19a-retagged-deployment) `S19A.csv` (`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`)
  - [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (`53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, used solely to map `codaNUM2018` to modal recording dates per tag)
- **Motivation:** Single-wearer sperm whales repeat the same coda type in continuous bouts. We test two distinct within-bout temporal hypotheses on verified single-wearer focal codas (`S19A`):
  1. **`P1` (Systematic bout-position tempo drift):** Does a whale systematically accelerate or decelerate its coda log-tempo `T_k = mean(ln ICI_k)` from the start (`pos = 0`) to the end (`pos = 1`) of a continuous same-type bout?
  2. **`P2` (Inter-coda pause-to-tempo coupling):** Does a longer preceding inter-coda onset interval `ln(dt_t)` forecast the next coda's tempo step `dT_t = T_t - T_{t-1}` beyond mean-reversion (`T_{t-1}`, `pos_t`), and does it beat the strictly-future inter-coda gap placebo `ln(dt_{t+1})`?

## 1. Eligibility, Deduplication, and Bout Segmentation (Frozen)

1. Retain `S19A` rows with `Focal in ('1', '1.0')`, finite `TsTo`, non-empty `Tag`, valid `guy_coda_type` (excluding `*NOISE*`/`NOISE`/`#N/A`/`NA`), and `m >= 2` consecutive positive finite ICIs (`ICI1..ICIm`, i.e., `nClicks >= 3`).
2. Match each `Tag` to its modal recording date in `S01` via `codaNUM2018` (using `DD/MM/YYYY` or `YYYY-MM-DD` normalization). Drop tags with no matched date.
3. Cross-tag deduplicate within `(date, m)` at `max|ICI_a - ICI_b| <= 0.002 s`, keeping the lexicographically first `Tag`.
4. Sort each tag's retained focal codas by ascending `TsTo`. Segment into **same-type continuous bouts**: consecutive codas stay in the same bout iff `guy_coda_type` is identical AND `0.0 < TsTo[i] - TsTo[i-1] <= 30.0 s`. Retain bouts with `L >= 5` codas.

## 2. Primary Tests, Nulls, and Guards (Frozen)

- **`P1` (Bout-position tempo drift):**
  - Within each bout `b` of length `L >= 5`, compute log-tempo `T_k = mean(ln ICI_k)` and normalized bout progress `pos_k = k / (L - 1)` for `k = 0..L-1`, and OLS slope `b_b = slope(T ~ pos)` (in `ln ICI` from bout start to end; `+` = slows down across bout, `−` = speeds up).
  - Aggregate to **equal-date mean `b_date`** (average `b_b` within each date, then average across dates).
  - Inference: exact/Monte-Carlo two-sided date sign-flip `p_date` (`2^D` exact if `D <= 16`, else `10,000` flips), 95% date-bootstrap CI (`2,000` resamples, linear quantiles), and **1,000-permutation within-bout order-shuffle null `p_perm`** (permuting `T_k` order inside each bout, seed `20261224`).
- **`P2` (Inter-coda gap `ln(dt_t)` forecasting tempo step `dT_t = T_t - T_{t-1}`):**
  - Across all interior transitions `t = 1..L-2` (so both preceding `dt_t = TsTo[t] - TsTo[t-1]` and strictly-future `dt_{t+1} = TsTo[t+1] - TsTo[t]` exist on the exact same transition set!), fit Leave-One-Date-Out (LODO) ridge regression (`lambda = 1.0`, unpenalized intercept, fold-internal z-scoring `ddof = 1`):
    - **`M0` (mean-reversion baseline):** `[T_{t-1}, pos_t]`.
    - **`M1` (causal preceding gap):** `M0 + [ln(dt_t)]`.
    - **`M_fut` (strictly-future gap placebo):** `M0 + [ln(dt_{t+1})]`.
  - Compute equal-date mean `rel_gain = 100 * (MSE(M0) - MSE(M1)) / MSE(M0)`, exact/Monte-Carlo date sign-flip `p_date`, 95% date-bootstrap CI, and `500`-shift circular-shift `p_shift` (shifting `ln(dt_t)` circularly within each bout).
- **Guards:**
  - **`G1` (exclude `1+1+3`):** Rerun `P1` and `P2` excluding `guy_coda_type == '1+1+3'`.
  - **`G2` (tight bouts `dt <= 10.0 s`):** Re-segment bouts at `dt <= 10.0 s` (`L >= 5`) and rerun `P1` and `P2`.
- **Verification:** `--self-test` (noise bouts fail both `P1` and `P2`; planted drift + gap coupling pass both) + independent pure-Python stdlib `check.py` (exact Gaussian elimination, zero `numpy`/`scipy`) verifying exact bout/date/transition counts and all `P1` slopes and `P2` LODO MSEs to `< 1e-9`.

## 3. Frozen Decision Rules

- **`P1` passes (`DRIFT_PASS`):** `|b_date| >= 0.03`, `p_date <= 0.01`, `p_perm <= 0.01`, same sign on `>= 75%` of dates, AND persists (same sign, `p_perm <= 0.025`) in `G2` (`dt <= 10 s`).
- **`P2` passes (`GAP_PASS`):** Equal-date `rel_gain >= +1.0%`, `p_date <= 0.01`, `p_shift <= 0.01`, positive on `>= 75%` of dates, AND `rel_gain(dt_t) > rel_gain(dt_{t+1})`.
- **Overall verdict:** `BOTH_SUPPORTED` if both pass; `DRIFT_ONLY` if only `P1` passes; `GAP_ONLY` if only `P2` passes; `NOT_SUPPORTED` if neither passes.
