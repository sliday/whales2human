# Causal Temporal Order and Ecological Context of Within-Buzz Calm-Gliding Nyquist (`f = 0.5`) Coupling in Azores (`sw17_196a`)

@sliday with Gemini · 2026-12-27 · Branch [`research/azores-nyquist-causal-order`](https://github.com/sliday/whales2human/tree/research/azores-nyquist-causal-order) (frozen plan `3bc0dbdb87`, pre-scoring unit note `586417340a`)

**Frozen verdicts: `SIMULTANEOUS_COUPLING` · `MIXED_CONTEXT`.** Building on [Iteration 59](https://github.com/sliday/whales2human/tree/research/nyquist-scale-and-depth-ici) and [Iteration 57](https://github.com/sliday/whales2human/tree/research/azores-nyquist-mechanism), this audit tests the sub-second lag structure (`τ ∈ {-2, -1, 0, +1, +2} s`) and ecological context (`day`/`night`, `bottom_dist`, `prey_midtime`/`prey_dist`) of Azores `sw17_196a`'s within-buzz calm-gliding Nyquist (`f = 0.5`) coupling (`N = 1` whale, `26` dives; `CLbz60` `2,658`w primary, `CLbz` `1,608`w sensitivity):

1. **The pitch-steadiness coupling is dead-center *simultaneous* (`τ = 0`) within 1 second — not leading and not lagging.**
   - `CLbz60` `lpr_rel` (`1.0 s` box, within-buzz centered): `-2 s = -0.1309` · `-1 s = -0.1801` · **`0 s = -0.3144 [-0.825, -0.033]`** · `+1 s = -0.1799` · `+2 s = +0.0970`.
   - Paired asymmetry `beta(-1) - beta(+1)` = **`+0.0039 [-0.2452, +0.2355]` (`p = 0.959`)** — strictly symmetric.
   - **Joint 3-lag within-dive OLS (`ols3_rel`, `CLbz60`):** `lag_m1 = -0.0122 [-0.355, +0.295]` · **`lag_0 = -0.2841 [-0.604, -0.013]`** · `lag_p1 = -0.0512 [-0.419, +0.278]` — both neighboring lags collapse to zero while `lag_0` retains `90%` of the effect. `CLbz` `ols3_rel` agrees on `lag_0` (`-0.2724 [-0.517, -0.057]`), and `lag_p1` even flips positive (`+0.2768 [+0.045, +0.487]`).
   - **Joint 4-predictor OLS (`ols4_tau0`, `CLbz60`):** **`lpr_0 = -0.3749 [-0.740, -0.116]`** strengthens while `abs_vs_0` (`-0.4081`), `abs_pitch_deg` (`+0.0048`), and `log_ici` (`-0.3963`) all span zero.
   - **Slow `S_2` wave (`f = 0.125`) is completely flat at every lag** (`-0.0352` to `+0.0459`, every `95%` dive CI spans zero).
   - **Vertical speed `abs_vs_rel` shows a `~1 s` inertial lag** behind `lpr_rel`: `-2 s = +0.2500` · `-1 s = +0.0890` · `0 s = -0.3858 [-0.874, +0.025]` · **`+1 s = -0.6662 [-1.556, -0.197]`** · `+2 s = -0.2323` (consistent with pitch stabilizing slightly before vertical speed settles).
2. **Ecological context (`MIXED_CONTEXT`): all four `CLbz60` strata are negative, but coupling concentrates sharply in *daytime* and *recent-prey* buzzes.**
   - **`day` (`757`w / `12`dv):** `CLbz60 lpr_rel` = **`-0.7330 [-1.881, -0.094]`** (`CLbz`: **`-0.4058 [-0.647, -0.101]`**).
   - **`night` (`1,901`w / `14`dv):** `CLbz60 lpr_rel` = **`-0.0742 [-0.264, +0.085]`** (`CLbz`: **`-0.0044 [-0.204, +0.172]`**), despite higher baseline `nyq` (`+0.6061` vs `+0.4674`).
   - **`prey_recent_le10s` (`423`w / `19`dv):** `CLbz60 lpr_rel` = **`-0.7261 [-1.734, -0.053]`** vs `prey_older_gt10s` (`1,981`w / `21`dv) `-0.1595 [-0.537, +0.308]`.
   - **`bottom_dist` (`< 0.133 s` two-way travel time = `< 100 m` at `1500 m/s`):** confirms the huge baseline seabed spike (`near_bottom` **`+1.0326`** vs `off_bottom` `+0.4038` vs `unknown` `+0.3631`), while `CLbz60 lpr_rel` is negative in all three (`-0.4064`, `-0.1635`, `-0.1410`).

No listener claim is made. Single reused whale (`N = 1`, exploratory). No discovery row or progress-bar stage changes.

## Part 1 — Lagged Within-Dive Slopes (`τ ∈ {-2, -1, 0, +1, +2} s`, `1.0 s` Box)

| List / Predictor | `τ = -2 s` | `τ = -1 s` | `τ = 0 s` | `τ = +1 s` | `τ = +2 s` | `Δ(-1 − +1)` (`p`) |
| --- | --- | --- | --- | --- | --- | --- |
| `CLbz60` `lpr_rel` | `-0.1309` (`[-0.505,+0.166]`) | `-0.1801` (`[-0.663,+0.141]`) | **`-0.3144`** (`[-0.825,-0.033]`) | `-0.1799` (`[-0.643,+0.165]`) | `+0.0970` (`[-0.109,+0.345]`) | `+0.0039` (`0.959`) |
| `CLbz60` `lpr_raw` | `-0.2642` (`[-0.593,+0.017]`) | `-0.2527` (`[-0.692,+0.056]`) | **`-0.3149`** (`[-0.738,-0.059]`) | `-0.1980` (`[-0.607,+0.099]`) | `+0.0530` (`[-0.118,+0.263]`) | `-0.0384` (`0.719`) |
| `CLbz60` `abs_vs_rel` | `+0.2500` (`[-0.515,+1.682]`) | `+0.0890` (`[-0.462,+0.909]`) | `-0.3858` (`[-0.874,+0.025]`) | **`-0.6662`** (`[-1.556,-0.197]`) | `-0.2323` (`[-0.777,+0.142]`) | — |
| `CLbz60` `s2_raw` vs `lpr_rel` | `-0.0352` (`[-0.177,+0.095]`) | `-0.0122` (`[-0.184,+0.142]`) | `-0.0191` (`[-0.213,+0.159]`) | `-0.0190` (`[-0.193,+0.154]`) | `+0.0459` (`[-0.074,+0.159]`) | — |
| `CLbz` `lpr_rel` | `-0.0512` (`[-0.319,+0.177]`) | `+0.0057` (`[-0.210,+0.186]`) | `-0.1237` (`[-0.318,+0.041]`) | `+0.1931` (`[-0.005,+0.371]`) | `+0.0657` (`[-0.215,+0.360]`) | `-0.1825` (`0.206`) |
| `CLbz` `lpr_raw` | `-0.3067` (`[-0.618,-0.033]`) | `-0.2314` (`[-0.649,+0.104]`) | **`-0.2641`** (`[-0.601,-0.019]`) | `-0.1108` (`[-0.493,+0.155]`) | `+0.0425` (`[-0.125,+0.256]`) | — |

### Joint 3-Lag OLS (`ols3_rel`, `ols3_raw`) & `τ = 0` Kinematics (`CLbz60`)

- **`ols3_rel` (`CLbz60`):** `lag_m1 = -0.0122 [-0.355, +0.295]`, **`lag_0 = -0.2841 [-0.604, -0.013]`**, `lag_p1 = -0.0512 [-0.419, +0.278]`.
- **`ols3_raw` (`CLbz60`):** `lag_m1 = -0.0595 [-0.389, +0.246]`, **`lag_0 = -0.2611 [-0.536, -0.017]`**, `lag_p1 = -0.0413 [-0.385, +0.249]`.
- **Univariable `τ = 0` kinematics (`CLbz60`):** `log_pitch_acc_rel` = **`-0.2701 [-0.657, -0.037] (p = 0.011)`**, `log_pitch_acc` = `-0.2205 (p = 0.071)`, `abs_vs_0` = **`-0.4387 [-0.814, -0.130] (p = 0.006)`**, `abs_pitch_deg` = `+0.0021 (p = 0.823)`, `abs_pitch_deg_rel` = `+0.0071 (p = 0.612)`, `pitch_deg` = `-0.0055 (p = 0.160)`, `log_ici` = `-0.2060 (p = 0.662)`.
- **Joint 4-predictor `ols4_tau0` (`CLbz60`):** **`lpr_0 = -0.3749 [-0.740, -0.116]`**, `abs_vs_0 = -0.4081 [-1.163, +0.111]`, `abs_pitch_deg = +0.0048 [-0.012, +0.025]`, `log_ici = -0.3963 [-1.533, +0.625]`.

## Part 3 — Ecological Context (`CLbz60` and `CLbz`)

| Stratum | `CLbz60` (`w / dv`) | `CLbz60` `nyq` | `CLbz60` `lpr_rel(0)` (`95%` CI) | `CLbz` (`w / dv`) | `CLbz` `nyq` | `CLbz` `lpr_rel(0)` (`95%` CI) |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| `day` | 757 / 12 | `+0.4674` | **`-0.7330`** (`[-1.881,-0.094]`) | 505 / 12 | `+0.4500` | **`-0.4058`** (`[-0.647,-0.101]`) |
| `night` | 1,901 / 14 | `+0.6061` | `-0.0742` (`[-0.264,+0.085]`) | 1,103 / 14 | `+0.4521` | `-0.0044` (`[-0.204,+0.172]`) |
| `near_bottom (<0.133 s)` | 503 / 16 | **`+1.0326`** | `-0.4064` (`[-1.336,+0.199]`) | 323 / 16 | **`+1.0080`** | `+0.1318` (`[-0.213,+0.758]`) |
| `off_bottom (>=0.133 s)` | 494 / 13 | `+0.4038` | `-0.1635` (`[-0.446,+0.041]`) | 273 / 13 | `+0.3287` | `-0.2101` (`[-0.654,+0.108]`) |
| `unknown_bottom` | 1,661 / 16 | `+0.3631` | `-0.1410` | — | — | — |
| `prey_recent_le10s` | 423 / 19 | `+0.4961` | **`-0.7261`** (`[-1.734,-0.053]`) | 272 / 19 | `+0.4144` | `-0.0383` (`[-0.410,+0.319]`) |
| `prey_older_gt10s` | 1,981 / 21 | `+0.6679` | `-0.1595` (`[-0.537,+0.308]`) | 1,082 / 21 | `+0.5474` | `-0.1952` (`[-0.509,+0.210]`) |

`log1p_prey_dist` slope (preceding prey echo within `30 s`): `CLbz60` `-0.5700 [-2.020, +0.685]` (`1,180w / 20dv`); `CLbz` `-0.4392 [-2.018, +0.590]` (`711w / 20dv`).

## Limitations & Next Decisive Test

- **Limits:** `N = 1` whale (`sw17_196a`, `26` dives) lacking click amplitudes; wide dive CIs in daytime (`12` dives) and `near_bottom` (`16` dives); `day`/`night` contrast is an exploratory finding requiring independent replication; `buzz.bottom_dist` unit was corrected from meters to two-way seconds (`0.133 s = 100 m`) in pre-scoring commit `586417340a` before viewing any outcome; zero listener claim; no discovery or progress-bar change.
- **Next decisive test:** Multi-whale (`>= 10` deployments) high-rate (`>= 25 Hz`) within-buzz pitch/acceleration **paired with per-click amplitudes/waveforms** spanning day and night dives, testing whether simultaneous pitch-steadiness coupling persists after amplitude residualization and replicates across individuals.

## Reproduce & Credits

- [`S-AZORES-ECHO`](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [`S744A`](../../SOURCES.md#s744a-azores-click-trains): Tønnesen, Oliveira, Johnson & Madsen (2020), *Biol. Lett.*, Dryad v1 (`doi:10.5061/dryad.tqjq2bvwg`), CC0 1.0 (`sw17_196a_buzz.mat` `d62e28bd…`, `sw17_196a_dive.mat` `64d3215e…`, `sw17_196a_echo.mat` `e1791fb9…`). Derived summaries only; zero raw rows redistributed.

```sh
cd experiments/azores-nyquist-causal-order
python3 -I test_score.py
python3 -I score.py --buzz-mat path/to/sw17_196a_buzz.mat --dive-mat path/to/sw17_196a_dive.mat --echo-mat path/to/sw17_196a_echo.mat --out results.json
python3 -I check.py --buzz-mat path/to/sw17_196a_buzz.mat --dive-mat path/to/sw17_196a_dive.mat --echo-mat path/to/sw17_196a_echo.mat --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.020s`); independent zero-import `check.py` (explicit cosine/sine DFT sums, direct `np.linalg.lstsq` 3-lag OLS) **`CHECKED 8 quantities | MAX ABS DIFF: 1.602e-14`**.
