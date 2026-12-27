# Why Did `T-2513` Even-Lag Contrast Hit `p = 0.001` in Azores While Binary Phase Sign Collapsed at Flat Amplitude in Norway?

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/norway-azores-t2513-lag-decomposition`
**Stage:** Stage 3 (within-whale biosonar / rapid-click timing decomposition; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Parent work:**
- [`T-2513`](../../theories/current/buzz-phase-continuity.md) (`S243C`, `28` tags, `23` days, `51,474` windows, `primary = +0.03068324`, `lag_contrast = +0.03407786`).
- [`research/norway-t2513-nonlinear-amp-control`](https://github.com/sliday/whales2human/tree/research/norway-t2513-nonlinear-amp-control) (`fac31110bf`): in `S243C` `FLAT_AMP_015` (`max(d_p, d_s) <= 0.15 dB`, `24,896`w / `48.4%`), `T-2513` binary sign collapsed to `+0.00006` (`p = 0.478`).
- [`research/azores-t2513-phase-transfer`](https://github.com/sliday/whales2human/tree/research/azores-t2513-phase-transfer) (`1a6704c959`): in Azores `sw17_196a` (`N = 1`, `26` dives, lacking click-level amplitudes), `CLbz` binary sign failed the frozen gate (`+0.032854`, `p_flip_upper = 0.152`, `79%` dead-zone ties), yet **continuous even-lag contrast reached `+0.049345` (`[+0.031851, +0.070991]`, `p = 0.001`, `22/26` dives `+`)** and `CLbz60` reached `+0.054685` (`p = 0.001`, `23/26` dives `+`).

## Question & Three Competing Explanations

Does `T-2513`'s **continuous even-lag contrast** (`(1, -4, 6, -4, 1)/16` over lags `2..6`) survive inside `S243C` `FLAT_AMP_015` (and under 5-fold run-CV `6×6` binned amplitude/energy control), and do `S243C` and Azores `sw17_196a` share a true period-2 autocorrelation profile (`r_2 > 0, r_3 < 0, r_4 > 0, r_5 < 0, r_6 > 0`)?

- **H1 — Pure amplitude/detector coupling:** `lag_contrast`, `cross_half_prod`, and `cross_half_sign_nodz` ALL collapse to `~0` in `S243C` `FLAT_AMP_015` and rise steeply across `> 0.15 dB`. (Implies Azores' `+0.0493` lag contrast likely reflects unmeasured amplitude-coupled detector shifts.)
- **H2 — Amplitude-independent period-2 alternation masked by the `±0.005` dead-zone:** In `S243C` `FLAT_AMP_015`, `primary` stays near `+0.00006` while **`lag_contrast` survives strongly (`>= +0.020`, `p <= 0.01`, `min(LOYO) > 0`)** — matching Azores `sw17_196a`. Sub-check `cross_half_prod` / `cross_half_sign_nodz` distinguishes continuous cross-half phase continuity from within-half-only alternation (`local_reset`).
- **H3 — Non-period-2 lag artifact:** `lag_contrast > 0` is dominated by `r_4 > 0` (period-4) or fails the alternating sign pattern `(+, -, +, -, +)` across lags `2..6` relative to the `G4` `unchanged` baseline.

## Prior Inspection Disclosure

All three archives are reused (exploratory diagnostic follow-up; zero new encounters):
- `S243C` binary sign scores across `ALL_28` / `OTHER_24` / `FLAT_AMP_015` were already seen in `T-2513` and `research/norway-t2513-nonlinear-amp-control`.
- `sw17_196a` `CLbz` and `CLbz60` binary sign and `lag_contrast` totals were already seen in `research/azores-t2513-phase-transfer`.
- **Unseen before freezing this plan:** `S243C` `lag_contrast` in `FLAT_AMP_015`, in the `4` amplitude-difference bins, and under 5-fold run-CV `6×6` binned amplitude control; `cross_half_prod` and `cross_half_sign_nodz` (zero dead-zone) in both datasets; and individual `r_1..r_6` autocorrelation profiles in both `S243C` and `sw17_196a`.

## Inputs & Checksums (verified before scoring)

| Source ID | File | SHA-256 | Role |
| --- | --- | --- | --- |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_2.zip` | `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476` | Northern Norway tags (`ppeak`, `sel90`, `clipped`, `sfromtot`) |
| [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) | `data_sheet_3.zip` | `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4` | Northern Norway tags (`ppeak`, `sel90`, `clipped`, `sfromtot`) |
| [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [S744A](../../SOURCES.md#s744a-azores-click-trains) | `sw17_196a_buzz.mat` | `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2` | Azores `CLbz` & `CLbz60` click times, `dive_no`, `bottom_dist` |

Credits: Isojunno & Miller (2018), *Front. Ecol. Evol.* (`S243C`); Tønnesen, Oliveira, Johnson & Madsen (2020), *Biol. Lett.* / Dryad v1 CC0 1.0 (`S-AZORES-ECHO` / `S744A`). Derived summaries only; zero raw rows redistributed. `SEED = 20261224`.

## Method (frozen before scoring)

1. **Exact `T-2513` windowing & tag groups:**
   - `S243C`: break runs at gaps outside `(0, 0.200] s`; `>= 73` marks, `>= 3.0 s`; trim `0.500 s` edges via `searchsorted`; tile non-overlapping `34`-mark (`33`-gap) windows; require `clipped == 0` & finite `ppeak`/`sel90` on all `34` marks; require all `33` gaps in `[0.012, 0.100] s`. Tag groups: `ALL_28`, `ECHO_4 = {sw09_142a, sw09_153a, sw09_160a, sw16_136a}`, `OTHER_24 = ALL_28 \ ECHO_4`.
   - `sw17_196a`: identical windowing on `CLbz` and `CLbz60` (no amplitude columns). `bottom_dist` median split (finite values only, raw units).
2. **Metrics per window (two disjoint 16-gap halves `0..15` and `17..32`, linear detrend `[1, 0..15]`):**
   - `primary`: exact `T-2513` `sign_h1 * sign_h2` with dead-zone `0.005`.
   - `cross_half_sign_nodz`: `sign(d1) * sign(d2)` (zero dead-zone; `0` if exact zero).
   - `cross_half_prod`: `(d1 * d2) / sqrt(v1 * v2)` (zero if `v1 <= 1e-20` or `v2 <= 1e-20`), where `d1 = (PARITY @ r1)/8`, `d2 = -(PARITY @ r2)/8`, `v_j = mean(r_j**2)`.
   - `r_1..r_6`: variance-normalized residual autocorrelation at lags `1..6`, averaged across the two halves (zero if `v_j <= 1e-20`).
   - `lag_contrast`: exact `T-2513` `(r_2 - 4*r_3 + 6*r_4 - 4*r_5 + r_6) / 16` averaged across halves.
3. **Amplitude-difference strata (`S243C`):** Using exact `T-2513` `d_p = |mean(ppeak[::2]) - mean(ppeak[1::2])|`, `d_s = |mean(sel90[::2]) - mean(sel90[1::2])|`, and `m_amp = max(d_p, d_s)`:
   - `FLAT_AMP_015`: `m_amp <= 0.15 dB`
   - `AMP_015_025`: `0.15 < m_amp <= 0.25 dB`
   - `AMP_025_050`: `0.25 < m_amp <= 0.50 dB`
   - `AMP_GT_050`: `m_amp > 0.50 dB`
   Also report a **post-window `d_p`/`d_s`-matched subset** check if needed (not part of the frozen verdict).
4. **5-fold run-CV `6×6` binned additive-ms amplitude control (`S243C`):**
   - Group runs `(tag, start)` in sorted order into `5` folds by `run_index % 5`.
   - For each 16-gap half (`0..15`, `17..32`), define `p_lead_c = p_lead - mean(p_lead)`, `s_lead_c = s_lead - mean(s_lead)`, `p_trail_c = p_trail - mean(p_trail)`, `s_trail_c = s_trail - mean(s_trail)`, and target `g_resid_ms = 1000.0 * (g - X @ beta_g)`.
   - Fit `6`-bin even quantile edges `[1/6, 2/6, 3/6, 4/6, 5/6]` separately for `p_lead_c`, `s_lead_c`, `p_trail_c`, `s_trail_c` on training folds only; form `72` binary indicators (`36` lead + `36` trail `p × s` cells); solve ridge OLS (`lambda = 1e-6 * I` on `XtX`).
   - On held-out fold halves, compute `g_adj = np.maximum(g - 0.001 * pred_ms, 1e-4)` and apply the exact `T-2513` metric functions. Report for `ALL_28` and `OTHER_24`.
5. **Aggregation & uncertainty:**
   - `S243C`: exact `T-2513` hierarchy (windows → runs → tags → equal days; keep days with `>= 10` runs and `>= 20` windows inside each subset; report raw counts even for small subsets). `10,000` field-year bootstraps (`95%` percentile CI), `LOYO`, `LODO`, and `999` run-wise random sign flips around `0` (`p_sym_upper`, `p_sym_2s`, `+1/1000` tail). Note: for `lag_contrast` and `r_k`, this is a one-sample symmetry test vs `0` (calibrated against `G4` `unchanged`/`delete`/`add` null means); for `primary`/`cross_half_*`, flipping Half 2 sign is equivalent to flipping the run's score.
   - `sw17_196a`: windows → runs → dives, `2,000` dive bootstraps (`95%` CI), `LODO`, `999` run-wise sign flips.
6. **Extended `G4` synthetic calibration (`2,000` valid sequences each, `SEED = 20261224`):**
   - `unchanged` (jitter `±1 ms`), `delete`, `add`, `alternating` (`exp(±0.12)`), `local_reset` (`exp(±0.12)` with random phase flip at separator gap `16`), and `period4` (`exp(0.12 * cos(pi * i / 2 + phi))`).
   - Gates: `unchanged`/`delete`/`add` have `|primary| <= 0.10` and `|lag_contrast| <= 0.025`; `alternating` has `primary >= 0.85` and `lag_contrast >= 0.80`; `local_reset` has `|primary| <= 0.10` and `lag_contrast >= 0.80`; `period4` has `r_4 > 0` and `r_2 < 0`.

## Frozen Verdicts

- **Axis A (`S243C` `FLAT_AMP_015`, `ALL_28`, `lag_contrast`):**
  - `LAG_SURVIVES_FLAT_AMP`: `lag_contrast >= +0.020` AND `ci95_lo > 0` AND `p_sym_upper <= 0.01` AND `min(LOYO) > 0`.
  - `LAG_COLLAPSES_IN_FLAT_AMP`: `lag_contrast <= +0.008` OR `p_sym_upper > 0.05` OR `ci95_lo <= 0`.
  - `LAG_PARTIAL_OR_MARGINAL`: otherwise.
- **Axis B (Null-adjusted lag shape `r_k - r_k_unchanged` for `k = 2..6`, comparing `S243C` `FLAT_AMP_015` [or `ALL_28` if `FLAT_AMP_015` collapses] and `sw17_196a` `CLbz`):**
  - `SHARED_PERIOD2_SHAPE`: strictly alternating signs `(+, -, +, -, +)` on `r_2..r_6` (null-adjusted) in both datasets.
  - `PERIOD4_OR_NON_PERIOD2`: `r_4 > 2 * r_2` (when `r_4 > 0`) OR alternating sign pattern fails in either dataset.
  - `MIXED_SHAPE`: otherwise.

## Verification

1. `test_score.py`: 4 synthetic unit tests (pure period-2 `alternating`, `local_reset` with `lag_contrast > 0` & `primary ~ 0`, `period4` with `r_4 > 0 & r_2 < 0`, and exact `6×6` CV residualization recovering null on planted amplitude-driven step while preserving flat-amplitude period-2).
2. `check.py`: independent verifier (zero imports from `score.py`, `np.linalg.lstsq`, scalar loops) matching `s243c_all_primary`, `s243c_all_lag`, `s243c_flat_nwin`, `s243c_flat_primary`, `s243c_flat_lag`, `s243c_flat_cross_prod`, `s243c_cv_other24_lag`, `az_clbz_lag`, and `az_clbz_cross_prod` to `< 1e-9`.

## Pre-Scoring Note (2026-12-27, before scoring real data)

Because `d1 = (PARITY @ r1) / 8 = 2 * mean(PARITY * r1)` has amplitude `2 * sqrt(v1)`, dividing `(d1 * d2)` by `sqrt(v1 * v2)` scaled `cross_half_prod` to `[-4, +4]` (`+3.83` on the pure alternating plant and `SE = 4 / sqrt(1200) = 0.115` on `local_reset`). Normalizing by `4.0` fixes `cross_half_prod = (d1 * d2) / (4.0 * sqrt(v1 * v2)) = cos(r1, PARITY) * cos(r2, -PARITY)` cleanly in `[-1, +1]`. No real-data scores were computed before this note.
