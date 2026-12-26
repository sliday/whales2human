# Within-Buzz `25 Hz` Braking & Prey-Echo Handoff Range in Azores Male `sw17_196a` (`S-AZORES-ECHO` / `S744A`)

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/azores-within-buzz-and-handoff`
**Frozen plan commit (before scoring):** `2a3ac57999` ([plan.md](../../experiments/azores-within-buzz-and-handoff/plan.md))
**Stage:** Stage 3 (**`N = 1` single whale**, `27` dives — correlated dive clusters within one already studied animal; zero population generalization; zero listener claim; no discovery or progress-bar change)
**Verdicts:** **`WITHIN_BUZZ_BRAKING_TRANSFERRED`** | **`NO_HANDOFF_RANGE_EFFECT`** | **`SUBSET_UNDERPOWERED_FOR_MEDIATION`**

## Question & Motivation

Two questions remained open after [`research/azores-buzz-phase-transfer`](https://github.com/sliday/whales2human/tree/research/azores-buzz-phase-transfer) (`56d06404ec`, `sw17_196a`) and [`research/norway-within-buzz-profile`](https://github.com/sliday/whales2human/tree/research/norway-within-buzz-profile) (`d7897500f3`, `28` Norwegian males):
1. **Does Norway's strictly within-buzz braking transfer to the Azores at `25 Hz`?** Comparing `plateau − ramp_up` inside the *same* buzz removes across-buzz and habitat heterogeneity (which in Norway had masked `mean_abs_vz` and in the Azores may have masked `abs_dpitch_deg_s`).
2. **Does pre-buzz prey-echo handoff range (`twtt_last`) explain `ramp_up` duration or mediate Iteration 45's vertical-speed split (`−0.1283 m/s, p = 0.002`)?**

## Data, Alignment & Checksums

- **[S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces)** and **[S744A](../../SOURCES.md#s744a-azores-click-trains)** (Tønnesen, Oliveira, Johnson & Madsen 2020, Dryad v1 `tqjq2bvwg` / Zenodo `3981161`, CC0 1.0): `sw17_196a_buzz.mat` (`d62e28bd…`), `sw17_196a_data.mat` (`8cd541c1…`), `sw17_196a_dive.mat` (`64d3215e…`, `pitch_data` in degrees), `sw17_196a_echo.mat` (`e1791fb9…`).
- **Sample accounting (`0.75 * p90` centered `5-ICI` split):** `108` buzzes across `26` active dives (Dive `16` has no buzzes) → `0` segmentation/kinematic/nonpositive drops, `1` missing following `CLreg` → **`107` buzzes (`2/3`-phase complete)**; `105` in the `24` dives with `echo.prey` arrays (Dives `17, 21, 23` have scalar `NaN`); **`80` buzzes** hold a strictly positive pre-buzz raw prey trace ending in `[start − 30, start]` (`20` multi-buzz dives); `72` hold positive `handoff_near_30s_dist`; `77` hold positive `bottom_dist`.

## Primary Results

### Part 1 · Strictly Within-Buzz `25 Hz` Paired Phase Profiles (`step = 10`, `Δt = 0.40 s`)

| Contrast | Buzzes / Dives | Equal-dive mean [95% CI] | Sign (`+/−`) | `p_dive` | LODO range |
| --- | --- | --- | --- | --- | --- |
| **`vz_pr` (`|Δz|/Δt`, plat − ramp)** | `106 / 25` | **`−0.1412 m/s` `[−0.2356, −0.0537]`** | `8 / 17` | **`0.0054`** | `[−0.1576, −0.1175]` |
| `vz_tp` (`|Δz|/Δt`, term − plat) | `96 / 24` | `−0.0317 m/s` `[−0.1255, +0.0484]` | `14 / 10` | `0.5325` | `[−0.0409, +0.0015]` |
| **`dp_pr` (`|Δpitch|/Δt`, plat − ramp)** | `106 / 25` | **`+5.3357°/s` `[+3.0284, +8.1246]`** | **`22 / 3`** | **`0.0001`** | `[+4.1877, +5.8089]` |
| `dp_tp` (`|Δpitch|/Δt`, term − plat) | `96 / 24` | `−2.1132°/s` `[−5.9605, +0.8082]` | `8 / 16` | `0.3029` | `[−2.7801, −0.5202]` |

Verdict **`WITHIN_BUZZ_BRAKING_TRANSFERRED`**: inside the *exact same buzz*, `sw17_196a` decelerates vertically from `ramp_up` to `plateau` (`−0.1412 m/s`, `17/25` dives negative, `p_dive = 0.0054`) while surging in pitch-rate maneuvering (**`+5.3357°/s`, `22/25` dives positive, `p_dive = 0.0001`**). Notably, removing across-buzz heterogeneity uncovered the pitch-rate surge that was null across buzzes in Iteration 45 (`−1.0111°/s, p = 0.739`) — echoing how Norway's `odba_rms`/`pitch_var`/`head_var` surged in `post_ramp` (`p < 0.001`) and Dominica's `roll_speed` surged (`+3.120°/s, p < 0.001`).

### Part 2 · Prey-Echo Handoff Range & Mediation (`80` buzzes / `20` multi-buzz dives, dive-FE OLS)

| Test | Estimate [95% CI] | `boot_p` | Note |
| --- | --- | --- | --- |
| **2A `log_ramp ~ z_log_twtt`** | `−0.0326` `[−0.1613, +0.0632]` | `0.362` | Does not extend `ramp_up` |
| 2A `log_post_ramp ~ z_log_twtt` | `+0.1303` `[−0.0948, +0.2636]` | `0.180` | Weakly positive |
| 2A `(log_ramp − log_post_ramp) ~ z_log_twtt` | `−0.1629` `[−0.3388, +0.0580]` | `0.104` | LODO `[−0.2091, −0.1307]` |
| **2B `vertical_speed` diff (base → `+z_log_twtt`)** | `−0.0884` → `−0.0816 m/s` | `0.173` → `0.276` | Attenuation `7.6%`; LODO `[−0.1085, −0.0337]` |
| 2B `log_pause` diff (base → `+z_log_twtt`) | `−0.4614` → `−0.4372` | `0.050` → `0.053` | Attenuation `5.3%`; `z_log_twtt +0.1048 (p = 0.093)` |

Verdicts: **`NO_HANDOFF_RANGE_EFFECT`** (longer pre-buzz prey two-way travel time does not lengthen `ramp_up`) and **`SUBSET_UNDERPOWERED_FOR_MEDIATION`** (the `80`-buzz subset's baseline `vertical_speed` diff crosses zero at `p = 0.173`, though adding `z_log_twtt` moves it by only `7.6%`).

## Guards & Sensitivity

- **`G1` positive `handoff_near_30s_dist` (`72`b / `20`d):** agrees with raw `twtt_last` — `2A` `ramp = +0.0080 (p = 0.994)`, `post = +0.1168 (p = 0.316)`, `diff = −0.1088 (p = 0.264)`; `2B` `speed` `−0.0586 → −0.0671 (att = −14.5%, p = 0.299 → 0.276)`; `2B` `pause` `−0.3197 → −0.2923 (att = 8.6%)`. Note `z_log_h30` itself predicts longer `log_pause` (`+0.1537 [+0.0422, +0.3020], p = 0.004`).
- **`G2` binary `has_pre30` (`102`b / `20`d) & `bottom_dist > 0` (`74`b / `19`d):** adding `has_pre30` preserves Iteration 45's full `vertical_speed` (`diff = −0.1215, p = 0.003`) and `log_pause` (`diff = −0.5295, p = 0.040`) splits (`has_pre30 p = 0.566` both). Adding `z_log_bot_dist` *strengthens* `vertical_speed` diff (`−0.1418 → −0.1863, p < 0.001`) and positively predicts `log_pause` (`+0.3212 [+0.0754, +0.6537], p = 0.019`).
- **`G3` pre-buzz `pre_v` (`80`b / `20`d):** `pre_v ~ z_log_twtt + z_depth` null (`+0.0209, p = 0.439`); `pre_v` phase split null in both base (`−0.0386, p = 0.427`) and mediated (`−0.0483, p = 0.291`).
- **`G4` within-buzz `vz_pr` sensitivity (every variant passes `p_dive <= 0.025`):**
  - `step = 1` (`0.04 s`, `107`b / `25`d): `−0.0774 m/s [−0.1417, −0.0159] (8/25 pos, p_dive = 0.0252)`.
  - `step = 25` (`1.0 s`, `104`b / `23`d): `−0.1487 m/s [−0.2414, −0.0591] (6/23 pos, p_dive = 0.0017)`.
  - `0.65 * p90` (`105`b / `24`d): `−0.1162 m/s [−0.2018, −0.0371] (8/24 pos, p_dive = 0.0124)`.
  - `0.85 * p90` (`107`b / `25`d): `−0.1206 m/s [−0.2147, −0.0371] (7/25 pos, p_dive = 0.0100)`.

## Interpretation & Limits

1. **Cross-ocean within-buzz braking & maneuvering confirmed at `25 Hz`:** Within the exact same buzz, `sw17_196a` replicates Norway's [`norway-within-buzz-profile`](https://github.com/sliday/whales2human/tree/research/norway-within-buzz-profile) braking transition (`−0.1412 m/s` vs Norway's `−0.0727 m/s`) and adds a stark **`+5.34°/s` pitch-rate surge (`22/25` dives)**. Unlike Norway, `sw17_196a` does not brake further from `plateau` to `terminal` (`−0.0317 m/s, p = 0.533`).
2. **Prey-handoff range (`twtt_last`) does not drive `ramp_up` or erase the speed split:** Both raw `twtt_last` (`80`b) and `handoff_near_30s_dist > 0` (`72`b) show null associations with `log_ramp` and attenuate the phase splits by `< 10%` (while `z_log_h30` and `z_log_bot_dist` independently predict longer post-buzz pauses, worth checking on multi-whale echo data).
3. **`N = 1` limit & no discovery change:** All `27` dives belong to one already studied Azores male. Stage 3 mechanistic test; zero listener claim; `README.md` and `assets/progress.json` unchanged.

## Verification

- `experiments/azores-within-buzz-and-handoff/test_score.py`: `4/4 OK` (`0.792s`).
- `experiments/azores-within-buzz-and-handoff/check.py` (zero imports from `score.py`): **`MAX ABS DIFF: 0.000e+00`** across `vz_pr`, `dp_pr`, `beta_ramp`, `beta_diff`, `spd_med_diff`, and `pau_med_diff`.
- Exact commands:
  ```sh
  python3 -B -m unittest -v experiments/azores-within-buzz-and-handoff/test_score.py
  python3 -IB experiments/azores-within-buzz-and-handoff/score.py --sw-dir "$SW_DIR" --out experiments/azores-within-buzz-and-handoff/results.json
  python3 -IB experiments/azores-within-buzz-and-handoff/check.py --sw-dir "$SW_DIR" --results experiments/azores-within-buzz-and-handoff/results.json
  ```
