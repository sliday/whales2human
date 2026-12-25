# Air reset vs. prey interruption: why is the series after an announced pause shorter?

**Date:** 2026-12-25 · **Owner:** `@sliday` with Gemini · **Branch:** `research/buzz-or-pause-after`
**Status:** Frozen before scoring (exploratory mechanism check on reused `S429C` tags; directional out-of-archive check on `sw17_196a`).

## Closest result, shared encounters, and distinguishing observation

- **Closest prior work:** Our contributor-branch checks [`research/dive-stage-next-length`](https://github.com/sliday/whales2human/tree/research/dive-stage-next-length) (`cf967c332`), [`research/next-length-matched`](https://github.com/sliday/whales2human/tree/research/next-length-matched) (`5a6daa227`), and [`research/after-two-pauses`](https://github.com/sliday/whales2human/tree/research/after-two-pauses) (`37802ebd7`), following [T-1767](../../theories/current/late-click.md) (`@boris-timofeenko`, `#1767`). Those showed that on `S429C` bottom-of-dive pauses, the series *after* an announced pause (last gap 5–40% late) is `−16.86%` shorter (`run`-matched `±20%`) and `−13.76%` shorter (`3D` matched on `run ±25%, z ±75 m, bot_frac ±0.15`) than after an abrupt pause (±2%), yet adding pause duration `g_pause ±25%` (`4D`) reduced it to `−8.35%` (CI `−17.62%` to `+3.95%`). Announced pauses were also slightly shorter (`g_pause −1.57 s`, `54−/22+` tags).
- **Shared encounters / prior viewing:** This reuses the exact same `S429C` tags (SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `7,559,858` rows, `150` tags, `17` `tag[:4]` blocks; Marques et al. and original tagging teams), so it is an **exploratory mechanism check, not independent confirmation**. Secondary directional check uses `sw17_196a` (Azores 2017, `S744A` / `S-AZORES-ECHO`, Zenodo `3981161`, cached `.mat` files, outside `S429C`, no vote).
- **Competing explanations & distinguishing predictions:**
  1. **Prey / buzz interruption:** If announced pauses precede feeding attempts sooner, the *next* series should end in a **buzz (`g < 0.2 s`)** more often after announced than abrupt pauses, shrinking `next_length` by early buzz entry.
  2. **Incomplete reset / air-limited run:** If announced pauses reflect a shorter pause or incomplete air reset, the shortening should persist among **pause-terminated** next series (`g > 2.5 s`, no buzzes), and **longer pause durations `g_pause`** should predict **longer** `next_length` (positive within-tag slope `d log(next_run) / d log(g_pause) > 0`).

## Whole method (fixed before scoring)

### 1. Event definitions (`S429C`, copied verbatim from `experiments/dive-stage-next-length/score.py`)

- Input: `clall.txt` (SHA-256 verified). Drop non-finite `sss`, sort per tag by `sss`, keep first row for duplicate `sss`.
- Gaps `g = diff(t)`. Usual clicking: `0.2 <= g <= 2.5 s`. Pause: `g[e] >= 3.0 s`.
- Require `e > 6`, `e + 1 < len(t)`, `runs[e-1] >= 21`.
- Dive split: `new_dive = (g > 300.0) | (z[1:] < 50.0)`, `did = [0, *cumsum(new_dive)]`.
- Bottom of dive: `dmax >= 300.0 m`, `z[e]` and `z[e+1]` finite, `z[e] >= 0.8 * dmax`.
- Vertical speed before pause: `back = searchsorted(t, t[e] - 20.0)`, `z[back]` finite, `abs(z[e] - z[back]) / max(t[e] - t[back], 1.0) < 0.5 m/s`.
- Pause class from `last_log = log(g[e-1] / median(g[e-6:e-1]))`:
  - **Announced:** `log(1.05) < last_log < log(1.40)`.
  - **Abrupt:** `abs(last_log) < log(1.02)`.
  - Others abstain.

### 2. Next-series termination and duration variables

- Forward usual run `nr` starting at `e + 1` (requiring `nr >= 1`, `next_len = log(nr)`).
- Terminating gap index `end_idx = e + 1 + nr`:
  - `end_idx >= len(g)` → `end_kind = "record_end"`.
  - `g[end_idx] < 0.2` → `end_kind = "buzz"`.
  - `g[end_idx] > 2.5` → `end_kind = "pause"`.
- `next_is_buzz = 1.0` if `end_kind == "buzz"`, `0.0` if `end_kind == "pause"`, `None` if `end_kind == "record_end"`.
- `next_pause_dur = log(g[end_idx])` if `end_kind == "pause"`, else `None`.
- `pause_chain_ann`: when `end_kind == "pause"` AND `g[end_idx] >= 3.0` AND `nr >= 21` AND `end_idx > 6`, evaluate `next_ll = log(g[end_idx - 1] / median(g[end_idx - 6 : end_idx - 1]))`, and set `pause_chain_ann = 1.0` if `log(1.05) < next_ll < log(1.40)` else `0.0`.

### 3. Three primary tests (`S429C`, Bonferroni 98.33% two-sided block CIs)

- Cluster bootstrap over `tag[:4]` blocks (`10,000` draws, `random.Random(1767)`), two-sided Bonferroni quantiles `[0.025/3, 1 - 0.025/3]` (`[0.008333, 0.991667]`), LODO range, tag sign counts. Support floor: `>= 20` tags, `>= 6` blocks, `>= 9,500` defined draws; otherwise `undecided (sparse)`.
- **Primary 1 (`delta_p_buzz`):** unweighted tag mean of `P(next_is_buzz | ann) - P(next_is_buzz | abr)` (`>= 5` non-`record_end` pauses of each class per tag).
  - `buzz-interruption supported` if CI lower `> 0` AND est `>= +0.03`.
  - `no +3 pp buzz excess` if CI upper `< +0.03`.
  - otherwise `undecided`.
- **Primary 2 (`next_len_pause_end_run_matched`):** restricted to `end_kind == "pause"`; within-tag greedy 1-to-1 match on `run_pre ±25%` (`|log(r_a / r_b)| <= log(1.25)`, iterating abrupt sorted by `run_pre`, `>= 5` pairs/tag), `mean(log(next_run_ann) - log(next_run_abr))`.
  - `shorter pause-terminated series` if CI upper `< 0%` AND est `<= −5.0%`.
  - `no −5% pause-terminated shortening` if CI lower `> −5.0%`.
  - otherwise `undecided`.
- **Primary 3 (`slope_dur_ann`):** within-tag OLS slope of `log(next_run)` on `log(g_pause)` among **announced** pauses with `nr >= 1` and `end_kind != "record_end"` (`>= 10` pauses/tag and `var(log(g_pause)) > 0`).
  - `longer pause resets next series` if CI lower `> 0` AND est `>= +0.05`.
  - `no +0.05 reset slope` if CI upper `< +0.05`.
  - otherwise `undecided`.

### 4. No-vote diagnostics and sensitivities

1. `delta_p_buzz_run_matched`: matched on `run_pre ±25%`.
2. `next_len_buzz_end_run_matched`: `end_kind == "buzz"` only, matched on `run_pre ±25%`.
3. `next_len_pause_end_run_dur_matched`: `end_kind == "pause"` only, matched on `run_pre ±25%` AND `g_pause ±25%`.
4. `slope_dur_abr` (abrupt pauses), `slope_dur_ann_pause_only` (announced, `end_kind == "pause"`), `slope_dur_abr_pause_only` (abrupt, `end_kind == "pause"`).
5. `next_pause_dur` (`log(g[end_idx])`, `announced − abrupt`, for `end_kind == "pause"`).
6. `pause_chain_ann` (`P(next pause also announced | ann) − P(... | abr)`, for `end_kind == "pause"` with `g[end_idx] >= 3.0`, `nr >= 21`).
7. Pooled announced `next_run` median by `g_pause` bin (`[3,5)`, `[5,10)`, `[10,20)`, `[20,60)`, `[60, inf)` s) for interpretability.
8. Out-of-archive `sw17_196a` (Azores 2017, `1` whale, no vote): `delta_p_buzz`, `next_len` split by `end_kind` (`"pause"` vs `"buzz"`), and `slope_dur_ann` with dive-level 95% bootstrap (`10,000` draws).

## Units, verification, and limits

- Single-whale biosonar timing only; no caller/recipient assignment, no listener claim, no discovery/progress-bar change.
- Verify with unit tests (`test_score.py`) covering `end_kind` classification (`buzz`, `pause`, `record_end`), `pause_chain_ann`, OLS slope recovery, and matching, plus an independent plain-Python checker (`check.py`) with zero imports from `score.py` reproducing all three primary tests identically.
- Note: in `clall.txt`, `g < 0.2 s` is a **short-gap / buzz proxy** (not verified acoustic buzz labels or prey echoes). Any `buzz` interpretation remains conditional on `g < 0.2 s` reflecting foraging buzzes.
