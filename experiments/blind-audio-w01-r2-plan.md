# Blind raw-audio W01 — Round 2 pre-registered expansion plan

Follows Round 1 (`30a27c788` / URL fix `81000e94f`, PR #1564), which returned an honest **INCONCLUSIVE** (underpowered: `S08-1ch` n=7, `S08-6ch` n=0, `S62R-1ch` n=3 at `thr=10.0` over short 3-min windows). Round 1's plan, scripts, and outputs are **preserved untouched**.

This Round-2 expansion is committed and pushed **before downloading or reading any Round-2 audio file**. It reuses the **exact unchanged** strictly causal detector functions from `experiments/blind_audio_w01.py` and the **exact unchanged** scorer from `experiments/blind_audio_w01_replay_table.py`.

## What changed (and why, strictly from non-outcome acoustics)

1. **Detection threshold:** Lowered from `thr=10.0` to `thr=6.0` (7.8 dB linear power ratio), matching the published `S08` array detector `experiments/array_codas.py` (`LEVEL = 6.0`). Also log `thr=8.0` and `thr=10.0` on the same files as sensitivities.
2. **Pre-registered 6-channel wiring on `S08_R2`:** Round 1 failed automatic minute-0 calibration on 10 of 14 encounters. Round 2 uses **only** the 6 encounters with already-established physical array wiring (`array_codas.py` `WIRING` for `1706_det53`, `1706_det121`, `1706_det291`; Round-1 `cal OK` for `1706_det79`, `1705_det98`, `1705_det196`) and fetches **6 consecutive new untouched minutes** strictly after Round 1's 3-minute window (**36 untouched minutes total**, zero overlap with Round 1 or `S08_DEV` `2017-07-19`).
3. **Caribbean raw audio (`S62R_R2` + `S04_R2`, zero `.xls` annotations read):**
   - `S62R_R2`: all **14 remaining untouched `CETI23-*.WAV` files** from `experiments/remote-shortage-files.tsv` (pilot `CETI22-027` and Round-1's 18 WAVs excluded; conservative `±5` recording-number clusters preserved).
   - `S04_R2`: all **27 non-duplicate launch raw mono 60 kHz FLACs** from [S04](../SOURCES.md#s04-may-recordings) (`sw140a`: 2, 3, 15, 16; `sw140b`: 7, 8, 11–14, 25, 27, 28, 30, 31, 33, 36, 38; `sw143a`: 1–9; overlapping `sw140b` 19, 21, 26 excluded). **Disclosure:** `S04` spans only 2 dates (`2018-05-20`, `2018-05-23`) that were previously examined in the *spreadsheet* W01 launch table (12 eligible / 4 forecasts); here no `.xls` file is read and all click/train detection is blind raw audio. `S04_R2` is reported separately and also combined with `S62R_R2` (both Eastern Caribbean Dominica) as a secondary sensitivity.

## Pre-registered test and verdict rules

Identical to `experiments/blind-audio-w01-plan.md`, evaluated with unmodified `experiments/blind_audio_w01_replay_table.py`:

- **Primary Round-2 arms:** `S08_R2` (`6ch` bearing-separated, `thr=6.0`, `ref=14.0 ms`, `T_end=1.00 s`, 6 dates) and `S62R_R2` (`1ch`, `thr=6.0`, `ref=14.0 ms`, `T_end=1.00 s`, 14 files).
- **Secondary arms (never override primary failures):** `S08_R2` (`1ch`, `thr=6.0`), `S04_R2` (`1ch`, `thr=6.0` and `10.0`), combined Caribbean `S62R_R2 + S04_R2`, and `S08_DEV` (`2017-07-19` `far-groups-clicks.csv`, reference only).
- **H1 (`SUPPORTED`):** In both `S08_R2-6ch` and `S62R_R2-1ch` (with support `>= 20` eligible, `>= 10` triggers, `>= 4` clusters), LOCO `R_count - R_gap > 0` with 95% cluster-bootstrap CI lower bound `> 0` on both `end` and boundary-free `h10`, AND forward > time-reversed (`eq_gain > 0`) on `>= 12`-click trains. **FAIL** if `R_count - R_gap <= 0` in either supported primary arm. Else `INCONCLUSIVE`.
- **H2 (`SUPPORTED`):** H1 is `SUPPORTED`, AND in both primary arms (LOCO and cross-ocean transfer) `R_elapsed - W_elapsed > 0` and `R_gap - W_gap > 0` with 95% CI lower bound `> 0`, omit-one-cluster `> 0`, `>= 1%` of rival loss, AND matched-peer `>= 12`-click `O > E` in both collections. **FAIL** if either threshold contrast is `<= 0` in either supported primary arm. Else `INCONCLUSIVE`.
- **Stage 2 progress bar:** Move `3/4 -> 4/4` ONLY if both H1 and H2 are cleanly `SUPPORTED` on independent blind audio and reproduced by the independent zero-shared-code checker.
