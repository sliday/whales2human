# Echo/Doublet Candidate Tag Audit (`ECHO_4` vs `OTHER_24`, `S101B × S243C`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-echo-doublet-tag-audit`
**Frozen plan commit (before scoring):** `42208fa0d0` ([plan.md](../../experiments/norway-echo-doublet-tag-audit/plan.md))
**Stage:** Stage 3 (within-whale biosonar / echo-contamination & detector-timing audit; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Verdicts:** **`VERDICT_ECHO4_MECHANISM: MIXED_ECHO4_MECHANISM`** · **`VERDICT_OTHER24_SURVIVAL: BOTH_SURVIVE_IN_OTHER24`**

## Question

In [`research/norway-sel90-window-censoring`](https://github.com/sliday/whales2human/tree/research/norway-sel90-window-censoring) (`8e07eb1a1f`), a post-hoc diagnostic revealed that 4 high-variance negative-`r` tags — **`ECHO_4 = {sw09_153a, sw16_136a, sw09_142a, sw09_160a}`** — drove the pooled negative `r(d_gap, d_p) = −0.2637`, while `18/28` tags were positive (median `+0.2498`). Here we test:

1. **Are `ECHO_4` interleaved direct clicks + fixed-delay echoes?** (Expected under fixed-delay echo: `Δp_open = mean(p_opener) − mean(p_closer) > 0` AND fixed-delay beats proportional scaling `diff_fp = err_prop − err_fixed > 0`; opposite sign `Δp_open < 0` under trigger-early time-walk.)
2. **Do [`T-2513`](buzz-phase-continuity.md) and Iteration 50 (`span_2` time-walk + recharge) survive in `OTHER_24` (`24` remaining tags, `19` dates)?**

## Inputs & Checksums

- **[S101B](../../SOURCES.md#s101b-buzz-tables)** (`Data_Sheet_1.ZIP`, SHA-256 `2b11e1a8…`): `IsojunnoMiller_2018_btab.csv`.
- **[S243C](../../SOURCES.md#s243c-individual-buzz-clicks)** (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`): `28` `C_table_*.mat` files (`sfromtot`, `ppeak`, `sel90`, `clipped`).
- **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1** (`experiment_clean.RData`, `22da2fa0…`): primitive XDR `first_son` only for `G1`; no R objects loaded.
- Derived summaries only; zero raw rows or source locators redistributed. Exploratory diagnostic follow-up on previously studied `S101B`/`S243C` encounters (zero new encounters, zero listener claim).

## Part 1 — `T-2513` Groups, Opener–Closer Asymmetry & Fixed-Delay Test

Mean-centering within each 16-gap half eliminated all conditioning fallbacks (`n_fallback_ppeak = 0`, `n_fallback_both = 0` across `102,948` half-windows).

| Group | Tags / Win / Days | `score_raw` (`p_up`) | `score_resid_both` (`p_up`) | `r_gap_p` | `Δp_open` dB (`+/−` tags) | `diff_fp_gap` (`fix/prop` tags) |
| --- | --- | --- | --- | --- | --- | --- |
| **`ALL_28`** | `28` / `51,474` / `23` | `+0.03068` (`0.001`) | `+0.01884` (`0.003`) | `−0.2637` | `−0.0476` (`3 / 25`) | `−0.2161` (**`0 / 28`**) |
| **`ECHO_4`** | `4` / `5,853` / `4` | `+0.03075` (`0.001`) | **`+0.01074`** (`0.038`, **`−65.1%`**) | **`−0.7861`** | **`+0.2324`** (**`3 / 1`**) | `−0.2827` (**`0 / 4`**) |
| **`OTHER_24`** | `24` / `45,621` / `19` | **`+0.03067`** (`0.001`) | **`+0.02055`** (`0.005`, `CI [+0.00234, +0.04681]`) | **`+0.1289`** | **`−0.0942`** (**`0 / 24`**) | `−0.2050` (**`0 / 24`**) |
| `ALL_NEG_R` (`r <= −0.20`) | `8` / `15,864` / `8` | `+0.03159` (`0.001`) | `+0.01287` (`0.006`, `−59.3%`, `Δ_both = −0.01872, p_2s = 0.013`) | `−0.6521` | `+0.0863` (`3 / 5`) | `−0.2433` (`0 / 8`) |
| `POS_R` (`r > 0`) | `18` / `30,145` / `16` | `+0.03189` (`0.002`) | **`+0.02429`** (`0.005`, `CI [+0.00282, +0.05735]`) | `+0.3331` | **`−0.1043`** (**`0 / 18`**) | `−0.2069` (`0 / 18`) |

### Per-Tag Breakdown of `ECHO_4`

| Tag | Windows | `r_gap_p` | `r_gap_d` | `sd_dp` (dB) | `Δp_open` (dB) | `Δd_open` (dB) | `score_raw` | `score_resid_both` | `diff_fp_gap` (`n`) | `diff_fp_amp` (`n`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`sw09_153a`** | `991` | **`−0.8794`** | **`+0.8800`** | `2.976` | **`+0.5826`** | `−0.1823` | `+0.0323` | **`−0.0081`** | `−0.2558` (`30`) | `−0.4424` (`7`) |
| **`sw16_136a`** | `1,557` | **`−0.8688`** | **`+0.6793`** | `2.011` | **`+0.3836`** | `−0.0590` | `+0.0167` | `+0.0148` | `−0.3075` (`17`) | `−0.3441` (`8`) |
| **`sw09_142a`** | `944` | **`−0.7172`** | `+0.6191` | `1.046` | **`+0.0246`** | `+0.0131` | `+0.0233` | **`−0.0021`** | `−0.4122` (`13`) | `−0.5214` (`6`) |
| `sw09_160a` | `2,361` | `−0.4739` | `+0.3021` | `1.343` | `−0.0613` | `+0.0316` | `+0.0191` | `+0.0072` | `−0.1555` (`50`) | `−0.2264` (`18`) |

### Key Findings (Part 1)

1. **Zero fixed-delay echo tags anywhere in `S243C` (`0 / 28`):** Every tag in both `ECHO_4` (`0/4` fixed-win; `diff_fp_gap = −0.1999`, `diff_fp_amp = −0.3592`) and `OTHER_24` (`0/24` fixed-win; `diff_fp_gap = −0.1915`, `diff_fp_amp = −0.2215`) scales proportionally with pair period `P` rather than matching a fixed acoustic echo delay.
2. **Sharp opener–closer polarity split (`Δp_open`):** **`0 / 24`** tags in `OTHER_24` have `Δp_open > 0` (`100%` negative, `−0.0942 dB`) — the exact **trigger-early time-walk** signature where a louder click pulls `t_k` earlier, shrinking the *preceding* gap. By contrast, `3/4` tags in `ECHO_4` are positive (`sw09_153a +0.58 dB`, `sw16_136a +0.38 dB`, `sw09_142a +0.02 dB`), and `sw09_153a`/`sw09_142a` both collapse to `<= 0` under `score_resid_both` (note: `VERDICT_ECHO4_MECHANISM = MIXED_ECHO4_MECHANISM` because `sw09_160a` has `Δp_open = −0.0613 dB` and `0/4` favor fixed delay).
3. **Removing `ECHO_4` strengthens `T-2513` after amplitude control:** On **`OTHER_24` (`45,621`w, `19`d)**, `r_gap_p` flips from `−0.2637` to **`+0.1289`**, `mark_ppeak = +0.03417`, `mark_sel90 = +0.03355`, and **`score_resid_both` rises above `+0.020`** (`+0.01884 → +0.02055 [+0.00234, +0.04681], p_up = 0.005`, `min LOYO = +0.00891`). In `POS_R` (`18`t), `score_resid_both = +0.02429` (`p_up = 0.005`). Conversely, `ALL_NEG_R` (`8`t) drops `−59.3%` (`Δ_both = −0.01872 [−0.03267, −0.00467], p_2s = 0.013`).

## Part 2 — Impact of `ECHO_4` on Iteration 50 (`span_2`) & Iteration 51 (`dur_proxy`)

| Group | Buzzes | `γ_prev` | `γ_next` | `γ_sum` (`p_tag` / `p_date`) | `tw_est` (`+/−`) | `frac_real` | `α_asym` (`p_tag`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **`ALL_28`** | `3,595` | `−3.8889` | `+7.2523` | `+3.3634` (`0.0001` / `0.0001`) | `+5.5706` (`28 / 0`) | `46.4%` | `+5.4333` (`0.0001`) |
| **`ECHO_4`** | `437` | `−4.9884` | `+6.9657` | `+1.9773` (`0.1250` / `0.1250`) | `+5.9770` (`4 / 0`) | `28.4%` | `+7.9226` (`0.1250`) |
| **`OTHER_24`** | `3,158` | `−3.7056` | `+7.3001` | **`+3.5944`** (**`0.0001` / `0.0004`**) | **`+5.5029`** (`24 / 0`) | **`49.2%`** | **`+5.0184`** (`0.0001`) |
| `ECHO_4 − OTHER_24` (`p_perm_2s`) | — | `−1.283` (`0.321`) | `−0.334` (`0.878`) | `−1.617` (`0.381`) | `+0.474` (`0.765`) | — | `+2.904` (`0.0569`) |

- **`G1` (`pre-SON`):** `OTHER_24` (`2,317`b) `γ_sum = +3.8852` (`p_tag = 0.0001`), `tw_est = +5.5816`, `α_asym = +4.7185`. `ECHO_4` (`225`b) `γ_sum = +1.4339` (`p = 0.250`), `tw_est = +7.2518`, `α_asym = +7.6367`.
- **`G2` (`filtBool1 == TRUE`):** `OTHER_24` (`1,659`b) `γ_sum = +3.2074` (`p_tag = 0.0002`), `tw_est = +6.5694`, `α_asym = +6.7672`. `ECHO_4` (`225`b) `γ_sum = +1.8453` (`p = 0.125`), `tw_est = +5.8206`, `α_asym = +10.2158`.
- **Verdict `BOTH_SURVIVE_IN_OTHER24`:** Excluding `ECHO_4` does *not* weaken either the Iteration 50 time-walk/recharge finding (`γ_sum` rises `+3.3634 → +3.5944`, `frac_real` `46.4% → 49.2%`) or `T-2513` (`score_resid_both` rises `+0.01884 → +0.02055`).

## Verification & Reproduction

- `test_score.py`: `4/4 OK` (`0.206s`).
- Independent `check.py` (zero imports from `score.py`, batched `np.linalg.qr` with `lstsq` fallback): **`MAX ABS DIFF: 2.220e-14`** across all 9 checks (`echo4_score_raw`, `other24_score_raw`, `echo4_dp_open`, `other24_dp_open`, `echo4_diff_fp_gap`, `other24_diff_fp_gap` all `0.000e+00`; `other24_score_resid_both` `6.939e-18`; `other24_tw_est` `8.882e-15`; `other24_g_sum` `2.220e-14`).

```sh
cd experiments/norway-echo-doublet-tag-audit && python3 -m unittest -v test_score.py
python3 -I experiments/norway-echo-doublet-tag-audit/score.py \
  --s243c-dir S243C_DIR --s2648r EXPERIMENT_CLEAN_RDATA \
  --out experiments/norway-echo-doublet-tag-audit/results.json
python3 -I experiments/norway-echo-doublet-tag-audit/check.py \
  --s243c-dir S243C_DIR --results experiments/norway-echo-doublet-tag-audit/results.json
```

## Next Step

Because even `OTHER_24` retains a strongly positive **`mark_ppeak = +0.03417`** / **`mark_sel90 = +0.03355`** disjoint-half amplitude parity and `0/24` tags have `Δp_open > 0`, the remaining `+0.02055` `score_resid_both` in `OTHER_24` could reflect *nonlinear* amplitude→timing coupling (e.g., threshold-trigger saturation or multi-pulse switching) OR genuine biological short–long buzz rhythm. Test a **nonlinear (cubic/spline or rank-order) amplitude-residualized `T-2513` audit** — or audit **`S243C` paired-click `dB`-step distributions** — and seek raw stereo waveform clips for `sw09_153a`, `sw16_136a`, and `sw17_179a` to resolve emission phase directly.
