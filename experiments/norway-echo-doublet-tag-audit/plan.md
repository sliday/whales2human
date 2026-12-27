# Echo/Doublet Candidate Tag Audit (`ECHO_4` vs `OTHER_24`, `S101B × S243C`)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-echo-doublet-tag-audit`
**Stage:** Stage 3 (within-whale biosonar / echo-contamination & detector-timing audit; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Parent work:**
- [`research/norway-sel90-window-censoring`](https://github.com/sliday/whales2human/tree/research/norway-sel90-window-censoring) (`8e07eb1a1f`): Iteration 51 post-hoc diagnostic revealed a bimodal split in `T-2513` within-half `r(d_gap, d_p)` — 4 high-variance negative-`r` tags (`sw09_153a` `−0.8794`, `sw16_136a` `−0.8688`, `sw09_142a` `−0.7172`, `sw09_160a` `−0.4739`; `sd_dp = 1.05–2.98 dB`) drove the pooled `r_gap_p = −0.2637`, whereas `18/28` tags were positive (median `+0.2498`, smooth 2017 tags `sd_dp = 0.34–0.46 dB`).
- [`research/norway-plateau-recharge-vs-doublets`](https://github.com/sliday/whales2human/tree/research/norway-plateau-recharge-vs-doublets) (`c8f414fc4a`): `HYBRID_TIME_WALK_AND_RECHARGE` (`tw_est = +5.5706 ms/10 dB`, `γ_sum = +3.3634 ms/10 dB`).
- [`T-2513`](../../theories/current/buzz-phase-continuity.md) (`51,474` windows, `23` days, `primary = +0.03068324`).

## Question & Competing Explanations

Do the 4 post-hoc high-variance negative-`r` tags **`ECHO_4 = {sw09_153a, sw16_136a, sw09_142a, sw09_160a}`** behave like interleaved **direct clicks + fixed-delay echoes**, and do they drive either `T-2513`'s alternating phase agreement or Iteration 50's detector time-walk / forward recharge findings?

- **Direct click + fixed-delay echo:** Loud direct click opens a *short* gap to a quieter echo at fixed delay `D` (`Δp_open = mean(p_opener) − mean(p_closer) > 0`), and when pair period `P` shifts by `>= 15%`, fixed-delay error `|log(D2/D1)|` beats proportional error `|log(D2/D1) − log(P2/P1)|` (`diff_fp = err_prop − err_fixed > 0`).
- **Proportional opposite-phase alternation (doublet/multi-pulse trigger locking or biological alternation):** `Δp_open > 0`, yet `diff_fp < 0` (the short gap still scales proportionally with `P`).
- **Trigger-early time-walk (`t_k = t_k* − α p_k`):** Loud click pulls `t_k` earlier, *lengthening* `gap_k` and *shrinking* `gap_{k−1}`, giving **`Δp_open < 0`** (opposite sign from direct+echo!).

## Prior Inspection Disclosure

We already saw Iteration 51's post-hoc `r_gap_p` and `sd_dp` for `ECHO_4` and the full 28-tag `T-2513` / Iter 50 / Iter 51 summaries. We have **NOT** computed `ECHO_4` vs `OTHER_24` `T-2513` fixed-delay vs proportional errors, `Δp_open` / `Δd_open`, group-split `T-2513` phase scores, or group-split Iter 50/51 slopes. **Exploration status:** Exploratory diagnostic follow-up on previously studied `S101B`/`S243C` encounters (zero new encounters, zero listener claim).

## Inputs & Checksums (verified before scoring)

| Source ID | File | SHA-256 | Role |
| --- | --- | --- | --- |
| [S101B](../../SOURCES.md#s101b-buzz-tables) | `Data_Sheet_1.ZIP` (`IsojunnoMiller_2018_btab.csv`) | `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5` | Part 2 buzz bounds, `filtBool1` |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_2.zip` (14 `C_table_*.mat`) | `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` | `sfromtot`, `ppeak`, `sel90`, `clipped` |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_3.zip` (14 `C_table_*.mat`) | `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4` | `sfromtot`, `ppeak`, `sel90`, `clipped` |
| [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1 | `experiment_clean.RData` (primitive XDR `first_son` only) | `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9` | `G1` `pre-SON` boundary (no R objects loaded) |

Derived summaries only; zero raw rows or source locators redistributed. `SEED = 20261226`.

## Frozen Tag Groups

- **`ECHO_4`:** `{sw09_153a, sw16_136a, sw09_142a, sw09_160a}` (`4` tags, `4` dates).
- **`OTHER_24`:** remaining `24` `S243C` tags (`19` dates; drop-4 complement).
- **Threshold sensitivity:** `ALL_NEG_R` (tags with `r(d_gap, d_p) <= −0.20`) vs `POS_R` (tags with `r(d_gap, d_p) > 0.0`).

## Part 1 — `T-2513` Windows Split by `ECHO_4` vs `OTHER_24`

Exact `T-2513` windowing (`data_sheet_2.zip` + `data_sheet_3.zip`, stored row order, cuts `(0, 0.200] s`, `>= 73` marks & `>= 3.0 s`, trim `±0.500 s`, non-overlapping `34`-mark tiles, all unclipped/finite `ppeak` & `sel90`, gaps in `[0.012, 0.100] s`, days with `>= 10` runs & `>= 20` windows):

1. **Test 1A (`T-2513` scores & mark parity):** Compute `score_raw`, `score_resid_ppeak` (`[1, k, p_k, p_{k+1}]`), `score_resid_both` (`[1, k, p_k, p_{k+1}, s_k, s_{k+1}]`), `delta_both`, mark parity (`ppeak`, `sel90`, `dur_proxy`, threshold `±0.05 dB`), and pooled/tag `r_gap_p`, `r_gap_s`, `r_gap_d` on `ALL_28`, `ECHO_4`, `OTHER_24`, `ALL_NEG_R`, and `POS_R`. Weight identically to `T-2513` (window → run → tag → day), `999` run-wise sign flips (`SEED = 20261226`, `+1` tail), `2,000` day bootstraps, `LODO`, `LOYO`. (For `ECHO_4` with only 4 days, report per-tag numbers alongside the 4-day aggregate.)
2. **Test 1B (Fixed-delay vs proportional paired-period error):**
   - **Gap-selected (exact `T-2513` rule):** phase-matched windows (`sign_a * sign_b == 1`) with `max(p1, p2) / min(p1, p2) >= 1.15`; short parity selected in Half 1 (`short_parity = int(sign_a > 0)`), `d1 = median(h1[sp::2])`, `d2 = median(h2[1−sp::2])`, `p1, p2` = medians of consecutive non-overlapping 2-gap sums. Compute `err_fixed = |log(d2/d1)|`, `err_prop = |log(d2/d1) − log(p2/p1)|`, `diff_fp = err_prop − err_fixed` (positive = fixed-delay wins).
   - **Amplitude-selected (unrestricted by gap sign):** windows where both halves have `|d_p| > 0.25 dB` and `sign(d_p1) == sign(d_p2)`, selecting `sp` so `even`/`odd` matches the **louder** mark parity (`sp = 0` if `d_p1 > 0` else `1` in Half 1, matching original mark index `0` vs `1`; `sp2 = 1 − sp` in Half 2 slice since Half 2 starts at original odd index `17`), requiring `max(p1, p2) / min(p1, p2) >= 1.15`. Report `err_fixed`, `err_prop`, `diff_fp` by `ECHO_4` vs `OTHER_24` (and per tag).
3. **Test 1C (Opener-vs-closer peak & duration asymmetry):** For every half-window with `|d_gap| > 0.005`, let `sp = 0` if `d_gap < 0` (even gaps shorter) else `1` (odd gaps shorter). Compute `Δp_open = mean(p[opener]) − mean(p[closer])` and `Δd_open = mean(dur[opener]) − mean(dur[closer])` over the 8 shorter-gap pairs inside the 16-gap half (`p[sp::2][:8]` vs `p[sp+1::2][:8]`). Report pooled and equal-tag means for `ECHO_4`, `OTHER_24`, and per tag (`ECHO_4` opener check: `+` = loud direct click precedes short gap to quieter mark; `−` = trigger-early time-walk pulls loud click earlier, shortening the *preceding* gap).

## Part 2 — Impact of `ECHO_4` on Iteration 50 (`span_2`) & Iteration 51 (`dur_proxy`)

Exact plateau quintuple rules from Iterations 50–51 (`0.75 * p90` centered 5-ICI rate plateau, `[0.005, 0.15] s`, jump-clean `|Δlog10(ICI)| <= 0.25`, unclipped finite `ppeak` & `sel90` on `i−1, i, i+1`, `>= 30` rows, `cond(Xc.T @ Xc) < 1e8`, `ici` controls in `ms` for `span_2` OLS):
- **Iteration 50 slopes (`ms / 10 dB`):** `g_prev`, `g_next`, `g_sum`, `tw_est`, `ici_ac1`, plus `frac_real = g_sum / g_next`.
- **Iteration 51 slopes (`dB / decade` / `dB / dB`):** `a_prev`, `a_next`, `a_asym`, `a_ppeak`.
- Report `ALL_28`, `ECHO_4`, `OTHER_24`, and `ECHO_4 − OTHER_24` two-sided tag permutation test (`10,000` permutations, `SEED = 20261226`, `+1` correction).
- Guards: `G1` (`pre-SON` from `S2648R` primitive XDR) and `G2` (`filtBool1 == TRUE`) for `OTHER_24` vs `ECHO_4`.

## Frozen Verdicts

- **`VERDICT_ECHO4_MECHANISM`:**
  - `ECHO_CONFIRMED_IN_ECHO4`: in `ECHO_4`, tag-level `diff_fp_gap > 0` on `>= 3/4` tags AND `Δp_open > 0` on `4/4` tags.
  - `PROPORTIONAL_OPPOSITE_PHASE_IN_ECHO4`: in `ECHO_4`, tag-level `diff_fp_gap < 0` on `>= 3/4` tags AND `Δp_open > 0` on `4/4` tags.
  - `MIXED_ECHO4_MECHANISM`: otherwise.
- **`VERDICT_OTHER24_SURVIVAL`:**
  - `BOTH_SURVIVE_IN_OTHER24`: in `OTHER_24`, `T-2513` `score_raw > 0` (`p_flip_upper <= 0.01`, `ci95_lo > 0`) AND Iter 50 `tw_est > 0` + `g_sum > 0` (`p_tag <= 0.01`, `p_date <= 0.05`).
  - `TIMEWALK_SURVIVES_T2513_COLLAPSES`: in `OTHER_24`, Iter 50 `tw_est > 0` + `g_sum > 0` (`p_tag <= 0.01`, `p_date <= 0.05`) while `T-2513` `score_raw <= 0.010` OR `ci95_lo <= 0` OR `p_flip_upper > 0.05`.
  - `T2513_ATTENUATED_TIMEWALK_INTACT`: otherwise if Iter 50 `tw_est > 0` + `g_sum > 0` (`p_tag <= 0.01`).
  - `MIXED_OR_COLLAPSED`: otherwise.

## Verification

1. `test_score.py`: 4 synthetic unit tests (direct+fixed-delay echo gives `Δp_open > 0` and `diff_fp > 0`; proportional loud-then-quiet doublet gives `Δp_open > 0` and `diff_fp < 0`; pure trigger-early time-walk gives `Δp_open < 0`; `ECHO_4` vs `OTHER_24` permutation & `span_2` recovery).
2. `check.py`: completely independent verifier (zero imports from `score.py`; uses batched `np.linalg.qr` with `lstsq` fallback on ill-conditioned windows so it runs fast!) verifying `echo4_score_raw`, `other24_score_raw`, `other24_score_resid_both`, `echo4_dp_open`, `other24_dp_open`, `echo4_diff_fp_gap`, `other24_diff_fp_gap`, `other24_g_sum`, and `other24_tw_est` to `< 1e-9`.
