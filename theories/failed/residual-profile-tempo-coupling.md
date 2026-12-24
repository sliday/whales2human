# T-2673 · Residual-Profile Surrogate Test of Coda Tempo-Rhythm Coupling (`S02`, `S782M`, `S01`, `S19A`)

- **Verdict (frozen plan, all `S782M` rows):** **`PARTIAL_OR_MIXED`** (`1/3` independent ocean catalogues pass both primary and `min_ICI > 0.050 s` gates: `S02` passes, `S782M` unfiltered misses `p_date <= 0.0125` at `0.0159`, and `S01` misses `p_date <= 0.0125` at `0.0175` with opposite sign driven by `1+1+3`).
- **Verdict sensitivity (post hoc `S782M` `codacontam == 'clean'`, matching [T-2459](tempo-rhythm-invariance.md)):** The frozen verdict **depends on this omitted filter** — excluding `395` contaminated `S782M` rows changes `S782M` uneven from `−0.1496` (`p_date = 0.0159`) to `−0.1946` (`52` dates, `p_date = 0.0029`; `>50 ms`: `−0.3746`, `p_date = 0.0001`), which would meet the `2/3` `COUPLED_CROSS_OCEAN` threshold.
- **Stage & Reuse:** Stage 2 **exploratory** re-evaluation (coda-structure tempo-to-shape correlation; zero listener claim). The observed within-cell correlations were already published in [T-2459](tempo-rhythm-invariance.md) (`#2459`); this analysis re-evaluates them against a residual-profile permutation null.
- **Post-scoring correction:** The initial scorer parsed hyphenated `DominicaCodas.csv` dates (e.g., `31-03-2015`, 13 dates) as `YYYY-MM-DD` and dropped `1,760` eligible codas (`S01` 49→55 dates, `S19A` 4→10 dates). Both `score.py` and `check.py` were corrected after review; all tables below reflect the corrected parsers.
- **Frozen plan:** [experiments/residual-profile-tempo-coupling/plan.md](../../experiments/residual-profile-tempo-coupling/plan.md) (committed at `0c1a41eda` before scoring)
- **Code & independent verification:** [score.py](../../experiments/residual-profile-tempo-coupling/score.py) (`--self-test` PASS including no-coupling surrogate negative control) · [check.py](../../experiments/residual-profile-tempo-coupling/check.py) (pure-Python stdlib, 28/28 cohorts verified, max abs diff `1.110e-16 < 1e-9`)

## 1. Motivation & Method

