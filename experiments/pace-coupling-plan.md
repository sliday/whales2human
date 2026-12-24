# Does one sperm whale's 10-second pace change predict another's on a 4-buoy array?

@meowfield · 2026-12-21 · pre-registered plan · [T02](../theories/current/shared-rhythm.md)

## Scientific question and rival explanations

In foraging sperm whales, the echolocation inter-click interval (ICI) scales with acoustic inspection range and prey proximity ($\text{ICI} \approx 2R/c + \text{lag}$) and is invariant to whale head rotation or sonar beam direction, unlike received click amplitude or apparent short dropouts. Previous [S09 WhaleSonic](../SOURCES.md#s09-whalesonic) timing tests (`#29`, `#87`, `#301`, `#411`, `#608`, `#736`) tested sub-second nudges on the very next click over 2–3 minute slices, where inter-whale sound travel time (0.3–2.5 s) often exceeds one click interval. Previous Norway DTAG buzz tests (`#95`, `#179`, `#368`, `#547`) used 1-minute summaries across 2–4 paired dates, obscuring multi-second interactions.

This test asks whether a **10-second shift** in one independently 4-buoy-localized sperm whale's clicking pace predicts how a second independently localized sperm whale adjusts its clicking pace over a **causally reachable 10-second horizon** starting 4 seconds later.

- **Acoustic distinction (cue):** Neighbor whale A's recent change in log median ICI over two consecutive 10 s windows prior to decision time $t_0$:
  $$\Delta_A(t_0) = m_A([t_0 - 10,\; t_0)) - m_A([t_0 - 20,\; t_0 - 10)), \quad \tilde{\Delta}_A = \text{clip}(\Delta_A, -0.5, +0.5)$$
  where $m_k([t_a, t_b)) = \log(\text{median}\{\Delta t_i\})$ over valid track intervals in $[0.25, 2.00]\text{ s}$ with end click in $[t_a, t_b)$ and start click $\ge t_a - 2.0\text{ s}$ (requiring at least 3 intervals).
- **Prediction time:** $t_0 + 0.6\text{ s}$ (allowing up to 0.6 s propagation across the buoy array for clicks arriving at the reference buoy before $t_0$).
- **Caller (A) and recipient (B):** Two distinct 4-buoy-localized sperm whale click tracks separated by $\ge 35.0\text{ ms}$ in Euclidean 3-component TDOA space at $t_0$, each with $\ge 8$ past clicks, causal past 3D TDOA closure residual $\le 2.5\text{ ms}$, causal past median ICI in $[0.30, 1.80]\text{ s}$, and zero multi-buoy shared clicks ($\ge 2$ buoys within $\pm 3\text{ ms}$) in $[t_0 - 20, t_0)$.
- **Behavior and horizon:** Recipient B's log median ICI change over $[t_0 + 4,\; t_0 + 14)$ relative to $[t_0 - 10,\; t_0)$:
  $$y_B(t_0) = m_B([t_0 + 4,\; t_0 + 14)) - m_B([t_0 - 10,\; t_0))$$
  The 4.0 s guard gap separates A's cue window from B's outcome window so that A's clicks have physically reached B before B's outcome window begins whenever the triangle-inequality arrival lag $\Delta_{\text{causal}}(A \to B) = (d_{AB} + d_{Br} - d_{Ar})/c \le 4.0\text{ s}$.
- **Expected direction (primary hypothesis):** **Positive coupling (local enhancement / pace following, $\beta_A > 0$)** — when whale A accelerates ($\Delta_A < 0$, entering a prey patch) or slows ($\Delta_A > 0$), whale B shifts in the same direction beyond B's own prior pace and trend.
- **Strongest competing explanations:**
  1. **Recipient's own dynamics** (persistence, mean reversion, dive-phase trend): controlled by the B-history baseline using $(b_2, b_2 - b_1)$.
  2. **Shared slow environment / prey field** (both whales responding independently to the same herring aggregation or dive phase): tested by a **reverse-time future-A placebo** using A's change in $[t_0 + 14, t_0 + 34)$ (strictly after B's outcome window ends) and by **within-date circular time-shift permutations**.
  3. **Acoustic leakage or false tracking** (reverberation, echoes, orca click bursts, or coincidental buoy matches): controlled by a sperm-whale spectral screen (`1.5–12 kHz` vs `15–35 kHz >= +6 dB`), strictly causal single-pass 4-buoy tracking, 3D closure $\le 2.5\text{ ms}$, $\ge 35\text{ ms}$ TDOA separation, exclusive peak assignment, and a **shifted-buoy decoy control** (`Rec-C` +3 s, `Rec-D` +7 s) across every recording.

