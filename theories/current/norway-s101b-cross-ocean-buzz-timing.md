# Norway `S101B` Cross-Ocean Replication of Dominica `S590Z` Buzz-Timing Laws

- **Status:** Pre-registered cross-ocean transfer complete (`2026-12-27`, frozen plan [`e6489e90f2`](../../experiments/norway-s101b-cross-ocean-buzz-timing/plan.md)).
- **Owner:** `@sliday` (with Gemini).
- **Verdicts (frozen rules):** **`DEPTH_SHORTENS_REPLICATED`** · **`DURATION_EXTENDS_PAUSE`** · **`WAIT_DOMINATES_DEPTH_JUMP`** · **`CARRYOVER_SELF_POSITIVE`**.
- **Scope & listener caveat:** Every row describes a single tagged male sperm whale's own buzz sequence (`S101B`). No acoustic recipient, exchange, discovery table entry, or progress-bar level changes.

## Why this test matters

Two Dominica (`S590Z`, Zaffina et al. 2026) analyses — [`research/s590z-terminal-pause-and-comeback`](https://github.com/sliday/whales2human/tree/research/s590z-terminal-pause-and-comeback) and [`research/s590z-buzz-phase-carryover`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-carryover) — established four within-whale buzz-timing patterns in Caribbean foraging dives. Here we test all four on an **independent ocean and population** (North Atlantic / Norway, [`S101B`](../../SOURCES.md#s101b-buzz-tables), Isojunno & Miller 2018; fieldwork and data access by Mark Johnson, Peter Madsen, and the 3S crews/teams), sharing **zero encounters** with `S590Z`. Prior `S101B` analyses in this repository (`T-119`, [`T-3205`](../failed/next-pursuit-effort.md)) addressed different questions on deployment subsets.

## Data integrity & critical causal-lag identity

- **Source:** `Data_Sheet_1.ZIP`, SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
- **Member read:** **`IsojunnoMiller_2018_btab.csv` ONLY**. `IsojunnoMiller_2018_data.Rd` was never loaded or executed. No source rows are redistributed.
- **Exact accounting identity (verified prior to scoring on all `3,687` consecutive within-`ind` pairs):**
  `IBI[k+1] = sfromtot[k+1] - (sfromtot[k] + duration[k] + pausedurl[k])`
  (`med |diff| = 4.263e-14 s`, `max |diff| = 7.776e-11 s`).
  Because `IBI` in `btab.csv` is **backward-looking**, assigning `IBI[k+1]` to buzz `k` preserves strict causal order: `pausedurl[k]` is the post-buzz silence right after buzz `k`, `next_ibi[k] = IBI[k+1]` is the subsequent search-click interval, and `ttnb[k] = pausedurl[k] + IBI[k+1]` matches `S590Z`'s end-to-start `time_to_next_buzz_s`.
- **Sample counts:** `3,715` valid buzz rows across `28` deployments (`0` unsorted) and `23` recording-date clusters (`ind[:8]`). Exclusions from `MAIN`: `28` `last_buzz`, `24` `na_or_nonfin`, `0` `nonpos_domain`, `6` `nonpos_ibi`, `612` `gt_cap` (`ttnb > 600 s`) → **`3,045` eligible `MAIN` pairs** (`28` deployments, `23` days). `P4` excludes `13` additional pairs lacking finite next-buzz `duration`/`rMax`/`repChange` → **`3,032` eligible `P4` pairs**. `ppeak_max` contains `13` NA and `20` `-Inf` entries, guarded with `math.isfinite` and restricted to sensitivity `S3_PPEAK`.

## Headline results vs Dominica `S590Z`

| Test | Frozen verdict | Norway `S101B` (equal-weight `ind` FE, `95%` dep / day CI; `LOIO`) | Dominica `S590Z` benchmark |
| --- | --- | --- | --- |
| **P1 (`depth_m → log_ttnb`)** | **`DEPTH_SHORTENS_REPLICATED`** | **`-0.000643`** `[-0.001073, -0.000189]` / `[-0.001042, -0.000207]`; `LOIO [-0.000821, -0.000587]` | DSWP `-0.0009 [-0.001, -0.000]`; CETI 2024 `-0.0020 [-0.003, -0.000]` |
| **P2 (`log_dur → log_pause01`)** | **`DURATION_EXTENDS_PAUSE`** | **`+0.438170`** `[+0.110348, +0.768219]` / `[+0.089896, +0.790671]`; `LOIO [+0.342631, +0.489390]` | `plateau`: `+0.1729 s/s` pause (`+0.3157` `log_ttnb`); `terminal`: `-0.2161 s/s` pause |
| **P3 (`log_djump`: `log_ttnb` vs `log_dur`)** | **`WAIT_DOMINATES_DEPTH_JUMP`** | `log_ttnb` **`+0.370567`** `[+0.312153, +0.440374]`; `log_dur` `+0.177551 [-0.143689, +0.493472]` | DSWP `log_ttnb +0.4339 [+0.355, +0.510]`, phase slopes null |
| **P4 (`z_log_dur_k → z_log_dur_{k+1}`)** | **`CARRYOVER_SELF_POSITIVE`** | **`+0.145247`** `[+0.048720, +0.241799]` / `[+0.050378, +0.246764]`; `LOIO [+0.129508, +0.171577]` | DSWP `ind` FE `plat→plat +0.0695`, `term→term +0.0625` |

## Primary covariate tables (`ind`-FE OLS, equal deployment weight)

### `P1_log_ttnb`, `P1_log_next_ibi`, and `P2_log_pause01` (`n = 3,045`, `28` deps, `23` days)

| Predictor | `P1_log_ttnb` (`dep` 95% CI) | `P1_log_next_ibi` (`dep` 95% CI) | `P2_log_pause01` (`dep` 95% CI) |
| --- | --- | --- | --- |
| `depth_m` | **`-0.000643`** `[-0.001073, -0.000189]` | **`-0.000736`** `[-0.001195, -0.000249]` | `-0.000029 [-0.000513, +0.000397]` |
| `log_dur` | `+0.511360 [+0.091063, +0.837401]` | `+0.455430 [-0.023494, +0.816767]` | **`+0.438170`** `[+0.110348, +0.768219]` |
| `log_rmax` | `+0.463139 [+0.134209, +0.803147]` | `+0.469228 [+0.111115, +0.907499]` | `+0.305036 [-0.062778, +0.610221]` |
| `log_repc` | `-0.681084 [-0.876591, -0.437971]` | `-0.754097 [-0.963661, -0.476956]` | `-0.213962 [-0.415507, -0.013132]` |
| `log_odba` | `-0.364530 [-0.545064, -0.184724]` | — | `-0.067735 [-0.267545, +0.148900]` |
| `abs_vs` | `-0.063077 [-0.231298, +0.104263]` | — | `-0.142249 [-0.259322, -0.030796]` |
| `log_pv` | `+0.017205 [-0.042918, +0.087316]` | — | `-0.050670 [-0.105156, +0.012274]` |
| `log_hv` | `-0.083613 [-0.152630, -0.019583]` | — | `-0.048616 [-0.129821, +0.030499]` |

### `P3_log_djump` (`n = 3,045`, `28` deps, `23` days)

- `log_ttnb`: **`+0.370567`** `dep[+0.312153, +0.440374]`, `day[+0.305112, +0.443820]`, `LOIO[+0.352390, +0.387706]`
- `log_dur`: `+0.177551 dep[-0.143689, +0.493472]`, `day[-0.166680, +0.548383]`, `LOIO[+0.124587, +0.285825]`
- `abs_vs`: `+0.620113 dep[+0.467303, +0.751568]`
- `log_rmax`: `-0.142659 [-0.402127, +0.002482]`; `log_repc`: `-0.002738 [-0.195365, +0.180555]`; `depth_m`: `+0.000179 [-0.000063, +0.000417]`; `log_odba`: `+0.052806 [-0.127716, +0.264553]`; `log_pv`: `+0.033352 [-0.016783, +0.089851]`; `log_hv`: `+0.002292 [-0.055066, +0.063948]`.

### `P4` standardized `3×3` carryover matrix (`n = 3,032`, `28` deps, `23` days)

| Predictor (`k`) → Outcome (`k+1`) | `z_log_dur_{k+1}` | `z_log_rmax_{k+1}` | `z_log_repc_{k+1}` |
| --- | --- | --- | --- |
| `z_log_dur_k` | **`+0.145247`** `[+0.048720, +0.241799]` | `-0.341400 [-0.563123, -0.000510]` | `-0.084220 [-0.236343, +0.126234]` |
| `z_log_rmax_k` | `-0.053038 [-0.114929, +0.015973]` | **`+0.387789`** `[+0.003957, +0.607371]` | `+0.039351 [-0.144169, +0.135104]` |
| `z_log_repc_k` | `+0.053536 [-0.039436, +0.124044]` | `+0.347706 [+0.078138, +0.524615]` | **`+0.244806`** `[+0.096365, +0.342600]` |

## Sensitivities (`S1..S9`) & important nuances

| Check | `n` (`deps`) | Key estimate (`95%` dep CI) |
| --- | --- | --- |
| `S1_PAUSE_POS` (`log_pause_pos`) | `1,845` (`23`) | **`log_dur = +0.056230 [-0.166473, +0.356488]`**; `depth_m = -0.000301 [-0.000502, -0.000097]`; `log_rmax = +0.111680 [-0.137453, +0.237921]`; `log_repc = -0.112487 [-0.257598, -0.003153]` |
| `S1_PAUSE_POS` (`log_pause01`) | `1,845` (`23`) | `log_dur = +0.038484 [-0.164971, +0.305880]`; `depth_m = -0.000305 [-0.000497, -0.000121]` |
| `S2_FILT_TRUE` (`log_ttnb`) | `1,537` (`27`) | `depth_m = -0.000830 [-0.001335, -0.000258]`; `log_dur = +0.155979 [-0.324594, +0.628380]` |
| `S2_FILT_TRUE` (`log_pause01`) | `1,537` (`27`) | `log_dur = +0.529967 [+0.082617, +0.985522]`; `depth_m = +0.000211 [-0.000520, +0.000893]` |
| `S2_FILT_TRUE` (`log_djump`) | `1,537` (`27`) | `log_ttnb = +0.338184 [+0.258613, +0.421787]`; **`log_dur = +0.578738 [+0.106353, +1.030226]`**; `depth_m = +0.000022 [-0.000444, +0.000335]` |
| `S3_PPEAK` (`log_ttnb`) | `3,031` (`28`) | `depth_m = -0.000543 [-0.001020, -0.000071]`; `log_dur = +0.339264 [+0.024467, +0.627363]`; `ppeak_max = +0.018435 [+0.000486, +0.035028]` |
| `S3_PPEAK` (`log_pause01`) | `3,031` (`28`) | `log_dur = +0.452024 [+0.105911, +0.836552]`; `ppeak_max = -0.010943 [-0.027390, +0.001653]` |
| `S4_UNCAPPED` (`log_ttnb`) | `3,657` (`28`) | `depth_m = -0.001119 [-0.001545, -0.000681]`; `log_dur = +0.714524 [+0.203546, +1.186413]` |
| `S4_UNCAPPED` (`log_pause01`) | `3,657` (`28`) | `log_dur = +0.395308 [+0.086484, +0.688931]`; `depth_m = -0.000322 [-0.000843, +0.000137]` |
| `S4_UNCAPPED` (`log_djump`) | `3,657` (`28`) | `log_ttnb = +0.340605 [+0.297761, +0.385671]`; `log_dur = +0.145477 [-0.064366, +0.375617]` |
| `S5_PREV_IBI` (`log_ttnb`) | `3,019` (`28`) | `depth_m = -0.000518 [-0.000958, -0.000056]`; `log_dur = +0.486992 [+0.060244, +0.804360]`; `log_prev_ibi = +0.070305 [+0.027028, +0.116300]` |
| `S5_PREV_IBI` (`log_pause01`) | `3,019` (`28`) | `log_dur = +0.461970 [+0.131397, +0.823238]`; `log_prev_ibi = +0.048446 [+0.010272, +0.085138]` |
| `S6_DAY_EQ` (`ttnb` / `pause01` / `djump` / `p4`) | `3,045` (`23` days) | `depth_m -0.000628 [-0.001105, -0.000187]`; `dur→pause +0.419177 [+0.079550, +0.817375]`; `ttnb→dj +0.350706` (`dur +0.158762 [-0.196236, +0.503323]`); `p4 +0.179309 [+0.083601, +0.268761]` |
| `S7_UNWEIGHTED` (`ttnb` / `pause01` / `djump` / `p4`) | `3,045` (`28`) | `depth_m -0.000602 [-0.001093, -0.000016]`; `dur→pause +0.440350 [+0.074925, +0.742957]`; `ttnb→dj +0.390699` (**`dur +0.226860 [+0.045385, +0.440647]`**); `p4 +0.164069 [+0.095161, +0.238515]` |
| `S9_LINEAR_PAUSE` (`pausedurl <= 60 s`) | `3,041` (`28`) | **`duration = +0.007233 [-0.028362, +0.058053]`**; `depth_m = -0.001882 [-0.003327, -0.000579]`; `log_rmax = +1.038904 [+0.066447, +2.010644]` |

- **Extensive vs intensive margin in `P2`:** Comparing `log_pause01` (`+0.4382`) against `S1_PAUSE_POS` (`+0.0562 [-0.1665, +0.3565]`) and `S9_LINEAR_PAUSE` (`+0.0072 [-0.0284, +0.0581]`) shows that longer buzz duration in Norway primarily tracks **whether** a non-zero post-buzz pause occurs (`pausedurl > 0` vs `0`), whereas conditional on a positive pause, duration is flat and depth slightly *shortens* the pause (`-0.000301 [-0.000502, -0.000097]`).
- **`S2_FILT_TRUE` and `S7_UNWEIGHTED` caveat on `P3`:** While the primary `ind`-FE rule returns `WAIT_DOMINATES_DEPTH_JUMP`, the `filtBool1 == TRUE` audited subset shows `log_dur = +0.5787 [+0.1064, +1.0302]` exceeding `log_ttnb = +0.3382 [+0.2586, +0.4218]`, and `S7_UNWEIGHTED` yields `log_dur = +0.2269 [+0.0454, +0.4406]`. Both warrant testing with dive-ID fixed effects and acoustic sub-phase labels in Norway.

### `S8_BUZZTYPE` descriptive strata (`ind`-FE OLS, equal deployment weight)

| `buzztype` | `eff` (`deps`) | `log_ttnb` `depth_m` (`dep` 95% CI) | `log_ttnb` `log_dur` | `log_pause01` `log_dur` (`dep` 95% CI) |
| --- | --- | --- | --- | --- |
| `shallow-sparse` | `760` (`27`) | `-0.000244 [-0.000932, +0.000407]` | `+0.7604` | `+0.6577 [+0.0856, +1.3362]` |
| `mid-active` | `634` (`25`) | `+0.000204 [-0.001177, +0.001533]` | `-0.0723` | `-0.1541 [-1.3727, +0.9297]` |
| `deep` | `925` (`18`) | **`-0.000755`** `[-0.001375, -0.000122]` | `+0.3922` | `+0.3874 [-0.6110, +1.2284]` |
| `deep-descent` | `272` (`14`) | `-0.000610 [-0.001415, +0.000530]` | `-0.0658` | `+0.7782 [-0.3487, +2.5386]` |
| `NA` | `443` (`24`) | `-0.000333 [-0.001194, +0.000509]` | `+0.1834` | `+0.4899 [-0.4211, +1.3697]` |

## Limitations & next decisive test

1. **Reused `S101B` deployments:** Independent of Dominica `S590Z`, but `S101B` itself is a published archive previously used in `T-119` and `T-3205`.
2. **No `plateau`/`terminal` split:** Total `duration` merges sub-phases that have opposing signs in `S590Z`, which could mask phase-specific compensation in `S1_PAUSE_POS` and `S9_LINEAR_PAUSE`.
3. **No dive-ID column for `P4`:** Without dive fixed effects, `P4` (`+0.1452`) cannot separate dive-level state persistence / Nickell bias from genuine buzz-to-buzz carryover.
4. **No listener claim:** Single-whale tag kinematics only; zero evidence on inter-whale signaling.
5. **Next decisive test:** Extract `plateau`/`terminal` sub-phases and dive IDs from raw Norway (`S101B`/`S243C`) or Azores (`sw17_196a`) acoustic click-rate profiles, then test (a) whether `depth_m → log_ttnb` survives within `deep` dives after prey-echo density control, (b) whether the `S1_PAUSE_POS` zero-pause margin maps onto `terminal` vs `plateau` duration, and (c) whether `P4` vanishes under dive FE as in Dominica `S590Z`.

## Verification

- Frozen plan commit: `e6489e90f2` (`experiments/norway-s101b-cross-ocean-buzz-timing/plan.md`).
- Unit tests: `test_score.py` → **`4/4 OK`** (`4.239s`).
- Independent zero-import verifier: `check.py` → **`CHECKED 10 quantities | MAX ABS DIFF: 7.050e-15`**.