Independent review of [PR #2578](https://github.com/DenisSergeevitch/whales2human/pull/2578) showed that column-shuffling gaps independently destroys *all* cross-gap dependence (both shared tempo variance and tempo-independent shape covariance), allowing a no-coupling surrogate to fire the gate. Here we test the same four catalogues against the **residual-profile permutation null**: inside each `(date, group_key, coda_type, m)` cell (`n >= 10`), each coda retains its exact log-tempo `T_i = mean(ln ICI_i)` while its centered residual log-profile `R_i = ln(ICI_i) - T_i` (equivalently `S_i = SD(R_i, ddof=1)`) is randomly permuted across codas in the cell (`1,000` permutations, seed `20261224`). This preserves the exact marginal tempo distribution and exact multivariate shape covariance, breaking only the link between tempo and `SD(R_i)` (`E[rho_null] = 0`).

In `--self-test`, a no-coupling surrogate (two-subtype mixture + correlated multivariate shape covariance + independent tempo, `20` dates × `2` cells × `80` codas) yields `obs = −0.0054`, `delta = −0.0057`, `p_perm = 0.7285`, `p_date = 0.7506` (does **not** fire), whereas planted tempo-shape coupling yields `obs = +0.9620`, `p_perm = 0.0020`, `p_date = 0.0001`.

## 2. Primary Results (`SD(ln ICI)`, `ddof = 1`, Corrected Dominica Dates)

### Uneven Codas (Primary Test Target)

| Catalogue | Codas | Cells | Dates | `obs_mean_rho` | `null_mean` (`sd`) | `delta_rho` | `p_perm` | `p_date` | 95% Date-Bootstrap CI | Primary Gate (`<= 0.0125`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **`S02` (Pacific)** | 4,538 | 206 | 90 | **−0.3213** | −0.0007 (0.0220) | **−0.3206** | **0.0010** | **0.0001** | `[−0.3956, −0.2415]` | **PASS** |
| **`S782M` (Med., frozen all rows)** | 2,407 | 99 | 54 | **−0.1496** | +0.0001 (0.0288) | **−0.1497** | **0.0010** | 0.0159 | `[−0.2644, −0.0286]` | FAIL (`p_date > 0.0125`) |
| *`S782M` (post hoc `codacontam == clean`)* | *2,261* | *95* | *52* | *−0.1946* | *+0.0002 (0.0285)* | *−0.1948* | *0.0010* | *0.0029* | *`[−0.3131, −0.0780]`* | *PASS (post hoc)* |
| **`S01` (Dominica)** | 3,931 | 71 | 55 | **+0.1630** | −0.0012 (0.0279) | **+0.1642** | **0.0010** | 0.0175 | `[+0.0351, +0.2892]` | FAIL (`p_date > 0.0125`) |
| `S19A` (Dom. focal, overlaps `S01`) | 809 | 16 | 10 | +0.1815 | −0.0008 (0.0635) | +0.1823 | 0.0050 | 0.3164 | `[−0.1741, +0.4853]` | (overlap check) |

### Even Codas (Comparison)

| Catalogue | Codas | Cells | Dates | `obs_mean_rho` | `delta_rho` | `p_perm` | `p_date` | 95% Date-Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `S02` even | 7,690 | 215 | 93 | −0.1538 | −0.1537 | 0.0010 | 0.0002 | `[−0.2192, −0.0866]` |
| `S782M` even | 579 | 30 | 16 | −0.1581 | −0.1587 | 0.0040 | 0.0590 | `[−0.3129, −0.0204]` |
| `S01` even | 2,696 | 80 | 57 | −0.0474 | −0.0470 | 0.1019 | 0.2312 | `[−0.1238, +0.0274]` |
| `S19A` even | 288 | 13 | 9 | +0.1024 | +0.1028 | 0.1688 | 0.3867 | `[−0.1130, +0.3141]` |

## 3. Pre-Registered Guards & Post Hoc Sensitivity Checks (Uneven Codas)

| Guard / Cohort | Codas | Cells | Dates | `obs_mean_rho` | `delta_rho` | `p_perm` | `p_date` | 95% Date-Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `S02` `min_ICI > 0.050 s` | 3,402 | 145 | 71 | **−0.3284** | −0.3287 | **0.0010** | **0.0001** | `[−0.4149, −0.2357]` |
| `S782M` `min_ICI > 0.050 s` (all rows) | 1,407 | 50 | 33 | **−0.3619** | −0.3612 | **0.0010** | **0.0002** | `[−0.4878, −0.2293]` |
| *`S782M` clean `min_ICI > 0.050 s` (post hoc)* | *1,363* | *50* | *33* | *−0.3746* | *−0.3731* | *0.0010* | *0.0001* | *`[−0.4975, −0.2450]`* |
| `S01` `min_ICI > 0.050 s` | 3,895 | 69 | 55 | +0.1702 | +0.1710 | 0.0010 | 0.0155 | `[+0.0395, +0.2986]` |
| `S19A` `min_ICI > 0.050 s` | 799 | 15 | 10 | +0.1946 | +0.1959 | 0.0030 | 0.2930 | `[−0.1660, +0.5046]` |
| **`S01` excl. `1+1+3`** | 442 | 20 | 17 | **−0.4450** | −0.4469 | **0.0010** | **0.0003** | `[−0.5740, −0.2949]` |
| **`S01` excl. `1+1+3`, `> 50 ms`** | 406 | 18 | 15 | **−0.4104** | −0.4128 | **0.0010** | **0.0005** | `[−0.5493, −0.2531]` |
| `S02` `IQR` (linear quantile) | 4,538 | 206 | 90 | −0.1998 | −0.1993 | 0.0010 | 0.0001 | `[−0.2765, −0.1164]` |
| `S782M` `IQR` (linear quantile) | 2,407 | 99 | 54 | −0.1568 | −0.1569 | 0.0010 | 0.0105 | `[−0.2699, −0.0386]` |
| `S01` `IQR` (linear quantile) | 3,931 | 71 | 55 | +0.1937 | +0.1946 | 0.0010 | 0.0045 | `[+0.0726, +0.3162]` |
| `S19A` `IQR` (linear quantile) | 809 | 16 | 10 | +0.2555 | +0.2561 | 0.0010 | 0.0879 | `[−0.0118, +0.4822]` |

- **`ddof = 0` sensitivity:** Because gap count `m` is fixed within every cell, `SD(ln ICI, ddof=0) = sqrt((m - 1)/m) * SD(ln ICI, ddof=1)` is a strictly monotone rescaling inside each cell, so every Spearman `rho_c`, `obs_mean_rho`, `p_perm`, and `p_date` is identically invariant to `ddof = 0` vs `ddof = 1`.

## 4. Interpretation & Caveats

1. **Verdict sensitivity:** Under the frozen plan (which omitted `codacontam == 'clean'` on `S782M`), the verdict is **`PARTIAL_OR_MIXED`** (`1/3` oceans pass). Applying the post hoc `codacontam == 'clean'` filter from [T-2459](tempo-rhythm-invariance.md) causes `S782M` to pass both primary (`−0.1946`, `p_date = 0.0029`) and `>50 ms` (`−0.3746`, `p_date = 0.0001`), which would flip the `>= 2/3` verdict to `COUPLED_CROSS_OCEAN`.
2. **Non-zero correlation does not prove active tempo-rhythm coupling:** Even though the residual-profile permutation null has expectation zero (`E[rho_null] = 0`) and does not fire on a tempo-independent shape-covariance surrogate, independently shuffling each gap position across codas still produces `~−0.275` for `S02` against `−0.321` observed ([PR #2578](https://github.com/DenisSergeevitch/whales2human/pull/2578), still open, which reports `−0.273`). Separate gap-level variation (including click-marking error on short gaps) can therefore account for most of the observed correlation in `S02`, while `S01` `1+1+3` pulls pooled `S01` positive (`+0.1630`) vs `S01 excl. 1+1+3` (`−0.4450`).
