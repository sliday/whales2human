# T-1420 · Regular-click deceleration failed to beat kinematics forecasting ascent onset across five non-Dominica oceans

22 December 2026 · `@meowfield` with Antigravity (Gemini) · [#1420](https://github.com/DenisSergeevitch/whales2human/pull/1420) · [Frozen plan](../../experiments/caller-ascent-plan.md) (`7f793d8dc`) · [Offline replay](../../experiments/README.md#caller-regular-click-deceleration-and-ascent-onset)

**Failed on zero-shot cross-ocean transfer and inconclusive below support on held-out Gulf of Mexico dates.** A logistic ridge model trained on 2001-2002 Gulf of Mexico dives (`S429C`, 13 dates, 425 windows, 19 ascents) showed an in-sample log-loss gain of `+0.00863` nats (`p_rot = 0.0005`), then lost sharply out of sample: **`-0.04862` nats (`-45.40%`) on 2003 Gulf of Mexico held-out dates** and **`-0.00424` nats (`-0.81%`, 95% CI `-0.04298` to `+0.03344`, `p_rot = 1.0000`) across 2,273 windows (248 ascents, 49 dates) from five independent non-Dominica populations** (Azores, Norway, Mediterranean, Kaikoura, Delaware). On an independent 2017 Azores tag with continuous 25 Hz pressure (`S744A`, CC0, 101 windows, 10 ascents, zero click censoring), adding the vocal features raised log loss by **`0.06461` nats (`-17.37%`)**, and raised it by `0.02451` nats even after controlling for prey-echo tracks. Stage 3 ("Caller") stays at **1/4**.

**Boundary audit, 23 December 2026.** [#2347](https://github.com/DenisSergeevitch/whales2human/pull/2347) found 21 gaps in the 120 s partition whose endpoint depths are incompatible with a visit to the upper 20 m under a 4 m/s vertical speed envelope. See the [follow-up](../../experiments/dive-boundary-feasibility/README.md) for the comparison with a 480 s cutoff and the limits of both acoustic partitions.

## Question and Stage 3 scope

[W02](../../discoveries/dive.md) linked fast five-click Dominica coda openings to long dives (exploratory, later matched or beaten by prior descent speed). Here we tested whether a sperm whale's **own** regular-click timing (`ICI` in `[0.20, 2.50] s`, strictly excluding fast buzz clicks and long gaps) predicts its **own** upcoming **ascent onset** (`z_end <= z0 - 100.0 m` over `(t0, t0 + 240 s]`) beyond prior kinematics (`z0`, `z0 - z_max_so_far`, `vz_15`, `vz_30`, `vz_60`, `vz_180`, `vz_15 - vz_60`, `z_sd_60`, `dive_elapsed_s`, `ln(1 + deep_elapsed_s)`), strictly requiring `vz_30 >= -0.35 m/s` so whales already ascending steadily are excluded.

Regular echolocation clicks are biosonar vocalizations rather than social codas. We also pre-registered a secondary test (`S_slow`) on male tags (`Norway`, `Kaikoura`, `Delaware`) using `>= 2` intervals in `[3.0, 10.0] s` during the preceding 60 s (candidate slow clicks per Oliveira et al. 2013, [S378O](../../SOURCES.md#s378o-male-slow-clicks)). Because this primary test failed and the slow-click test was inconclusive, `assets/progress.json` is unchanged.

## Data, checksums, and frozen revision

- **Primary archive:** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques et al. 2024 supplement; original field/tagging/annotation teams credited there). No license is stated, so `clall.txt` was analyzed locally only and deleted after verification. Zero raw click times, depths, or coordinates are committed. All 118 clean unexposed baseline tags from `ListOfTagsUsed.txt` were included (`3,862,924` listed rows, `1` parse error, `3,696,933` unlisted/exposed tag rows excluded, `2,339` duplicate timestamps dropped).
- **Continuous-pressure audit:** [S744A](../../SOURCES.md#s744a-azores-click-trains) (Tønnesen et al. 2020, Dryad `tqjq2bvwg` / Zenodo `3981161`, CC0, `sw17_196a`, Azores 2017, disjoint in year and deployment from all `S429C` Azores tags).
- Full 64-character SHA-256 pins are in [caller-ascent-archives.sha256](../../experiments/caller-ascent-archives.sha256).
- **Plan freeze and single key fix:** [caller-ascent-plan.md](../../experiments/caller-ascent-plan.md) and [caller_ascent.py](../../experiments/caller_ascent.py) were committed in `7f793d8dc` and pushed to draft PR `#1420` **before** downloading `clall.txt` or `sw17_196a_*.mat`. A single one-word MAT struct key bug (`"dive"` -> `"diving"` in `sw17_196a_dive.mat`) raised `KeyError` before any outcome was printed and was fixed in `00af94bf5`. No model, threshold, split, or feature changed.

## Primary frozen results

Fitted once on `GoM_train` (2001-2002: 13 dates, 18 tags, `n = 425`, `19` positives, prevalence `0.0447`, ridge `lambda = 1.0`, unpenalized intercept, Newton-Raphson). Standardized `K+V` vocal slopes: `log_ici_med_20 = +0.3607`, `log_ici_shift = -0.0248`, `ici_slope_60 = +0.2107`, `ici_iqr_60 = -0.1652`.

| Panel | Windows (pos) | Dates | `LL(K)` | `LL(K+V)` | `dLL` (nats) | 95% date CI | `p_rot` | `dLL_quad` | `S_level` | Fresh minus stale | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| `GoM_train` (in-sample) | 425 (19) | 13 | 0.1485 | 0.1399 | +0.00863 | -0.00310 to +0.02451 | 0.0005 | +0.00844 | +0.01177 | +0.01086 | Fit |
| **`GoM_held` (2003)** | **314 (12)** | **7** | **0.1071** | **0.1557** | **-0.04862** | **-0.13629 to +0.01237** | **1.0000** | **-0.02913** | **-0.05259** | +0.01842 | **Inconclusive (below support)** |
| **`NonDominica_transfer` (5 oceans)** | **2,273 (248)** | **49** | **0.5208** | **0.5251** | **-0.00424** | **-0.04298 to +0.03344** | **1.0000** | **+0.00565** | **-0.01166** | **-0.02057** | **Failed** |
| Azores | 1,592 (162) | 26 | 0.2719 | 0.2824 | -0.01051 | -0.02831 to +0.00664 | 0.7075 | -0.00232 | -0.00832 | -0.00615 | — |
| Norway | 212 (38) | 9 | 1.4210 | 1.3093 | +0.11169 | -0.01881 to +0.25505 | 1.0000 | +0.09806 | +0.07865 | -0.09235 | Artifact (below) |
| Mediterranean | 261 (29) | 4 | 0.1806 | 0.2181 | -0.03746 | -0.06681 to -0.02081 | 0.8340 | -0.01278 | -0.04009 | -0.04499 | — |
| Kaikoura | 134 (9) | 5 | 0.1813 | 0.2046 | -0.02328 | -0.04770 to +0.00114 | 0.0950 | -0.00188 | -0.04962 | +0.02268 | — |
| Delaware | 74 (10) | 5 | 0.8069 | 0.9416 | -0.13469 | -0.36287 to -0.00039 | 1.0000 | -0.09699 | -0.11283 | -0.01837 | — |
| Dominica (separate) | 1,096 (125) | 19 | 0.3189 | 0.3196 | -0.00063 | -0.01043 to +0.00908 | 0.6720 | +0.00155 | -0.00423 | -0.00454 | — |
| `S744A` (25 Hz continuous) | 101 (10) | 1 (23 dives) | 0.3719 | 0.4365 | -0.06461 | — | 0.8095 | -0.04812 | -0.07765 | +0.02655 | — |

AUROC fell with vocal cues on every panel outside `GoM_train`: `GoM_held` `0.961 -> 0.925`, `NonDominica_transfer` `0.783 -> 0.748`, `Azores` `0.811 -> 0.782`, `Norway` `0.689 -> 0.613`, `Mediterranean` `0.886 -> 0.791`, `Kaikoura` `0.852 -> 0.776`, `Delaware` `0.738 -> 0.616`, `Dominica` `0.795 -> 0.760`, `S744A` `0.778 -> 0.763`.

**Exclusions and censoring bounds (`S429C`):** 893 deep dives considered (`122` too short, `107` shallow, `8` possible mid-dive tag-on dropped). Of 4,339 otherwise eligible windows, `231` (`5.3%`) lacked confirmed follow-up (`GoM_held`: `26/340 = 7.6%`; `NonDominica_transfer`: `94/2,367 = 4.0%`). Worst-case imputations stay negative on both panels: `GoM_held` `all_0 = -0.04885`, `all_1 = -0.02068`; `NonDominica_transfer` `all_0 = -0.00249`, `all_1 = -0.00320`. Confirmed ascent-into-silence positives totaled `5` (`GoM_train`), `7` (`GoM_held`), `48` (`NonDominica_transfer`), `17` (`Dominica`), and `0` (`S744A`).

**Independent verification:** [caller_ascent_check.py](../../experiments/caller_ascent_check.py) shares no code with the primary script, uses `scipy.optimize.minimize` (L-BFGS-B) and Python `bisect`, re-verifies SHA-256 digests, and matches all 10 panels on `n`, `n_pos`, `LL(K)`, `LL(K+V)`, `dLL`, and `dLL_quad` with maximum discrepancy **`3.58e-08`**. The offline table replay ([caller_ascent_replay_table.py](../../experiments/caller_ascent_replay_table.py)) reproduces all point estimates from [caller-ascent-rows.tsv](../../experiments/caller-ascent-rows.tsv) (4,440 derived rows, hashed tag/date IDs only, zero raw audio/click times/depths/coordinates); bootstrap CIs in the replay differ slightly (`~0.002`) because `date_hash8` sorts differently than `date_key`.

**Secondary male slow-click test (`S_slow`):** Across `420` male windows (`Norway`, `Kaikoura`, `Delaware`), `33` windows on `11` dates had `>= 2` intervals in `[3.0, 10.0] s` during the prior 60 s. Raw ascent rate was `10/33` (`30.3%`) versus `47/387` (`12.1%`). However, slow-gap windows occurred much deeper (`994.4 m` vs `749.9 m`) and later in the dive (`1,190.7 s` vs `935.7 s`), and leave-one-date-out logistic regression (`K -> K + has_slow_60`) yielded only `dLL = +0.00148` with **95% CI `-0.01127` to `+0.01203`** (inconclusive). A buzz-presence audit found `8/29` ascents on male tags that also record `>= 50` clicks with `ICI < 0.2 s`, so omitted buzzes do not account for all of those intervals, though `S429C` still cannot separate male slow clicks from silence or missed detections.

**`S744A` prey-echo nested control (23 dives, `n = 101`, `10` pos, `92` windows with prey echo in prior 60 s):** leave-one-dive-out log loss rose from `0.3248` (`K + echo_60`) to `0.3493` (`K + echo_60 + V`), `dLL = -0.02451`.

## Why Norway appeared positive (+0.11169) and post-hoc diagnostics

Everything in this section was computed **after** inspecting the frozen primary results and is exploratory only.

1. **The `Norway` gain was a regional base-rate intercept artifact.** `GoM_train` had ascent prevalence `0.045` and mean `ici20 = 0.457 s`; `Norway` had prevalence `0.179` (4x higher) and mean `ici20 = 0.645 s` (41% longer), causing `LL(K)` on Norway to explode to `1.4210`. Adding `log_ici_med_20` (with positive `GoM_train` slope `+0.3607`) accidentally lifted Norway's under-predicted baseline probability (`+0.15549` alone), while `log_ici_shift` (`-0.04023`), `ici_slope_60` (`-0.00561`), and `ici_iqr_60` (`-0.03999`) all hurt, AUROC **fell** from `0.689` to `0.613`, `p_rot = 1.0000`, and stale `V(w-1)` beat fresh `V(w)` by `+0.09235`.
2. **Recalibrating only each region's intercept turns all 7 out-of-sample regions negative:** `GoM_held -0.02939`, `Azores -0.02375`, `Norway -0.03489`, `Mediterranean -0.06184`, `Kaikoura -0.01164`, `Delaware -0.22868`, `Dominica -0.02226`.
3. **Training on the largest region (`Azores`, 1,592 windows, 162 positives, `lambda = 10`) still fails:** `Azores` LODO `dLL = -0.00295` (CI `-0.00689` to `+0.00091`), `Dominica` `-0.00604` (CI `-0.01194` to `-0.00034`), `GoM_all` `-0.01729`, `Mediterranean` `-0.01349`, and `Norway` again jumped `+0.12041` (`LL_K = 1.6632`) for the same base-rate reason.
4. **Within-region LODO (`lambda = 10`):** `GoM_all` `-0.01048`, `Azores` `-0.00295`, `Mediterranean` `-0.00891` (CI `-0.01742` to `-0.00041`), `Kaikoura` `-0.00800`, `Dominica` `-0.00412`, `Norway` `+0.02239` (CI `-0.01166` to `+0.06062`, AUROC `0.736 -> 0.790`), `Delaware` `+0.05903` (CI `-0.01973` to `+0.16619`), pooled 5 non-Dominica regions `+0.01129` (CI `-0.00293` to `+0.03130`). In Norway LODO, `log_ici_med_20` **reversed sign** (`-0.486` vs `+0.361` in `GoM_train`), while deceleration terms (`log_ici_shift -0.052`, `ici_slope_60 -0.035`) were negative; only `ici_iqr_60` (`+0.330`, `dLL = +0.01282`) leaned positive.
5. **Posture leakage on `S744A` (25 Hz `pitch_data`):** Even after our `vz_30 >= -0.35 m/s` screen, upcoming ascents (`y = 1`) were already pitched `9.4 deg` closer to horizontal/upward (`mean_y1 = -10.04 deg` vs `mean_y0 = -19.40 deg`), and `log_ici_shift` correlated `+0.303` with `pitch_15s`. Controlling for continuous pitch (`K + pitch` vs `K + pitch + V`, LODO `lambda = 10`) left `dLL = +0.00097` (`0.3107 -> 0.3098`).

## Limits and next decisive test

- `GoM_train` had only 19 positives for 10-14 features (low EPV), which exaggerated overfitting in the frozen primary model; post-hoc refitting on `Azores` (162 positives) and within-region LODO confirm the deceleration hypothesis still fails without that bottleneck.
- `S429C` lacks continuous pressure between clicks, pitch, roll, heading, and verified acoustic call labels (regular clicks vs slow clicks vs omitted buzzes).
- **Next test:** Pre-register `ici_iqr_60` (regular-click variability, **not** deceleration) and verified male slow clicks (`S378O`) separately on fresh tags carrying continuous **pitch, roll, ODBA, and verified call-type audio** — e.g. the `21` Norway tags in [S101B](../../SOURCES.md#s101b-buzz-tables) outside `S429C` (`ltab`/`btab` with `odba_rms`, `pitch_var`, `head_var`, `vspeed_mean`) or new multi-sensor non-Dominica coda/slow-click deployments.
