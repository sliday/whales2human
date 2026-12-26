# Within-Buzz Vertical Speed, Tortuosity & Source-Level Profiles in Northern Norway Males (`S101B × S243C`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-within-buzz-profile`
**Frozen plan commit (before scoring):** `6dad7f1102` ([plan.md](../../experiments/norway-within-buzz-profile/plan.md))
**Stage:** Stage 3 (within-whale acoustic-kinematic structure; zero listener claim; derived summaries only)
**Verdicts:** **`VERDICT_CANCELLATION: NOT_CONFIRMED`** | **`VERDICT_WITHIN_BUZZ: WITHIN_BUZZ_BRAKING_CONFIRMED`** (No discovery or progress-bar change.)

## Question & Motivation

In [`research/norway-buzz-phase-transfer`](https://github.com/sliday/whales2human/tree/research/norway-buzz-phase-transfer) (`16e2c14e33`), `28` Northern Norway male tags (`S101B btab.csv × S243C C_table_*.mat`, `3,688` buzzes) showed strong `post_ramp` maneuvering surges (`odba_rms +0.2838`, `pitch_var +0.0353`, `head_var +0.1071`, all `p < 0.001`), while signed `|vspeed_mean|` yielded `SAME_SIGN_UNDERPOWERED` (`−0.0310 [−0.0914, +0.0185], p = 0.225`; `pre-SON −0.0768, p = 0.018`). Because `btab.csv` `vspeed_mean` is a signed whole-buzz mean, vertical reversals inside long Norwegian buzzes (median `11.85 s`) could cancel out.

Using `0.5 s` bins from **`IsojunnoMiller_2018_ltab.csv`** (`S101B`) joined to `C_table_*.mat` (`S243C`), this pre-registered study tests:
1. **Part 1 (across-buzz tag-FE OLS):** whether unsigned instantaneous `mean_abs_vz = mean(|Δz|/Δt)` (Test 1A) and vertical tortuosity `v_tortuosity = 1 − |z[-1] − z[0]| / sum(|Δz|)` (Test 1B) expose cancellation behind `|vspeed_mean|`.
2. **Part 2 (strictly within-buzz paired phase diffs):** whether `plateau − ramp_up` and `terminal − plateau` shift `|Δz|/Δt` and click source levels (`ltab` `ppeak.max`, `sel`, and unclipped `C_table` `ppeak`, `clipped == 0`) inside the exact same buzz, eliminating across-buzz confounding entirely.

## Data, Alignment & Checksums

- **[S101B](../../SOURCES.md#s101b-buzz-tables)** (`Data_Sheet_1.ZIP`, SHA-256 `2b11e1a8…`): `IsojunnoMiller_2018_btab.csv` and `IsojunnoMiller_2018_ltab.csv`.
- **[S243C](../../SOURCES.md#s243c-individual-buzz-clicks)** (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`): `28` `C_table_*.mat` files (`sfromtot`, `ppeak`, `clipped`).
- **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)** v1 (`experiment_clean.RData`, `22da2fa0…`): primitive XDR `first_son` timestamps only for `G1`; no R objects loaded.
- **Sample accounting (`0.75 * p90` centered `5-ICI` split):** `3,715` `btab` buzzes across `28` tags (`23` dates) → `6` missing, `21` segmentation failures, `543` `< 3` `ltab` bins / `< 2` valid intervals (`0.1 <= Δt <= 2.0 s`) → **`3,145` buzzes kept (`28/28` tags, `2,328` `pre-SON`, `1,891` `filtBool1 == TRUE`)**. Derived summaries only; zero raw rows redistributed.

## Primary Results

### Part 1 · Across-Buzz Signed-Cancellation Test (`3,145` buzzes / `28` tags, tag-FE OLS, `2,000` tag-cluster bootstraps)

| Test | Metric | `z_log_ramp` | `z_log_post_ramp` | `diff (post − ramp)` [95% CI] | `boot_p` | LODO range |
| --- | --- | --- | --- | --- | --- | --- |
| **Test 1A** | `mean_abs_vz` (m/s) | `+0.0337` (`p = 0.026`) | `+0.0089` (`p = 0.694`) | **`−0.0249` `[−0.0925, +0.0325]`** | `0.402` | `[−0.0365, −0.0115]` |
| **Test 1B** | `v_tortuosity` | `+0.0207` (`p < 0.001`) | `+0.0622` (`p < 0.001`) | **`+0.0416` `[+0.0208, +0.0640]`** | `< 0.001` | `[+0.0377, +0.0476]` |

Verdict **`NOT_CONFIRMED`** by frozen rule (Test 1A pooled misses zero; `date`-clustered `diff = −0.0249 [−0.0950, +0.0430], p = 0.489`). However, Test 1B reveals a **strong, rock-solid vertical-tortuosity surge in `post_ramp`** (`+0.0416`, `z_log_post_ramp = +0.0622` vs `z_log_ramp = +0.0207`, `boot_p < 0.001`), and `G1` strictly `pre-SON` (`2,328`b / `28`t) clears zero on **both** tests (`mean_abs_vz diff = −0.0726 [−0.1362, −0.0094], p = 0.028`; `v_tortuosity diff = +0.0469 [+0.0270, +0.0684], p < 0.001`).

### Part 2 · Strictly Within-Buzz Paired Phase Profiles (`28` tags / `23` dates)

| Contrast | Buzzes | Equal-tag mean [95% CI] | Sign (`+/−`) | `p_tag` | `p_date` |
| --- | --- | --- | --- | --- | --- |
| **`vz_pr` (`|Δz|/Δt`, plat − ramp)** | `2,946` | **`−0.0727 m/s` `[−0.1100, −0.0356]`** | `6 / 22` | **`0.0010`** | **`0.0075`** |
| `vz_tp` (`|Δz|/Δt`, term − plat) | `2,517` | **`−0.0818 m/s` `[−0.1260, −0.0430]`** | `6 / 22` | **`0.0001`** | **`0.0004`** |
| **`pp_un_pr` (unclipped `ppeak`, plat − ramp)** | `3,145` | **`−2.8705 dB` `[−3.6957, −2.1170]`** | `2 / 26` | **`0.0001`** | **`0.0001`** |
| `pp_un_tp` (unclipped `ppeak`, term − plat) | `3,145` | `+0.3204 dB` `[−0.9136, +1.4089]` | `18 / 10` | `0.5865` | `0.8356` |
| `pp_lt_pr` (`ltab ppeak.max`, plat − ramp) | `2,960` | `−4.2208 dB` `[−5.4083, −2.9168]` | `2 / 26` | `0.0001` | `0.0002` |
| `pp_lt_tp` (`ltab ppeak.max`, term − plat) | `3,064` | `+2.6183 dB` `[+1.3799, +3.8651]` | `22 / 6` | `0.0004` | `0.0061` |
| `sel_pr` (`ltab sel`, plat − ramp) | `2,991` | `+9.0973 dB` `[+5.7681, +12.7336]` | `25 / 3` | `0.0002` | `0.0002` |
| `sel_tp` (`ltab sel`, term − plat) | `3,070` | `−7.6389 dB` `[−12.9397, −3.5928]` | `4 / 24` | `0.0001` | `0.0002` |

Verdict **`WITHIN_BUZZ_BRAKING_CONFIRMED`**: within the exact same buzz, vertical speed **monotonically decelerates** from `ramp_up` to `plateau` (`−0.0727 m/s`, `22/28` tags negative, `p_tag = 0.0010`, `p_date = 0.0075`) and **further** from `plateau` to `terminal` (`−0.0818 m/s`, `22/28` tags negative, `p_tag = 0.0001`, `p_date = 0.0004`) — a combined `~0.155 m/s` within-buzz slowdown. Simultaneously, unclipped click peak source level drops **`−2.87 dB`** (`26/28` tags negative) entering `plateau` and stays flat into `terminal`, while `0.5 s` bin `sel` rises **`+9.10 dB`** in `plateau` (reflecting higher click density) and drops **`−7.64 dB`** in `terminal`.

## Guards & Robustness

- **`G1` strictly `pre-SON` (`2,328`b / `28`t):**
  - Test 1A `mean_abs_vz`: `diff = −0.0726 [−0.1362, −0.0094], p = 0.028` (`z_log_ramp = +0.0566, p < 0.001`; `z_log_post_ramp = −0.0160, p = 0.532`).
  - Test 1B `v_tortuosity`: `diff = +0.0469 [+0.0270, +0.0684], p < 0.001`.
  - Part 2: `vz_pr = −0.0905 m/s` (`21/28` neg, `p_tag = 0.0017`, `p_date = 0.0090`); `vz_tp = −0.0833 m/s` (`19/28` neg, `p_tag = 0.0009`, `p_date = 0.0031`); `pp_un_pr = −2.7983 dB` (`24/28` neg, `p_tag = 0.0001`, `p_date = 0.0002`); `pp_un_tp = +0.3287 dB` (`p_tag = 0.6656`).
- **`G2` `filtBool1 == TRUE` (`1,891`b / `28`t) & `buzztype` split:**
  - `filtBool1` overall: Test 1A `−0.0048 (p = 0.863)`, Test 1B `+0.0305 (p = 0.014)`, `vz_pr = −0.0726 m/s (p_tag = 0.0065, p_date = 0.0315)`, `pp_un_pr = −2.3334 dB (25/28 neg, p_tag = 0.0001)`.
  - **`shallow-sparse`** (`703`b / `27`t): `vz_pr = +0.0306 (p_tag = 0.331)`, `pp_un_pr = −2.8786 dB (27/27 neg, p_tag = 0.0001)`.
  - **`mid-active`** (`487`b / `23`–`24`t): **`vz_pr = −0.2168 m/s [−0.3040, −0.1255] (17/24 neg, p_tag = 0.0003, p_date = 0.0012)`**; `pp_un_pr = +0.0106 dB (p_tag = 0.983)`.
  - **`deep`** (`556`b / `19`–`22`t): `vz_pr = −0.0323 (p_tag = 0.234)`, `pp_un_pr = −3.8357 dB (21/22 neg, p_tag = 0.0001)`.
  - **`deep-descent`** (`138`b / `10`–`13`t): Test 1A `−0.1397 [−0.3346, −0.0003] (p = 0.050)`, `vz_pr = −0.2367 (10/12 neg, p_tag = 0.196)`, `pp_un_pr = −3.0003 dB (12/13 neg, p_tag = 0.0105)`.
- **`G3` downstream `log1p(pausedurl)` (`2,946`b / `28`t, adding within-buzz `z_vz_pr` & `z_pp_un_pr`):**
  - `z_log_ramp = +0.0700 (p < 0.001)`, `z_log_plat = +0.0431 (p = 0.190)`, `z_log_term = −0.0251 (p = 0.350)`, `diff(term − plat) = −0.0682 [−0.1576, +0.0256] (p = 0.167)`; `z_vz_pr = +0.0347 [−0.0007, +0.0618] (p = 0.055)`, `z_pp_un_pr = −0.0202 (p = 0.449)`.
- **`G4` click-rate cutoff sensitivity:**
  - `0.65 * p90`: Test 1A `−0.0103 (p = 0.688)`, **`vz_pr = −0.0976 m/s (23/28 neg, p_tag = 0.0003, p_date = 0.0014)`**.
  - `0.85 * p90`: Test 1A `−0.0280 (p = 0.329)`, **`vz_pr = −0.0482 m/s (20/28 neg, p_tag = 0.0090, p_date = 0.0410)`**.

## Interpretation & Limits

1. **Why across-buzz `mean_abs_vz` missed while within-buzz `vz_pr` passed decisively:** Norwegian males vary enormously across `buzztype`s (e.g., `mid-active` dives brake `−0.217 m/s` into `plateau`, while `shallow-sparse` dives stay flat at `+0.031 m/s`). Comparing `plateau` against `ramp_up` inside the *same* buzz removes across-buzz and across-habitat heterogeneity, revealing a monotonic two-step braking curve (`ramp_up` → `plateau` `−0.073 m/s` → `terminal` `−0.082 m/s`) that closely parallels Dominica ([`s590z-buzz-phase-kinematics`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-kinematics)) and Azores ([`azores-buzz-phase-transfer`](https://github.com/sliday/whales2human/tree/research/azores-buzz-phase-transfer)) — completing a **3-ocean behavioral-kinematic synthesis**.
2. **Stage 3 boundary & caveat:** All observations come from single-whale tags (no recipient/listener claim). Acoustic source level (`ppeak`) drop entering `plateau` mirrors the expected shorter prey-range biosonar adjustment, and `mid-active` buzzes show braking without `ppeak` drop, cautioning that `ppeak` and vertical deceleration can decouple by foraging context. Notice also that `ltab` `ppeak.max` includes clipped clicks whereas unclipped `C_table` `ppeak` removes them (flattening `terminal − plateau` from `+2.62 dB` to `+0.32 dB`).
3. **No discovery or progress-bar change:** Stage 3 within-whale foraging mechanics; `README.md` and `assets/progress.json` unchanged.

## Verification

- `experiments/norway-within-buzz-profile/test_score.py`: `4/4 OK` (`0.001s`).
- `experiments/norway-within-buzz-profile/check.py` (zero imports from `score.py`): **`MAX ABS DIFF: 0.000e+00`** across Test 1A `diff`, Test 1B `diff`, Part 2 `vz_pr`, and unclipped `pp_un_pr`.
- Exact commands:
  ```sh
  python3 -B -m unittest -v experiments/norway-within-buzz-profile/test_score.py
  python3 -IB experiments/norway-within-buzz-profile/score.py --s243c-dir "$S243C_DIR" --s2648r "$S2648R_FILE" --out experiments/norway-within-buzz-profile/results.json
  python3 -IB experiments/norway-within-buzz-profile/check.py --s243c-dir "$S243C_DIR" --results experiments/norway-within-buzz-profile/results.json
  ```
