# Pre-registered Plan: Fixed-ms vs Fixed-% Click-Timing Tolerance in Mediterranean Sperm Whales (`S782M`)

- **Status:** Exploratory cross-ocean follow-up to [T-1427](../../theories/current/weber.md) and [T-1843](../../theories/failed/weber-all-clans.md) on the Mediterranean catalogue [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, Hersh et al. 2026, OSF `hvj6k`, CC BY-SA 4.0). Measures as-marked catalogue scatter, not a biological clock without sub-millisecond audio re-marking.
- **Date frozen:** 2026-12-23 (committed before any scoring script is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question

[T-1427](../../theories/current/weber.md) found that as-marked click-timing scatter in Dominica (`S01`) and Pacific Regular (`REG`) even codas is closer to fixed milliseconds (`~7–9 ms`) than a fixed percentage of gap length. [T-1843](../../theories/failed/weber-all-clans.md) extended that test across all 7 Pacific clans (`S02`) using leave-one-call-out rhythm templates and found fixed-ms reproduced in `REG` (`delta NLL = +0.06165`) but tied fixed-% across the other 6 Pacific clans (`+0.00201`, 3–3 split, median scatter `19.97 ms`).

Neither `T-1427` nor `T-1843` tested the isolated **Mediterranean** population (`S782M`: Balearic `BAL` and Hellenic Trench `HEL`). Using the exact leave-one-call-out template and leave-one-date-out (LODO) Gaussian NLL framework of `T-1843`, does Mediterranean as-marked timing scatter favour fixed milliseconds (`M_ms`), fixed percentage (`M_pct`), or tie between them?

## Pinned Input (never redistributed)

- `S782M`: `data_MedSpermWhales_AnalysedCodas.csv` — SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` (OSF `hvj6k`, CC BY-SA 4.0).

## Eligibility & Hygiene Filters (fixed before scoring)

- Valid calendar date constructed from integer `(year, month, day)` via `datetime.date(y, m, d).isoformat()`.
- Non-empty `loc` (`BAL` or `HEL`), non-empty `codatype` (excluding `NA`, `#N/A`, `UNK`), integer `nclicks`.
- Exact `m = nclicks - 1` positive finite ICIs (`ICI1..ICI_m`), each `>= 0.015 s` (`15 ms`).
- Deduplicate within `(date, loc, nclicks)` using `<= 2 ms` max ICI tolerance (matching `T-1843`).
- Group key: `(date, loc, codatype, nclicks)`, keeping groups with at least `5` codas.
- **Primary sample (`ALL_4_10_CLEAN`):** `codacontam.lower() == "clean"` and `4 <= nclicks <= 10` (`m >= 3` gaps, capturing Mediterranean's signature 4-click `3+1` dialect alongside 5–10 click codas).
- **Secondary subsets (all pre-registered):**
  - `NC_5_10_CLEAN`: `codacontam == "clean"` and `5 <= nclicks <= 10` (exact `T-1843` click-count range).
  - `ALL_4_10_WITH_CONTAM`: `4 <= nclicks <= 10` including non-`clean` `codacontam` rows.
  - `BAL_CLEAN` and `HEL_CLEAN`: regional splits of `ALL_4_10_CLEAN`.
  - `EVEN_CLEAN` (`max(mean_gaps) / min(mean_gaps) < 1.3`) and `UNEVEN_CLEAN` (`>= 1.3`): rhythm-evenness splits of `ALL_4_10_CLEAN`.

## Model, Metrics & Decision Rule (identical to `T-1843`)

1. Within each kept group of $n$ codas and $m$ gaps, compute leave-one-call-out rhythm template $G_{-i}$, predicted gaps $p_{i,k} = (\sum_j c_{i,j} / \sum_j G_{-i,j}) G_{-i,k}$ (in ms), residuals $r_{i,k} = c_{i,k} - p_{i,k}$, and degrees-of-freedom-scaled squared residuals $r^2_{i,k} = \frac{m}{m-1} r_{i,k}^2$.
2. Evaluate leave-one-date-out (LODO) Gaussian negative log-likelihood per gap for:
   - `M_ms`: constant variance $\sigma^2$ (fixed ms),
   - `M_pct`: proportional variance $(c \cdot p)^2$ (fixed %),
   - `M_fit`: power-law MLE $\sigma(p) = a (p / 200)^\beta$.
3. Primary statistic: $\Delta\text{NLL} = \text{NLL}(M_{\text{pct}}) - \text{NLL}(M_{\text{ms}})$ (positive favours fixed-ms; negative favours fixed-%), reported with 95% date-cluster bootstrap CI (`B = 1000`, seed `20261223`), equal-date mean $\Delta\text{NLL}$, fraction of dates favouring `M_ms`, median LODO $\beta_{\text{fit}}$, median group RMS/MAD scatter (ms), and within-group position-scaling slope `pos_beta` on uneven groups (`ratio >= 1.3`).
4. **Pre-registered verdict:**
   - `FIXED_MS` if `ALL_4_10_CLEAN` has $\Delta\text{NLL} > +0.02$, 95% date-bootstrap CI excludes `0` above, and both `BAL_CLEAN` and `HEL_CLEAN` are positive.
   - `FIXED_PCT` if `ALL_4_10_CLEAN` has $\Delta\text{NLL} < -0.02$, 95% date-bootstrap CI excludes `0` below, and both `BAL_CLEAN` and `HEL_CLEAN` are negative.
   - `MIXED_OR_TIE` otherwise.

## Independent Verification

A standalone stdlib `check.py` (zero imports from `score.py`) will independently verify the SHA-256 digest, row/group counts, LODO NLLs, $\Delta\text{NLL}$, date-bootstrap 95% CIs, LODO $\beta_{\text{fit}}$, median scatter, and `pos_beta` across all pre-registered subsets against `results.json`.
