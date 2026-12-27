# Click-by-Click Pneumatic Recharge vs Detector Time-Walk & Doublet Alternation inside Northern Norway Buzz Plateaus (`S101B × S243C`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-plateau-recharge-vs-doublets`
**Frozen plan commits (before scoring):** `a1fb79da47` + pre-scoring conditioning note `4ce27500aa` ([plan.md](../../experiments/norway-plateau-recharge-vs-doublets/plan.md))
**Stage:** Stage 3 (within-whale biosonar sound-production / detector-timing audit; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Verdict:** **`HYBRID_TIME_WALK_AND_RECHARGE`**

## Question & Algebraic Cancellation Invariant

In [`research/norway-buzz-agc-vs-depletion`](https://github.com/sliday/whales2human/tree/research/norway-buzz-agc-vs-depletion) (`edac0c8a6d`), jump-cleaned Norwegian buzzes showed a universal `28/28`-tag click-to-click asymmetry: **`r(+1) = +0.3663`** (louder click `i` → longer *next* `ICI`), `r(0) = −0.1708`, `r(−1) = +0.0703`, `r_asym = −0.2960` (`0/28` pos).

Two competing mechanisms could produce that exact asymmetry:
1. **Detector trigger time-walk (or `p0`–`p1` multi-pulse trigger switching):** if a louder click crosses threshold earlier (`t_i = t_i^* − α p_i`), then `ICI_prev = t_i − t_{i−1}` shrinks by `−α p_i` (`γ_prev < 0`) and `ICI_next = t_{i+1} − t_i` lengthens by `+α p_i` (`γ_next > 0`), **cancelling identically** in **`span_2 = ICI_prev + ICI_next = t_{i+1} − t_{i−1}`** (`γ_sum = γ_prev + γ_next ≡ 0`).
2. **Forward pneumatic/energy recharge (or doublet alternation, `T-2513`):** genuine forward recharge lengthens `ICI_next` without pulling `t_i` earlier (`γ_next > 0`, `γ_prev ≈ 0`, **`γ_sum > 0`**).

Regressing `{ICI_prev, ICI_next, span_2}` (`ms / 10 dB`) on demeaned `[p_i, p_{i−1}, p_{i+1}, ici_m2, ici_p2]` (bracketing controls exclude `t_i`; neighbor amplitudes absorb neighbor time-walk) separates pure time-walk, pure recharge, hybrid, and backward reverb cleanly.

## Data, Checksums & Sample Accounting

- **[S101B](../../SOURCES.md#s101b-buzz-tables)** (`Data_Sheet_1.ZIP`, SHA-256 `2b11e1a8…`): `IsojunnoMiller_2018_btab.csv` (`3,715` buzzes).
- **[S243C](../../SOURCES.md#s243c-individual-buzz-clicks)** (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`): `28` `C_table_*.mat` files (`sfromtot`, `ppeak`, `sel90`, `clipped`).
- **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)** v1 (`experiment_clean.RData`, `22da2fa0…`): primitive XDR `first_son` timestamps only for `G1`; no R objects loaded.
- **Counts (`0.75 * p90` centered `5-ICI` split, jump-clean `[0.005, 0.15] s`, `|Δlog10(ICI)| <= 0.25`):** `3,715` buzzes → `24` segmentation fails, `96` `< 30` qualifying interior quintuples → **`3,595` buzzes (`28/28` tags, `23` dates, `1,607,171` interior `plateau` quintuples; `2,542` `pre-SON`, `1,884` `filtBool1 == TRUE`)**. Derived summaries only; zero raw rows redistributed.
- **Pre-scoring conditioning note (`4ce27500aa`):** `ici_m2`, `ici_p2` controls passed in `ms` (`1000.0 * ici`) rather than seconds to avoid spurious `~1e6` unit-mismatch conditioning drops (`3,276` → `3,595/3,595` buzzes, identical `ppeak`/`sel90` slopes).

## Primary Results

### Part 1 · Time-Walk vs Forward Recharge Decomposition (`3,595` buzzes / `28` tags / `1,607,171` quintuples; `ms / 10 dB`)

| Metric | Equal-tag mean [95% CI] | Sign (`+/−`) | `p_tag` | `p_date` | LODO range |
| --- | --- | --- | --- | --- | --- |
| **`γ_prev` (`∂ICI_prev / ∂p_i`)** | **`−3.8889` `[−4.6909, −3.0394]`** | `1 / 27` | **`0.0001`** | **`0.0001`** | `[−4.090, −3.680]` |
| **`γ_next` (`∂ICI_next / ∂p_i`)** | **`+7.2523` `[+5.8905, +8.8156]`** | **`28 / 0`** | **`0.0001`** | **`0.0001`** | `[+6.687, +7.443]` |
| **`γ_sum` (`∂span_2 / ∂p_i ≡ γ_prev + γ_next`)** | **`+3.3634` `[+2.1998, +4.7428]`** | **`25 / 3`** | **`0.0001`** | **`0.0001`** | `[+2.839, +3.572]` |
| **`tw_est` (`0.5 * (γ_next − γ_prev)`)** | **`+5.5706` `[+4.5692, +6.6498]`** | **`28 / 0`** | **`0.0001`** | **`0.0001`** | `[+5.267, +5.719]` |

**Verdict `HYBRID_TIME_WALK_AND_RECHARGE` (`frac_real = 46.4%`):**
- **Half (`~53.6%`, `tw_est = +5.57 ms / 10 dB`, `28/28` tags)** is genuine **detector trigger time-walk (or multi-pulse peak-trigger shift)** inside `S243C` — a critical **~5 ms / 10 dB** caution for any sub-10 ms click-timing claim on amplitude-varying buzz clicks.
- **Nearly half (`46.4%`, `γ_sum = +3.36 ms / 10 dB`, `25/28` tags, `p_tag = p_date = 0.0001`)** survives **`span_2 = t_{i+1} − t_{i−1}`**, strictly independent of click `i`'s timestamp `t_i`.

### Part 2 · Doublet Alternation (`T-2513` Rival) & Lag-2 Rebound

- **Doublet alternation ruled out:** mean plateau `ici_ac1 = +0.797` (`28/28` tags positive, smooth tempo). **`3,590 / 3,595` (`99.9%`)** buzzes fall in **low-alternation (`ici_ac1 > −0.20`)** with virtually identical results (`γ_prev = −3.884`, `γ_next = +7.243`, **`γ_sum = +3.3595, 25/28 pos, p_tag = 0.0001`**, `frac_real = 46.4%`). Only `5` buzzes are high-alternation (`γ_sum = +8.786, p = 0.250`).
- **Lag-2 (`3,595`b / `28`t):** **`γ_lag2 = −1.0461 ms / 10 dB [−1.4911, −0.5644]`** (`4/28` pos, `p_tag = 0.0007`, `p_date = 0.0005`) — a partial rebound right after the lengthened `ICI_next`, consistent with click `i+1` arriving later without shifting the underlying dive-pace clock by the full `+3.36 ms`.

### Part 3 · Joint `ppeak` vs Integrated Energy `sel90` (`3,595`b / `28`t)

| Predictor | `γ_prev` [95% CI] | `γ_next` [95% CI] | `γ_sum` [95% CI] (`p_tag`) | `tw_est` [95% CI] |
| --- | --- | --- | --- | --- |
| **`ppeak` (partial)** | `−0.978` `[−1.540, −0.390]` | `+1.899` `[+0.332, +3.520]` | `+0.921` `[−0.409, +2.414]` (`0.234`) | `+1.438` (`21/28` pos) |
| **`sel90` (partial)** | **`−6.793`** `[−8.383, −5.226]` | **`+9.008`** `[+6.927, +11.254]` | **`+2.215`** `[−0.459, +4.718]` (`0.120`) | **`+7.901`** (**`28/28`** pos) |

When entered jointly, **integrated click energy (`sel90`) dominates peak pressure (`ppeak`)**: **`5.5×` larger time-walk (`+7.90` vs `+1.44 ms / 10 dB`)**, **`4.7×` larger `γ_next` (`+9.01` vs `+1.90`)**, and **`2.4×` larger `γ_sum` (`+2.22` vs `+0.92`)**, though `ppeak`–`sel90` collinearity widens both `γ_sum` CIs across zero.

## Guards & Robustness (every guard confirms `HYBRID_TIME_WALK_AND_RECHARGE`)

- **`G1a` multiplicative `log10(ICI)` (`3,595`b / `28`t):** `log_g_prev = −0.0715` (`1/28` pos), `log_g_next = +0.1359` (`28/28` pos), **`log_g_sum = +0.0644 [+0.0432, +0.0902]` (`25/28` pos, `p_tag = p_date = 0.0001`)**.
- **`G1b` strictly `pre-SON` (`2,542`b / `28`t):** `γ_prev = −4.053`, `γ_next = +7.588`, **`γ_sum = +3.535` (`24/28` pos, `frac_real = 46.6%`, `p_tag = p_date = 0.0001`)**, `tw_est = +5.820`.
- **`G2` `filtBool1 == TRUE` (`1,884`b / `28`t) & `buzztype` split:**
  - `filtBool1` overall: `γ_prev = −4.956` (`0/28` pos), `γ_next = +7.969` (`28/28` pos), **`γ_sum = +3.013` (`25/28` pos, `frac_real = 37.8%`, `p_tag = p_date = 0.0001`)**, `tw_est = +6.462`.
  - `shallow-sparse` (`703`b / `27`t): `γ_sum = +2.835` (`22/27` pos, `p_tag = 0.0002`, `tw_est = +6.371`).
  - `mid-active` (`488`b / `24`t): `γ_sum = +2.202` (`20/24` pos, `p_tag = 0.0005`, `tw_est = +5.545`).
  - `deep` (`557`b / `22`t): `γ_sum = +4.195` (`18/22` pos, `p_tag = 0.0002`, `tw_est = +7.499`).
  - `deep-descent` (`136`b / `13`t): dominated by time-walk (`tw_est = +10.614`, `13/13` pos; `γ_sum = +1.521, p_tag = 0.262, frac_real = 13.4%`).
- **`G3a` quadratic neighbor-amplitude controls (`3,595`b / `28`t):** `q_g_prev = −3.881`, `q_g_next = +7.358`, **`q_g_sum = +3.477` (`25/28` pos, `p_tag = p_date = 0.0001`)** — zero second-order time-walk leakage.
- **`G3b` unfiltered (no jump cut, `3,636`b / `28`t):** `γ_prev = −2.523`, `γ_next = +7.397`, **`γ_sum = +4.874` (`28/28` pos, `frac_real = 65.9%`, `p_tag = p_date = 0.0001`)**.
- **`G4` click-rate cutoffs:** `0.65` (`3,615`b: `γ_sum = +3.695`, `26/28` pos, `frac_real = 46.6%`) and `0.85` (`3,576`b: `γ_sum = +3.062`, `25/28` pos, `frac_real = 46.8%`).

## Significance & Limits

1. **Both halves of the mystery are now quantitatively separated:**
   - **Methodological warning for `S243C` timing studies:** `~5.6 ms / 10 dB` (`tw_est`, **`28/28` tags**, even stronger on `sel90` at **`+7.9 ms / 10 dB`**) is a pure detector-timing walk / multi-pulse trigger shift. Any sub-10 ms gap analysis (`T-2513` parity, coda-like alternation, cross-tag delay) must control for click amplitude/energy!
   - **Genuine biological/mechanical forward interval effect:** **`+3.36 ms / 10 dB`** (`25/28` tags, `p_tag = p_date = 0.0001`) persists in `span_2 = t_{i+1} − t_{i−1}` (completely independent of `t_i`), in multiplicative `log10(ICI)`, with quadratic neighbor controls, in `pre-SON`, and in `99.9%` smooth non-alternating buzzes.
2. **Next decisive test:** Waveform-level onset re-picking (fixed SNR-independent cross-correlation / Hilbert-envelope onset) on raw buzz audio to eliminate the `5.6 ms / 10 dB` trigger walk directly and separate true pneumatic recharge from click-duration / reverberation energy effects (`sel90` vs `ppeak`).
3. **Stage 3 limit:** Within-whale acoustic/detector timing audit; zero listener claim; `README.md` and `assets/progress.json` unchanged.

## Verification

- `experiments/norway-plateau-recharge-vs-doublets/test_score.py`: `4/4 OK` (`0.007s`).
- `experiments/norway-plateau-recharge-vs-doublets/check.py` (zero imports from `score.py`, independent `np.linalg.lstsq`): **`MAX ABS DIFF: 2.007e-13`** across `γ_prev`, `γ_next`, `γ_sum`, `tw_est`, low-alt `γ_sum`, `γ_lag2`, and Part 3 `γ_sum_p` / `γ_sum_s`.
- Exact commands:
  ```sh
  python3 -B -m unittest -v experiments/norway-plateau-recharge-vs-doublets/test_score.py
  python3 -IB experiments/norway-plateau-recharge-vs-doublets/score.py --s243c-dir "$S243C_DIR" --s2648r "$S2648R_FILE" --out experiments/norway-plateau-recharge-vs-doublets/results.json
  python3 -IB experiments/norway-plateau-recharge-vs-doublets/check.py --s243c-dir "$S243C_DIR" --results experiments/norway-plateau-recharge-vs-doublets/results.json
  ```
