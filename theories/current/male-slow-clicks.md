# T-1439 · Male slow-click bouts and companion click rate on S09

**Verdict: Inconclusive (underpowered).** Across 8 [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) dates (**6 untouched + 2 partly reused**; **230.8 minutes** streamed across 3-4 GPS-locked buoys, 110-2,366 m baselines), we detected **69 slow-click bouts** (median 3 clicks, max 12, median ICI 5.18 s, median peak frequency 3,900 Hz, median 1.5-6 kHz energy share 0.83) on 7 of 8 dates, against **19 decoy bouts** (`+1.37 s` shift). Only **16 eligible cue-recipient pairs from 14 distinct bouts across 3 dates** (`2023-12-01`: 12 pairs from 11 bouts; `2023-12-29`: 2 pairs from 2 bouts; `2024-01-11`: 2 pairs sharing 1 bout) had an independently localized, actively regular-clicking second male (`|daz| >= 15 deg`), below the pre-registered floor of 20 pairs across 4 dates and giving only **36.0% synthetic power** at `-0.20 clicks/s` (floor: 70%).

**Post-review methodological disclosures (added after review; frozen plan and primary score preserved unchanged):**
1. **Reused audio:** The frozen plan (`2d15f2e1d`) erroneously described all 8 holdout dates as "untouched" and mis-summed the listed windows as `210.8 min` instead of **`230.8 min`** (`13,848 s`). Two holdout dates (`2023-12-28`, `2023-12-29`) are **partly reused** (see overlap audit below; 8 of `2023-12-29`'s 25 control rows start in reused audio, 0 cue rows do), and simultaneous bottom-hydrophone recordings were used in `#70` and `#1064`.
2. **Non-causal frozen issue time:** We withdraw the word "causal" for the frozen primary score (`t_1 + 0.5 s`), because the `+/- 2.2 s` neighbour veto (`male_slow_clicks.py` lines 564-573) looks 2.2 s past click 2 and caller azimuth (line 597) uses the whole bout. A clearly labeled **post-hoc strictly causal rescore** (`t_1 + 2.7 s` and `t_1 + 2.2 s`, first two clicks only) is reported separately below and gives the same **Inconclusive (underpowered)** verdict.
3. **Corrected `p_shift`:** Frozen `p_shift = 0.311` compared matched controls for observed (`-0.045683`, line 915) against all controls for shifts (line 1018). Corrected like-for-like 999-shift values are **`0.310`** (matched vs matched) and **`0.383`** (all controls vs all controls, where observed is **`-0.029985`**).
4. **Just-determined 4-buoy ambiguity on `2023-12-29` bout #4 (added after slice verification):** After all 18 pinned slice digests matched, independent re-detection rebuilt 4 of 5 cue bouts cleanly (`2023-12-01` `#7`, `#23`; `2023-12-29` `#2`; `2024-01-11` `#3`). On the fifth (`2023-12-29` bout #4, `674.5880` and `679.0855 s`, filed `45.914 deg`, listener `133.332 deg` frozen / `133.241 deg` causal), both clicks also fit `133.1-133.2 deg` with zero residual (`rms = 0.0 ms`), match the listener's own TDOAs, and fall on its regular train; **4 buoys give 3 delays for 3 unknowns `(x, y, z)`**, so picking the smallest residual (`male_slow_clicks.py` line 426) cannot choose between them. Across all 16 frozen and 16 causal pairs (15 union bouts, 53 clicks), bout #4 is the **only** cue bout whose first two clicks have an alternative direction or fit within `6 deg` of a listener. Without bout #4 (post-hoc, control-exclusion zone fixed), frozen `Delta_rate` moves from `-0.045683` to **`-0.141480`** and `Delta_MSE` from `-0.057877` to **`-0.107417`** (causal `t_1 + 2.7 s`: `-0.201168`, `Delta_MSE = -0.063457`); the verdict stays **Inconclusive (underpowered)**. See [TDOA ambiguity audit](#tdoa-ambiguity-audit-all-16-frozen-and-16-causal-pairs-added-after-review).

- **Track / PR:** `T-1439` · [#1439](https://github.com/DenisSergeevitch/whales2human/pull/1439)
- **Owner:** `@meowfield`
- **Frozen plan & primary scorer:** commit `2d15f2e1d` ([male-slow-clicks-plan.md](../../experiments/male-slow-clicks-plan.md), [male_slow_clicks.py](../../experiments/male_slow_clicks.py), [archive SHA-256 manifest](../../experiments/male-slow-clicks-archives.sha256)) — unchanged after holdout access
- **Derived replay tables (zero raw audio, GPS coordinates, or local paths; CC BY 4.0 from S09):**
  - Decoded-sample cue-bout slice digests: [male-slow-clicks-slice-sha256.tsv](../../experiments/male-slow-clicks-slice-sha256.tsv) (18 channel-slices covering 5 cue bouts across all 3 scored cue dates: `2023-12-01` bouts #7 and #23, both `2023-12-29` bouts #2 and #4, and the shared `2024-01-11` bout #3; `SHA-256 bb5f569040b9e4cb32474e3ff3eb77d4b1a1be706cbf533972bf16bfe8ea970c`). Each digest is `hashlib.sha256(np.asarray(dset[first_sample : last_sample + 1], dtype="<f4").tobytes()).hexdigest()` (0-based inclusive `first_sample`..`last_sample`, `fs_hz = 100000`, native HDF5 `float32` = `<f4`, matching `#608`); standalone detection on each short slice reproduces the exact bout timestamps, click counts, and azimuths.
  - Localized & shifted-decoy event detections: [male-slow-clicks-events.tsv](../../experiments/male-slow-clicks-events.tsv) (12,730 rows: 8,758 real + 3,972 `+1.37 s` decoy events across 9 recordings; 1.1 MB, SHA-256 `a94d1139a207525109c329b183a763bc681afed07439004411651a1a2ca286a1`) + window/emission limits [male-slow-clicks-windows.tsv](../../experiments/male-slow-clicks-windows.tsv) (9 rows, 1.4 KB, SHA-256 `8f723d80020c8b85edb9c4deb93f3bd9cbc1623db43af1628b85fe6c88844238`) — lets any reviewer rebuild all 69 real / 19 decoy bouts, 16 pairs (from 14 bouts), controls, and both corrected `p_shift` pairs completely offline
  - Frozen primary rows: [male-slow-clicks-rows.tsv](../../experiments/male-slow-clicks-rows.tsv) (341 rows, 41 KB, SHA-256 `5727f8f1e5193bd4a63cca14350633c9ab1554a96c753ddd52506d47f967b16e`)
  - All detected real & decoy bouts: [male-slow-clicks-bouts.tsv](../../experiments/male-slow-clicks-bouts.tsv) (96 rows: 69 real + 19 decoy holdout, 6 real + 2 decoy dev; 10 KB, SHA-256 `718f46437b04fd12bda90a3e8a7e30674b5e70d3ed22c2e4cfc77250c78339b3`)
  - Post-hoc strictly causal rows (`t_1 + 2.7 s`, clicks 1-2 azimuth): [male-slow-clicks-causal-rows.tsv](../../experiments/male-slow-clicks-causal-rows.tsv) (317 rows, 37 KB, SHA-256 `6737158275899196debad6482156c874ecb355dadb57b3b7856191dc50dcc38b`)
  - Alternative-direction TDOA audit across all 16 frozen and 16 causal pairs (15 union bouts, 53 clicks): [male-slow-clicks-alt-az.tsv](../../experiments/male-slow-clicks-alt-az.tsv) (53 rows, 4.7 KB, SHA-256 `8ec1b6ac43b528c9c09b3ff3423d975cc850ac1d62f43d2be665df65fa76cd84`)
- **Independent checks and scope:**
  - [male_slow_clicks_check.py](../../experiments/male_slow_clicks_check.py) (zero shared code): recomputes slow clicks, bouts, decoys, bouts-TSV cross-check, active-B recipients, cooldown, SVD-ridge LODO `Delta_rate`/`Delta_MSE` across all 6 subsets, and holdout TSV row count directly from committed `male-slow-clicks-events.tsv` + `male-slow-clicks-windows.tsv` (or raw `events.json`). **Does not recompute `p_shift` or synthetic power.**
  - [male_slow_clicks_replay_table.py](../../experiments/male_slow_clicks_replay_table.py) (<1 s offline replay from `male-slow-clicks-rows.tsv`): replays all frozen primary/control/sensitivity scores and synthetic power calibration.
  - [male_slow_clicks_posthoc.py](../../experiments/male_slow_clicks_posthoc.py): offline (~15 s, zero downloads; `--skip-shifts` for <1 s) end-to-end rebuild from `male-slow-clicks-events.tsv` + `male-slow-clicks-windows.tsv` of all 69 real / 19 decoy bouts, 341 frozen rows, 317 causal rows (16 pairs from 14 bouts), overlap sensitivity, post-hoc scores excluding `2023-12-29` bout #4, summary of `male-slow-clicks-alt-az.tsv`, and corrected like-for-like 999-shift `p_shift` pairs (`0.310/0.383` frozen, `0.043/0.068` causal, plus bout-#4-excluded sensitivities).
- **Related work:** [S378O / #378](../failed/slow-ascent.md) (2005 tag depth forecast, failed), [S382B / #382](../failed/bleik-clangs.md) (2011 stereo hull hydrophones, 0 warnings), [S441A / #441](../failed/adrift-hours.md) (hourly presence logs, zero overlap), merged [#68](../failed/s09-arrival-order.md) and [#70](bottom-pressure.md), open [PR #1030](https://github.com/DenisSergeevitch/whales2human/pull/1030), [PR #1064](https://github.com/DenisSergeevitch/whales2human/pull/1064), and [PR #2038](https://github.com/DenisSergeevitch/whales2human/pull/2038) (`T-2038`, `@abarsegov`, Northeast Channel / AEON, frozen 2023 plan tested on 2022 and 2024-2025: 737 bouts and 1,047 hunting-whale listeners, clicking time `-1.0 pp` `[-2.7, +0.5]` in 1 min from `27.1%`, pace `-0.8%` `[-3.3, +1.7]` on `n=145`, and `71.3%` `[66.2, 76.1%]` vs `76.0%` `[71.7, 80.4%]` random still clicking in the next 15 s among 275 already-clicking listeners; cites `#1439`).

## Recording overlap and duration audit

The 8 holdout windows total **`13,848 s = 230.8 min` (`3.85 h`)**, not `210.8 min` as mis-summed in the frozen plan (plus `15.0 min` dev on `2023-12-15` = `245.8 min` total streamed). `2023-12-15` (`240..1140 s`) was the sole development/pilot date and is permanently excluded from holdout scoring.

- **Direct buoy-audio reuse (2 partly reused holdout dates):**
  - `2023-12-28` (`300..2700 s`, `17:13:10..17:53:10 UTC`): open [PR #1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) already analysed `2100..2580 s` of the same buoy HDF5. Overlap with our rows: `0/4` control rows, `0` cue rows, `1/13` slow-click bouts (`t_0 = 2433.8 s`).
  - `2023-12-29` (`300..1500 s`, `17:17:53..17:37:53 UTC`): merged [#68](../failed/s09-arrival-order.md) used `480..600 s` (`17:20:53..17:22:53 UTC`) and open [PR #1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) analysed `1200..1680 s` (`17:32:53..17:40:53 UTC`, overlapping `1200..1500 s`) of the same buoy HDF5. Overlap with our rows: **`8/25` control rows** start in reused audio (5 in `#68` at `495, 570, 575, 580, 590 s`; 3 in `#1030` at `1200, 1260, 1270 s`), **`0/2` cue rows** start in or overlap reused audio, `2/3` future-placebo windows overlap reused audio (`0/3` start inside), and `5/10` slow-click bouts (`1322..1498 s`) overlap `#1030`.
  - Earlier non-overlapping slices on the same buoy files: `0..180 s` on `2023-12-01` and `2023-12-28` (`array-pace`, `pulse-early`, `lead_download`, `pulse-direction`); `7200..7380 s` on `2024-01-11` (`close-lead`).
- **Simultaneous bottom-hydrophone (`BottomHydrophones`) recordings:**
  - Merged [#70](bottom-pressure.md) used `2023-12-29--17-20-00.flac` (`17:20..17:30 UTC`, simultaneous with our `2023-12-29` window) and `2023-12-19--22-00-00/22-10-00.flac` (11 hours after our `10:45 UTC` `2023-12-19` window).
  - Open [PR #1064](https://github.com/DenisSergeevitch/whales2human/pull/1064) used simultaneous bottom-hydrophone FLACs during our windows on `2023-12-07` (`08:30`, `08:40`), `2023-12-24` (`23:10`), `2023-12-28` (`17:10`, `17:40`), `2023-12-29` (`17:30`), `2024-01-11` (`08:10`, `08:20`), and dev `2023-12-15` (`21:30`, `21:40`), plus non-simultaneous hours on `2023-12-01` (`01:30`, `01:40`) and `2023-12-19` (`22:00`).
  - Only `2024-01-12` had zero buoy or bottom-array overlap across all prior PRs.
- **Sensitivity excluding the 8 reused control rows on `2023-12-29`** (`215` vs `223` holdout controls): frozen `Delta_rate` moves from `-0.045683` to **`-0.043613`** (`Delta_MSE = -0.058154`, `2023-12-29` diff `+0.11302` vs `+0.11526`).
- **Stream integrity note:** `male_slow_clicks.py` pinned the upstream `S09/SHA256SUMS.txt` archive digests in `male-slow-clicks-archives.sha256` and recorded the extracted `events.json` SHA-256 (`18a4426d06869c8e5a63100af0e8ee44414159d9d7f42164cf8c2cb9c0437ecb`), without hashing the full multi-GB streamed HDF5 byte stream during transfer. To allow small range-read verification without downloading multi-GB archives, [male-slow-clicks-slice-sha256.tsv](../../experiments/male-slow-clicks-slice-sha256.tsv) pins `<f4` decoded-sample SHA-256 digests for 18 channel-slices spanning 5 cue bouts across all 3 scored dates (`2023-12-01`, `2023-12-29`, `2024-01-11`).

## What happened by date

| Date | Role | Audio status | Window (min) | Buoys | Events | Decoy (+1.37 s) | Slow clicks | Bouts (`>=2`) | Bouts (`>=3`) | Decoy bouts (`>=2`) | Cue pairs | Control rows | Future placebo | Reg onset |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2023-12-15` | dev | dev (sim. BMH `#1064`) | 15.0 | 4 | 1,090 | 104 | 31 | 6 | 3 | 2 | 5 | 47 | 5 | 2 |
| `2023-12-01` | holdout | untouched (diff. hr `#29`/`#1064`) | 60.0 | 3 | 3,583 | 1,436 | 254 | 39 | 20 | 15 | 12 | 99 | 13 | 2 |
| `2023-12-19` | holdout | untouched (diff. hr `#70`/`#1064`) | 20.8 | 4 | 34 | 2 | 20 | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| `2023-12-28` | holdout | **partly reused** (`#1030`; sim. BMH `#1064`) | 40.0 | 4 | 195 | 2 | 52 | 13 | 9 | 0 | 0 | 4 | 0 | 0 |
| `2024-01-12` | holdout | untouched | 30.0 | 4 | 44 | 0 | 11 | 1 | 1 | 0 | 0 | 2 | 0 | 0 |
| `2023-12-07` | holdout | untouched buoy (sim. BMH `#1064`) | 20.0 | 4 | 87 | 1 | 10 | 1 | 1 | 0 | 0 | 5 | 0 | 0 |
| `2023-12-24` | holdout | untouched buoy (sim. BMH `#1064`) | 20.0 | 4 | 882 | 172 | 14 | 0 | 0 | 0 | 0 | 39 | 0 | 0 |
| `2023-12-29` | holdout | **partly reused** (`#68`, `#1030`; sim. BMH `#70`, `#1064`) | 20.0 | 4 | 1,412 | 1,154 | 134 | 10 | 4 | 4 | 2 | 25 (8 reused) | 3 | 0 |
| `2024-01-11` | holdout | untouched buoy (sim. BMH `#1064`) | 20.0 | 4 | 1,431 | 1,101 | 39 | 3 | 2 | 0 | 2 | 49 | 0 | 2 |

On `2023-12-19` (1.05-2.37 km wide baseline, 0 speaker emissions), the first detected 6-click clang bout began at `t = 851.6 s` (`10:59:39 UTC`, `ICI = 6.69 s`, `f_pk = 3,317 Hz`, `az = +84.5 deg`), matching the field log note that clicks and clangs appeared after engine noise dropped at `10:58 UTC`, followed by a 9-click bout at `t = 1040.4 s` (`ICI = 4.15 s`, `f_pk = 3,167 Hz`, `az = +85.1 deg`). However, no distinct regular-clicking whale was simultaneously localized across all 4 wide-baseline buoys on `2023-12-19`, `2023-12-28`, `2024-01-12`, or `2023-12-07`.

## Frozen primary score and controls (holdout only, non-causal as described)

All forecast scores are leave-one-date-out (LODO) ridge regression residuals (`r_post - r_pred`, in `clicks/s` over `(t_issue, t_issue + 20 s]`, trained strictly on other dates' control rows), averaged equally across eligible dates. Because the frozen rule issues at `t_1 + 0.5 s` while the neighbour veto looks `+2.2 s` past `t_1` and caller azimuth uses the whole bout, this frozen primary score is **not strictly causal**.

| Test / control (frozen) | Pairs | Dates | `Delta_rate` matched (clicks/s) | `Delta_rate` all-ctrl | `Delta_MSE` | Neg dates | LODO drop range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary (`t_1 + 0.5 s`, `>=2` clicks)** | **16** | **3** | **-0.045683** | **-0.029985** | **-0.057877** | **2/3 (66.7%)** | **-0.126153 to +0.012672** |
| Primary excl. 8 reused controls (post-hoc) | 16 | 3 | -0.043613 | -0.021399 | -0.058154 | 2/3 (66.7%) | -0.121929 to +0.012371 |
| Primary excl. `2023-12-29` bout #4 (post-hoc) | 15 | 3 | -0.141480 | -0.133159 | -0.107417 | 3/3 (100.0%) | -0.167264 to -0.126153 |
| Future-cue placebo (`t_0 - 30 s`) | 16 | 2 | +0.107395 | +0.113002 | -0.110307 | 0/2 (0.0%) | +0.106815 to +0.107975 |
| Regular-click onset control | 2 | 1 | -0.481229 | -0.580992 | 0.000000 | 1/1 | n/a |
| Sensitivity: `t_0 + 0.5 s` onset | 19 | 2 | -0.076217 | n/a | -0.087462 | 2/2 | -0.122176 to -0.030258 |
| Sensitivity: 4-buoy dates only | 4 | 2 | -0.023569 | -0.022790 | -0.012455 | 1/2 | -0.162394 to +0.115257 |
| Sensitivity: `>=3` slow clicks only | 9 | 2 | -0.142918 | -0.118723 | -0.125444 | 2/2 | -0.162394 to -0.123441 |

Per-date frozen primary breakdown (**16 pairs from 14 distinct bouts**):
- `2023-12-01` (3 buoys, `n = 12` pairs from **11 bouts** — 1 bout at `t_0 = 3782.2 s` had 2 distinct active recipients): cue residual `+0.13613`, matched control `+0.22604` (all-ctrl `+0.18050`), diff **`-0.08991`** (all-ctrl `-0.04437`), MSE `0.191792 -> 0.273907` (persistence MAE `0.53750` vs history MAE `0.33299`), stop fraction `0/12`.
- `2023-12-29` (4 buoys, `n = 2` pairs from **2 bouts**, partly reused): cue residual `-0.05829`, matched control `-0.17355` (all-ctrl `-0.18843`), diff **`+0.11526`** (all-ctrl `+0.13014`; excl. 8 reused controls `+0.11302`), MSE `0.099202 -> 0.113110`, stop fraction `0/2`.
- `2024-01-11` (4 buoys, `n = 2` pairs sharing **1 bout** at `t_0 = 1175.9 s`, `az = 155.0 deg`): cue residual `-0.30394`, matched control `-0.14155` (all-ctrl `-0.12823`), diff **`-0.16239`** (all-ctrl `-0.17572`), MSE `0.103917 -> 0.181525`, stop fraction `1/2`.

Key null, uncertainty, and secondary figures (frozen primary):
- Date-bootstrap 95% CI on matched `Delta_rate` (2,000 draws across 3 dates): **`[-0.16239, +0.11526]`**.
- **Within-recording circular time-shift null (999 shifts, seed `20261222`):**
  - Frozen mismatched `p_shift` (preserved for transparency; compares matched-control observed `-0.045683` against all-control shifts): `0.311` (flawed).
  - **Corrected like-for-like `p_shift` (matched controls vs matched controls):** observed `-0.045683`, **`p_shift = 0.310`** (null median `-0.004583`, p05 `-0.134030`, p95 `+0.132863`).
  - **Corrected like-for-like `p_shift` (all controls vs all controls):** observed **`-0.029985`**, **`p_shift = 0.383`** (null median `-0.007647`, p05 `-0.138445`, p95 `+0.145056`).
- Synthetic planted-effect power calibration (200 draws per size from pure control-pool null): false-positive rate at `0.00` = `0.0%`; power at `-0.10` = `12.5%`, at **`-0.20` = `36.0%`**, at `-0.30` = `70.0%`.
- Secondary endpoints (descriptive only): 20 s cessation was `1/16` (`6.25%`) on cue rows vs `25/223` (`11.21%`) on control rows; slow-click reply at `az_B +/- 6 deg` within 45 s was `1/16` (`6.25%`); azimuth-drift rate change was `+0.0869 deg/s` (`n = 13`).

## Pre-registered gate status (frozen primary)

*Note: In the frozen script (`male_slow_clicks.py` lines 1087 and 1092), missing control rows (`delta_rate is None`) defaulted to `True` (`PASS`) instead of `INCONCLUSIVE`. Neither control was empty on this holdout (`n = 16` future placebo, `n = 2` regular onset), and `male_slow_clicks_posthoc.py` fixes missing controls to return `INCONCLUSIVE`.*

| Gate | Requirement | Observed (frozen) | Status |
| --- | --- | --- | --- |
| Support: pairs | `>= 20` cue pairs | `16` | FAIL |
| Support: dates | `>= 4` eligible dates | `3` | FAIL |
| Support: power | `>= 70%` at `-0.20 clicks/s` | `36.0%` | FAIL |
| G1: effect size | `Delta_rate <= -0.05` | `-0.045683` (all-ctrl `-0.029985`) | FAIL |
| G2: out-of-date MSE | `Delta_MSE > 0` | `-0.057877` | FAIL |
| G3: circular shift | `p_shift < 0.05` | `0.310` matched / `0.383` all-ctrl (frozen mismatched `0.311`) | FAIL |
| G4: LODO & dates | max drop `< 0` and `>= 75%` neg | `+0.012672`, `66.7%` | FAIL |
| G5: future placebo | beats `t_0 - 30 s` | `-0.0457` vs `+0.1074` (`n=16`) | PASS |
| G6: reg onset | beats regular-click onset | `-0.0457` vs `-0.4812` (`n=2`) | FAIL |
| G7: decoy shift | `+1.37 s` decoy bouts `<= 10%` | `19/69 (27.5%)` | FAIL |

## Post-hoc strictly causal rescore (added after review)

To remove both lookahead sources flagged in review, `experiments/male_slow_clicks_posthoc.py` rescores the same extracted events using:
1. **Strictly causal issue time after the `+/- 2.2 s` neighbour veto closes** (since `t_1 - t_0 >= 2.8 s > 2.2 s`, click 1's veto has already closed before `t_1`, and click 2's veto closes at `t_1 + 2.2 s` in `Rec-B` arrival time): primary post-hoc issue time **`t_issue = t_1 + 2.7 s`** (`2.2 s` veto close + the original `0.5 s` confirmation margin; committed in [male-slow-clicks-causal-rows.tsv](../../experiments/male-slow-clicks-causal-rows.tsv)), plus immediate veto-close sensitivity **`t_issue = t_1 + 2.2 s`**.
2. **Caller azimuth from clicks 1-2 only** (`az_first2`, circular mean of `b[0]` and `b[1]`; max shift vs whole-bout median is `1.298 deg` across all 69 bouts).
3. **Causal regular-onset control** issued at `t_3 + 0.5 s` (after click 4 confirms the `>=4`-click burst) and **corrected like-for-like 999-shift `p_shift`** + missing-control `INCONCLUSIVE` gate logic.

| Post-hoc causal specification | Pairs | Dates | `Delta_rate` matched | `Delta_rate` all-ctrl | `Delta_MSE` | `p_shift` (matched / all-ctrl) | Reg-onset (`t_3+0.5`) | Power at `-0.20` |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| **`t_1 + 2.7 s`, clicks 1-2 az** | **16** | **3** | **-0.152207** | **-0.134798** | **-0.048937** | **0.043 / 0.068** | **-0.281762 (`n=2`)** | **33.0%** |
| `t_1 + 2.7 s`, excl. 8 reused controls | 16 | 3 | -0.154299 | -0.126336 | -0.047614 | n/a | n/a | n/a |
| `t_1 + 2.7 s`, excl. `2023-12-29` bout #4 | 15 | 3 | -0.201168 | -0.181498 | -0.063457 | 0.009 / 0.019 (0.010 / 0.023*) | -0.281762 (`n=2`) | 32.5% |
| `t_1 + 2.2 s`, clicks 1-2 az (veto close) | 16 | 3 | -0.122858 | -0.123715 | -0.073167 | 0.071 / 0.087 | -0.281762 (`n=2`) | n/a |
| `t_1 + 2.2 s`, excl. `2023-12-29` bout #4 | 15 | 3 | -0.197503 | -0.196098 | -0.104733 | n/a | -0.281762 (`n=2`) | 32.0% |
| `t_1 + 2.7 s`, 4-buoy dates only | 4 | 2 | -0.131113 | -0.144460 | +0.090103 | n/a | n/a | n/a |
| `t_1 + 2.7 s`, `>=3` slow clicks only | 8 | 2 | -0.155011 | -0.129780 | -0.082409 | n/a | n/a | n/a |

Per-date breakdown at `t_1 + 2.7 s` (**16 pairs from 14 distinct bouts**): `2023-12-01` (`n=12` from 11 bouts, diff `-0.19440`), `2023-12-29` (`n=2` from 2 bouts, diff `-0.12326`, 0 cue rows in reused audio), `2024-01-11` (`n=2` sharing 1 bout, diff `-0.13897`); date-bootstrap 95% CI `[-0.19440, -0.12326]`, future placebo `+0.107395`. Although the point estimate shifts more negative at `t_1 + 2.7 s` (and matched `p_shift` reaches `0.043`, vs `0.068` all-ctrl and `0.071`/`0.087` at `t_1 + 2.2 s`), this is **post-hoc**, out-of-date **`Delta_MSE` remains negative (`-0.048937`)**, the causal regular-onset control is still more negative (`-0.281762`), decoy rate remains `27.5%`, and support/power (`16` pairs, `3` dates, `33.0%` power) remain far below floor. **The verdict stays Inconclusive (underpowered).** *(Asterisk in the table above: `p_shift` recomputed with `2023-12-29` bout #4's two events also omitted from the 999-shift pool; see next section.)*

## TDOA ambiguity audit (all 16 frozen and 16 causal pairs; added after review)

After verifying all 18 decoded-sample digests in [male-slow-clicks-slice-sha256.tsv](../../experiments/male-slow-clicks-slice-sha256.tsv), independent detection from the original S09 audio rebuilt four of the five pinned cue bouts (`2023-12-01` `#7` and `#23`, `2023-12-29` `#2`, `2024-01-11` `#3`). On the fifth (`2023-12-29` bout #4, `t_0 = 674.5880 s`, `t_1 = 679.0855 s`, filed at `45.914 deg`, listener at `133.332 deg` frozen / `133.241 deg` causal), both clicks are ambiguous on 4 buoys and match the listener itself:

- **Listener median TDOAs relative to `Rec-B`** (15 clean nearby clicks at `133.2-133.5 deg`): `Rec-A -357.0 ms`, `Rec-C +38.5 ms`, `Rec-D +358.0 ms`.
- **Click 1 (`674.5880 s`):** filed `45.614 deg` (`rms = 0.0 ms`, `un = 1.0435`, `Rec-A +385.5`, `Rec-C +590.5`, `Rec-D +341.5 ms`) vs alternative **`133.125 deg`** (`rms = 0.0 ms`, `un = 0.9708`, `Rec-A -357.0`, `Rec-C +38.5`, `Rec-D +341.5 ms`), plus a third candidate at `-64.369 deg` (`rms = 1.390 ms`).
- **Click 2 (`679.0855 s`):** filed `46.214 deg` (`rms = 0.0 ms`, `un = 1.0279`, `Rec-A +390.5`, `Rec-C +565.0`, `Rec-D +358.5 ms`) vs alternative **`133.201 deg`** (`rms = 0.0 ms`, `un = 0.9957`, `Rec-A -357.0`, `Rec-C +39.0`, `Rec-D +358.5 ms`). The `46 deg` reading forces `Rec-C` to jump `-25.5 ms` (`590.5 -> 565.0 ms`), whereas `133 deg` keeps `Rec-A` identical (`-357.0 ms`) and `Rec-C` within `0.5 ms`.
- **Listener regular train:** Both clicks fall straight on the `133 deg` whale's regular train (`673.7880`, `674.5880`, `675.3325`, `676.0990 s`, then `679.0855`, `679.8330`, `680.6445`, `681.5480 s`). Note that `673.7880 s` was likewise mislocalized to `-60.621 deg` (`rms = 0.0 ms`) despite having a zero-residual alternative at `133.429 deg` (`Rec-A -359.5`, `Rec-C +36.5`, `Rec-D +353.0 ms`). Because the mislocalization moved `674.5880` and `679.0855` `87 deg` away from `133 deg`, they bypassed both the `+/- 2.2 s` neighbour veto (`<= 5 deg`) and the `|daz(A, B)| >= 15 deg` separation rule.
- **Why `male_slow_clicks.py` missed it:** Four buoys yield only 3 independent TDOAs for 3 unknowns `(x, y, z)`, so distinct feasible peak combinations tie at `rms = 0.0 ms` and minimizing `rms` (line 426) cannot choose between them.

**Check across all 16 frozen and 16 causal pairs (15 union bouts, 53 clicks):** Streaming the exact 12 covering 150 s chunks from S09 (0 raw audio saved) and enumerating every feasible candidate combination both inside `associate()`'s exact pool (`snr >= 8`, `imp >= 3`, `|fL - fL_a| <= 0.35`, top `cap`), without `cap` (`nocap`), and without the `|fL - fL_a|` spectral gate (`nofL`) — full per-click table in [male-slow-clicks-alt-az.tsv](../../experiments/male-slow-clicks-alt-az.tsv):

| Date & bout | Buoys | Clicks | Sets (frozen / causal) | Filed `az_bout` | Listener `az_b` | Pool `sols` (c0 / c1) | Any alt `>5 deg` in pool (c0, c1 / later) | Alt `<=6 deg` of B (pool / `nofL`) | Notes |
| --- | ---: | ---: | --- | ---: | --- | --- | --- | --- | --- |
| `2023-12-01` `#5` | 3 | 3 | yes / yes | `93.611` | `67.175` / `67.194` | `1 / 1` | none / none | `0 / 0` | unique |
| `2023-12-01` `#6` | 3 | 2 | yes / yes | `93.453` | `67.256` / `67.266` | `1 / 1` | none / none | `0 / 0` | unique |
| `2023-12-01` `#7` | 3 | 3 | yes / yes | `103.993` | `67.258`; `88.948` / `88.956` | `1 / 1` | none / c2: `13.642 deg` (`rms=0`) | `0 / 0` | c1 unique, `14.816 deg` from `88.948` (bout `15.045 deg`) |
| `2023-12-01` `#8` | 3 | 2 | yes / yes | `55.297` | `103.824` / `103.836` | `1 / 1` | none / none | `0 / 0` | unique |
| `2023-12-01` `#10` | 3 | 5 | yes / yes | `102.984` | `34.761` | `1 / 1` | none / none | `0 / 0` | c2: 1 `nofL` alt (not near B) |
| `2023-12-01` `#12` | 3 | 2 | yes / yes | `120.088` | `34.448` / `34.421` | `1 / 1` | none / none | `0 / 0` | unique |
| `2023-12-01` `#13` | 3 | 11 | yes / no | `56.110` | `28.509` | `1 / 1` | none / none | `0 / 0` | c7: 3 `nofL` alts (not near B) |
| `2023-12-01` `#20` | 3 | 2 | yes / yes | `94.481` | `31.639` / `31.484` | `1 / 1` | none / none | `0 / 0` | unique |
| `2023-12-01` `#23` | 3 | 6 | yes / yes | `57.973` | `18.724` / `18.548` | `1 / 1` | none / none | `0 / 0` | c1, c3: 1 `nofL` alt each (not near B) |
| `2023-12-01` `#24` | 3 | 2 | no / yes | `105.081` | `17.478` | `1 / 1` | none / none | `0 / 0` | unique |
| `2023-12-01` `#30` | 3 | 2 | yes / yes | `22.996` | `71.088` / `71.135` | `1 / 1` | none / none | `0 / 0` | unique |
| `2023-12-01` `#39` | 3 | 3 | yes / yes | `62.373` | `27.565` / `27.566` | `1 / 1` | none / none | `0 / 0` | c2: 1 `nofL` alt (not near B) |
| `2023-12-29` `#2` | 4 | 2 | yes / yes | `-27.101` | `7.561` / `7.596` | `1 / 1` | none / none | `0 / 0` | c0: 2 `nofL` alts (not near B); `rms 0.0 / 0.163 ms` |
| **`2023-12-29` `#4`** | **4** | **2** | **yes / yes** | **`45.914`** | **`133.332` / `133.241`** | **`3 / 2`** | **c0: `133.125`, `-64.369`; c1: `133.201`** | **`1 / 1` (both clicks)** | **likely listener; `Rec-C` jumps `-25.5 ms`** |
| `2024-01-11` `#3` | 4 | 6 | yes / yes | `154.983` | `0.259`; `36.752` | `1 / 1` | none / none (c5: 2 sols `<=5 deg` of `158.4`) | `0 / 0` | c0/c1: 1/3 `nofL` alts (not near B); `rms 0.322/0.087 ms` |

Across all 15 union bouts, removing `cap` added zero new candidate solutions anywhere, and `2023-12-29` bout #4 is the **only** bout whose first two clicks admit an alternative direction in the candidate pool (or any solution within `6 deg` of a listener even after dropping the `|fL - fL_a|` spectral gate).

**Post-hoc scores excluding `2023-12-29` bout #4** (cue and future-placebo rows dropped; the `+/- 30 s` control-exclusion zone around `674.6..679.1 s` is left fixed, so this is a sensitivity check rather than a full re-extraction):
- **Frozen (`t_1 + 0.5 s`):** `15` pairs from `13` bouts across `3` dates (`2023-12-01` `12/11`, `2023-12-29` `1/1`, `2024-01-11` `2/1`); `Delta_rate = -0.141480` matched (`-0.133159` all-ctrl; `-0.142893` excl. 8 reused controls), `Delta_MSE = -0.107417`, `3/3` dates negative, LODO `-0.167264` to `-0.126153`, date-bootstrap 95% CI `[-0.17213, -0.08991]`, `p_shift = 0.044` matched / `0.065` all-ctrl (unchanged 999-shift pool) or `0.051` / `0.071` (bout #4's two events also removed from the shift pool), future placebo `+0.157628` (`n=15`), reg-onset `-0.481229` (`n=2`), power `34.0%` at `-0.20 clicks/s`.
- **Post-hoc strictly causal (`t_1 + 2.7 s`, clicks 1-2 az):** `15` pairs from `13` bouts across `3` dates; `Delta_rate = -0.201168` matched (`-0.181498` all-ctrl; `-0.202391` excl. 8 reused controls), `Delta_MSE = -0.063457`, `3/3` dates negative, LODO `-0.232267` to `-0.166683`, 95% CI `[-0.27014, -0.13897]`, `p_shift = 0.009` / `0.019` (unchanged pool) or `0.010` / `0.023` (events removed), causal reg-onset `-0.281762` (`n=2`), power `32.5%`. At `t_1 + 2.2 s`: `Delta_rate = -0.197503`, `Delta_MSE = -0.104733`, power `32.0%`.
- **Decoy rate if bout #4 is removed:** `19/68 = 27.9%` (vs `19/69 = 27.5%` frozen).
- **Verdict unchanged:** Removing bout #4 makes `Delta_MSE` **more negative** under both rules (`-0.057877 -> -0.107417` frozen, `-0.048937 -> -0.063457` causal), regular-onset controls stay more negative, decoy rate stays `~28%`, and support/power stay far below floor. **Inconclusive (underpowered).**

## Crucial methodological finding (post-hoc decoy audit)

All 69 real and 19 decoy holdout slow-click bouts (plus 6 real and 2 decoy dev bouts) are committed in [male-slow-clicks-bouts.tsv](../../experiments/male-slow-clicks-bouts.tsv) for direct verification. Under the frozen `>= 2`-click bout rule, shifting `Rec-D` by `+1.37 s` yielded **19 decoy bouts vs 69 real bouts (`27.5%`)**, driven by dense click traffic on 3-buoy `2023-12-01` (`15/39` decoy) and 4-buoy `2023-12-29` (`4/10` decoy). The five quieter 4-buoy dates had **`0/17` decoy bouts**.

As a **post-hoc diagnostic only** (not altering the frozen primary verdict), tightening the bout requirement to **`>= 3` slow clicks** cuts decoy bouts sharply across both array types:
- All holdout dates (`>= 3` clicks): `39` real bouts, **`2` decoy bouts (`5.1%`)**.
- 4-buoy holdout dates (`>= 3` clicks): `19` real bouts, **`1` decoy bout (`5.3%`)**.
- 3-buoy `2023-12-01` (`>= 3` clicks): `20` real bouts, **`1` decoy bout (`5.0%`)**.

Note also that **even on the `>= 3`-click subset**, `Delta_MSE` remained negative under both the frozen score (`-0.125444`, 9 pairs on 2 dates) and the post-hoc causal rescore (`-0.082409`, 8 pairs on 2 dates).

## Limits and next decisive test

- **No animal reception or causal inference:** A localized buoy arrival time does not prove whale B heard whale A's slow click, especially across multi-kilometre separations where arrival order at B can lag `Rec-B` (and on wide baselines up to 2.37 km, cross-buoy TDOA itself spans up to `~1.6 s`).
- **Small sample, just-determined TDOAs, and 3-buoy concentration:** Both **3-buoy** (`2` independent TDOAs for horizontal `(u_x, u_y)`) and **4-buoy** (`3` independent TDOAs for `(x, y, z)`) localization are **just-determined**, with zero degrees of freedom for an overdetermination residual check; genuine overdetermination requires **`>= 5` buoys**. On 4 buoys, `solve_tdoa` (`male_slow_clicks.py` lines 315-333, 426) returns a nonzero `rms` only when the bounded optimizer (`z in [-600, -5] m`, box `+/- 8 km`) hits a boundary, so multiple distinct peak combinations inside the feasible box tie at `rms = 0.0 ms` (as happened on `2023-12-29` bout #4, above). In addition, 12 of 16 primary cue pairs came from 3-buoy `2023-12-01`, which also had a high decoy rate at `n >= 2`.
- **What would settle Stage 4 for male slow clicks (updated after `#2038`):** Open [PR #2038](https://github.com/DenisSergeevitch/whales2human/pull/2038) (`T-2038`, `@abarsegov`) bounds the average 1-min reaction on AEON near `-1.0 pp` (`-2.7` to `+0.5`, from `27.1%`; pace `-0.8%`, `n=145`; 15-s continuation `71.3%` vs `76.0%` random, `n=275`). Because our active-B cue baseline is `0.81 clicks/s` (`0.41` on controls), an earlier target of `>= 60` pairs powered at `-0.15 clicks/s` (`~19%` of cue baseline / `~36%` of control baseline) would likely still be underpowered for an average effect of `#2038`'s size (scales are not converted exactly). A stronger follow-up on S09 should instead use **wide-baseline 4-buoy (or `>= 5`-buoy overdetermined) recordings** (e.g., `0.5-2.4 km` aperture, where broadside wavefront curvature at `2-4 km` range spans `16-220 ms` at `866-2,366 m` baseline) to test **near vs far** caller-listener separation (addressing `#2038`'s unknown-distance limitation), while validating just-determined 3D range uncertainty under timing jitter and depth bounds (`z in [-600, -5] m`) and **explicitly rejecting multi-solution or listener-train-ambiguous clicks** rather than breaking `rms = 0` ties by loop order. Pre-register a strictly causal (`t_1 + 2.7 s` or later, clicks 1-2 azimuth, matched-control `p_shift`, missing-control `INCONCLUSIVE` gates) `>= 3`-click slow-bout rule across untouched full-length wide-baseline recordings (pinning ETag and hashing decoded slices). Our current 8-date scan produced only `4` four-buoy cue pairs (`3` after excluding `2023-12-29` bout #4; `0` on `2023-12-19`, `1,053-2,366 m`), so a near-vs-far test requires substantially more wide-baseline hours.
- **Progress bar / discoveries:** Unchanged (`INCONCLUSIVE_UNDERPOWERED`).