## Data split before viewing held-out audio

Source: [WhaleSonic S09](../SOURCES.md#s09-whalesonic) (Rychen et al., ETH Zurich 2026, CC BY 4.0, DOI `10.3929/ethz-b-000722140`), calibrated 100 kHz `Tetra-Top` channels and 1 Hz local Cartesian `(x, y, z)` tracks on all four buoys (`Rec-A`, `Rec-B`, `Rec-C`, `Rec-D`), nominal sound speed $c = 1469.1\text{ m/s}$ from `bottom_hydrophones.yaml`.

### Development excerpt (inspected during method calibration; excluded from confirmation scores)

- `2023-12-15`: `2023-12-15--21-24-43--00-50-34.hdf5`, elapsed `300..660 s` (6 min, `21:29:43–21:35:43 UTC`).
  - Used only to calibrate the spectral screen, 4-buoy zero-mean `log(1+SNR)` cross-correlation thresholds, strictly causal online track assignment, decoy-shift false-track guard, and non-overlapping window grid.
  - Pre-freeze development check (not used for confirmation): `ref=B`, 1,912 sperm-whale-screened peaks, 7 verified tracks (`>=20` clicks, 3D closure `<=2.5 ms`) on real audio vs **0** verified tracks and **0** scored windows on decoy-shifted buoys (`+3 s` C, `+7 s` D); **17** scored unique recipient windows (11 abstained for missing outcome, 0 shared-click exclusions) across 5 ordered pairs, TDOA separation 118.3–301.7 ms, 14/17 with $\hat{\Delta}_{\text{causal}} \le 4.0\text{ s}$; persistence MSE `0.035563`, fixed `+0.10` MSE `0.037290` (`-0.001728`), fixed `-0.10` MSE `0.034553` (`+0.001009`).

### Reserved held-out confirmation excerpts (12 independent dates; ZERO audio bytes read before this commit)

Selected strictly from `Recordings/recording_overview.xlsx` metadata: all four buoys deployed, sperm whales reported present/dominant, zero speaker emissions inside the selected 480 s (8 min) window, and disjoint from all earlier S09 windows in `#29`, `#68`, `#70`, `#85`, `#87`, `#608`, `#736`, and `F01`. Several recording *dates* were sampled at other times in those earlier single-click studies; no date will be replaced or added after inspection, and any missing buoy/channel or empty date is retained and reported honestly.

| # | Date | S09 HDF5 filename | Elapsed (s) | Duration (s) | Official archive SHA-256 (prefix) |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | 2023-12-07 | `2023-12-07--08-22-00--01-15-10.hdf5` | 2760–3240 | 480 | `667c83d512c1d13a` |
| 2 | 2023-12-11 | `2023-12-11--22-17-30--02-03-33.hdf5` | 5400–5880 | 480 | `ce55601a69940474` |
| 3 | 2023-12-18 | `2023-12-18--23-53-51--00-15-28.hdf5` | 180–660 | 480 | `34ce9e57700f5c3a` |
| 4 | 2023-12-19 | `2023-12-19--21-55-13--01-42-19.hdf5` | 2400–2880 | 480 | `7b5d85bd830bd8f3` |
| 5 | 2023-12-24 | `2023-12-24--23-05-40--01-02-52.hdf5` | 2400–2880 | 480 | `961e0fc0b51db784` |
| 6 | 2023-12-28 | `2023-12-28--17-08-10--01-16-10.hdf5` | 2100–2580 | 480 | `6502d9f48d2beeaf` |
| 7 | 2023-12-29 | `2023-12-29--17-12-53--01-55-12.hdf5` | 1200–1680 | 480 | `98d05915c2fcf7a8` |
| 8 | 2024-01-01 | `2024-01-01--17-01-42--00-25-39.hdf5` | 240–720 | 480 | `8199b25415762b04` |
| 9 | 2024-01-02 | `2024-01-02--18-17-17--01-06-01.hdf5` | 1200–1680 | 480 | `4b3cdc976c4c9f83` |
| 10 | 2024-01-04 | `2024-01-04--20-55-35--00-56-36.hdf5` | 1200–1680 | 480 | `9a33db74b2b6455d` |
| 11 | 2024-01-11 | `2024-01-11--08-00-48--04-35-27.hdf5` | 3600–4080 | 480 | `862dba21b0255a67` |
| 12 | 2024-01-12 | `2024-01-12--09-40-29--01-18-54.hdf5` | 3900–4380 | 480 | `a454c91ec2011d9c` |

## Frozen tracking, eligibility, and abstention rules

All rules are frozen in `experiments/pace_coupling.py` at this commit:

1. **Filtering and envelopes:** 4th-order Butterworth causal bandpass `1.5–12 kHz` (sperm whale band) and `15–35 kHz` (orca veto band), binned into non-overlapping 0.5 ms (50-sample) RMS envelopes ($f_e = 2000\text{ Hz}$).
2. **Causal reference buoy and noise normalization:** Reference buoy `ref` is the buoy with the smallest median `1.5–12 kHz` envelope over the first 20 s (`[0, 20)` s, strictly before the first decision time $t_0 = 20\text{ s}$). Each buoy's SNR uses the *previous complete second's* median envelope (`bg_prev`), and correlations use `log(1 + SNR)`.
3. **Peak detection and spectral screen:** Local peaks on `ref` with `SNR >= 3.0`, minimum separation `25 ms`, away from excerpt edges by `max_lim + 40` bins, and `10*log10(E_sw / E_vh) >= +6.0 dB` over `±5 ms`.
4. **Strictly causal single-pass 4-buoy tracking:**
   - Physical pair delay bounds `lim(b1, b2) = ceil((max ||pos_b1 - pos_b2|| + 15 m) / 1450 m/s * f_e)`.
   - Zero-mean Pearson correlation over `±6 ms` (`h = 12` bins).
   - First check active tracks ($\ge 3$ clicks, last seen within `0.04..45 s`) within `±5 ms` of that track's causal trailing-7 median TDOA on each of the 3 other buoys: require `min(r) >= 0.55`, at least 2 of 3 other buoys with `r >= 0.68` and `SNR >= 2.0`, and pairwise triangle bounds satisfied. Assign exclusively if unique or if best mean `r` beats second-best by `>= 0.08`; otherwise abstain on that ambiguous click.
   - If no active track matched, run global 4-buoy search within `lim(ref, b)`: require triangle bounds, `min(r) >= 0.58`, at least 2 of 3 other buoys with `r >= 0.68` and `SNR >= 2.2`. Attach to the closest recent track within `7.0 + 0.2 * dt` ms, else start a new track.
5. **Non-overlapping decision grid and recipient uniqueness:**
   - Evaluate $t_0 \in \{20, 30, 40, \dots, T - 14\}\text{ s}$ (step 10 s; consecutive outcome windows $[t_0 + 4, t_0 + 14)$ are disjoint).
   - For each track B, require strictly from clicks before $t_0$: $\ge 8$ past clicks, valid $b_1, b_2$ ($\ge 3$ intervals in `[0.25, 2.0] s` each), causal past median ICI in `[0.30, 1.80] s`, and causal 3D TDOA closure residual $\le 2.5\text{ ms}$ on trailing-7 median TDOA.
   - Among all other tracks A passing the identical past-only criteria with $\|\boldsymbol{\tau}_A(t_0^-) - \boldsymbol{\tau}_B(t_0^-)\|_2 \ge 35.0\text{ ms}$ and zero multi-buoy shared clicks ($\ge 2$ buoys within $\pm 3\text{ ms}$) in $[t_0 - 20, t_0)$, select **at most one** neighbor A deterministically by highest median `ref` SNR in $[t_0 - 20, t_0)$ (tie-break: click count in $[t_0 - 20, t_0)$, then lowest track index).
   - **Abstention:** If B lacks $\ge 3$ valid intervals in $[t_0 + 4, t_0 + 14)$, record an abstention for missing follow-up; never impute silence.

## Models, score, controls, and decision rule

- **Unit of comparison:** Recording date (each eligible reserved date weighted equally).
- **Primary models (leave-one-date-out cross-validation across eligible reserved dates):**
  - $M_0$ (B-history baseline): equal-date-weighted ridge regression ($\lambda = 5.0$, unpenalized intercept, training-only standardization) predicting $y_B = b_3 - b_2$ from $(b_2,\; b_2 - b_1)$.
  - $M_1$ (Cue model): identical ridge regression adding $\tilde{\Delta}_A = \text{clip}(a_2 - a_1, -0.5, +0.5)$.
- **Secondary fixed-weight & zero-parameter comparisons:**
  - Zero-parameter persistence ($\hat{y} = 0$).
  - Fixed positive nudge $\hat{y}_{+0.10} = \hat{y}_0 + 0.10\,\tilde{\Delta}_A$ and opposite-sign nudge $\hat{y}_{-0.10} = \hat{y}_0 - 0.10\,\tilde{\Delta}_A$ (and same on top of persistence).
- **Primary score:** Equal-date MSE saving $S = \frac{1}{|D_{\text{elig}}|} \sum_{d \in D_{\text{elig}}} (\text{MSE}_d(M_0) - \text{MSE}_d(M_1))$. Also report MAE saving, relative MSE reduction, per-date table, and 2,000-draw date-bootstrap 95% CI (seed `20261222`).
- **Falsification controls:**
  1. **Within-date circular time-shift permutation** (999 random shifts of $\tilde{\Delta}_A$ within each date, seed `20261221`, refitting LODO $M_1$ on each draw; add-one upper tail $p_{\text{shift}}$).
  2. **Reverse-time / Future-A placebo** on the matched subset where A also has valid windows $[t_0+14, t_0+24)$ and $[t_0+24, t_0+34)$: compare LODO $M_1(\tilde{\Delta}_A)$ against $M_1^{\text{fut}}(\tilde{\Delta}_A^{\text{fut}})$.
  3. **Strict causal travel-time subset** ($\hat{\Delta}_{\text{causal}}(A \to B) \le 4.0\text{ s}$ and $\le 3.0\text{ s}$).
  4. **Leave-one-date-out deletion** and **largest-pair-per-date deletion**.
  5. **Shifted-buoy decoy control** (`Rec-C` rolled `+3 s`, `Rec-D` rolled `+7 s`) on every recording.
- **Decision rule (frozen):**
  - **Inconclusive (underpowered):** Fewer than 6 eligible reserved dates, fewer than 100 scored recipient windows total, or fewer than 4 dates with $\ge 10$ scored windows.
  - **Pass (positive candidate):** Adequate power AND $S \ge 0.0005$ AND positive $\hat{\beta}_A$ on a majority of LODO folds AND $S > 0$ after dropping any single date AND wins on $\ge 70\%$ of eligible dates AND $p_{\text{shift}} \le 0.05$ AND beats the future-A placebo on the matched subset ($S_{\text{past}} > S_{\text{future}}$ and $S_{\text{past}} > 0$) AND remains positive on the strict causal subset ($\hat{\Delta}_{\text{causal}} \le 4.0\text{ s}$).
  - **Fail (retire hypothesis):** Adequate power AND ($S \le 0$, OR $p_{\text{shift}} > 0.10$ with bootstrap upper 95% relative MSE reduction $< 2\%$, OR future-A placebo ties or beats past-A).
  - **Inconclusive (mixed):** Adequate power with small positive $S > 0$ that fails sensitivity/permutation checks without meeting the retirement bound.

## Verification target

After streaming the 12 reserved excerpts outside the repository checkout (`$D/S09`), pin every extracted `.npy` SHA-256 in `experiments/pace-coupling.sha256`, run `experiments/pace_coupling.py` once on the 12 reserved excerpts, and verify every track count, window count, MSE, permutation tail, and placebo score with an independent second implementation (`experiments/pace_coupling_check.py`) that shares no code with `pace_coupling.py`.

---

## Cycle 1 result (commit `d38a67c9`) and diagnosed bottlenecks

Running the exact frozen Cycle-1 code across all 12 reserved dates (480 s each, 96 minutes of 4-buoy 100 kHz audio) matched the independent implementation (`experiments/pace_coupling_check.py`) to 0 key mismatches, `0.0` difference in `y` and `da`, and 15 decimal places on all LODO metrics:

- **Decoy control (`+3 s` C, `+7 s` D):** **0** verified tracks and **0** scored windows across all 12 reserved dates (and 0 on development `2023-12-15`; **0/13** total).
- **Power & verdict under Cycle-1 rules:** **Inconclusive (underpowered).** Only **5** of 12 reserved dates scored windows (`2023-12-18`: 11, `2023-12-24`: 4, `2024-01-01`: 8, `2024-01-02`: 2, `2024-01-12`: 1), totaling **26** unique recipient windows (18 abstained for missing outcome, 0 shared-click exclusions) and only **1** date with $\ge 10$ windows — below the frozen 6-date / 100-window / 4-date-$\ge 10$ floor.
- **Cycle-1 scores (5 dates, 26 windows):** Equal-date LODO ridge MSE rose from `0.211011` ($M_0$) to `0.235223` ($M_1$), saving **`-0.024212`** (`-11.5%`, 95% date-bootstrap CI `[-0.0468, -0.0016]`, wins `2/5`, circular-shift $p = 0.904$). Zero-parameter persistence (`0.135187`) beat both ridge models by 36%, fixed `+0.10` lost (`0.137157`), and the reverse-time future-A placebo (`+0.042583`, 7 windows) beat past-A (`-0.000328`).
- **Diagnosed engineering bottlenecks:**
  1. **Wide-baseline global-`argmax` fragmentation:** On 500–1,131 m arrays (`2023-12-07`, `12-29`, `2024-01-04`, `01-11`), requiring each buoy's single global `argmax` over ±550 ms collapsed `1,677–4,298` sperm-whale clicks into `262–1,448` tiny tracklets and only `0–1` verified tracks (`0` scored windows on 7 dates).
  2. **1-window equal-date weight blowup:** Giving a 1-window date (`2024-01-12`) 20% of training weight inflated LODO ridge MSE by 56% over persistence (`0.2110` vs `0.1352`).
  3. **Far-field 3D range ill-conditioning:** On compact 100–200 m arrays (`2023-12-18`, `2024-01-12`), TRF and L-BFGS-B 3D fits agreed to `0.00 ms` TDOA residual yet diverged by up to `46.5 s` in estimated range-based $\hat{\Delta}_{\text{causal}}$.

---

## Cycle 2 pre-registered revision (frozen before scoring 9 unscored dates)

To resolve Cycle 1's power bottleneck without tuning on unscored outcomes, Cycle 2 modifies only the wide-baseline tracker seeding and small-date weighting, calibrated exclusively on already-spent `2024-01-01` (535–978 m wide baseline):

- **Tracker upgrade (`experiments/pace_coupling_v2.py` + independent `experiments/pace_coupling_v2_check.py`):**
  - Replace single global `argmax` seeding with **Top-K (`k <= 5`, min separation 15 ms, `r >= 0.58`, `SNR >= 2.0`)** per buoy, selecting the best 4-buoy tuple passing all pairwise triangle bounds, `>= 2` buoys with `r >= 0.68` and `SNR >= 2.2`, AND exact **4-buoy 3D closure residual `<= 2.0 ms`**.
  - Active-track continuation radius `±6 ms`, `min(r) >= 0.45`, `>= 2` buoys `r >= 0.65` and `SNR >= 2.0`, exclusive margin `>= 0.06`, attachment `8.0 + 0.25 * dt` ms.
  - Calibration check on already-spent `2024-01-01` (excluded from Cycle-2 primary test): recovered **10** verified tracks and **44** scored windows (up from 5 tracks / 8 windows in Cycle 1), while keeping **0** verified tracks and **0** scored windows on decoy-shifted buoys (`+3 s` C, `+7 s` D).
- **Model stabilization:** Keep the exact same target $y_B = b_3 - b_2$, 10 s windows, 4 s causal guard, and predictor set $(b_2, b_2 - b_1, \tilde{\Delta}_A)$, but cap per-date weight at $w_d = \min(n_d, 10)$ (so dates with $\ge 10$ windows carry equal weight while 1–2 window dates cannot distort ridge fits) and set $\lambda = 20.0$. Report persistence, fixed `+0.10`/`-0.10` rules, pooled MSE, and equal-date MSE on dates with $n_d \ge 5$ alongside the primary capped-weight LODO ridge score.
- **Cycle-2 primary test set — 9 previously unscored dates (ZERO outcomes observed in Cycle 1):**
  - Seven dates that produced `0` scored windows in Cycle 1 (`2023-12-07`, `12-11`, `12-19`, `12-28`, `12-29`, `2024-01-04`, `01-11`, exact same 480 s excerpts) PLUS two completely untouched 4-buoy dates from `recording_overview.xlsx`:
    - `2023-11-30`: `2023-11-30--04-00-37--00-40-15.hdf5`, elapsed `1200–1680 s` (480 s, official SHA-256 prefix `3f985869e9f75ded`; after engine noise ends at `04h20` and before speaker emission at `04h35`).
    - `2024-01-08`: `2024-01-08--16-57-00--00-51-16.hdf5`, elapsed `300–780 s` (480 s, official SHA-256 prefix `5777f32030273a95`; medium-density sperm whales, disjoint from `0–180 s` in `#87`).
  - None of the 5 Cycle-1 scored dates (`Dec 18, Dec 24, Jan 1, Jan 2, Jan 12`) or dev date (`Dec 15`) enters the Cycle-2 primary score.
- **Frozen Cycle-2 decision rule:**
  - **Inconclusive (underpowered):** Fewer than 5 eligible dates, fewer than 100 total scored windows, or fewer than 4 dates with $\ge 10$ scored windows.
  - **Pass:** Adequate power AND capped-weight LODO saving $S \ge 0.0005$ AND $M_1$ beats persistence AND positive $\hat{\beta}_A$ on a majority of folds AND $S > 0$ after dropping any single date AND wins on $\ge 70\%$ of dates with $n_d \ge 5$ AND $p_{\text{shift}} \le 0.05$ AND beats future-A placebo ($S_{\text{past}} > S_{\text{future}}, S_{\text{past}} > 0$) AND remains positive on well-constrained causal pairs (`max(dc_trf, dc_lbfgs) <= 4.0 s`).
  - **Fail (retire hypothesis):** Adequate power AND ($S \le 0$, OR $M_1$ loses to persistence, OR $p_{\text{shift}} > 0.10$ with bootstrap upper 95% relative saving $< 2\%$, OR future-A placebo ties or beats past-A).

