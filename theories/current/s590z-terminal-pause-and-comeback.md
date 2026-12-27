# Conservation Test of `terminal_duration_s → post_buzz_pause_s`, `comeback_buzz` Forecast, and Out-of-Time `CETI 2024` Transfer (`S590Z`)

@sliday with Gemini · 2026-12-27 · Branch [`research/s590z-terminal-pause-and-comeback`](https://github.com/sliday/whales2human/tree/research/s590z-terminal-pause-and-comeback) (frozen plan `cb05a0bc65`)

**Frozen verdicts: `PARTIAL_COMPENSATION` · `NO_PHASE_COMEBACK_SIGNAL` · `NOT_TRANSFERRED_OR_UNDERPOWERED`.** Building on [`s590z-buzz-phase-kinematics`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-kinematics), this audit tests three questions on `S590Z` (`DSWP 2014–2018`, `20` individuals, `243` dives → held-out `CETI 2024`, `13` units; `D001..` deployment IDs never deanonymized):

1. **Part 1 — Exact conservation test (`DSWP 2014–2018`, `3,452` buzzes / `20` individuals): *NOT* a fixed refractory timer.**
   - In raw seconds (`s/s`, `post_buzz_pause_s <= 60 s`, `individual_id` FE, controlling for `ramp_up`, `plateau`, `avg_depth_m`, `avg_speed_3d_m_s`, `avg_roll_speed_deg_s`), `terminal_duration_s` shortens the following silence by only **`-0.2161 s/s [-0.343, -0.077]`** — far from `-1.0 s/s`. Measured from `plateau_end_s` (`from_plateau_end_s = terminal + post_buzz_pause`), total time rises strongly at **`+0.7839 s/s [+0.657, +0.923]`** (nearly identical unfiltered and under `dive_id` FE: `-0.2040` / `+0.7960`).
   - Meanwhile, **`plateau_duration_s` *extends* the post-buzz pause** (`+0.1729 s/s [+0.042, +0.253]` under `individual_id` FE; `+0.0599 [-0.095, +0.212]` under `dive_id` FE) and strongly lengthens **`log(time_to_next_buzz_s)`** (`+0.3157 [+0.193, +0.426]` in 3-phase OLS, vs `ramp = -0.0699 [-0.125, -0.015]` and `terminal = -0.1023 [-0.258, +0.038]`).
   - So the opposing `plateau` vs `terminal` pause effects are *partially compensatory* (`PARTIAL_COMPENSATION`), not a pure mechanical boundary shift from `plateau_end_s`.
2. **Part 2 — Acoustic buzz phase does *not* forecast patch revisit (`comeback_buzz`, `113` True / `3,451` rows).**
   - Within-`individual_id` FE linear probability model controlling for depth, 3D speed, roll speed, and `vertical_direction_before` (`vdb_pos = 1[val > 0]`, binary `±1.0` pre-scoring note in `plan.md`): all three phases span zero (`z_log1p_ramp = -0.0067 [-0.019, +0.002]`, `z_log1p_plat = +0.0117 [-0.007, +0.032]`, `z_log1p_term = +0.0001 [-0.003, +0.004]`), as do `median_click_rate_hz` (`-0.0250 [-0.058, +0.001]`), `max_click_rate_hz` (`+0.0153 [-0.010, +0.047]`), and `log(post_buzz_pause_s + 0.1)` (`-0.0024 [-0.0077, +0.0032], p = 0.423`). Removing `reference_comeback` anchor rows (`3,351` rows) leaves every estimate unchanged.
3. **Part 3 — Zero-tuning out-of-time transfer to `CETI 2024` (`212–227` buzzes / `9–10` units): underpowered on `post_ramp` (`NOT_TRANSFERRED_OR_UNDERPOWERED`), matching signs on `time_to_next_buzz_s`, and replicating `depth_m` and `20 m` post-buzz turning.**
   - **`log(time_to_next_buzz_s)` (`212` rows / `9` units):** both acoustic phase predictors keep the **same signs** as DSWP (`log1p_ramp = -0.1503 [-0.454, +0.134]` vs DSWP `-0.0544 [-0.108, +0.002]`; `log1p_post_ramp = +0.0151 [-0.506, +0.395]` vs DSWP `+0.1973 [+0.077, +0.315]`), and **`depth_m` replicates strictly negative** (`-0.0020 [-0.003, -0.000]` vs DSWP `-0.0009 [-0.001, -0.000]`), though the dominant `post_ramp` CI spans zero.
   - **Bonus `Δstraightness_20m` (`149` rows / `5` units):** longer `ramp_up` predicts *less straight* (`more tortuous`) swimming after vs before the buzz (`log1p_ramp = -0.0207 [-0.037, -0.005]`, `log1p_post_ramp = -0.0309 [-0.093, +0.001]`).

No listener claim is made. Reused `S590Z` data (`D001..` never deanonymized). No discovery row or progress-bar stage changes.

## Part 1 — Raw-Seconds Conservation Test (`DSWP 2014–2018`, `3,452` Buzzes / `20` Individuals)

| Spec | Outcome | `ramp_s` (`95%` CI) | `plat_s` (`95%` CI) | `term_s` (`95%` CI) |
| --- | --- | --- | --- | --- |
| `<= 60 s`, `ind` FE | `post_buzz_pause_s` | `+0.0059` (`[-0.131,+0.192]`) | **`+0.1729`** (`[+0.042,+0.253]`) | **`-0.2161`** (`[-0.343,-0.077]`) |
| `<= 60 s`, `ind` FE | `from_plateau_end_s` | `+0.0059` (`[-0.131,+0.192]`) | **`+0.1729`** (`[+0.042,+0.253]`) | **`+0.7839`** (`[+0.657,+0.923]`) |
| Unfiltered, `ind` FE | `post_buzz_pause_s` | `+0.0059` (`[-0.131,+0.192]`) | **`+0.1729`** (`[+0.042,+0.253]`) | **`-0.2161`** (`[-0.343,-0.077]`) |
| `<= 60 s`, `dive` FE | `post_buzz_pause_s` | `+0.0729` (`[-0.018,+0.200]`) | `+0.0599` (`[-0.095,+0.212]`) | **`-0.2040`** (`[-0.327,-0.060]`) |
| `<= 60 s`, `dive` FE | `from_plateau_end_s` | `+0.0729` (`[-0.018,+0.200]`) | `+0.0599` (`[-0.095,+0.212]`) | **`+0.7960`** (`[+0.673,+0.940]`) |
| `<= 60 s`, `ind` FE (log) | `log(pause + 0.1)` | `+0.0017` (`[-0.036,+0.054]`) | `+0.0440` (`[-0.005,+0.075]`) | **`-0.1271`** (`[-0.181,-0.090]`) |
| `<= 60 s`, `ind` FE (log) | `log(from_plat_end + 0.1)` | `+0.0036` (`[-0.026,+0.043]`) | **`+0.0435`** (`[+0.005,+0.067]`) | **`+0.1042`** (`[+0.081,+0.138]`) |

### `DSWP` `log(time_to_next_buzz_s)` (`3,436` Rows / `20` Individuals)

- **2-phase:** `log1p_ramp = -0.0544 [-0.108, +0.002]`, **`log1p_post_ramp = +0.1973 [+0.077, +0.315]`**, `depth_m = -0.0009 [-0.001, -0.000]`.
- **3-phase:** **`log1p_ramp = -0.0699 [-0.125, -0.015]`**, **`log1p_plat = +0.3157 [+0.193, +0.426]`**, `log1p_term = -0.1023 [-0.258, +0.038]`, `depth_m = -0.0009 [-0.001, -0.000]`.

## Part 2 — `comeback_buzz` LPM (`DSWP 2014–2018`, `113` True / `3,451` Rows)

| Sample | `n` | `z_log1p_ramp` | `z_log1p_plat` | `z_log1p_term` | `z_mrate` | `z_xrate` |
| --- | ---: | --- | --- | --- | --- | --- |
| All rows | 3,451 | `-0.0067` (`[-0.019,+0.002]`) | `+0.0117` (`[-0.007,+0.032]`) | `+0.0001` (`[-0.003,+0.004]`) | `-0.0250` (`[-0.058,+0.001]`) | `+0.0153` (`[-0.010,+0.047]`) |
| Excl. `reference_comeback` | 3,351 | `-0.0065` (`[-0.019,+0.002]`) | `+0.0119` (`[-0.007,+0.032]`) | `+0.0002` (`[-0.003,+0.004]`) | `-0.0249` (`[-0.057,+0.001]`) | `+0.0151` (`[-0.011,+0.047]`) |

`z_log_pause` alone (same kinematic controls): `-0.0024 [-0.0077, +0.0032]` (`p = 0.423`).

## Part 3 — Out-of-Time `CETI 2024` Transfer (`9–10` Units; Straightness `5` Units)

| Outcome | `n` (rows / units) | `ramp` predictor | `post_ramp` predictor | `depth_m` |
| --- | ---: | --- | --- | --- |
| `post_buzz_pause_s` (raw s) | 227 / 10 | `+0.0012` (`[-0.189,+0.169]`) | `-0.0287` (`[-0.333,+0.224]`) | `+0.0052` (`[-0.001,+0.009]`) |
| `post_ramp + pause` (raw s) | 227 / 10 | `+0.0012` (`[-0.189,+0.169]`) | `+0.9713` (`[+0.667,+1.224]`) | `+0.0052` (`[-0.001,+0.009]`) |
| `log(pause + 0.1)` | 227 / 10 | `-0.1121` (`[-0.462,+0.205]`) | `-0.0635` (`[-0.814,+0.616]`) | `+0.0020` (`[-0.000,+0.004]`) |
| `log(time_to_next_buzz_s)` | 212 / 9 | `-0.1503` (`[-0.454,+0.134]`) | `+0.0151` (`[-0.506,+0.395]`) | **`-0.0020`** (`[-0.003,-0.000]`) |
| `Δstraightness_10m` | 149 / 5 | `-0.0109` (`[-0.020,+0.003]`) | `-0.0105` (`[-0.060,+0.012]`) | `+0.0000` (`[-0.000,+0.000]`) |
| `Δstraightness_20m` | 149 / 5 | **`-0.0207`** (`[-0.037,-0.005]`) | `-0.0309` (`[-0.093,+0.001]`) | `-0.0000` (`[-0.000,+0.000]`) |

## Limitations & Next Decisive Test

- **Limits:** Reused `S590Z` data; `comeback_buzz` is sparse (`113/3,451 = 3.3%`), limiting power for small effects; `CETI 2024` lacks separate `plateau`/`terminal` columns and has only `5` units with `straightness_after_*` and `9` with `time_to_next_buzz_s`; zero listener claim; `D001..` never deanonymized; no discovery or progress-bar change.
- **Next decisive test:** Separate `plateau` vs `terminal` phase annotations on **`>= 20` independent dives/whales outside `S590Z`** (with per-buzz capture confirmation or prey-echo traces) to test whether `terminal_duration_s`'s `-0.22 s/s` partial pause compensation reflects capture-success switching vs click-train ending dynamics.

## Reproduce & Credits

- [`S590Z`](../../SOURCES.md#s590z-dominica-feeding-buzzes): Zaffina et al. (2026), CC BY 4.0 (`buzz_events.csv` `69c6d1d6…`, `ceti2024_buzz_features.csv` `1092f1b5…`). Derived summaries only; zero raw rows redistributed; `D001..` never deanonymized.

```sh
cd experiments/s590z-terminal-pause-and-comeback
python3 -I test_score.py
python3 -I score.py --dswp-csv path/to/buzz_events.csv --ceti-csv path/to/ceti2024_buzz_features.csv --out results.json
python3 -I check.py --dswp-csv path/to/buzz_events.csv --ceti-csv path/to/ceti2024_buzz_features.csv --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.075s`); independent zero-import `check.py` **`CHECKED 9 quantities | MAX ABS DIFF: 6.661e-16`**.
