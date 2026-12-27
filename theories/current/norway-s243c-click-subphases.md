# Norway `S243C` Click-by-Click ICI Sub-Phase Re-Segmentation (`H_BIOLOGY` vs `H_BIN_ARTIFACT`)

- **Status:** Pre-registered resolution complete (`2026-12-27`, frozen plan [`af2873c31e`](../../experiments/norway-s243c-click-subphases/plan.md)).
- **Owner:** `@sliday` (with Gemini).
- **Verdicts (frozen rules):** **`BIOLOGY_SEARCH_CONFIRMED`** · **`RAMP_PAUSE_SURVIVES_CLICKS`** · **`NO_TERM_COMPENSATION`** · **`DIVE_FE_CONFIRMS_C1`**.
- **Scope & listener caveat:** Single tagged male sperm whales (`S101B`/`S243C`); zero recipient, acoustic-exchange, discovery-table, or progress-bar change.

## Why this settles the four-study arc

Comparing Norway [`research/norway-s101b-ltab-subphases`](https://github.com/sliday/whales2human/tree/research/norway-s101b-ltab-subphases) (`0.5 s` binned `ltab.csv`) against Dominica [`research/s590z-search-interval-transfer`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer) (individual click ICIs; zero shared encounters) uncovered a mirror-image split: `terminal` duration shortened **post-pause search** in Norway (`-0.9624`), yet shortened **immediate post-buzz pause** in Dominica (`-0.7521`), while `ramp` duration extended pause in Norway (`+0.1458`) yet shortened search in Dominica (`-0.1335`). Re-segmenting all `28` Norway deployments at **raw click-by-click ICI resolution** using [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks) (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`) joined to [`S101B`](../../SOURCES.md#s101b-buzz-tables) (`Data_Sheet_1.ZIP` `2b11e1a8…`, `btab.csv` only, `.Rd` never loaded) rules out `0.5 s` binning artifacts on **every single test**. Credit Isojunno & Miller (2018), Mark Johnson, Peter Madsen, and the 3S crews/teams.

## Sample & click-level sub-phase stats

- `28/28` deployments overlapped (`3,698/3,715` buzzes matched; median `449` clicks/buzz; `3,150/3,150` classified + `548/565` `NA` buzzes).
- Exclusions from `MAIN`: `28` `last_buzz`, `19` `no_click_split_k`, `1` `na_or_nonfin`, `0` `nonpos_domain`, `6` `nonpos_ibi`, `617` `gt_600s` → **`3,044` eligible `MAIN` pairs** (`28` deps, `23` dates; `1,844` with `pausedurl > 0`; `2,953` intra-dive pairs across `402` pseudo-dives at `gap > 600 s`).
- Smoothed 5-interval rolling-median ICI split (`theta = 0.70 × p90`): `ramp_s` `med = 1.22 s` (`mean = 2.09 s`, `7.4%` zeros), `plat_s` `med = 7.25 s` (`mean = 11.39 s`, `0.0%` zeros), `term_s` `med = 1.06 s` (`mean = 1.99 s`, `3.9%` zeros), `click_span_s` `med = 11.08 s` (vs `btab.duration` `med = 11.30 s`).

## Headline click-level results vs `ltab.csv` and Dominica `S590Z`

| Outcome (`fe`) | `n` (`deps`) | `log1p_ramp` (`dep` 95% CI) | `log1p_plat` (`dep` 95% CI) | `log1p_term` (`dep` 95% CI) | `depth_m` (`dep` 95% CI) |
| --- | --- | --- | --- | --- | --- |
| **`log_next_ibi`** (`ind`) | `3,044` (`28`) | **`+0.2650`** `[+0.0190, +0.4497]` | `-0.1001 [-0.3888, +0.1644]` | **`-0.7063`** `[-0.9203, -0.4962]` | **`-0.000691`** `[-0.0011, -0.0002]` |
| **`log_next_ibi`** (`dive`) | `2,953` (`28`) | `+0.1904 [-0.0486, +0.3825]` | `+0.0554 [-0.1646, +0.2622]` | **`-0.4571`** `[-0.7069, -0.2174]` | `-0.000646 [-0.0012, +0.0001]` |
| **`log_ttnb`** (`ind`) | `3,044` (`28`) | **`+0.3478`** `[+0.2110, +0.4603]` | `-0.0072 [-0.2536, +0.2197]` | **`-0.6187`** `[-0.8012, -0.4207]` | **`-0.000572`** `[-0.0009, -0.0002]` |
| **`log_ttnb`** (`dive`) | `2,953` (`28`) | **`+0.2422`** `[+0.0719, +0.4100]` | `+0.0890 [-0.1030, +0.2778]` | **`-0.4037`** `[-0.6392, -0.1527]` | `-0.000472 [-0.0009, +0.0002]` |
| **`log_pause_pos`** (`ind`) | `1,844` (`24`) | **`+0.1192`** `[+0.0543, +0.2191]` | `-0.0334 [-0.1439, +0.1055]` | **`-0.0045`** `[-0.0992, +0.0922]` | **`-0.000313`** `[-0.0005, -0.0001]` |
| **`log_pause_pos`** (`dive`) | `1,743` (`24`) | **`+0.1224`** `[+0.0387, +0.2568]` | `+0.0250 [-0.1053, +0.1879]` | `+0.0663 [-0.0564, +0.1724]` | **`-0.000459`** `[-0.0008, -0.0001]` |
| `log_pause01` (`ind`) | `3,044` (`28`) | **`+0.2816`** `[+0.0451, +0.5662]` | `+0.1042 [-0.0532, +0.2837]` | `+0.0841 [-0.1320, +0.2941]` | `+0.000016 [-0.0005, +0.0005]` |
| `has_pause` (`ind`) | `3,044` (`28`) | `+0.0439 [-0.0014, +0.0959]` | `+0.0281 [-0.0045, +0.0643]` | `+0.0156 [-0.0278, +0.0551]` | `+0.000053 [-0.0000, +0.0001]` |

- **Linear `C3` conservation (`pausedurl <= 60 s`, `n = 3,040`):** `ramp_s = +0.2403 s/s [+0.0546, +0.5436]`, `plat_s = -0.0266 [-0.0601, +0.0042]`, `term_s = +0.0763 [-0.0851, +0.2635]` (`from_plat_end = +1.0763`, exact identity diff **`0.0`**). On audited **`S_FILT_TRUE`**, `term_s` snaps to **`-0.2334 s/s [-0.3853, -0.0945]`** (matching Dominica `-0.2161`).
- **Expanded `C4` carryover (`2,953` pairs / `402` pseudo-dives):** `z_log_dur_k → z_log_dur_{k+1}` flips cleanly from **`+0.1908 [+0.0854, +0.2856]`** (`ind` FE, `LOIO [+0.1721, +0.2115]`) to **`-0.1432 [-0.2302, -0.0687]`** (`dive` FE, `LOIO [-0.1610, -0.1279]`) — holding in `S_DAY_EQ` (`+0.2039 → -0.1485`) and `S_UNWEIGHTED` (`+0.2304 → -0.0834`).

## Cross-ocean synthesis (identical click-ICI resolution in both oceans)

| Relationship | Norway `S243C` (`3,044` pairs, `28` deps) | Dominica `S590Z` (`3,442` pairs, `20` ind) |
| --- | --- | --- |
| `depth_m → log_next_search` | **`-0.000691`** `[-0.0011, -0.0002]` | **`-0.001162`** `[-0.0016, -0.0008]` (conserved) |
| `log1p_term → log_next_search` | **`-0.7063`** `[-0.9203, -0.4962]` (`dive -0.4571`) | `-0.1185 [-0.3453, +0.0848]` (Norway-stronger) |
| `log1p_term → log_pause_pos` | `-0.0045 [-0.0992, +0.0922]` (`S_FILT_TRUE -0.2360`) | **`-0.7521`** `[-1.0382, -0.3549]` (Dominica-stronger) |
| `log1p_ramp → log_pause_pos` | **`+0.1192`** `[+0.0543, +0.2191]` (`dive +0.1224`) | `+0.0365 [-0.0956, +0.1558]` (search **`-0.1335`**) |
| `z_log_dur` (`ind → dive` FE) | `+0.1908 → -0.1432 [-0.2302, -0.0687]` | `+0.0325 → -0.0449 [-0.1023, +0.0069]` (conserved collapse) |

## Sensitivities (all 10 pre-registered checks)

| Check (`n_pairs`) | `ibi_ind` `log1p_term` (`dep` CI) | `ppos_ind` `log1p_ramp` (`dep` CI) | `ppos_ind` `log1p_term` (`dep` CI) | `c3` `term_s` |
| --- | --- | --- | --- | --- |
| `T60` (`3,044`) | `-0.6261 [-0.8413, -0.4112]` | **`+0.1267`** `[+0.0572, +0.2380]` | `+0.0263 [-0.0733, +0.1411]` | `+0.1375` |
| `T80` (`3,044`) | `-0.7373 [-0.9738, -0.5088]` | **`+0.0978`** `[+0.0421, +0.1767]` | `-0.0296 [-0.1115, +0.0639]` | `+0.0803` |
| `T_RAW` (`3,044`) | `-0.4039 [-0.5828, -0.2211]` | **`+0.1040`** `[+0.0359, +0.1794]` | `+0.0317 [-0.0747, +0.1640]` | `+0.1797` |
| `T_FIX25` (`3,010`) | `-0.4660 [-0.7099, -0.2321]` | **`+0.1521`** `[+0.0646, +0.2739]` | `+0.0522 [-0.0760, +0.1975]` | `+0.1082` |
| `S_FILT_TRUE` (`1,538`) | **`-1.1357`** `[-1.4466, -0.7906]` | **`+0.1205`** `[+0.0128, +0.2304]` | **`-0.2360`** `[-0.3812, -0.0400]` | **`-0.2334`** |
| `S_NO_CLIP` (`3,017`) | `-0.7398 [-0.9896, -0.5175]` | **`+0.1148`** `[+0.0517, +0.2098]` | `-0.0097 [-0.1054, +0.0878]` | `+0.0914` |
| `S_LTAB_MATCHED` (`2,607`) | `-0.7261 [-0.9998, -0.4792]` | **`+0.1226`** `[+0.0408, +0.2497]` | `+0.0360 [-0.1029, +0.1850]` | `+0.1219` |
| `S_NA_ONLY` (`437`) | `-0.3127 [-0.5892, +0.0329]` | `+0.0264 [-0.3084, +0.2683]` | `-0.0793 [-0.3424, +0.1620]` | `+0.1471` |
| `S_DAY_EQ` (`3,044`) | `-0.7231 [-0.9429, -0.5019]` | **`+0.1331`** `[+0.0565, +0.2335]` | `+0.0152 [-0.0930, +0.1133]` | — |
| `S_UNWEIGHTED` (`3,044`) | `-0.7699 [-1.0355, -0.5581]` | **`+0.1563`** `[+0.0932, +0.2282]` | `-0.0368 [-0.1554, +0.1274]` | — |

## Limitations & next decisive test

1. **Reused `S101B`/`S243C` archive**; zero listener claim; finite-`T` Nickell bias contributes to negative `dive`-FE lag slopes.
2. **Next decisive test:** Test whether the **`log1p_term → log_next_ibi (-0.7063)`** signal in Norway reflects **prey capture vs aborted pursuit** (or depth-stratified prey patch density) using `S243C` click-level `ppeak`/`sel90` trajectories and `btab.csv` `buzztype` strata (`shallow-sparse`, `mid-active`, `deep`, `deep-descent`).

## Verification

- Frozen plan commit: `af2873c31e` (`experiments/norway-s243c-click-subphases/plan.md`).
- Unit tests: `test_score.py` → **`4/4 OK`** (`0.067s`).
- Independent zero-import verifier: `check.py` → **`CHECKED 10 quantities | MAX ABS DIFF: 1.096e-15`**.
