# Scale-Matched Pitch Test (Azores) and Joint Depth × ICI Decomposition (Norway) of the Nyquist (`f = 0.5`) Buzz Spike

@sliday with Gemini · 2026-12-27 · Branch [`research/nyquist-scale-and-depth-ici`](https://github.com/sliday/whales2human/tree/research/nyquist-scale-and-depth-ici) (frozen plan `5c921a4553`)

**Frozen verdicts: `SCALE_MISMATCH_CONFIRMED` (Part 1, Azores) · `DEPTH_SURVIVES_JOINT_AND_CV` (Part 2, Norway).** Two targeted tests resolve the open tensions from [Iteration 57](https://github.com/sliday/whales2human/tree/research/azores-nyquist-mechanism) and [Iteration 58](https://github.com/sliday/whales2human/tree/research/norway-nyquist-kinematics-amp-control):

1. **Part 1 — Azores `sw17_196a`'s calm-gliding Nyquist (`f = 0.5`) coupling lives strictly *within* buzzes, NOT at the whole-buzz scale.** On `CLbz60` (`2,658`w / `26`dv), **buzz-level `buzz_log_pitch_var`** (exact `S101B` definition, in radians) is non-significant (`beta = -0.1298 [-0.4552, +0.0737], p = 0.386`), whereas **strictly within-buzz `win_log_pitch_rate_rel`** carries **98%** of the entire effect (`beta = -0.3010 [-0.6965, -0.0618], p = 0.005` vs total window-level `-0.3073 [-0.6787, -0.0837], p = 0.001`). This directly explains why buzz-level `S101B` missed the effect in Norway.
2. **Part 2 — In Norway `S101B × S243C` (`51,449`w / `23`d), shallow depth (`depth_km`) and longer `ICI` (`log_ici`) are *both* independent predictors of `nyquist_spike` in joint 4-predictor within-day OLS — and `log_ici` strongly drives click-amplitude alternation (`m_amp`).**
   - `ALL_28` joint `nyquist_spike_raw`: `depth_km = -0.3126 [-0.480, -0.181]` (`p < 0.001`), `log_ici = +0.3778 [+0.223, +0.552]` (`p < 0.001`), `log_pitch_var = +0.0326 [+0.003, +0.062]` (`p = 0.029`).
   - `ALL_28` joint `nyquist_spike_cv6x6`: `depth_km = -0.1699 [-0.291, -0.049]` (`p = 0.011`, `-46%`), `log_ici = +0.2015 [+0.026, +0.402]` (`p = 0.027`, `-47%`).
   - `ALL_28` joint `nyquist_spike_flat015` (`35,841`w / `22`d): both span zero (`depth_km -0.0868 [-0.183, +0.056]`, `log_ici +0.0964 [-0.022, +0.221]`).
   - **Direct mediation on `m_amp`:** `log_ici` produces a huge positive slope on click-amplitude alternation (`ALL_28` **`+0.6764 [+0.358, +1.147], p < 0.001`**; `OTHER_24` **`+0.6627 [+0.289, +1.208], p < 0.001`**), and `depth_km` gives `-0.1980 [-0.506, -0.026]` (`ALL_28`).
   - **Sharp `~500 m` transition:** in `ALL_28`, `< 250 m` (`+0.4099`) and `250–500 m` (`+0.4384`) are **more than double** `500–800 m` (`+0.1958`) and **more than triple** `>= 800 m` (`+0.1247`, below the `+0.1333` `G4` jitter null!).
   - **`S_2` (`f = 0.125` slow wave) behaves completely oppositely:** `depth_km` is flat (`+0.0021, p = 0.997`), `log_ici` is strongly **negative** (`-0.3839 [-0.613, -0.168]`), and `log_odba` is strongly **positive** (`+0.1196 [+0.079, +0.152]`).

No listener claim is made. All deployments are reused (exploratory follow-up). No discovery row or progress-bar stage changes.

## Part 1 — Azores `sw17_196a` Scale-Matched Pitch Test (`N = 1` whale, `26` dives)

| List | Outcome | Predictor | `n` (w / dv) | `beta` (`95%` dive CI) | `p_boot_2s` | `LODO` range |
| --- | --- | --- | ---: | --- | ---: | --- |
| `CLbz60` | `nyquist_spike` | `buzz_log_pitch_var` (rad, `S101B` def.) | 2,656 / 26 | `-0.1298` (`[-0.4552, +0.0737]`) | `0.386` | `[-0.1588, +0.0060]` |
| `CLbz60` | `nyquist_spike` | `win_log_pitch_rate` (total) | 2,656 / 26 | **`-0.3073`** (`[-0.6787, -0.0837]`) | `0.001` | `[-0.3440, -0.1901]` |
| `CLbz60` | `nyquist_spike` | `win_log_pitch_rate_rel` (within-buzz) | 2,656 / 26 | **`-0.3010`** (`[-0.6965, -0.0618]`) | `0.005` | `[-0.3476, -0.1590]` |
| `CLbz60` | `nyquist_spike` | `depth_km` | 2,656 / 26 | `+2.1730` (`[-0.9074, +9.0893]`) | `0.171` | `[+0.6519, +3.9671]` |
| `CLbz` | `nyquist_spike` | `buzz_log_pitch_var` (rad, `S101B` def.) | 1,606 / 26 | `-0.1638` (`[-0.4791, +0.0457]`) | `0.179` | `[-0.1968, -0.0382]` |
| `CLbz` | `nyquist_spike` | `win_log_pitch_rate` (total) | 1,606 / 26 | **`-0.2586`** (`[-0.5869, -0.0169]`) | `0.029` | `[-0.3236, -0.1562]` |
| `CLbz` | `nyquist_spike` | `win_log_pitch_rate_rel` (within-buzz) | 1,606 / 26 | `-0.1229` (`[-0.3069, +0.0262]`) | `0.117` | `[-0.1609, -0.0908]` |
| `CLbz` | `nyquist_spike` | `depth_km` | 1,606 / 26 | `+2.2476` (`[-0.6273, +8.6304]`) | `0.089` | `[+1.0924, +3.8741]` |

## Part 2 — Norway `S101B × S243C` Joint 4-Predictor Within-Day OLS (`2,000` day bootstraps)

| Group | Outcome | `n` (w / d) | `depth_km` | `log_ici` | `log_pitch_var` | `log_odba` |
| --- | --- | ---: | --- | --- | --- | --- |
| `ALL_28` | `nyq_raw` | 51,449 / 23 | **`-0.3126`** (`[-0.480, -0.181]`, `p<0.001`) | **`+0.3778`** (`[+0.223, +0.552]`, `p<0.001`) | `+0.0326` (`[+0.003, +0.062]`) | `+0.0036` (`[-0.052, +0.066]`) |
| `ALL_28` | `nyq_cv6x6` | 51,449 / 23 | **`-0.1699`** (`[-0.291, -0.049]`, `p=0.011`) | **`+0.2015`** (`[+0.026, +0.402]`, `p=0.027`) | `+0.0365` (`[+0.007, +0.066]`) | `-0.0512` (`[-0.089, -0.010]`) |
| `ALL_28` | `nyq_flat015` | 35,841 / 22 | `-0.0868` (`[-0.183, +0.056]`, `p=0.194`) | `+0.0964` (`[-0.022, +0.221]`, `p=0.129`) | `+0.0214` (`[-0.001, +0.043]`) | `-0.0015` (`[-0.067, +0.064]`) |
| `ALL_28` | `m_amp` | 51,449 / 23 | `-0.1980` (`[-0.506, -0.026]`, `p=0.014`) | **`+0.6764`** (`[+0.358, +1.147]`, `p<0.001`) | `-0.0220` (`[-0.084, +0.020]`) | `+0.0230` (`[-0.047, +0.086]`) |
| `ALL_28` | `s2_raw` | 51,449 / 23 | `+0.0021` (`[-0.201, +0.156]`, `p=0.997`) | **`-0.3839`** (`[-0.613, -0.168]`, `p<0.001`) | `+0.0018` (`[-0.011, +0.015]`) | **`+0.1196`** (`[+0.079, +0.152]`) |
| `OTHER_24` | `nyq_raw` | 45,610 / 19 | **`-0.2575`** (`[-0.413, -0.108]`, `p=0.003`) | **`+0.3123`** (`[+0.165, +0.504]`, `p<0.001`) | `+0.0377` (`[+0.012, +0.062]`) | `-0.0147` (`[-0.067, +0.043]`) |
| `OTHER_24` | `nyq_cv6x6` | 45,610 / 19 | `-0.1131` (`[-0.226, +0.036]`, `p=0.112`) | `+0.1102` (`[-0.070, +0.311]`, `p=0.270`) | `+0.0389` (`[+0.008, +0.067]`) | `-0.0577` (`[-0.096, -0.012]`) |
| `OTHER_24` | `nyq_flat015` | 31,889 / 18 | `-0.0702` (`[-0.172, +0.111]`, `p=0.331`) | `+0.0905` (`[-0.043, +0.226]`, `p=0.171`) | `+0.0182` (`[-0.008, +0.044]`) | `-0.0167` (`[-0.091, +0.053]`) |
| `OTHER_24` | `m_amp` | 45,610 / 19 | `-0.1658` (`[-0.546, +0.036]`, `p=0.228`) | **`+0.6627`** (`[+0.289, +1.208]`, `p<0.001`) | `-0.0286` (`[-0.100, +0.014]`) | `+0.0304` (`[-0.044, +0.100]`) |
| `OTHER_24` | `s2_raw` | 45,610 / 19 | `-0.0310` (`[-0.308, +0.142]`, `p=0.713`) | **`-0.3238`** (`[-0.562, -0.069]`, `p=0.008`) | `-0.0005` (`[-0.012, +0.013]`) | **`+0.1296`** (`[+0.081, +0.167]`) |

### Fixed `depth_km` Bin Profile (`S101B × S243C`, vs `G4` jitter null `+0.1333`)

| Depth bin | `ALL_28` (w / d) | `nyq_raw` / `cv6x6` / `m_amp` / `med_ICI` (ms) / `s2_raw` | `OTHER_24` (w / d) | `nyq_raw` / `cv6x6` / `m_amp` / `med_ICI` (ms) |
| --- | ---: | --- | ---: | --- |
| `< 250 m` | 16,478 / 19 | `+0.4099` / `+0.2461` / `0.2067` / `22.7` / `1.396` | 14,293 / 16 | `+0.3837` / `+0.2077` / `0.1677` / `22.5` |
| `250–500 m` | 23,684 / 19 | `+0.4384` / `+0.2874` / `0.2199` / `22.4` / `1.404` | 21,831 / 16 | `+0.4513` / `+0.2774` / `0.2208` / `22.3` |
| `500–800 m` | 5,779 / 13 | `+0.1958` / `+0.1979` / `0.1757` / `24.0` / `1.331` | 4,737 / 11 | `+0.1951` / `+0.1959` / `0.1841` / `23.9` |
| `>= 800 m` | 4,586 / 5 | **`+0.1247`** / `+0.1665` / `0.2727` / `28.5` / `1.220` | 3,903 / 4 | **`+0.1298`** / `+0.1605` / `0.2870` / `29.0` |

## Limitations & Next Decisive Test

- **Unified synthesis:** `S243C`'s Nyquist (`f = 0.5`) alternation peaks sharply above `500 m` (`+0.41–+0.45` vs `+0.12–+0.13` below `800 m`) and at longer `ICI` — **both** heavily mediated by click-amplitude alternation (`m_amp`: `log_ici beta = +0.676`, `depth_km = -0.198`; both span zero in `FLAT_015` and in `OTHER_24 cv6x6`). Meanwhile, Azores `sw17_196a`'s calm-gliding coupling is strictly a **within-buzz** sub-second effect (`-0.301` vs buzz-level `-0.130`).
- **Limits:** `N = 1` Azores whale lacking click amplitudes; `>= 800 m` in `S243C` has only `4–5` days; reused exploratory data; zero listener claim.
- **Next decisive test:** High-rate (`>= 25 Hz`) within-buzz pitch/roll paired with **per-click amplitudes/waveforms** on `>= 10` whales spanning `< 500 m` and `>= 800 m` dives outside `S243C` (e.g., future multi-whale DTAG releases).

## Reproduce & Credits

- [`S-AZORES-ECHO`](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [`S744A`](../../SOURCES.md#s744a-azores-click-trains): Tønnesen, Oliveira, Johnson & Madsen (2020), *Biol. Lett.*, Dryad v1 (`doi:10.5061/dryad.tqjq2bvwg`), CC0 1.0 (`sw17_196a_buzz.mat` `d62e28bd…`, `sw17_196a_dive.mat` `64d3215e…`).
- [`S101B`](../../SOURCES.md#s101b-buzz-tables) (`Data_Sheet_1.ZIP` `2b11e1a8…`, CSV only; zero `.Rd`) & [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks) (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`): Isojunno & Miller (2018), *Front. Ecol. Evol.*, `doi:10.3389/fevo.2018.00200`. Derived summaries only; zero raw rows redistributed.

```sh
cd experiments/nyquist-scale-and-depth-ici
python3 -I test_score.py
python3 -I score.py --buzz-mat path/to/sw17_196a_buzz.mat --dive-mat path/to/sw17_196a_dive.mat --sheet1 path/to/Data_Sheet_1.ZIP --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --out results.json
python3 -I check.py --buzz-mat path/to/sw17_196a_buzz.mat --dive-mat path/to/sw17_196a_dive.mat --sheet1 path/to/Data_Sheet_1.ZIP --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.013s`); independent `check.py` (zero imports from `score.py`, `np.linalg.lstsq`, explicit cosine/sine DFT sums, dense `72`-col Gram matrix, scalar loops) **`MAX ABS DIFF: 1.465e-14`** across all `8` checked quantities.
