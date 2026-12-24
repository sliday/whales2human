# Does 3-of-4 buoy continuation pace coupling hold across multi-hour wide-baseline S09 recordings?

[T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469) · @meowfield with Antigravity (Gemini) · Parent: [T02 Shared rhythm](shared-rhythm.md) · Predecessor: [T-1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) · [Pre-registered plan](../../experiments/s09-3of4-pace-plan.md) · [Replay](../../experiments/README.md#s09-multi-hour-3-of-4-pace-coupling)

**Inconclusive (underpowered on date count: 4 < 5 dates), despite reaching 140 causally verified recipient windows.** Initializing tracks only on strict 4-buoy 3D closure (`<= 2.0 ms`) and allowing bounded `ref+2-of-3` continuation during temporary single-buoy dropouts (`max_consec_3of4 = 4`, `last4_max = 12.0 s`, `min_frac4_win = 0.40`) kept false-positive decoy windows low across `5.12 h` (`18,420 s`) of valid wide-baseline [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) recordings (`C+3 s, D+7 s`: **0/0** primary/checker across all 12 segments; single-buoy `B+5 s`: **1/123** or **0.81%** primary causal and **3/188** or **1.60%** checker eligible across the 8 segments where `ref != B`; **1/140** or **0.71%** overall, see B-as-reference decoy gap below) and rescued **+23.9%** more causally verified windows over the strict `4-of-4` baseline (**113 -> 140** causal, **202** eligible, **129/140** containing at least one 3-of-4 click).

However, only **4 of 8** sampled wide-baseline dates produced a scored causally verified window (`2023-12-29`: 96, `2023-12-24`: 23, `2024-01-04`: 17, `2024-01-11`: 4; `0` on `2023-12-07`, `2023-12-11`, `2024-01-02`, and `2024-01-08`), missing the frozen **5-date** floor. Under the pre-registered decision rule, the verdict is **inconclusive (underpowered)**. Setting aside the date floor, the capped MSE saving (**+0.000507**) passes the `0.0005` floor and `M1` (**0.064888**) beats zero-parameter persistence (**0.079213**), **but with the opposite sign to the pre-registered positive-coupling hypothesis**: all four LODO slopes were negative (**0/4** positive folds, median slope **−0.083**). Moreover, every directional and robustness check failed: fixed positive nudges (`+0.05` and `+0.10`) lost to zero-parameter persistence, the 95% date-bootstrap CI crossed zero (`−0.00155` to `+0.00219`), circular-shift permutation gave **p = 0.139**, the reverse-time future-A placebo (**+0.005905**) beat the real past cue (**−0.001477**), MAE worsened (`0.194974 -> 0.195597`), dropping 3 of 4 dates or trimming track ends turned MSE saving negative (**−0.001218**), and the independent zero-shared-code `L-BFGS-B` tracker gave a negative saving (**−0.001314** on 148 windows, `p_shift = 0.768`).

---

## Pre-registration, calibration audit, and revisions

- **Commit #1 (frozen before reading any held-out Wave 1 or Wave 2 audio):** [`d5accb04c`](https://github.com/meowfield/whales2human/commit/d5accb04c) — `experiments/s09-3of4-pace-plan.md`, `experiments/s09-3of4-pace-archives.sha256`, `experiments/s09_3of4_pace.py`, `experiments/s09_3of4_pace_check.py`. Both the frozen plan and frozen primary scorer (`s09_3of4_pace.py`) remain unmodified after scoring.
- **Calibration threshold discrepancy (`min_n4_track = 8` vs `6`) and post-review rerun at `6`:** Plan line 33 reported an earlier calibration run on spent T-1030 excerpt `2024-01-01--17-01-42--00-25-39.hdf5` (`[240, 720) s`, excluded from held-out) at `min_n4_track = 8` (`13` tracks, `35` windows, `0` `C+3,D+7` decoys, `0` `B+5` decoys), whereas plan lines 15 and 79 and the frozen scored script (`s09_3of4_pace.py` line 45) used `MIN_PAST_N4 = 6`. In response to review, we ran the exact frozen `s09_3of4_pace.py --wave calib --no-score` (and independent checker `s09_3of4_pace_check.py --wave calib --no-score`) on `2024-01-01 [240, 720)` at `MIN_PAST_N4 = 6` (`ref = C`, so `B+5` genuinely shifts a non-reference buoy; zero coupling scores computed):
  - **Primary at `MIN_PAST_N4 = 6`:** `3,407` SW peaks, `21` qualifying tracks, `145` 3-of-4 clicks, **`28` eligible / `20` causally verified** windows (`1` strict 4-of-4), vs `4-of-4` baseline (`20` qualifying tracks, `28` eligible / `17` causally verified); decoys: **`0`** eligible / **`0`** causal on `C+3,D+7`, **`0`** / **`0`** on `B+5` (`9` decoy qualifying tracks, `0` paired windows), and **`0`** / **`0`** on alternate non-reference shifts `A+5` and `D+5`.
  - **Independent checker at `MIN_PAST_N4 = 6`** (live `extract_env_indep` -> `*_c.npz` -> `check_env`): `3,407` SW peaks, `21` qualifying tracks, **`29` eligible** windows; **`0`** `C+3,D+7` decoys and **`0`** `B+5` decoys.
- **Pre-outcome coordinate-frame fix ([`ec488899a`](https://github.com/meowfield/whales2human/commit/ec488899a)) and pre-fix readout disclosure:** Centered the ±25 km horizontal 3D TDOA search box on each array's centroid `mean_p` instead of `(0, 0)` after `2023-12-11--09-49-30` (`x ≈ 25.0–26.4 km`) threw `ValueError: Initial guess is outside of provided bounds` during tracking. **What had been read/printed before `ec488899a`:** only Wave 1 segment #1 (`2023-12-07 [180, 1500)`) had finished tracking, printing a single count-only line (`elig=0, causal=0, dCD=0, dB5=0`; zero windows existed, so no coupling score was possible or computed), and `2023-12-11 [840, 2340)` had streamed its temporary envelopes before crashing with `ValueError`. Zero held-out coupling outcomes had been read, and zero thresholds, models, or verdict rules changed.
- **Conditional Wave 2 trigger:** Wave 1 yielded `69` causally verified windows across `4` dates (`< 100` and `< 5` dates), checked strictly on count-only output with zero coupling scores viewed, triggering the pre-registered Wave 2 reserve (`+2.72 h`, 6 disjoint segments including 8th date `2024-01-08`). (Operational note raised in review: although Wave 1 counts were checked via a count-only runner, `s09_3of4_pace.py` itself defaults to printing scores unless `--no-score` is passed; future protocols should make `--no-score` mandatory before Wave 2 decisions.)
- **Post-review checker completion (this revision):** Without altering the frozen plan or `s09_3of4_pace.py`, added the missing independent envelope-extraction step (`extract_env_indep` -> `*_c.npz`), circular-shift permutation (`shift_perm_svd`), future-A placebo (`placebo_future_svd`), alternate non-reference single-buoy shift (`A+5` when `ref == B`), and offline `--replay-tsv` mode to `experiments/s09_3of4_pace_check.py`, and committed the checker's `212` derived rows in `experiments/s09-3of4-pace-check-rows.tsv`.
- **Same-date overlap disclosure:** Every segment is **100% temporally disjoint** from `#29`, `#68`, `#85`, `#87`, `#608`, and `#1030`. Six of the eight dates (`2023-12-07`, `12-24`, `12-29`, `2024-01-02`, `01-04`, `01-11`) appeared in T-1030 at other timestamps (`2023-12-11--09-49-30` and `2024-01-08` were different deployments or untouched). Returning whales may occur hours apart on the same date, so this tests disjoint multi-hour segments on S09 rather than a new population.

---

## Segment-by-segment tracking, rescue, and decoy controls

All 13 scheduled segments were streamed via a single persistent HTTP/1.1 keep-alive connection in 120 s raw `float32` chunks in RAM (zero raw audio written to disk; temporary 2 kHz envelopes deleted after each segment). Official 64-character archive HDF5 SHA-256 checksums are pinned in [`experiments/s09-3of4-pace-archives.sha256`](../../experiments/s09-3of4-pace-archives.sha256).

| Wave | Date | File (`[start, end)` s) | Dur (s) | Ref | SW peaks | Qual tracks | 3-of-4 clicks | 4-of-4 causal | 3-of-4 elig / causal (strict4) | Decoy `C+3,D+7` (P/C) | Decoy `B+5` (P/C) | Checker elig (matched) |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2023-12-07 | `08-22-00` `[180,1500)` | 1320 | D | 2,981 | 14 | 122 | 0 | 0 / 0 (0) | 0 / 0 | 0 / 0 | 0 (0) |
| 1 | 2023-12-11 | `09-49-30` `[840,2340)` | 1500 | A | 3,994 | 8 | 53 | 0 | 0 / 0 (0) | 0 / 0 | 0 / 0 | 0 (0) |
| 1 | 2023-12-24 | `23-05-40` `[480,2280)` | 1800 | C | 12,932 | 54 | 455 | 14 | 49 / 18 (0) | 0 / 0 | 1 / 1 | 48 (21) |
| 1 | 2023-12-29 | `17-12-53` `[1800,3600)` | 1800 | A | 13,792 | 86 | 612 | 35 | 43 / 37 (3) | 0 / 0 | 0 / 0 | 55 (28) |
| 1 | 2024-01-02 | `18-17-17` `[1740,3540)` | 1800 | C | 11,502 | 62 | 448 | 0 | 0 / 0 (0) | 0 / 0 | 0 / 0 | 0 (0) |
| 1 | 2024-01-04 | `20-55-35` `[1740,3360)` | 1620 | B\* | 9,232 | 48 | 313 | 11 | 12 / 10 (0) | 0 / 0 | 0 / 0\* | 16 (6) |
| 1 | 2024-01-11 | `08-00-48` `[4200,6600)` | 2400 | C | 20,330 | 81 | 807 | 1 | 5 / 4 (0) | 0 / 0 | 0 / 0 | 7 (2) |
| 2 | 2023-12-07 | `08-22-00` `[3240,3840)` | 600 | B\* | 3,925 | 2 | 180 | 0 | 0 / 0 (0) | 0 / 0 | 0 / 0\* | 0 (0) |
| 2 | 2023-12-24 | `23-05-40` `[2940,3720)` | 780 | D | 5,354 | 22 | 228 | 5 | 9 / 5 (0) | 0 / 0 | 0 / 2 | 9 (8) |
| 2 | 2023-12-29 | `17-12-53` `[3600,5400)` | 1800 | D | 13,285 | 94 | 713 | 45 | 75 / 59 (8) | 0 / 0 | 0 / 0 | 69 (41) |
| 2 | 2024-01-04 | `17-32-53` `[240,2040)` | 1800 | B\* | 8,108 | 28 | 258 | 2 | 9 / 7 (0) | 0 / 0 | 0 / 0\* | 8 (6) |
| 2 | 2024-01-08 | `16-57-00` `[840,2040)` | 1200 | B\* | 1,719 | 8 | 24 | 0 | 0 / 0 (0) | 0 / 0 | 0 / 0\* | 0 (0) |
| 2 | 2024-01-11 | `08-00-48` `[7500,11100)` | 3600 | — | — | — | — | — | skipped (`bad_track_B`) | — | — | — |
| **Total (all 12)** | **8 dates** | **12 valid segments** | **18,420** | — | **107,154** | **507** | **4,213** | **113** | **202 / 140 (11)** | **0 / 0** | **1 / 3** | **212 (112)** |
| **Excl. `ref=B` (8 segs)** | **7 dates** | **8 non-`B`-ref segs** | **13,200** | — | **84,170** | **421** | **3,438** | **100** | **181 / 123 (11)** | **0 / 0** | **1 / 3** | **188 (100)** |

*\*B-as-reference decoy gap and post-review `A+5` check:* On the **4 segments** marked `B*` (`2024-01-04` W1 `20-55-35`, `2024-01-04` W2 `17-32-53`, `2023-12-07` W2, and `2024-01-08` W2; `5,220 s` total, contributing **17 of 140** primary causal windows, **21 of 202** primary eligible, and **24 of 212** checker eligible — all 17 causal windows on `2024-01-04`), `Rec-B` was selected as the reference buoy. Shifting `Rec-B` by `+5 s` shifts every delay relative to `{A, C, D}`, so `B+5` cannot test whether `ref+2-of-3` continues false tracks across three mutually unshifted buoys on those 4 segments. (`C+3, D+7` leaves at most two buoys aligned regardless of `ref`, so it remains valid on all 12 segments.) Excluding the 4 `ref = B` segments, the frozen `B+5` decoy rate on the remaining 8 segments is **`1 / 123 = 0.81%`** (primary causal; `1 / 181 = 0.55%` primary eligible) and **`3 / 188 = 1.60%`** (checker eligible) — still well under the `5%` gate. In addition, post-review alternate non-reference single-buoy shift (`A+5 s`) checks were run on **all 4 `ref = B` segments** (`2024-01-04` W1 `20-55-35`, `2024-01-04` W2 `17-32-53`, `2023-12-07` W2, and `2024-01-08` W2), yielding **`0`** eligible / **`0`** causal decoy windows on all four (giving `1 / 140 = 0.71%` primary causal across all 12 valid segments with a valid non-reference single-buoy shift). The updated verifier (`s09_3of4_pace_check.py`) also runs `A+5` whenever `ref == B` for future runs.

*Exclusions and geometry:* `132,253` raw peaks -> `107,154` sperm-whale peaks; `507` qualifying tracks (`>= 10` past clicks, `>= 6` past 4-buoy clicks). Across the window grid: `584` abstentions for no qualifying neighbor, `8` shared-click exclusions (`>= 2` observed buoys within ±3 ms), `173` missing-outcome abstentions, and `62` eligible windows excluded by the dual-solver causal gate (`60` with `max(dc) > 4.0 s`, `9` with `|dc_trf - dc_lbfgs| > 0.5 s`, `7` both). On the `140` causally verified windows (`87` unique `(file, A, B)` pairs, `59` unique recipients `B`), inter-whale distance `d_AB` spanned `345.4–9,070.8 m` (median `2,695.3 m`), TDOA separation `35.4–1,809.9 ms` (median `195.3 ms`), `frac4_min` `0.43–1.00` (median `0.75`), and solver lag disagreement `|dc_trf - dc_lbfgs|` had median **`1.28e-09 s`** (range `1.44e-14–0.461 s`). `2024-01-11 [7500, 11100)` triggered `bad_track_B` (non-finite buoy track values), consistent with the overview note that Rec-B contains two merged tracks.

### Zero-window dates: decisive candidate-track and stopping-rule tables

To allow offline verification of why the four dates with no scored window (`2023-12-07`, `2023-12-11`, `2024-01-02`, and `2024-01-08`; `5` valid segments) yielded `0` eligible and `0` causally verified windows under the frozen primary `3-of-4` tracker without downloading S09 audio, we re-streamed all 5 segments once (matching stored `<f4` digests bit-for-bit on the 4 previously hashed segments, pinning the 4 missing `2023-12-11` digests, and reproducing every original tracking and abstention count identically) and committed:

- [`experiments/s09-3of4-pace-zero-tracks.tsv`](../../experiments/s09-3of4-pace-zero-tracks.tsv) (`2,690` raw candidate tracks, SHA-256 `5b909962c675c43381526cebe7a33f9f348e401ba869d56b83348aeabd1e1c9c`): every raw track's click counts, 4-buoy count, span, qualifying flag, and dominant stopping rule.
- [`experiments/s09-3of4-pace-zero-clicks.tsv`](../../experiments/s09-3of4-pace-zero-clicks.tsv) (`4,627` clicks across all `94` qualifying tracks, SHA-256 `3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b`): exact click times, delays, and `is_3of4` flags (same 13-column schema as `s09-3of4-pace-clicks.tsv`). The other `2,596` raw tracks all had `< 10` total clicks (`4,574` clicks total; none reached `MIN_PAST_CLICKS = 10`).
- [`experiments/s09-3of4-pace-zero-windows.tsv`](../../experiments/s09-3of4-pace-zero-windows.tsv) (`7,501` recipient window checks, SHA-256 `2b3c19b1bf98eabfcd0ec81ed56b11c319da6cdc68b3cdfda4e39cba4b57d837`): every `(t0_rel, tid_b)` with `len(pb) >= 10` and its exact stopping rule.
- [`experiments/s09-3of4-pace-zero-neighbors.tsv`](../../experiments/s09-3of4-pace-zero-neighbors.tsv) (`3,670` neighbor checks, SHA-256 `109a82f0f97cefba48ace80921df2e32ab31b2f124306a0730a0db80c4d821ce`): every active neighbor track (`len(pa) >= 10`) tested on the `159` recipient checks that passed all pre-neighbor filters.
- [`experiments/s09-3of4-pace-zero-buoys.tsv`](../../experiments/s09-3of4-pace-zero-buoys.tsv) (`137` unique `t0` times, SHA-256 `e3bd0020a869ead181b955e63267806770b7065d613dc63f7ef9c7f1af516711`): 4-buoy coordinates wherever `loc3d_trf` was evaluated.

| Wave | Date (`[start, end)`) | Ref | Raw tracks (`<10` cl) | Qual tracks (clicks) | Window checks (`last4>15s` / `<3 ICI` / `frac4<0.4` / `res_b>2.5 ms` / `no_nb`) | Neighbor checks (`last4>15s` / `<3 ICI` / `sep<35 ms`) | Eligible |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 2023-12-07 `[180,1500)` | D | 183 (169) | 14 (447) | 871 (`789` / `66` / `1` / `1` / `14`) | 74 (`70` / `4` / `0`) | 0 |
| 1 | 2023-12-11 `[840,2340)` | A | 707 (699) | 8 (255) | 602 (`582` / `20` / `0` / `0` / `0`) | 0 (`0` / `0` / `0`) | 0 |
| 1 | 2024-01-02 `[1740,3540)` | C | 1,097 (1,035) | 62 (3,267) | 5,592 (`4,917` / `550` / `0` / `1` / `124`) | 3,583 (`3,245` / `286` / `52`) | 0 |
| 2 | 2023-12-07 `[3240,3840)` | B | 591 (589) | 2 (506) | 29 (`0` / `9` / `3` / `0` / `17`) | 0 (`0` / `0` / `0`) | 0 |
| 2 | 2024-01-08 `[840,2040)` | B | 112 (104) | 8 (152) | 407 (`368` / `35` / `0` / `0` / `4`) | 13 (`11` / `2` / `0`) | 0 |
| **Total** | **4 dates, 5 segs** | — | **2,690 (2,596)** | **94 (4,627)** | **7,501 (`6,656` / `680` / `4` / `2` / `159`)** | **3,670 (`3,326` / `292` / `52`)** | **0** |

On `2024-01-02`, note that the `4-of-4` baseline (not primary `3-of-4`) had `1` eligible window (`0` causally verified; `abstained_shared = 2`, `abstained_no_outcome = 3`). `s09_3of4_pace_replay_table.py` replays all `94` qualifying tracks, `7,501` window checks, and `3,670` neighbor checks offline from these tables (`eligible=0`, `max_res_err=4.88e-07 ms`, `max_sep_err=4.84e-05 ms`).

---

## Primary and control results (`140` causally verified windows, `4` dates)

Derived primary table: [`experiments/s09-3of4-pace-rows.tsv`](../../experiments/s09-3of4-pace-rows.tsv) (SHA-256 `134529f1f1df9711bf2cd8fa8b871118284511fdcd9ce45138f6bdfcdf9bd399`, `202` eligible rows, `140` causally verified, `0.00e+00` arithmetic residual).

### Per-date breakdown (capped-date-weighted LODO ridge, `w_d = min(n_d, 10) / n_d`, `lambda = 20.0`)

| Date | `n` causal (`pairs`, max pair) | `strict_4of4` | `MSE(M0)` | `MSE(M1)` | Saving `M0 − M1` | LODO slope `beta_A` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023-12-24 | 23 (`15`, 4) | 0 | 0.024898 | 0.027335 | −0.002436 | −0.1458 |
| 2023-12-29 | 96 (`56`, 7) | 11 | 0.062978 | 0.061883 | +0.001095 | −0.0440 |
| 2024-01-04 | 17 (`13`, 3) | 0 | 0.078323 | 0.076300 | +0.002023 | −0.0730 |
| 2024-01-11 | 4 (`3`, 2) | 0 | 0.140357 | 0.137753 | +0.002604 | −0.0937 |

### Model, baseline, and falsification summary

| Check | Causal verified (`n = 140`, 4 dates) | All eligible (`n = 202`, 4 dates) |
| --- | ---: | ---: |
| Zero-parameter persistence (`y_hat = 0`) | 0.079213 | 0.089908 |
| Persistence `+ 0.05 * da` (`p_shift`) | 0.079232 (`p = 0.384`) | 0.090136 (`p = 0.498`) |
| Persistence `+ 0.10 * da` (`p_shift`) | 0.079643 (`p = 0.384`) | 0.090783 (`p = 0.498`) |
| Persistence `− 0.10 * da` | 0.080349 | 0.090708 |
| `M0` (`b2, db_prev`) capped MSE / MAE | 0.065395 / 0.194974 | 0.072421 / 0.210216 |
| `M1` (`b2, db_prev, da`) capped MSE / MAE | 0.064888 / 0.195597 | 0.071680 / 0.209236 |
| Saving `M0 − M1` (`rel`, 95% date-boot CI) | +0.000507 (`+0.77%`, `−0.00155` to `+0.00219`) | +0.000741 (`+1.02%`, `−0.00084` to `+0.00256`) |
| Relative saving 95% date-boot CI | `−4.51%` to `+2.40%` | `−1.28%` to `+3.27%` |
| `M0 + 0.10 * da` / `M0 − 0.10 * da` | 0.067837 / 0.064518 | 0.075160 / 0.071357 |
| Equal-date saving (`n_d >= 10`, 3 dates) | +0.000227 | +0.000221 |
| Pooled MSE `M0` -> `M1` (persistence) | 0.060796 -> 0.060126 (0.074825) | 0.061187 -> 0.060510 (0.078050) |
| Positive LODO folds / median slope | **0 / 4** (`−0.0834`) | **0 / 4** (`−0.1095`) |
| Circular-shift `p_shift` (999 draws) | 0.139 | 0.147 |
| Dominant-pair-per-date deletion | −0.000393 (`n = 124`) | −0.000933 (`n = 185`) |
| Trimmed-track-end (`>= 10 s` tails) | −0.001218 (`n = 117`) | −0.000377 (`n = 171`) |
| Future-A placebo: `S_past` vs `S_future` | **−0.001477 vs +0.005905** (`n = 42`) | **−0.000734 vs +0.005461** (`n = 56`) |
| `3-of-4` rescued subset (`strict_4of4 = 0`) | +0.000488 (`n = 129`, 4 dates) | +0.000433 (`n = 187`, 4 dates) |
| `strict_4of4` subset (`strict_4of4 = 1`) | n/a (`n = 11`, 1 date) | +0.002161 (`n = 15`, 2 dates) |
| Cluster OLS `beta_A ± SE` (`t`-CI95, 1-sided upper) | −0.144 ± 0.066 (`−0.354` to `+0.067`, **`+0.012`**) | −0.137 ± 0.049 (`−0.293` to `+0.020`, **`−0.021`**) |

- **Leave-one-date-out jackknife (causal verified):** drop `2023-12-24`: `+0.000806`; drop `2023-12-29`: **`−0.000037`**; drop `2024-01-04`: **`−0.002782`**; drop `2024-01-11`: **`−0.000091`**.
- **Wave 1 descriptive check (before Wave 2):** `69` causal windows on `4` dates, `M0 = 0.054053 -> M1 = 0.054722`, saving **`−0.000669`** (persistence `0.064190`).
- **Counterexamples (largest opposite-sign `da * y`):**
  - `2023-12-29` `t0 = 5240` (`A=2140, B=2090`, `dc = 3.427 s`): `da = +0.473`, `y = −0.769`
  - `2023-12-29` `t0 = 4390` (`A=1199, B=1094`, `dc = 0.565 s`): `da = −0.500`, `y = +0.707`
  - `2023-12-29` `t0 = 4510` (`A=1119, B=1129`, `dc = 3.466 s`): `da = −0.486`, `y = +0.533`
- **Why the negative point estimate is NOT a finding:** Although `M1` lowered capped MSE by `+0.000507` (clearing the `0.0005` floor) and beat zero-parameter persistence (`0.064888` vs `0.079213`), it did so with a **negative slope (`−0.083`, `0/4` positive folds)** opposite to the pre-registered positive-coupling direction and failed every robustness check: `MAE` increased (`0.194974 -> 0.195597`), `p_shift = 0.139`, 95% bootstrap CI crossed zero, future-A placebo (`+0.005905`) far beat past-A (`−0.001477`), 3 of 4 jackknife omissions flipped negative, dominant-pair deletion flipped negative (`−0.000393`), trimmed track ends flipped negative (`−0.001218`), and the independent `L-BFGS-B` end-to-end tracker flipped negative (**−0.001314**).

---

## Independent verification and solver-boundary sensitivity

The zero-shared-code verifier [`experiments/s09_3of4_pace_check.py`](../../experiments/s09_3of4_pace_check.py) (independent keep-alive byte-range HDF5 streamer + 5 s block `float64` envelope extraction `extract_env_indep` -> `*_c.npz`, greedy peak finder, FFT Pearson cross-correlation, adaptive LM + `L-BFGS-B` 3D solver, augmented SVD weighted ridge regression, circular-shift permutation, and future-A placebo) produced:

- **Envelope agreement:** `max |env_p − env_c| = 1.46e-05` across all freshly streamed segments (note: the original Wave 1 run of `2023-12-11` reused already-extracted envelopes from the aborted pre-fix run; the post-review re-stream of `2023-12-11 [840, 2340)` reproduced every primary tracking and abstention count identically and pinned its four `<f4` full-segment SHA-256 digests). Live end-to-end `extract_env_indep` -> `check_env` was re-verified on `2024-01-01 [240, 720)` (`3,407` peaks, `21` qual tracks, `29` eligible, `0` `C+3,D+7` and `0` `B+5` decoys).
- **Exact SVD replay of primary's 140 causal rows (`--replay-tsv`):** `M0 = 0.065394786` (`diff = 2.78e-17`), `M1 = 0.064887982` (`diff = 0.0`), `p_shift = 0.139`, future-A placebo `S_past = −0.001477` vs `S_future = +0.005905` (`n = 42`).
- **Offline forecast and click-to-window rebuild replay ([`s09_3of4_pace_replay_table.py`](../../experiments/s09_3of4_pace_replay_table.py)):** finishes in `< 4 s` (`max_arith_err = 0.00e+00`), reproducing every primary and secondary score, permutation p-value, placebo, bootstrap CI, and OLS estimate identically from `s09-3of4-pace-rows.tsv`. Using the committed derived tracked-click table [`experiments/s09-3of4-pace-clicks.tsv`](../../experiments/s09-3of4-pace-clicks.tsv) (`10,674` tracked clicks across all `105` tracks behind the `202` windows: `tid`, `t_rel_s`, `t_abs_s`, `tau_A..D_ms`, `is_3of4`; SHA-256 `3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119`) and window-time 4-buoy coordinate table [`experiments/s09-3of4-pace-buoys.tsv`](../../experiments/s09-3of4-pace-buoys.tsv) (`140` unique window times; SHA-256 `e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457`), it also rebuilds all `202` window pace values (`a1, a2, b1, b2, b3, da, y, da_fut`, 3-of-4 counts/fractions, track tails), TDOA separations (`sep_ms`), 3D closure residuals (`res_a_ms, res_b_ms`), and dual-solver TRF + L-BFGS-B causal lags (`dcausal_trf_s, dcausal_lbfgs_s, causal_verified`) offline without audio (`max_pace_err = 0.00e+00`, `max_sep_err = 0.00e+00`, `max_closure_err = 3.35e-10 ms`, `max_dc_err = 1.11e-06 s`).
- **Decoded-sample slice digests ([`experiments/s09-3of4-pace-slices.tsv`](../../experiments/s09-3of4-pace-slices.tsv), SHA-256 `733eaf1a5f35f6b22de93931fb670d6f4b15de6c67800b079ba1478f461fa235`, `76` rows):** Pins decoded little-endian `float32` (`<f4`) SHA-256 digests (`file, channel, first_sample, last_sample, dtype, sha256, scope`) for all `48` full-segment channels across all **`12/12` valid segments** (including the 4 `2023-12-11--09-49-30` `[840, 2340)` digests added post-review) plus `28` short 10 s Range-verifiable window slices across all `7` productive segments on the `4` scored dates. All `7` productive segments and all `4` previously hashed zero-window segments matched their original decoded `<f4` digests bit-for-bit during export.
- **Committed independent checker table ([`experiments/s09-3of4-pace-check-rows.tsv`](../../experiments/s09-3of4-pace-check-rows.tsv), SHA-256 `d5e8e2e295c794967990f5fa7f8c53ced41a28ab02146e28932a9ae2311b4859`, `212` eligible rows, `0.00e+00` arithmetic residual):** Replayed offline via `python3 -I experiments/s09_3of4_pace_check.py --replay-tsv` in `< 2 s`:
  - Matches **`112/212`** rows to primary (`max |dy| = 0.352`, `max |dda| = 0.515`, `max |ddc_lb| = 0.226`); the remainder diverged at the `2.000 ms` 3D closure seeding boundary between TRF and L-BFGS-B, where seeding or omitting a single marginal click cascades into track IDs and occasional click-assignment differences.
  - `dc_lbfgs <= 4.0 s` (`n = 148`, 4 dates): `M0 = 0.066696 -> M1 = 0.068010`, saving **`−0.001314`** (persistence `0.068360`, `1/4` positive folds, circular-shift `p_shift = 0.768`).
  - All eligible (`n = 212`, 4 dates): `M0 = 0.072786 -> M1 = 0.073282`, saving **`−0.000496`** (`p_shift = 0.494`).
  - Note: `da_fut` was added to `check_env()` post-review and was not stored in the original 212-row checker capture; offline SVD future-A placebo verification therefore runs on primary's 202-row TSV, while fresh streaming runs of `s09_3of4_pace_check.py` also populate `da_fut` on checker rows.

---

## Synthetic power calibration (500 draws each on realized design)

Using within-date circularly shifted residuals of `M0` plus planted `beta_true * da` (fast no-nested-permutation proxy for the Pass rule: `saving >= 0.0005`, `MSE(M1) < MSE(pers)`, majority folds `> 0`, `wins_ge5 >= 70%`, 95% date-bootstrap CI `> 0`):

| Planted `beta_true` | Pass rate (no nested perm) | Fail rate (`saving <= 0` or loses to pers) |
| ---: | ---: | ---: |
| 0.05 | 0.2% | 78.8% |
| 0.10 | 1.4% | 65.0% |
| 0.20 | 19.2% | 17.8% |
| 0.30 | 41.2% | 0.6% |
| 0.50 | 85.4% | 0.0% |

With `140` windows on `4` dates, this design detects strong positive coupling (`beta >= 0.50`) reliably (`85.4%`) but has low power for weak effects (`<= 0.20`), consistent with [T-1171](../../discoveries/side-by-side.md)'s `< 5%` upper bound off Hawaii and [T-1064](https://github.com/DenisSergeevitch/whales2human/pull/1064)'s `4%` power at `beta = 0.20` on BMH-7. As also noted in pre-scoring review (and confirmed by the `65.0%` fail rate at `beta_true = 0.10` above), a fail rule triggered by `S <= 0` alone without an explicit power floor can retire a small real effect; future protocols should require adequate power at a stated target slope before retiring an effect.

---

## Limits and what cannot be excluded

- **Underpowered date count (`4 < 5` dates):** Four of the eight sampled wide-baseline dates produced zero eligible paired windows (`2023-12-07`, `2023-12-11`, `2024-01-02`, `2024-01-08`), likely reflecting non-overlapping bouts, distant sources, or beam/propagation dropouts (beam orientation was not measured).
- **B-as-reference decoy gap:** `B+5` could not test three-unshifted-buoy false continuation on the 4 segments where `Rec-B` was chosen as reference (`17/140` primary causal windows, all on `2024-01-04`); excluding those 4 segments gives `1/123` (`0.81%`) primary causal and `3/188` (`1.60%`) checker eligible decoy rates.
- **Solver-boundary tracker sensitivity:** Even with adaptive Levenberg-Marquardt (`0/300` solver misses vs TRF) and strict 4-buoy initialization, TRF and L-BFGS-B diverge at the `2.000 ms` closure boundary on a subset of clicks (`112/212` matched rows), and `2023-12-24` yielded `1` (primary) / `3` (checker) single-buoy `B+5 s` decoy windows (`0.81%` primary causal on non-`B`-ref segments, well under the `5%` gate).
- **Small positive coupling (`beta <= 0.20`):** Neither this run nor [T-1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) excludes weak coupling (`beta <= 0.10–0.20`), though the one-sided 95% upper bound on cluster OLS `beta_A` here is `+0.012` (`df = 3`, `−0.021` on all `202` eligible windows).
- **No species/identity or hearing proof:** Tracked sources are inferred from acoustic timing and `1.5–12 kHz` vs `15–35 kHz >= +6 dB` spectral screening; direct arrival paths and whether whale B heard whale A are not directly observed.
- **Same-date overlap with T-1030:** Excerpts are disjoint in time but share six winter dates with T-1030, so this is not an independent-population replication.

## Next decisive test

Adding a fifth scored date on S09 requires genuinely unscored 4-buoy sperm-whale dates (for example `2023-12-14--10-49-51`, `2023-12-19--10-45-27`, or `2024-01-05--11-30-00`, or unscored deployments on zero-window dates such as `2023-12-11--22-17-30`, noting that `T-1030` already tracked part of `2023-12-19--21-55-13` with no scored window, the S09 overview lists only isolated sperm whale clicks for `2024-01-08--09-30-47`, and several remaining S09 dates have narrower `100–300 m` baselines with weaker 3D range conditioning) — NOT additional hours of `2024-01-11`, which is already one of the four scored dates. Even with a 5th S09 date, detecting weak coupling (`beta <= 0.05–0.10`) requires moving to **continuous synchronized multi-whale tags (DTAGs)** or **large towed arrays** with verified individual click separation, `>= 10` independent encounters, non-reference decoy shifting on every segment, mandatory `--no-score` wave gating, and an explicit power floor on any fail rule.
