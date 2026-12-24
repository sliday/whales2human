# T-1564 · Blind raw-audio test of W01 without human boundaries

**Inconclusive in both pre-registered rounds. Stage 2 stays at 3/4.** We ran a physical click detector directly on 137 public sperm whale audio files (195.15 min across Hawaii, Dominica remote, and May 2018 Dominica) without reading a single human coda CSV or `.xls` annotation. The 1-channel detector uses a forward-only bandpass and trailing noise floor, whereas the 6-channel stream is **not strictly causal** because it drops end-fire clicks using the largest `|delay_ms|` across the whole recording (`blind_audio_w01.py`, lines 394–395). Single-channel detection collapsed under dense social overlap and echoes, leaving too few clean rapid-opening trains to test [W01](../../discoveries/closing.md) under the pre-registered support bar. Post hoc on 6-channel bearing-separated Hawaii streams — combining 34 `>= 12`-click forecasts from one `S08_DEV` date (`2017-07-19`, whose clicks came from `array_codas.py` with forward-backward filtering, not this PR's detector) with 5 held-out `S08_R2` forecasts on `2017-07-31` — ending rates exceeded suffix-permutation baselines on both silence-cut `end` (`19/39`, `48.7%` vs `12.1%`, `p=0.000999`) and boundary-free 1.00 s horizon `h10` (`21/39`, `53.8%` vs `14.7%`, `p=0.000999`; p-values treat trains within a date as independent), yet raw hit rates fell from 94.0% (268/285 in human Pacific tables) to roughly 49–54%, and the binary 100 ms cutoff lost to continuous current-gap length on `S08_DEV`.

2026-12-22 · exploratory blind-audio test · @meowfield · [#1564](https://github.com/DenisSergeevitch/whales2human/pull/1564) · Round-1 [plan](../../experiments/blind-audio-w01-plan.md) frozen in `30a27c788` (URL fix `81000e94f`) · Round-2 [plan](../../experiments/blind-audio-w01-r2-plan.md) frozen in `55dd05773` · Agent: Antigravity · [Derived rows R1](../../experiments/blind-audio-w01-rows.tsv), [R2](../../experiments/blind-audio-w01-r2-rows.tsv) · [SHA-256 R1](../../experiments/blind-audio-w01-archives.sha256), [R2](../../experiments/blind-audio-w01-r2-archives.sha256)

## Why this test matters

[W01](../../discoveries/closing.md) predicts that after a rapid opening, the first inter-click gap of at least 100 ms from click nine onward leaves at most two more clicks. Stage 2 ("Pattern") stands at 3/4 because human coda boundaries are disputed ([T03](endings.md)), [T-1177](../failed/w01-count-clock.md) showed continuous gap length and click counting carry part of the gain, and [T-1299](w01-both-ends.md) questioned time-direction symmetry. Removing human boundaries altogether tests whether an acoustic ending signal survives in raw waveforms.

Two hypotheses were pre-registered before reading held-out audio:

- **H1 (non-counting slowdown):** Leave-one-cluster-out (LOCO) log-loss gain `R_count - R_gap > 0` (95% cluster-bootstrap CI `> 0`) on both silence-cut endings (`end`) and boundary-free fixed-horizon endings (`h10`: at most two clicks in the next 1.00 s), plus positive forward vs time-reversed asymmetry on `>= 12`-click trains.
- **H2 (specific 100 ms cutoff):** On top of H1, adding `1[gap >= 100 ms]` beats continuous `log(elapsed)` and `log(cur_gap)` (`R_elapsed - W_elapsed > 0`, `R_gap - W_gap > 0`, CI `> 0`, omit-one-cluster `> 0`, `>= 1%` gain) in LOCO and cross-ocean transfer, and beats W01's matched-peer baseline on `>= 12`-click trains.

**Support gate (both rounds):** `>= 20` eligible trains, `>= 10` issued triggers, and `>= 4` independent encounter clusters in each primary collection.

## Audio scanned and provenance

No coda CSV or `.xls` annotation file was opened in either round. Every downloaded archive file was hashed (64-hex SHA-256), processed directly from raw waveforms, and deleted immediately.

| Arm | Source | Files | Duration | Clicks detected | Prior use & exact overlap |
| --- | --- | ---: | ---: | ---: | --- |
| `S08` R1 (`thr=10.0`) | [S08](../../SOURCES.md#s08-hawaiian-array) (14 dates × 3 min) | 42 FLACs | 2,516.9 s | 11,450 (1-ch) | **42/42 min in `hawaii-coda-effect-minutes.txt` ([#1415](https://github.com/DenisSergeevitch/whales2human/pull/1415), merged before R1 plan commit `30a27c788`, click times public in `hawaii-coda-effect-clicks.txt`);** 12 min overlap `beat-clicks.md5` ([T-1171](side-by-side.md)); 6 min overlap `pacific-arrival.sha256` and 1 min `hawaii-pace.sha256` across R1+R2; regular clicks / coda-effect, never W01 |
| `S62R` R1 (`thr=10.0`) | [S62R](../../SOURCES.md#s62r-remote-codas) (18 `CETI23-*.WAV`) | 18 WAVs | 1,449.0 s | 15,640 (1-ch) | 32/32 R1+R2 SHA-256 match `paired-opening.sha256` (`T02`, `T-126`, `T-1056`, `T-1068`; never W01; zero `.xls` read) |
| `S08_R2` (`thr=6.0`) | [S08](../../SOURCES.md#s08-hawaiian-array) (6 calibrated dates × 6 min) | 36 FLACs | 2,160.0 s | 5,425 (6-ch), 21,902 (1-ch) | **36/36 min in `hawaii-coda-effect-minutes.txt` ([#1415](https://github.com/DenisSergeevitch/whales2human/pull/1415), merged before R1 plan commit, click times public);** 18 min overlap `beat-clicks.md5` (`det53`, `det121`, `det291`); zero overlap with R1 or `far-groups.sha256` |
| `S62R_R2` (`thr=6.0`) | [S62R](../../SOURCES.md#s62r-remote-codas) (remaining 14 `CETI23-*.WAV`) | 14 WAVs | 1,857.3 s | 37,249 (1-ch) | All 14 match `paired-opening.sha256`; zero overlap with R1 or pilot `CETI22-027` |
| `S04_R2` (`thr=6.0`, secondary) | [S04](../../SOURCES.md#s04-may-recordings) (27 non-duplicate launch FLACs) | 27 FLACs | 3,725.7 s | 67,620 (1-ch) | 27/27 SHA-256 match `may-audio.sha256`; 2 dates (`2018-05-20`, `2018-05-23`) were previously in the W01 launch spreadsheet (12 eligible / 4 forecasts); zero `.xls` read here |
| **Total raw audio** | **Zero R1/R2 overlap** | **137 files** | **11,708.9 s (195.15 min)** | **159,286 click detections** | Also cites `S08_DEV` (`2017-07-19` `far-groups-clicks.csv`, 65 min, from `array_codas.py`, NOT this PR's detector and NOT holdout) |

Candidate archives screened and excluded before Round-1 freeze: [S09](../../SOURCES.md#s09-whalesonic) (0 sperm whale coda rows in `recording_overview.xlsx`), `dclde/2018` (no *Physeter macrocephalus*), [S07](../../SOURCES.md#s07-wham-clips) (cropped around human boundaries), [S63W](../../SOURCES.md#s63w-watkins-database) (WHOI TLS chain failure; reposts restricted), and [S285P](../../SOURCES.md#s285p-pascal-recordings) / [S285A](../../SOURCES.md#s285a-adrift-markers) (only 3 untouched files resolved before SSL timeout after pilot `1543540773.160820184406.flac`). Pilot files (`CETI22-027.WAV`, `1706_20170719_004746_862.flac`, `1543540773.160820184406.flac`) were excluded from holdout.

Note on Round-1 execution: `S08` download initially hit HTTP 404 due to a URL prefix typo (`dclde_{cruise}` instead of `dclde_2022_{cruise}`), fixed in commit `81000e94f` with zero detector or scoring parameter changes. `S62R` R1 rows were already complete and untouched.

### Post-review disclosures (prior Hawaii overlap and non-causal steps)

- **All 78 Hawaii minutes were already public in `#1415`:** Every `S08` minute scanned here (42/42 in Round 1 and 36/36 in Round 2) is listed in `experiments/hawaii-coda-effect-minutes.txt` from [#1415](https://github.com/DenisSergeevitch/whales2human/pull/1415) (merged `2026-12-22 17:23:58 +0100`, before our first plan commit `30a27c788`), with click times and directions committed in `experiments/hawaii-coda-effect-clicks.txt` (and `#1171` for `det53`, `det121`, `det291`, `det264`). Because this branch forked from `6637287bc` prior to `#1415`, the frozen Round-2 plan called those 36 minutes "untouched"; both plan files are kept frozen as committed, and the full `#1415` overlap is disclosed above and in [SOURCES.md](../../SOURCES.md).
- **Non-causal steps (neither `S08_DEV` nor the 6-channel stream is strictly causal):**
  1. The `2017-07-19` (`S08_DEV`) clicks in `far-groups-clicks.csv` did **not** come from this PR's detector — they came from `experiments/array_codas.py` (`#1090`), which filters forward and backward (`sosfiltfilt`, line 126) and interpolates a whole-minute noise floor. Any positive post hoc result on `2017-07-19` is therefore `array_codas.py`'s output, not this detector's.
  2. This PR's own 6-channel detector (`experiments/blind_audio_w01.py`, lines 393–395) is also **not strictly causal**: once `>= 20` clicks are kept, it drops end-fire clicks within `0.40 ms` of the largest `|delay_ms|` across the entire recording (and Round-1 minute-0 auto-calibration uses minute-0 median energy). Only the 1-channel detector (`detect_1ch_causal`) uses purely forward-only `sosfilt` filtering and a trailing past-only noise floor (bounded `<= 14 ms` peak localization).

## Pre-registered results (both rounds INCONCLUSIVE)

All derived rows passed the opening-screen audit and spectral sperm-whale screen (`bad_open = 0`, `bad_hs = 0`, `high_share < 0.30`). Physical IPI checks confirmed sperm whale clicks (`3.12–4.18 ms` medians across raw-audio arms).

| Round & arm | Eligible (`>=12`) | Clusters | Raw hits `end` (`>=12`) | Matched peer `end` (`>=12`) | Key LOCO contrast (bits/train) | Support | Verdict |
| --- | ---: | ---: | ---: | ---: | --- | :---: | :---: |
| R1 `S08-1ch` (`thr=10.0`) | 7 (2) | 4 | 5/6 (0/1) | 0/0 vs 0.00 (0/0) | `R_count - R_gap = -1.51316` (`[-2.89499, -0.13134]`), `R_gap - W_gap = -0.23587` | No | **INCONCLUSIVE** |
| R1 `S08-6ch` (`thr=10.0`) | 0 (0) | 0 | — | — | Minute-0 auto-calibration failed on 10/14 windows | No | **INCONCLUSIVE** |
| R1 `S62R-1ch` (`thr=10.0`) | 3 (3) | 2 | 0/3 (0/3) | 0/0 vs 0.00 (0/0) | Degenerate (all `y=0`; loss `0.0000`) | No | **INCONCLUSIVE** |
| R2 `S08_R2-6ch` (`thr=6.0`, primary) | 5 (5) | 1 | 3/5 (3/5) | 0/0 vs 0.00 (0/0) | `<2` clusters; suffix perm `end` `3/5 (0.600)` vs `0.149` (`p=0.01299`); `h10` `3/5 (0.600)` vs `0.219` (`p=0.05694`) | No | **INCONCLUSIVE** |
| R2 `S08_R2-1ch` (`thr=6.0`, sec.) | 8 (8) | 3 | 0/8 (0/8) | 0/1 vs 0.00 (0/1) | `h10`: `R_count - R_gap = -0.21221` (`[-0.40394, -0.08297]`, 0/3 won) | No | — |
| R2 `S62R_R2-1ch` (`thr=6.0`, primary) | 0 (0) | 0 | — | — | Empty (`tend060`: n=4, 0/4; `thr10`: n=1, 0/1) | No | **INCONCLUSIVE** |
| R2 `S04_R2-1ch` (`thr=6.0`, sec.) | 2 (2) | 1 | 0/2 (0/2) | 0/0 vs 0.00 (0/0) | `<2` clusters (`tend060`: n=18, 1/18; `thr10`: n=11, 0/11) | No | — |

In Round-1 cross-ocean transfer (`end`), `S08 -> S62R` (n=3, opp=10, cl=2) gave `R_count - R_gap = -0.53773`, `R_elapsed - W_elapsed = +0.24224`, and `R_gap - W_gap = +0.06557`; `S62R -> S08` was degenerate (all training `y=0`, constant loss `25.7449`). In the Round-1 shifted threshold sweep on `S08-1ch`, `R_gap - W_gap` was negative at every cutoff tested (`60 ms: -0.18468`, `80 ms: -0.23587`, `100 ms: -0.23587`, `120 ms: -0.26619`, `150 ms: -0.30139`).

All five `S08_R2-6ch` primary trains occurred on one encounter (`2017-07-31`, `1706_det121_r2`, bearings `-23.126` to `-22.779 ms`, lengths `16, 25, 20, 22, 22`, IPI median `3.91 ms`, `high_share` median `0.024`, SNR median `9.9 dB`). Trigger click and remaining clicks were `15/0`, `23/1`, `15/4`, `21/0`, and `10/11` (3/5 hits, 1/1 on time-reversed `both`: `fwd=(1,0,0)` vs `rev=(0,0,1)`).

## Why single-channel blind detection failed: crowding merges codas

Dense Dominica social recordings reach roughly 18 clicks/s overall (`67,620 / 3,725.7 s` in `S04_R2`; `37,249 / 1,857.3 s` in `S62R_R2`). Without spatial separation, overlapping whales and echoes fill the 1.00 s silence gap between codas and merge separate calls into giant continuous streams:

| Stream | Eligible trains | Min clicks | Median clicks | Max clicks |
| --- | ---: | ---: | ---: | ---: |
| `S08_DEV` 6-ch bearing-separated | 49 | 9 | 19.0 | 384 |
| `S08_R2` 6-ch (`thr=6.0`) | 5 | 16 | 22.0 | 25 |
| `S08` R1 1-ch (`thr=10.0`) | 7 | 10 | 10.0 | 19 |
| `S08_R2` 1-ch (`thr=6.0`) | 8 | 15 | 37.0 | 261 |
| `S62R` R1 1-ch (`thr=10.0`) | 3 | 30 | 32.0 | 208 |
| `S04_R2` 1-ch (`thr=6.0`) | 2 | 382 | 573.5 | 765 |
| `S04_R2` 1-ch (`thr=10.0`) | 11 | 20 | 49.0 | 415 |

That crowding explains why `S04_R2` produced only 2 eligible openings in 62 min at `thr=6.0` (both merged trains of 382 and 765 clicks) and why `S62R_R2` yielded 0 eligible openings.

## Post hoc diagnostics (not primary tests)

These summaries were computed after inspecting Round-1 and Round-2 outcomes and cannot pass a Stage 2 check.

- **`S08_DEV` reference (`2017-07-19`, `far-groups-clicks.csv`, 65 min, 1 date, 6-ch; clicks from `array_codas.py` with forward-backward `sosfiltfilt`, NOT this PR's detector):** 49 eligible trains (`>=12`: 41; length buckets `9-11: 8`, `12-19: 19`, `20-39: 15`, `40+: 7`). Raw `end` (silence-cut) hit rate was `20/38` (52.6%; `[10, 8, 2, 18]`), matched peer `13/27 vs 6.00` (48.1% vs 22.2%, `+0.259`); `>=12 end`: raw `16/34` (47.1%), matched `11/25 vs 4.33` (`+0.267`). On the boundary-free 1.00 s horizon `h10`: all raw `21/38`, matched `14/27 vs 5.50` (`+0.315`); `>=12 h10`: raw `18/34` (52.9%), matched `13/25 vs 3.83` (52.0% vs 15.3%, `+0.367`). Time-reversed `>=12`: `both=19` (`fwd_only=22`), `fwd=(10,3,6)` vs `rev=(6,4,9)`, `eq_gain=+0.263`. Suffix permutation `>=12`: silence-cut `end` `16/34 (0.471)` vs `0.114` (`p=0.000999`); boundary-free `h10` `18/34 (0.529)` vs `0.133` (`p=0.000999`; both p-values treat trains within this single date as independent). Split post hoc into three 10-min blocks (`b0=19, b1=22, b2=8`, still 1 date), LOCO gave `R_count - R_gap = +0.09086` (`[-0.82089, +0.57061]`, 2/3 blocks) on `end` and `+0.15856` (`[-0.74735, +0.62553]`, 2/3) on `h10`, while continuous `log(cur_gap)` beat the binary 100 ms threshold in every block (`R_gap - W_gap = -0.08543`, `[-0.13256, -0.00086]`, 0/3 on `end`; `-0.04066`, `[-0.05697, -0.02864]`, 0/3 on `h10`).
- **`S08` 6-ch pooled (`S08_DEV` + `S08_R2`, 2 dates; 34 of 39 `>=12` forecasts from one date `2017-07-19` via `array_codas.py`, 5 from `2017-07-31` via `blind_audio_w01.py`):** 54 eligible trains (`>=12`: 46). Silence-cut `>=12 end`: raw `19/39` (48.7%; `[9, 8, 2, 20]`), suffix permutation `19/39 (0.487)` vs `0.121` (`p=0.000999`). Boundary-free 1.00 s horizon `>=12 h10`: raw `21/39` (53.8%), suffix permutation `21/39 (0.538)` vs `0.147` (`p=0.000999`, `0` mismatches between stream `horizon_counts` and within-train gap counts). **Both suffix-permutation p-values treat trains within a date as independent.** Time-reversed `>=12`: `both=20, eq_gain=+0.632` (2/2 non-tied dates, `p=0.25`). All matched-peer pairs still came from `S08_DEV` alone. The 2-date LOCO (`R_count - R_gap = -0.28330`, `R_gap - W_gap = +0.09237` on `end`) suffers severe fold imbalance (49 vs 5 trains, so holding out `S08_DEV` trains an 11-parameter logistic model on 5 trains) and is not interpretable as out-of-sample evidence.
- **Caribbean 1-ch pooled (`thr=10.0, T_end=1.0`, `S62R` R1+R2 + `S04_R2`):** 15 eligible trains (all `>=12`, 4 clusters, IPI median `3.15 ms`, `high_share` median `0.031`). Raw `0/15` (`[0, 0, 0, 15]`), matched `0/2 vs 0.00`, `h10` LOCO `R_count - R_gap = -0.00018`, `R_gap - W_gap = +0.00272` (+0.46%), time-reversed `both=5, fwd=(0,5,0)` vs `rev=(0,5,0)` (`eq_gain=+0.000`), suffix permutation `0/15` vs `0.007` (`p=1`).
- **`S08` 1-ch pooled (`thr=10.0, T_end=1.0`, R1+R2):** 11 eligible trains (`>=12`: 5, 4 clusters). Raw `>=12` `0/4`, LOCO `end` `R_count - R_gap = -0.35080`, `h10` `R_count - R_gap = -0.30904`, `R_gap - W_gap = -0.10839` (`end`) / `-0.07030` (`h10`).

## Independent verification

An independent zero-shared-code verifier ([blind_audio_w01_check.py](../../experiments/blind_audio_w01_check.py)) using SciPy `L-BFGS-B` reproduced every Round-1, Round-2, `S08_DEV`, transfer, `end` and `h10` suffix-permutation, and post hoc pooled metric to 5 decimal places in `< 1 s`, and verified all 137 archive SHA-256 lines (`60` R1 + `77` R2, `bad_lines=0`). Exact replay commands are listed in [experiments/README.md](../../experiments/README.md#t-1564--blind-raw-audio-w01-test).

## Claim limit and next decisive test

This study does **not** refute W01 on bearing-separated codas, nor does it confirm W01 without human boundaries. What it demonstrates empirically is: (1) single-channel raw-audio detection on dense social recordings merges overlapping whales and cannot supply a clean W01 test; (2) post hoc across the two 6-channel `S08` dates — where **34 of the 39 `>= 12` forecasts come from one date (`2017-07-19`) whose clicks came from `array_codas.py` (forward-backward filtering), not this PR's detector**, and only 5 come from this PR's non-strictly-causal 6-ch stream (`2017-07-31`) — ending rates exceeded suffix-permutation baselines on both silence-cut `end` (`19/39`, `48.7%` vs `12.1%`, `p=0.000999`) and boundary-free `h10` (`21/39`, `53.8%` vs `14.7%`, `p=0.000999`; both p-values treat trains within a date as independent), roughly half the 94.0% hit rate seen in human Pacific tables; and (3) `S08_DEV` (`array_codas.py`) echoes [T-1177](../failed/w01-count-clock.md) in favoring continuous current-gap length over a sharp 100 ms threshold.

**Next decisive test.** Pre-register a genuinely causal 6-channel bearing-separated detector (replacing the whole-recording max-delay end-fire drop with a fixed physical end-fire delay bound) and boundary-free `h10` scorer on **multi-hour calibrated towed-array recordings** covering at least 6–8 independent social encounters not already examined in `#1415` or `#1171` (e.g., fresh multi-channel array recordings outside Hawaii or newly reserved hours), with enough `>= 12`-click trains per encounter to compare `R_count`, `R_gap`, and `W_gap` across dates without fold imbalance.
