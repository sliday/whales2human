# Within-Buzz Biosonar Gain Control vs Pneumatic Depletion & Phase-Switch in Northern Norway Males (`S101B × S243C`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-buzz-agc-vs-depletion`
**Frozen plan commit (before scoring):** `6c78a1c80a` ([plan.md](../../experiments/norway-buzz-agc-vs-depletion/plan.md))
**Stage:** Stage 3 (within-whale biosonar sound-production mechanics; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Verdicts:** **`PARTIAL_AGC_ONLY`** | **`PARTIAL_TIME_DRIFT`** | **`EXPLAINED_BY_CONTINUOUS_FACTORS`**

## Question & Motivation

In [`research/norway-within-buzz-profile`](https://github.com/sliday/whales2human/tree/research/norway-within-buzz-profile) (`d7897500f3`), unclipped `C_table` `ppeak` dropped **`−2.8705 dB [−3.6957, −2.1170]`** (`26/28` tags negative, `p_tag = 0.0001`) from `ramp_up` to `plateau`, stayed flat entering `terminal` (`+0.3204 dB, p_tag = 0.5865`), and vanished in `mid-active` buzzes (`+0.0106 dB, p_tag = 0.983`).

Using **`2,059,169` unclipped clicks** across **`3,694` segmented buzzes** (`28` Northern Norway male tags, `23` dates; `S101B × S243C`), this pre-registered study distinguishes three physical mechanisms:
1. **Continuous range-lock AGC (`β_ici > 0`):** `ppeak` tracks `log10(ICI)` continuously within each buzz and within `plateau`, recovers in `terminal`, and tracks click-to-click `Δlog10(ICI)`.
2. **Pneumatic air-depletion / fatigue (`β_time < 0`):** `ppeak` drops with normalized elapsed buzz time `u ∈ [0, 1]` holding `log10(ICI)` and phase fixed.
3. **Discrete dual-power phase switch (`δ_plat_adj < 0`):** the `plateau − ramp_up` step survives after controlling for `log10(ICI)` and `u`.

## Data, Checksums & Sample Accounting

- **[S101B](../../SOURCES.md#s101b-buzz-tables)** (`Data_Sheet_1.ZIP`, SHA-256 `2b11e1a8…`): `IsojunnoMiller_2018_btab.csv` (`3,715` buzzes across `28` tags, `23` dates).
- **[S243C](../../SOURCES.md#s243c-individual-buzz-clicks)** (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`): `28` `C_table_*.mat` files (`sfromtot`, `ppeak`, `sel90`, `clipped`).
- **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)** v1 (`experiment_clean.RData`, `22da2fa0…`): primitive XDR `first_son` timestamps only for `G1`; no R objects loaded.
- **Counts (`0.75 * p90` centered `5-ICI` split):** `3,715` `btab` buzzes → `0` missing, `21` segmentation fails → **`3,694` segmented buzzes** (`2,059,169` valid unclipped clicks; `2,593` `pre-SON`, `1,891` `filtBool1 == TRUE`; **`3,129` buzzes** meet Part 1 full-joint requirements). Derived summaries only; zero raw rows redistributed.

## Primary Results

### Part 1 · Joint Within-Buzz Decomposition (`3,129` buzzes / `28` tags / `23` dates)

| Metric | Equal-tag mean [95% CI] | Sign (`+/−`) | `p_tag` | `p_date` | LODO range |
| --- | --- | --- | --- | --- | --- |
| `d_plat` (`M0` phase-only) | `−2.950 dB` `[−3.642, −2.262]` | `1 / 27` | `0.0001` | `0.0001` | `[−3.061, −2.795]` |
| **`d_plat_adj` (`M1` full joint)** | **`−0.189 dB` `[−0.643, +0.267]`** | `12 / 16` | **`0.4289`** | **`0.7110`** | `[−0.288, −0.103]` |
| `d_plat_drop` (`d_plat − d_plat_adj`) | `−2.761 dB` `[−3.488, −1.976]` | `2 / 26` | `0.0001` | `0.0001` | `[−2.919, −2.635]` |
| **`β_ici` (dB/decade `log10(ICI)`)** | **`+5.910 dB/dec` `[+4.731, +7.092]`** | **`27 / 1`** | **`0.0001`** | **`0.0001`** | `[+5.658, +6.194]` |
| **`β_time` (dB across buzz `u`)** | **`−2.693 dB` `[−4.254, −1.071]`** | `8 / 20` | **`0.0022`** | **`0.0009`** | `[−2.993, −2.315]` |
| `R²` (`M0` → `M1`) | **`0.307` → `0.551`** | `28 / 0` | `0.0001` | `0.0001` | — |

**Attenuation of the discrete `plateau` step: `93.6%`** (`EXPLAINED_BY_CONTINUOUS_FACTORS`). Virtually the entire `−2.95 dB` `plateau` drop from Iteration 47 is absorbed by continuous `log10(ICI)` (`+5.910 dB/dec`) and elapsed time `u` (`−2.693 dB`), lifting within-buzz `R²` from `0.307` to `0.551`.

### Part 2 · Pure Within-Phase Slopes (`28` tags / `23` dates)

| Phase / Contrast | Buzzes | Equal-tag mean [95% CI] | Sign (`+/−`) | `p_tag` | `p_date` |
| --- | --- | --- | --- | --- | --- |
| **`β_ici_ramp`** | `3,023` | **`+4.310 dB/dec` `[+3.183, +5.431]`** | **`27 / 1`** | **`0.0001`** | **`0.0001`** |
| `β_time_ramp` | `3,023` | `−2.897 dB` `[−3.859, −2.003]` | `3 / 25` | `0.0001` | `0.0001` |
| `β_ici_plat` | `3,677` | `+1.675 dB/dec` `[−0.804, +4.159]` | `18 / 10` | `0.2024` | `0.5365` |
| `β_time_plat` | `3,677` | `−1.524 dB` `[−2.655, −0.450]` | `9 / 19` | `0.0109` | `0.0052` |
| **`β_ici_term`** | `2,888` | **`+5.562 dB/dec` `[+4.483, +6.580]`** | **`26 / 2`** | **`0.0001`** | **`0.0001`** |
| `β_time_term` | `2,888` | `+0.183 dB` `[−1.347, +1.656]` | `15 / 13` | `0.8226` | `0.9086` |
| `β_ici_term − β_ici_ramp` | `2,444` | `+1.246 dB/dec` `[−0.121, +2.738]` | `18 / 10` | `0.1045` | `0.0945` |

Crucially, `ppeak` tracks `log10(ICI)` with virtually the same positive slope in **`terminal` (`+5.562 dB/dec, 26/28 pos`)** as in **`ramp_up` (`+4.310 dB/dec, 27/28 pos`)**, while `β_time_term` vanishes (`+0.183, p = 0.823`) — demonstrating that **`ppeak` recovers when `ICI` lengthens at the end of a buzz**, inconsistent with irreversible pneumatic exhaustion as the sole explanation.

### Part 3 · Click-to-Click First Differences & Lead-Lag (`3,677–3,678` buzzes / `28` tags)

| Metric | Equal-tag mean [95% CI] | Sign (`+/−`) | `p_tag` | `p_date` |
| --- | --- | --- | --- | --- |
| `β_fd` (`Δp` on `Δlog10(ICI)`) | `+1.614 dB/dec` `[+0.538, +2.773]` | `19 / 9` | `0.0115` | `0.0326` |
| `r(−2)` | `+0.0271` `[+0.0044, +0.0556]` | `20 / 8` | `0.0383` | `0.1077` |
| `r(−1)` (prior `ΔICI` → next `Δp`) | `−0.0185` `[−0.0540, +0.0134]` | `14 / 14` | `0.3284` | `0.2613` |
| `r(0)` (same-click `Δp` vs `ΔICI`) | `+0.0089` `[−0.0410, +0.0645]` | `13 / 15` | `0.7485` | `0.8436` |
| **`r(+1)` (current `Δp` → *next* `ΔICI`)** | **`+0.2612` `[+0.2079, +0.3128]`** | **`26 / 2`** | **`0.0001`** | **`0.0001`** |
| `r(+2)` | `−0.0761` `[−0.1080, −0.0398]` | `3 / 25` | `0.0003` | `0.0016` |
| **`r_asym = r(−1) − r(+1)`** | **`−0.2797` `[−0.3104, −0.2486]`** | **`0 / 28`** | **`0.0001`** | **`0.0001`** |

*Note on synthetic unit-test check:* a pure discrete step at `plateau` entry creates a small positive `b_fd` (`+1.70`) from the single boundary click pair, whereas pure continuous depletion gives `b_fd ≈ 0.0`. Here, the striking result is **`r(+1) = +0.2612` (`26/28` pos) vs `r(−1) = −0.0185` (`r_asym = −0.2797`, `28/28` tags negative!)**: because `ici[i]` is the interval *preceding* click `i`, `r(+1)` correlates `Δppeak` at click `t+1` with the `ΔICI` of the interval **immediately *after* click `t+1`** — meaning a louder click is followed by a longer wait before the next click!

## Guards & Context Breakdown

- **`G1` strictly `pre-SON` (`2,228`b / `28`t):** virtually identical — `β_ici = +5.670 (p_tag = 0.0001)`, `β_time = −2.172 (p_tag = 0.042)`, `d_plat = −2.854 → d_plat_adj = −0.192 (att = 93.3%, p_tag = 0.532)`.
- **`G2` `filtBool1 == TRUE` (`1,704`b / `28`t) & `buzztype` split:**
  - `filtBool1` overall: `β_ici = +5.183 (p_tag = 0.0001)`, `β_time = −4.039 (p_tag = 0.0071)`, `att = 110.1%`, `b_ici_plat = −1.088 (p_tag = 0.522)`, `b_time_plat = −2.114 (p_tag = 0.0087)`.
  - **`shallow-sparse`** (`662`b / `27`t): `β_ici = +5.225 (p = 0.0001)`, `β_time = −4.698 (p = 0.0028)`, `d_plat = −3.209 → −0.105 (att = 96.7%)`.
  - **`mid-active`** (`437`b / `24`t): `β_ici = +5.181 (p = 0.0003)`, **`β_time = +4.664 dB (23/24 pos, p = 0.0001)`** (sign flip!), `d_plat = +0.330 → −0.667`, **`b_ici_plat = +6.043 (p = 0.0057)`**, `b_fd = −2.897 (23/24 neg, p = 0.0001)`.
  - **`deep`** (`504`b / `22`t): `β_ici = +6.170 (p = 0.0002)`, **`β_time = −8.170 dB (19/22 neg, p = 0.0002)`**, `d_plat = −4.490 → +0.834 (att = 118.6%)`, `b_ici_plat = −6.719 (p = 0.022)`.
  - **`deep-descent`** (`101`b / `11`t): `β_ici = +6.498 (p = 0.0049)`, `β_time = −4.602 (11/11 neg, p = 0.0010)`, `d_plat = −4.525 → −0.493 (att = 89.1%)`.
- **`G3a` jump-cleaned (`0.005 <= ICI <= 0.15 s`, `|Δlog10(ICI)| <= 0.25`, `2,828`b / `28`t):** `2×` missed-click jumps do **NOT** create the `r(+1)` asymmetry — removing them **strengthens** it!
  - `β_ici = +5.704 (p_tag = 0.0001)`, `β_time = −3.403 (p_tag = 0.0023)`, `att = 91.3%`.
  - **`r(+1) = +0.3663 [+0.3203, +0.4090]` (`28/28` tags positive, `p_tag = 0.0001`, `p_date = 0.0001`)**; `r(0) = −0.1708` (`25/28` neg, `p_tag = 0.0001`); `r(−1) = +0.0703` (`25/28` pos, `p_tag = 0.0001`); `r_asym = −0.2960` (`0/28` pos, `p_tag = 0.0001`); `b_fd = −2.872` (`23/28` neg, `p_tag = 0.0003`).
- **`G3b` `sel90` (`3,129`b / `28`t):** `β_ici = +5.777 (p_tag = 0.0001)`, `β_time = −2.171 (p_tag = 0.0037)`, `d_plat = −2.676 → −0.142 (att = 94.7%)`.
- **`G4` click-rate cutoffs:** `0.65` (`att = 87.1%`, `β_ici = +5.268`, `β_time = −3.005`) and `0.85` (`att = 107.3%`, `β_ici = +6.466`, `β_time = −2.806`).

## Interpretation & Next Decisive Test

1. **No discrete power-mode switch:** The `−2.95 dB` `plateau` drop from Iteration 47 is `93.6%` explained (`87–119%` across every guard and cutoff) by smooth `log10(ICI)` scaling (`+5.9 dB/dec`, ~30% of theoretical `20 dB/dec` 1-way spreading) plus context-dependent elapsed time `u`.
2. **Why `mid-active` looked flat in Iteration 47:** `β_ici` is universally `+5.2` to `+6.5 dB/dec` across every `buzztype`, whereas `β_time` reverses sign from `−8.2 dB` (`deep`) and `−4.7 dB` (`shallow-sparse`) to **`+4.7 dB` (`mid-active`, `23/24` tags positive)** — cancelling the `ICI`-linked drop.
3. **Click-to-click pneumatic recharge / wait signature (`r(+1) = +0.366`, `28/28` tags):** Removing missed-click jumps *strengthened* `r(+1)` from `+0.261` to `+0.366` and exposed a negative same-click correlation `r(0) = −0.171` — consistent with a louder click requiring a longer post-click recharge/wait interval (next decisive test: isolate `plateau` interior with doublet/phase-alternation control and test `ppeak[i]` → `ICI[i+1]` vs `ICI[i]` directly).
4. **Stage 3 limit:** Single-whale biosonar mechanics; zero listener claim; `README.md` and `assets/progress.json` unchanged.

## Verification

- `experiments/norway-buzz-agc-vs-depletion/test_score.py`: `4/4 OK` (`0.004s`).
- `experiments/norway-buzz-agc-vs-depletion/check.py` (zero imports from `score.py`, independent `np.linalg.lstsq` solver): **`MAX ABS DIFF: 8.882e-16`** across `b_ici`, `b_time`, `d_plat`, `d_plat_adj`, `b_ici_plat`, `b_time_plat`, and `b_fd`.
- Exact commands:
  ```sh
  python3 -B -m unittest -v experiments/norway-buzz-agc-vs-depletion/test_score.py
  python3 -IB experiments/norway-buzz-agc-vs-depletion/score.py --s243c-dir "$S243C_DIR" --s2648r "$S2648R_FILE" --out experiments/norway-buzz-agc-vs-depletion/results.json
  python3 -IB experiments/norway-buzz-agc-vs-depletion/check.py --s243c-dir "$S243C_DIR" --results experiments/norway-buzz-agc-vs-depletion/results.json
  ```
