# Independent-Ocean Transfer Test of `T-2513` Short–Long Buzz Phase Continuity (`sw17_196a`, Azores)

**Date:** 2026-12-27 · **Owner:** `@sliday` with Gemini · **Branch:** `research/azores-t2513-phase-transfer`
**Stage:** Stage 3 (within-whale biosonar / rapid-click timing transfer test; zero listener claim; derived summaries only; no discovery or progress-bar change)
**Parent work:**
- [`T-2513`](../../theories/current/buzz-phase-continuity.md) ([plan](../buzz-phase-continuity/plan.md), Northern Norway `S243C`, `28` tags, `23` days, `51,474` windows, `primary = +0.03068324`, `lag = +0.03407786`, `UNRESOLVED`).
- [`research/norway-t2513-nonlinear-amp-control`](https://github.com/sliday/whales2human/tree/research/norway-t2513-nonlinear-amp-control) (`fac31110bf`): in `S243C`, `T-2513` vanished completely (`+0.00006, p = 0.478`) in the `48.4%` (`24,896`w) of windows with flat amplitude/energy parity (`<= 0.15 dB`), raising the question of whether `T-2513` reflects `S243C`-specific detector/level coupling or a general rapid-buzz cadence that also appears in an independent ocean and analyst team.

## Question & Competing Explanations

Does `T-2513`'s disjoint-half short–long alternation phase continuity transfer to the independent Azores sperm whale deployment **`sw17_196a`** (`S-AZORES-ECHO` / `S744A`, Tønnesen, Oliveira, Johnson & Madsen 2020, different ocean, tag, and analyst team)?

- **General rapid-buzz timing (or shared detector phenomenon):** `sw17_196a` `CLbz` yields positive disjoint-half phase agreement (`>= +0.030`, `p_flip_upper <= 0.01`, `lag_contrast > 0`, `min(LODO) > 0`).
- **`S243C`-specific pattern:** `sw17_196a` `CLbz` yields near-zero phase agreement (`<= 0.010` or `p_flip_upper > 0.05` or `ci95_lo <= 0`).
- **Seabed-echo clutter rival (within `sw17_196a`):** If near-bottom echoes create alternation, phase agreement should be much higher for **near-bottom** buzzes (`bottom_dist < median`) than **off-bottom** buzzes (`bottom_dist >= median`) and favor **fixed-delay** over proportional scaling (`diff_fp > 0`).

## Prior Inspection Disclosure

Before freezing this plan:
- **Blinded availability check only:** Verified `sw17_196a_buzz.mat` fields (`CLbz`, `CLbz60`, `dive_no`, `diurnal`, `depth`, `bottom_dist`, `duration`, `no_cl`) and window counts: `107/108` buzzes `>= 73` marks, **`1,608` eligible `T-2513` windows across `26` dives in `CLbz`** and **`2,658` in `CLbz60`**. Zero phase scores, lag contrasts, or delay errors were computed.
- **Limitation stated up front:** `sw17_196a` is **`N = 1` whale** (single deployment date, dive-clustered inference) and lacks click-level `ppeak`/`sel90` amplitude columns. Therefore a positive result tests transfer of *detected* timing alternation (cannot exclude amplitude-coupled trigger shifts without levels/waveforms), and cannot establish population-wide prevalence across Azores whales.

## Inputs & Checksums (verified before scoring)

| Source ID | File | SHA-256 | Role |
| --- | --- | --- | --- |
| [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [S744A](../../SOURCES.md#s744a-azores-click-trains) | `sw17_196a_buzz.mat` | `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2` | Primary `CLbz`, sensitivity `CLbz60`, dive/depth/bottom/diurnal metadata |

Credit: Pernille Tønnesen, Cláudia Oliveira, Mark Johnson & Peter Teglberg Madsen (2020), Dryad v1, CC0 1.0. Derived summaries only; zero raw rows redistributed. `SEED = 20261226`.

## Method (exact `T-2513` rules adapted to `N = 1` dive-clustered tag)

1. **Windows (`CLbz` primary, `CLbz60` sensitivity):** Keep stored row order of each buzz's click vector. Break runs at gaps outside `(0, 0.200] s`. Require `>= 73` marks spanning `>= 3.0 s`. Trim `[times[start] + 0.500, times[stop−1] − 0.500)` via `searchsorted`. Tile non-overlapping `34`-mark (`33`-gap) windows from `first` (`range(first, end−33, 34)`). Keep windows with all 33 gaps in `[0.012, 0.100] s`.
2. **Per-window phase & lag scores (exact `T-2513` formulas):**
   - `logs = log(gaps)`. Half 1: `0..15`, Half 2: `17..32` (separator gap `16` excluded so endpoints are disjoint).
   - Linearly detrend each half on `[1, 0..15]`. `diff = mean(even orig) − mean(odd orig)`, i.e. `(tile([1, −1], 8) @ resid) / 8 * [1, −1]`.
   - `sign = 0` if `|diff| <= 0.005`, else `±1`. Window phase score = `sign_h1 * sign_h2`.
   - Secondary lag contrast: average each half's residual products at lags 2–6 normalized by its variance (zero if `<= 1e-20`), combine with `(1, −4, 6, −4, 1) / 16`, average halves.
3. **Aggregation & inference:** Equal windows within run (buzz segment) → equal runs within dive → equal dives across all dives with `>= 1` window. Also report **pooled** window mean and **strict `>= 10`-window dives** sensitivity. `999` run-wise sign flips of Half 2 (`SEED = 20261226`, `+1` tail; both `p_flip_upper` and `p_flip_2s`), `2,000` dive bootstraps (`95%` percentile CI), and leave-one-dive-out (`LODO`) range.
4. **Challenges & context splits (`CLbz`):**
   - **`omission_clean`:** exact `T-2513` rule (drop window if any gap is `1.85–2.15×` median of its 4 neighbors with `max/min <= 1.20`).
   - **Fixed-delay vs proportional paired-period error:** phase-matched windows (`sign_h1 * sign_h2 == 1`) with `max(p1, p2) / min(p1, p2) >= 1.15`; compute `err_fixed = |log(d2/d1)|`, `err_prop = |log(d2/d1) − log(p2/p1)|`, `diff_fp = err_prop − err_fixed` (positive = fixed-delay echo wins; negative = proportional wins).
   - **Context median splits (on `CLbz` windows with finite metadata):** `bottom_dist` (`< median` near-bottom vs `>= median` off-bottom), `depth` (shallow vs deep), `diurnal` (unique values if `>= 2` values with `>= 5` dives each), and window median `ICI` (fast vs slow). Report two-sided window/run-clustered difference note and per-stratum dive-weighted scores.
   - **`G4` synthetic calibration:** exact `T-2513` 4 plants (`unchanged`, `delete`, `add`, `alternating` `exp(±0.12)`, `2,000` sequences each, `SEED = 20261226`); require `|mean| <= 0.10` on the 3 negatives and `>= 0.85` on the positive.

## Frozen Verdict (primary on `CLbz`, dive-weighted)

- `TRANSFERS_TO_AZORES`: `score >= +0.030` AND `ci95_lo > 0` AND `p_flip_upper <= 0.01` AND `lag_contrast > 0` AND `min(LODO) > 0`.
- `WEAK_OR_MARGINAL_TRANSFER`: `score > 0` AND `p_flip_upper <= 0.05` (and not meeting `TRANSFERS_TO_AZORES`).
- `NOT_REPLICATED_IN_AZORES`: `score <= 0.010` OR `p_flip_upper > 0.05` OR `ci95_lo <= 0` (also flag `BELOW_S243C_EFFECT` if `ci95_hi < +0.030`).
- `INCONCLUSIVE_MIXED`: otherwise.

## Verification

1. `test_score.py`: 4 synthetic unit tests (alternating plant `>= 0.90`, unchanged/delete/add null `|mean| <= 0.10`, omission filter, fixed-delay vs proportional paired-period error).
2. `check.py`: completely independent verifier (zero imports from `score.py`, `np.linalg.lstsq`, scalar aggregation) matching `clbz_nwin`, `clbz_ndives`, `clbz_score`, `clbz_lag`, `clbz_omit_score`, `clbz_diff_fp`, `clbz60_nwin`, and `clbz60_score` to `< 1e-9`.
