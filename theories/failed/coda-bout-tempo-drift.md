# T-2680 · Within-Bout Coda Tempo Drift and Inter-Coda Gap Coupling on Single Wearers (`S19A`)

- **Verdict:** **`NOT_SUPPORTED`** (`P1_pass = False`, `P2_pass = False`; neither systematic bout-position tempo drift nor inter-coda gap-to-tempo coupling passed the frozen gates across `84` bouts / `834` codas / `14` reused dates on `S19A` focal wearers; the tight-bout `dt <= 10 s` lead from the buggy initial run is **withdrawn** after restoring all 14 dates: `−6.087%`, `7/14` dates, `p_shift = 1.0000`)
- **Stage & Reuse:** Stage 2 (single-wearer within-bout coda tempo dynamics; zero listener claim). All `14` Dominica dates are **reused**; see also [T02 pace after pauses](https://github.com/DenisSergeevitch/whales2human/pull/1748) (`#1748`), which tested gaps and pace changes on the same `S19A` table.
- **Post-scoring correction:** The initial scorer parsed hyphenated `DominicaCodas.csv` dates (e.g., `19-03-2015`) as `YYYY-MM-DD`, silently dropping `17` of `22` wearer tags and `10` of `14` dates (`48` bouts / `509` codas / `4` dates), which created a spurious `+10.315%` (`4/4`) tight-bout lead. Both `score.py` and `check.py` were corrected after review to parse `DD-MM-YYYY` dates and to **exclude both copies** whenever two tags claim the same coda (`<= 0.002 s`). All tables below reflect this post-scoring correction.
- **Frozen plan:** [experiments/coda-bout-tempo-drift/plan.md](../../experiments/coda-bout-tempo-drift/plan.md) (committed at `7355731d9` before scoring)
- **Code & independent verification:** [score.py](../../experiments/coda-bout-tempo-drift/score.py) (`--self-test` PASS: null `P1 p_perm = 0.1891` / `P2 −0.412%`, planted `P1 p_perm = 0.0050` / `P2 +74.237%` vs future `−0.285%`) · [check.py](../../experiments/coda-bout-tempo-drift/check.py) (pure-Python stdlib Gaussian elimination, 7/7 evaluations verified, max abs diff `1.048e-13 < 1e-9`)

## 1. Motivation & Method

On single-wearer focal codas in `S19A` (`S19A.csv`, `Focal in ('1', '1.0')`, SHA-256 `17b37605...`; modal tag dates matched to `S01` `DominicaCodas.csv`, SHA-256 `53dd44fb...`; excluding both copies whenever two tags claim the same coda within `(date, m)` at `<= 0.002 s`), we segmented continuous same-type bouts (`0 < dt <= 30.0 s`, `L >= 5` codas) and tested:
1. **`P1` (Bout-position tempo drift):** Within-bout OLS `slope(T ~ pos)` from bout start (`pos = 0`) to end (`pos = 1`), where `T = mean(ln ICI)`, aggregated to equal-date mean `b_date` with exact date sign-flip `p_date` and `1,000`-permutation within-bout order-shuffle `p_perm`.
2. **`P2` (Inter-coda gap coupling):** Across interior transitions `t = 1..L-2`, whether preceding inter-coda onset interval `ln(dt_t)` forecasts tempo step `dT_t = T_t - T_{t-1}` beyond mean-reversion `M0 = [T_{t-1}, pos_t]` via Leave-One-Date-Out (LODO) ridge regression (`lambda = 1.0`, fold-internal z-scoring `ddof = 1`), paired with a `500`-shift within-bout circular-shift null (`p_shift`) and a strictly-future inter-coda gap placebo `ln(dt_{t+1})`.

## 2. Results (Post-Scoring Corrected Parsers, 14 Reused Dates, Both Copies Excluded)

### `P1`: Within-Bout Tempo Drift (`ln ICI` from Start to End)

| Cohort | Bouts | Codas | Dates | Equal-Date `b_date` | Positive Dates | Exact `p_date` | Order-Shuffle `p_perm` | 95% Date CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary (`dt <= 30 s`, `L >= 5`)** | 84 | 834 | 14 | **+0.0120** | 6/14 | 0.4570 | 0.0819 | `[−0.0168, +0.0429]` |
| Guard `G1` (excl. `1+1+3`) | 29 | 225 | 12 | −0.0001 | 5/12 | 0.9980 | 0.9850 | `[−0.0303, +0.0345]` |
| Guard `G2` (`dt <= 10 s`, `L >= 5`) | 83 | 696 | 14 | −0.0022 | 6/14 | 0.8717 | 0.7912 | `[−0.0275, +0.0237]` |

### `P2`: Inter-Coda Gap `ln(dt)` Forecasting Next Tempo Step `dT_t` (LODO Ridge `lambda = 1.0`)

| Cohort / Cue | Transitions | Dates | `M0` MSE | `M1` MSE | Equal-Date `rel_gain` | Pooled `rel_gain` | Positive Dates | Mean `beta` | Exact `p_date` | Circular `p_shift` | 95% Date CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary: `ln(dt_t)` (`dt <= 30 s`)** | 666 | 14 | 0.002072 | 0.002063 | **+2.481%** | +0.304% | 9/14 | +0.0177 | 0.8567 | 0.0319 | `[−3.796%, +8.934%]` |
| Placebo: future `ln(dt_{t+1})` | 666 | 14 | 0.002072 | 0.002080 | +0.341% | −0.133% | 7/14 | +0.0062 | 0.2367 | 0.6727 | `[−2.125%, +3.387%]` |
| Guard `G1` (excl. `1+1+3`) | 167 | 12 | 0.001894 | 0.001838 | −3.586% | +0.537% | 8/12 | +0.0138 | 0.5015 | 0.4651 | `[−21.103%, +10.064%]` |
| Guard `G2` (`dt <= 10 s`) | 530 | 14 | 0.001628 | 0.001634 | **−6.087%** | +1.558% | 7/14 | +0.0278 | 0.8837 | 1.0000 | `[−17.597%, +3.844%]` |

## 3. Interpretation

Neither `P1` nor `P2` is supported across all `14` reused `S19A` dates: single wearers show no consistent tempo drift across a same-type coda bout (`+0.0120`, `6/14` positive, `p_date = 0.4570`), and `ln(dt_t)` does not pass the date test (`+2.481%` equal-date / `+0.304%` pooled, `p_date = 0.8567`, 95% CI `[−3.796%, +8.934%]`). The tight-bout (`dt <= 10 s`) lead from the buggy 4-date run fails completely across all 14 dates (`−6.087%`, `7/14` positive, `p_shift = 1.0000`) and is withdrawn.
