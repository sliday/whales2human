# Vertical Reversal, Next-Buzz Depth Jump (`|Δdepth|`), and Cross-Phase Carryover (`k → k+1`) in `S590Z`

@sliday with Gemini · 2026-12-27 · Branch [`research/s590z-buzz-phase-carryover`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-carryover) (frozen plan `7ad3f35d0d`)

**Frozen verdicts: `PHASE_PREDICTS_TURN` · `NO_PHASE_DEPTH_JUMP` · `SELF_AUTOCORRELATION_ONLY`.** Following [Iteration 63](https://github.com/sliday/whales2human/tree/research/s590z-terminal-pause-and-comeback) (`PARTIAL_COMPENSATION`), this audit tests whether `S590Z` buzz phases (`ramp_up`, `plateau`, `terminal`) predict vertical direction reversals, patch-holding (`|Δdepth|`), and `k → k+1` phase switching across `DSWP 2014–2018` (`20` individuals, `243` dives, `3,488` buzzes / `3,436` consecutive pairs) and held-out `CETI 2024` (`212` pairs / `9` units; `D001..` deployment IDs never deanonymized):

1. **Part 1 — Longer `plateau_duration_s` predicts a vertical reversal (`turn_around = 1[vdb_after != vdb_before]`, `1,180 / 3,488 = 33.8%`) and explains Iteration 63's `plat_s` pause extension.**
   - Beyond depth, 3D speed, roll speed, and `|pre_buzz_vertical_velocity|`, **`z_log1p_plat`** increases turnaround probability under **both** `individual_id` FE (**`+0.0279 [+0.004, +0.055]`**, LOIO **`[+0.0138, +0.0310]`**) and `dive_id` FE (**`+0.0293 [+0.008, +0.052]`**, LOIO **`[+0.0184, +0.0328]`**), while `ramp_up` (`+0.0159`) and `terminal` (`+0.0139`) span zero.
   - **Stratifying `post_buzz_pause_s` (raw s, `<= 60 s`) by `turn_around` sharply splits `plateau`:**
     - **Straight-through (`turn_0`, `2,278` buzzes):** **`plat_s = +0.6039 s/s [+0.104, +0.999]`**, **`term_s = -0.2722 s/s [-0.452, -0.114]`**, `ramp_s = -0.0961`.
     - **Reversal (`turn_1`, `1,174` buzzes):** `plat_s` flips flat/negative (`-0.3133 [-1.041, +0.279]`), **`ramp_s` turns positive (`+0.1795 [+0.061, +0.253]`)**, and **`term_s` stays strictly negative (`-0.1439 [-0.290, -0.004]`)**.
2. **Part 2 — Next-buzz depth jump (`log1p(|Δdepth|)`, `3,436` pairs) is driven by wait time and depth, not buzz phase.**
   - Controlling for `log_ttnb` (`+0.4339 [+0.355, +0.510]`) and `depth_m` (`+0.0013 [+0.001, +0.002]`), all three phases span zero (`log1p_ramp = -0.0497`, `log1p_plat = -0.0125`, `log1p_term = -0.0928`). Dropping `log_ttnb` inflates `log1p_plat` to `+0.1245`, confirming a wait-time confound. `CETI 2024` (`212` pairs / `9` units) also shows no `post_ramp` depth-jump effect (`-0.0068 [-0.582, +0.521]`).
3. **Part 3 — Cross-phase `3×3` carryover (`k → k+1`, `ind` FE) is strictly diagonal (`SELF_AUTOCORRELATION_ONLY`), reflecting dive-level foraging state rather than `term_k → ramp_{k+1}` switching.**
   - Under `ind` FE (`3,436` pairs): `plat_k → plat_{k+1} = +0.0695 [+0.021, +0.110]`, `term_k → term_{k+1} = +0.0625 [+0.004, +0.145]`, while `term_k → ramp_{k+1}` spans zero (`+0.0497 [-0.043, +0.129]`).
   - Under `dive` FE (sensitivity), both positive diagonals vanish (`next_plat = -0.0290 [-0.069, +0.007]`, `next_term = -0.0182 [-0.077, +0.062]`, and `next_ramp` flips `-0.0787 [-0.115, -0.040]`, consistent with dive-level heterogeneity / finite-sample Nickell bias).
   - **Out-of-time `CETI 2024` (`212` pairs / `9` units):** `ramp_k → ramp_{k+1}` is positive (`+0.1694 [+0.012, +0.399]`), whereas `post_ramp_k → post_ramp_{k+1}` is **negative (`-0.1886 [-0.296, -0.112]`)** — opposite to DSWP's `ind`-FE `plat` diagonal, warranting larger independent samples.

No listener claim is made. Reused `S590Z` data (`D001..` never deanonymized). No discovery row or progress-bar stage changes.

## Part 1 — Vertical Reversal (`turn_around`) & Stratified Pause (`DSWP 2014–2018`)

| Model | `n` | `ramp` (`95%` CI) | `plat` (`95%` CI) | `term` (`95%` CI) |
| --- | ---: | --- | --- | --- |
| `turn_around`, `ind` FE (z-log1p) | 3,488 | `+0.0159` (`[-0.004,+0.038]`) | **`+0.0279`** (`[+0.004,+0.055]`) | `+0.0139` (`[-0.013,+0.041]`) |
| `turn_around`, `dive` FE (z-log1p) | 3,488 | `+0.0152` (`[-0.005,+0.036]`) | **`+0.0293`** (`[+0.008,+0.052]`) | `+0.0146` (`[-0.014,+0.045]`) |
| `pause` (`s/s`), `turn_0` (`straight`) | 2,278 | `-0.0961` (`[-0.319,+0.229]`) | **`+0.6039`** (`[+0.104,+0.999]`) | **`-0.2722`** (`[-0.452,-0.114]`) |
| `pause` (`s/s`), `turn_1` (`reversal`) | 1,174 | **`+0.1795`** (`[+0.061,+0.253]`) | `-0.3133` (`[-1.041,+0.279]`) | **`-0.1439`** (`[-0.290,-0.004]`) |

## Part 2 — Next-Buzz Depth Jump `log1p(|depth_{k+1} - depth_k|)`

| Sample / Spec | `n` | `log1p_ramp` | `log1p_plat` / `post_ramp` | `log1p_term` | `log_ttnb` |
| --- | ---: | --- | --- | --- | --- |
| DSWP `3ph + wait`, `ind` FE | 3,436 | `-0.0497` (`[-0.154,+0.064]`) | `-0.0125` (`[-0.231,+0.187]`) | `-0.0928` (`[-0.259,+0.055]`) | **`+0.4339`** (`[+0.355,+0.510]`) |
| DSWP `3ph`, no wait, `ind` FE | 3,436 | `-0.0801` (`[-0.184,+0.038]`) | `+0.1245` (`[-0.103,+0.328]`) | `-0.1372` (`[-0.338,+0.036]`) | — |
| DSWP `3ph + wait`, `dive` FE | 3,436 | `-0.0052` (`[-0.080,+0.083]`) | `-0.0022` (`[-0.209,+0.210]`) | `-0.0511` (`[-0.231,+0.112]`) | **`+0.4156`** (`[+0.335,+0.492]`) |
| DSWP `2ph + wait`, `ind` FE | 3,436 | `-0.0462` (`[-0.154,+0.066]`) | `-0.0633` (`[-0.263,+0.130]`) | — | **`+0.4359`** (`[+0.355,+0.514]`) |
| `CETI 2024` `2ph + wait`, `unit` FE | 212 | `-0.3573` (`[-0.591,+0.001]`) | `-0.0068` (`[-0.582,+0.521]`) | — | `+0.1326` (`[-0.115,+0.438]`) |

## Part 3 — Cross-Phase Carryover Matrix (`k → k+1`)

| Sample / Next Outcome | `log1p_ramp_k` | `log1p_plat_k` / `post_ramp_k` | `log1p_term_k` |
| --- | --- | --- | --- |
| DSWP `ind` FE → `next_ramp` | `+0.0194` (`[-0.037,+0.061]`) | `-0.1042` (`[-0.242,+0.016]`) | `+0.0497` (`[-0.043,+0.129]`) |
| DSWP `ind` FE → `next_plat` | `-0.0047` (`[-0.029,+0.024]`) | **`+0.0695`** (`[+0.021,+0.110]`) | `-0.0011` (`[-0.058,+0.044]`) |
| DSWP `ind` FE → `next_term` | `+0.0046` (`[-0.021,+0.036]`) | `+0.0399` (`[-0.003,+0.090]`) | **`+0.0625`** (`[+0.004,+0.145]`) |
| DSWP `dive` FE → `next_ramp` | **`-0.0787`** (`[-0.115,-0.040]`) | `-0.0520` (`[-0.133,+0.024]`) | `+0.0340` (`[-0.056,+0.123]`) |
| DSWP `dive` FE → `next_plat` | `+0.0092` (`[-0.014,+0.030]`) | `-0.0290` (`[-0.069,+0.007]`) | `-0.0087` (`[-0.059,+0.030]`) |
| DSWP `dive` FE → `next_term` | `+0.0032` (`[-0.023,+0.037]`) | `+0.0299` (`[-0.024,+0.088]`) | `-0.0182` (`[-0.077,+0.062]`) |
| `CETI 2024` `unit` FE → `next_ramp` | **`+0.1694`** (`[+0.012,+0.399]`) | `-0.1148` (`[-0.357,+0.093]`) | — |
| `CETI 2024` `unit` FE → `next_post_ramp` | `+0.0404` (`[-0.047,+0.148]`) | **`-0.1886`** (`[-0.296,-0.112]`) | — |

## Limitations & Next Decisive Test

- **Limits:** Reused `S590Z` data; `turn_around` is defined on vertical velocity sign only (not 3D heading); `dive` FE lagged regressions can exhibit Nickell downward bias on short dives; `CETI 2024` has only `9` paired units and lacks separate `plateau`/`terminal` columns; zero listener claim; `D001..` never deanonymized; no discovery or progress-bar change.
- **Next decisive test:** Independent 3D-tracked foraging dives (`>= 20` whales outside `S590Z`) with separate `plateau`/`terminal` annotations and prey-capture indicators, testing whether `plateau_duration_s` triggers vertical reversals and whether `plat_s → pause` splits cleanly between straight-through (`+0.60 s/s`) and reversing (`-0.31 s/s`) buzzes.

## Reproduce & Credits

- [`S590Z`](../../SOURCES.md#s590z-dominica-feeding-buzzes): Zaffina et al. (2026), CC BY 4.0 (`buzz_events.csv` `69c6d1d6…`, `ceti2024_buzz_features.csv` `1092f1b5…`). Derived summaries only; zero raw rows redistributed; `D001..` never deanonymized.

```sh
cd experiments/s590z-buzz-phase-carryover
python3 -I test_score.py
python3 -I score.py --dswp-csv path/to/buzz_events.csv --ceti-csv path/to/ceti2024_buzz_features.csv --out results.json
python3 -I check.py --dswp-csv path/to/buzz_events.csv --ceti-csv path/to/ceti2024_buzz_features.csv --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.446s`); independent zero-import `check.py` **`CHECKED 10 quantities | MAX ABS DIFF: 1.710e-15`**.
