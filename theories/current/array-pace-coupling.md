# Does one sperm whale's 10-second pace change predict another's on a 4-buoy array?

[T-1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) · @meowfield with Antigravity (Gemini) · Parent track: [T02 Shared rhythm](shared-rhythm.md) · [Pre-registered plan](../../experiments/pace-coupling-plan.md) · [Replay](../../experiments/README.md#four-buoy-pace-coupling)

**Inconclusive (underpowered) — nothing in either pre-registered cycle supports pace coupling.** Foraging sperm whales emit regular echolocation clicks whose spacing (inter-click interval, ICI) reflects their inspection range and does not depend on which way the whale's head points toward a recorder. Across 15 independent winter dates in northern Norway ([S09 WhaleSonic](../../SOURCES.md#s09-whalesonic)) — 1 development date and 14 held-out test dates across two cycles, of which **only 8 test dates produced a scored window** (5 in Cycle 1 and 3 in Cycle 2) — we tested whether a 10-second speedup or slowdown by one 4-buoy-localized whale (A) helps forecast how a second localized whale (B) changes its clicking pace over a causally reachable 10-second window starting 4 seconds later, beyond B's own recent pace and trend.

Both pre-registered cycles missed their frozen power floors (fewer than 100 scored recipient windows) and both gave **negative** out-of-sample forecast savings against B's own history and against simple persistence (predicting zero pace change):

- **Cycle 1 (frozen at [`d38a67c9`](https://github.com/meowfield/whales2human/commit/d38a67c91f4f11d35546dce775ee06f4c3268b65), 12 reserved dates, 480 s each):** Only **5 dates** scored windows (**26** unique recipient windows, 1 date with >= 10 windows; frozen floor: >= 6 dates, >= 100 windows, >= 4 dates with >= 10). Equal-date leave-one-date-out (LODO) ridge MSE **rose** from **0.211011** (B history alone, $M_0$) to **0.235223** (adding A's pace change, $M_1$), a saving of **−0.024212** (−11.5%, 95% date-bootstrap CI −0.0468 to −0.0016, wins on 2/5 dates, circular-shift permutation $p = 0.904$). Zero-parameter persistence (**0.135187**) beat both ridge models by 36%, adding a fixed +0.10 nudge in A's direction worsened persistence (**0.137157**), and a reverse-time future-A placebo (**+0.042583**, 7 windows) beat the real past cue (**−0.000328**).
- **Cycle 2 (frozen at [`75a99732`](https://github.com/meowfield/whales2human/commit/75a9973205914815c8af143795c2d34e9e191456), 9 previously unscored dates, 480 s each):** After upgrading the wide-baseline tracker (calibrated exclusively on already-spent `2024-01-01`), verified 4-buoy tracks rose from 12 to **41** across the seven overlapping dates (about 3.4x; **51** verified tracks across all 9 Cycle-2 dates, including 10 on `2023-11-30`), yet only **3 dates** yielded **10** scored unique recipient windows (0 dates with >= 10 windows; frozen floor: >= 5 dates, >= 100 windows, >= 4 dates with >= 10). Capped-weight LODO ridge MSE **rose** from **0.056497** ($M_0$) to **0.059248** ($M_1$), a saving of **−0.002751** (−4.87%, 95% CI −0.00500 to −0.00089), **losing on all 3 dates** (improving 0 of 3; $p_{\text{shift}} = 0.768$). Persistence (**0.051570**) again beat both ridge models, and a fixed +0.10 nudge worsened both persistence (**0.053083**, $p = 0.565$) and $M_0$ (**0.057283**).
- **Decoy check across both cycles:** Shifting two buoys in time (`Rec-C` +3 s, `Rec-D` +7 s) produced **0** scored windows across all **23** recording runs (1 development + 12 Cycle 1 + 1 Cycle-2 calibration + 9 Cycle 2).

Because both cycles fell far short of the pre-registered 100-window power floor, the frozen decision rule classifies `T-1030` as **inconclusive (underpowered)** rather than retired. A likely reason is that two foraging whales rarely remain tracked continuously across all four surface buoys for the 34 seconds required by a paired cue-guard-outcome window (`[t0 − 20, t0 + 14)` s) — whether from directional click beams rotating off a buoy, remaining tracker fragmentation, or intervals when only one whale is clicking. Across the entire 82-recording S09 archive, only 20 dates have all four buoys deployed with sperm whales mentioned, and 15 of those 20 (all high- and medium-density dates) have now been sampled here.

---

## Scientific setup and causal timing

Previous S09 array studies ([array-pace](array-pace.md), [close-lead](close-lead.md), [F01](../failed/rapid-invitation.md)) tested sub-second nudges on the very next click over 1–3 minute slices, where inter-whale acoustic travel time (0.3–2.5 s) often exceeds a single click interval. Previous Norway DTAG buzz tests ([shared-foraging](../failed/shared-foraging.md), [repeated-buzz](../failed/repeated-buzz.md), [buzz-direction](../failed/buzz-direction.md)) aggregated behavior into 1-minute counts across 2–4 paired dates.

This track tested an intermediate, physically causal scale:

- **Prediction time:** $t_0 + 0.6\text{ s}$ (all inputs use strictly clicks arriving at the reference buoy before $t_0$, plus up to 0.6 s array transit to finish 4-buoy matching on clicks before $t_0$).
- **Cue ($\tilde{\Delta}_A$):** Neighbor whale A's clipped change in log median ICI between `[t0 − 20, t0 − 10)` s and `[t0 − 10, t0)` s:
  $$\Delta_A(t_0) = m_A([t_0 - 10,\; t_0)) - m_A([t_0 - 20,\; t_0 - 10)), \quad \tilde{\Delta}_A = \operatorname{clip}(\Delta_A, -0.5, +0.5)$$
  requiring >= 3 valid track intervals in `[0.25, 2.00]` s in each 10 s sub-window.
- **Outcome ($y_B$):** Recipient whale B's change in log median ICI over `[t0 + 4, t0 + 14)` s relative to `[t0 − 10, t0)` s, separated by a **4.0 s causal guard** so A's sound reaches B before B's outcome window starts whenever $\Delta_{\text{causal}}(A \to B) = (d_{AB} + d_{Br} - d_{Ar})/c \le 4.0\text{ s}$. Non-overlapping 10 s decision grid ($t_0 = 20, 30, \dots, T - 14$ s) ensures consecutive outcome windows never overlap.
- **Caller and recipient separation:** Strictly causal single-pass 4-buoy tracking on calibrated 100 kHz `Tetra-Top` channels (`Rec-A` through `Rec-D`, nominal sound speed $c = 1469.1\text{ m/s}$ from `bottom_hydrophones.yaml`), sperm-whale spectral screen (`1.5–12 kHz` vs `15–35 kHz >= +6 dB` to reject orca bursts), causal 3D TDOA closure residual <= 2.5 ms, >= 35.0 ms Euclidean TDOA separation between A and B at $t_0^-$, zero multi-buoy shared clicks (>= 2 buoys within ±3 ms), at most one neighbor A selected deterministically per recipient window `(B, t0)`, and abstention (never imputing silence) whenever B lacks >= 3 intervals in `[t0 + 4, t0 + 14)` s.
- **Rival explanations tested directly:**
  1. *B's own pace dynamics* — ridge baseline $M_0$ using $(b_2,\; b_2 - b_1)$ plus zero-parameter persistence ($\hat{y} = 0$).
  2. *Shared environment / slow prey field* — reverse-time **future-A placebo** using A's pace change in `[t0 + 14, t0 + 34)` s (strictly after B's outcome ends) and **999 within-date circular time-shift permutations**.
  3. *False tracks or acoustic cross-talk* — **shifted-buoy decoy control** (`Rec-C` rolled +3 s, `Rec-D` rolled +7 s) on every single recording.

---

## Cycle 1: Frozen global-argmax 4-buoy tracker (commit `d38a67c9`)

Method parameters were calibrated solely on one development slice (`2023-12-15`, elapsed 300–660 s, excluded from all test scores: `ref=B`, 1,912 sperm-whale peaks, 7 verified tracks, 17 scored windows, 11 no-outcome abstentions, 0 shared-click exclusions, 0 decoy tracks / 0 decoy windows; persistence MSE `0.035563` vs fixed `+0.10` `0.037290` and `-0.10` `0.034553`).

All 12 reserved confirmation dates (480 s each, 96 minutes of 4-buoy audio, zero bytes read before commit `d38a67c9`) were then streamed once, hash-verified, and scored by both `experiments/pace_coupling.py` and the independent checker `experiments/pace_coupling_check.py`:

| Date | Excerpt (s) | Array span (m) | Ref | SW peaks | Raw tracks | Verified tracks (>=20) | No neighbor | No outcome | Scored | Decoy tracks / scored | Max solver diff $\Delta_{\text{causal}}$ (s) |
| --- | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| 2023-12-07 | 2760–3240 | 447.7–1118.6 | B | 1,690 | 390 | 0 | 0 | 0 | 0 | 0 / 0 | 0.000 |
| 2023-12-11 | 5400–5880 | 94.4–561.7 | D | 1,875 | 180 | 3 | 6 | 0 | 0 | 0 / 0 | 0.000 |
| 2023-12-18 | 180–660 | 118.9–197.0 | A | 2,496 | 240 | 9 | 49 | 5 | **11** | 0 / 0 | 46.531 |
| 2023-12-19 | 2400–2880 | 116.7–277.9 | D | 3,405 | 391 | 5 | 69 | 0 | 0 | 0 / 0 | 0.000 |
| 2023-12-24 | 2400–2880 | 283.9–718.9 | D | 3,527 | 463 | 9 | 19 | 8 | **4** | 0 / 0 | 0.129 |
| 2023-12-28 | 2100–2580 | 110.6–261.8 | D | 1,210 | 89 | 1 | 0 | 0 | 0 | 0 / 0 | 0.000 |
| 2023-12-29 | 1200–1680 | 655.1–1073.2 | A | 4,057 | 925 | 1 | 2 | 0 | 0 | 0 / 0 | 0.000 |
| 2024-01-01 | 240–720 | 530.7–964.1 | C | 3,407 | 948 | 5 | 22 | 2 | **8** | 0 / 0 | 1.000 |
| 2024-01-02 | 1200–1680 | 310.1–536.0 | C | 2,814 | 433 | 4 | 33 | 2 | **2** | 0 / 0 | 0.003 |
| 2024-01-04 | 1200–1680 | 599.9–1064.2 | B | 1,677 | 262 | 1 | 3 | 0 | 0 | 0 / 0 | 0.000 |
| 2024-01-11 | 3600–4080 | 492.6–795.7 | C | 4,298 | 1,448 | 1 | 0 | 0 | 0 | 0 / 0 | 0.000 |
| 2024-01-12 | 3900–4380 | 87.5–176.3 | B | 542 | 40 | 4 | 11 | 1 | **1** | 0 / 0 | 14.469 |
| **Total** | **5,760 s** | — | — | **30,998** | **5,809** | **43** | **214** | **18** | **26** | **0 / 0** | — |

Zero multi-buoy shared-click exclusions (`0` across all 12 dates) and `349` ambiguous single-click abstentions.

### Cycle 1 forecast comparison (5 eligible dates, 26 windows)

| Metric / check | Value | Notes |
| --- | ---: | --- |
| Zero-parameter persistence MSE ($\hat{y} = 0$) | **0.135187** | Beat both ridge models by 36% |
| Persistence + fixed $+0.10\,\tilde{\Delta}_A$ MSE | 0.137157 | Saving −0.001970 (lost) |
| Persistence + fixed $-0.10\,\tilde{\Delta}_A$ MSE | 0.133632 | Opposite sign slightly lower |
| B-history ridge $M_0$ equal-date MSE ($\lambda = 5$) | **0.211011** | MAE 0.392110 |
| Cue ridge $M_1$ equal-date MSE ($\lambda = 5$) | **0.235223** | MAE 0.415733 |
| **Primary saving $S = \text{MSE}(M_0) - \text{MSE}(M_1)$** | **−0.024212** | **−11.5%**, 95% date-bootstrap CI `[−0.0468, −0.0016]` |
| Dates improved by $M_1$ | **2 / 5** | `2023-12-24` (+0.000604), `2024-01-01` (+0.004378); lost on `12-18` (−0.056056), `01-02` (−0.051951), `01-12` (−0.018034) |
| LODO slope $\hat{\beta}_A$ (median; positive folds) | −0.1217 (2 / 5) | Range −0.6495 to +0.1788 |
| Circular time-shift permutation (999 draws) | **$p = 0.904$** | Not significant |
| Future-A placebo (matched subset: 3 dates, 7 windows) | **+0.042583** vs **−0.000328** | Future A beat past A cleanly (median slope +0.325 vs +0.109) |
| Leave-one-date-out drop range | −0.0623 to +0.0153 | Only dropping `2023-12-18` turned saving positive |
| Largest-pair-per-date drop (4 dates, 16 windows) | +0.002017 | Driven by instability of 1–2 window dates under equal weighting |
| Nominal causal subset ($\hat{\Delta}_{\text{causal}} \le 4.0\text{ s}$, 4 dates, 16 rows) | +0.004444 | Sensitive to far-field range solver choice on compact arrays (see below) |

### Three bottlenecks diagnosed from Cycle 1

1. **Wide-baseline global-`argmax` fragmentation:** On 500–1,119 m arrays (`2023-12-07`, `12-29`, `2024-01-04`, `01-11`), taking each buoy's single global correlation peak over ±550 ms allowed another clicking whale to hijack one buoy and shatter `1,677–4,298` sperm-whale clicks into `262–1,448` tiny tracklets, leaving `0–1` verified tracks and `0` scored windows on 7 dates.
2. **Equal-weight blowup on 1-window dates:** Giving `2024-01-12` (`n = 1` window) 20% of training weight destabilized LODO ridge (raising $M_0$ MSE to `0.2110` vs `0.1352` for persistence).
3. **Far-field 3D range ill-conditioning on compact arrays:** On compact arrays (`88–197 m` span on `2023-12-18` and `2024-01-12`), our two independent 3D TDOA solvers (`scipy.optimize.least_squares(method='trf')` vs `L-BFGS-B`) matched click arrival delays to `0.00 ms` residual yet diverged by **46.53 s** (`2023-12-18`) and **14.47 s** (`2024-01-12`) in range-derived $\hat{\Delta}_{\text{causal}}$ because distant sources sit along nearly parallel hyperboloid asymptotes. On wide arrays (`>= 500 m`), both solvers agreed to `0.003–1.000 s` (and `<= 0.000009 s` in Cycle 2).

---

## Cycle 2: Pre-registered Top-K 3D-closure upgrade on 9 unscored dates (commit `75a99732`)

Before touching any unscored outcome, we calibrated a Top-K 3D-closure seeder (`k <= 5` local correlation peaks per buoy, exact 4-buoy 3D closure residual <= 2.0 ms) exclusively on already-spent `2024-01-01` (531–964 m wide baseline), where verified tracks rose from 5 to **10** and scored windows rose 5.5x from 8 to **44** while keeping **0** decoy tracks and **0** decoy windows. We also stabilized the LODO ridge weighting to capped per-date weights $w_d = \min(n_d, 10) / n_d$ with $\lambda = 20.0$, and froze `experiments/pace_coupling_v2.py` plus its independent checker `experiments/pace_coupling_v2_check.py` at commit `75a99732`.

The Cycle-2 primary test set comprised **9 previously unscored dates** (zero outcomes observed in Cycle 1): the 7 dates that produced 0 scored windows in Cycle 1 (identical 480 s slices) plus 2 completely untouched 4-buoy dates (`2023-11-30` 1200–1680 s and `2024-01-08` 300–780 s). None of the 5 Cycle-1 scored dates (`12-18`, `12-24`, `01-01`, `01-02`, `01-12`) or dev (`12-15`) entered Cycle 2.

| Date | Excerpt (s) | Array span (m) | Ref | SW peaks | Raw tracks | Verified tracks (>=20) | No neighbor | No outcome | Scored | Decoy tracks (P/C) / scored | Max solver diff $\Delta_{\text{causal}}$ (s) |
| --- | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| 2023-11-30 | 1200–1680 | 135.8–332.6 | D | 1,800 | 90 | 10 / 10 | 18 | 6 | **4** | 0 / 0 · 0 | 6.526 |
| 2023-12-07 | 2760–3240 | 447.7–1118.6 | B | 1,690 | 859 | 1 / 1 | 0 | 0 | 0 | 0 / 0 · 0 | 0.000 |
| 2023-12-11 | 5400–5880 | 94.4–561.7 | D | 1,875 | 297 | 6 / 6 | 17 | 0 | 0 | 0 / 0 · 0 | 0.000 |
| 2023-12-19 | 2400–2880 | 116.7–277.9 | D | 3,405 | 265 | 10 / 10 | 70 | 0 | 0 | 0 / 1 · 0 | 0.000 |
| 2023-12-28 | 2100–2580 | 110.6–261.8 | D | 1,210 | 48 | 4 / 4 | 3 | 0 | 0 | 0 / 0 · 0 | 0.000 |
| 2023-12-29 | 1200–1680 | 655.1–1073.2 | A | 4,057 | 1,332 | 6 / 5 | 7 | 2 | **4** | 0 / 0 · 0 | 0.000009 |
| 2024-01-04 | 1200–1680 | 599.9–1064.2 | B | 1,677 | 206 | 2 / 2 | 7 | 0 | 0 | 0 / 0 · 0 | 0.000 |
| 2024-01-08 | 300–780 | 337.5–515.1 | A | 532 | 37 | 0 / 0 | 0 | 0 | 0 | 0 / 0 · 0 | 0.000 |
| 2024-01-11 | 3600–4080 | 492.6–795.7 | C | 4,298 | 1,258 | 12 / 12 | 23 | 12 | **2** | 0 / 0 · 0 | 0.0000004 |
| **Total** | **4,320 s** | — | — | **20,544** | **4,392** | **51 / 50** | **145** | **20** | **10** | **0 / 1 · 0** | — |

Zero multi-buoy shared-click exclusions (`0` across all 9 dates) and `337` ambiguous single-click abstentions.

### Cycle 2 forecast comparison (3 eligible dates, 10 windows)

| Metric / check | Value | Notes |
| --- | ---: | --- |
| Zero-parameter persistence MSE ($\hat{y} = 0$) | **0.051570** | Beat both ridge models |
| Persistence + fixed $+0.10\,\tilde{\Delta}_A$ MSE | 0.053083 | Saving −0.001514 (lost; shift $p = 0.565$) |
| Persistence + fixed $-0.10\,\tilde{\Delta}_A$ MSE | 0.050893 | Opposite sign slightly lower |
| B-history ridge $M_0$ capped-weight MSE ($\lambda = 20$) | **0.056497** | MAE 0.216251 |
| Cue ridge $M_1$ capped-weight MSE ($\lambda = 20$) | **0.059248** | MAE 0.226024 |
| **Primary saving $S = \text{MSE}(M_0) - \text{MSE}(M_1)$** | **−0.002751** | **−4.87%**, 95% date-bootstrap CI `[−0.00500, −0.00089]` |
| Dates improved by $M_1$ | **0 / 3** | `2023-11-30` (−0.005003, n=4), `2023-12-29` (−0.001428, n=4), `2024-01-11` (−0.000894, n=2) |
| LODO slope $\hat{\beta}_A$ (median; positive folds) | +0.0251 (2 / 3) | `−0.1273`, `+0.0271`, `+0.0251` |
| Circular time-shift permutation (999 draws) | **$p = 0.768$** | Not significant |
| Future-A placebo (matched subset: 2 dates, 2 rows) | 0.000 vs 0.000 | Underpowered (`n = 2`, 1 row per date) |
| Leave-one-date-out drop | +0.001589 / −0.001186 / −0.000691 | Dropping `2023-11-30`, `2023-12-29`, `2024-01-11` respectively |
| Largest-pair-per-date drop (3 dates, 4 rows) | −0.002759 | Still negative |
| Well-constrained causal subset (both solvers <= 4.0 s and diff <= 1.0 s; 3 dates, 8 rows) | $M_0$ 0.079280 -> $M_1$ 0.077006 (+0.002273) | Earned from a **negative** median slope (**−0.0717**, wrong direction); persistence (**0.064251**) beat both by 17%, and fixed +0.10 (**0.065406**) lost to persistence |

### Descriptive post-hoc combined audit (8 disjoint dates, 36 windows)

*Labeled post hoc (not a pre-registered test; pools the 26 Cycle-1 v1 windows on 5 dates with the 10 Cycle-2 v2 windows on 3 disjoint dates under the Cycle-2 capped-weight $\lambda = 20$ scorer):*

- Capped-weight LODO ridge MSE rises from **0.077999** ($M_0$) to **0.079749** ($M_1$), saving **−0.001750** (−2.24%, 95% CI `[−0.00326, −0.00033]`, wins **2/8** dates, $p_{\text{shift}} = 0.577$).
- Zero-parameter persistence (**0.075101**) beats both ridge models. Adding fixed $+0.10\,\tilde{\Delta}_A$ to persistence moves MSE slightly to **0.074732** (+0.000369, $p_{\text{shift}} = 0.224$), improving only **2 of 8** dates (`2023-12-18` and `2024-01-01`) while worsening **6 of 8** dates; pooled Pearson correlation across all 36 windows is $r(y_B, \tilde{\Delta}_A) = +0.068$.

---

## Why simultaneous 4-buoy overlap hits a hard attrition ceiling

Top-K 3D-closure succeeded at track recovery on wide arrays — boosting `2024-01-11` from 1 to **12** verified tracks, `2023-12-29` from 1 to **6**, `2023-12-19` from 5 to **10**, and `2023-11-30` to **10** (51 verified tracks across 9 dates). Yet 480 s excerpts still yielded only 10 complete paired windows because of two cumulative attrition gates:

1. **Lack of a simultaneous 4-buoy neighbor (`214` windows in Cycle 1, `145` in Cycle 2):** Even on `2023-12-19` with 10 verified tracks (`>= 20` clicks each) and `70` eligible single-whale windows, no two tracks held all four surface buoys continuously over the same 20 s pre-decision window. One plausible contributor is directional click beams dropping below the correlation floor on one of the four buoys as whales roll or dive across a 300–1,000 m array, alongside remaining tracker fragmentation and genuinely non-overlapping clicking bouts; this study did not measure beam orientation directly.
2. **Outcome dropout (`18` windows in Cycle 1, `20` in Cycle 2):** On `2024-01-11`, 14 paired candidates qualified at $t_0^-$, but 12 lost continuous 4-buoy reception on whale B during `[t0 + 4, t0 + 14)` s (leaving only 2 scored windows). We abstained on all 38 missing-outcome windows rather than imputing silence.
3. **Archive exhaustion check:** Across all 82 recordings in `Recordings/recording_overview.xlsx`, only **20 dates** have all four buoys deployed with sperm whales mentioned. We have already sampled **15 of those 20 dates** (every high- and medium-density sperm-whale date); the remaining 5 (`2023-11-27`, `12-10`, `12-14`, `12-21`, `2024-01-05`) report only isolated or low-density clicks in engine, fin, humpback, or orca recordings.

---

## Individual counterexamples and positive examples

Inspecting every large cue ($|\tilde{\Delta}_A| \ge 0.15$, i.e. >= 16% change in A's median ICI) highlights why the linear cue does not generalize:

- **Well-constrained counterexamples (both 3D solvers agree on $\hat{\Delta}_{\text{causal}} < 1.5\text{ s}$ to <= 0.00001 s):**
  - `2023-12-29`, $t_0 = 40\text{ s}$ (A=44 -> B=30, separation 400.5 ms, $\hat{\Delta}_{\text{causal}} = 0.310\text{ s}$): A slowed sharply ($\tilde{\Delta}_A = +0.218$, +24% ICI), yet B accelerated sharply ($y_B = -0.261$, −23% ICI).
  - `2024-01-11`, $t_0 = 70\text{ s}$ (A=78 -> B=0, separation 574.4 ms, $\hat{\Delta}_{\text{causal}} = 1.341\text{ s}$): A accelerated sharply ($\tilde{\Delta}_A = -0.217$, −20% ICI), yet B slowed sharply ($y_B = +0.371$, +45% ICI), rebounding from B's own prior drop ($b_2 - b_1 = -0.293$).
- **Other counterexamples:**
  - `2023-11-30`, $t_0 = 310\text{ s}$ (A=42 -> B=36, separation 177.4 ms, far-field $\hat{\Delta}_{\text{causal}} = 24.75 / 18.22\text{ s}$): A accelerated steeply ($\tilde{\Delta}_A = -0.480$), while B stayed flat ($y_B = +0.028$).
  - `2023-12-24`, $t_0 = 250\text{ s}$ (A=220 -> B=22, separation 43.3 ms): A slowed ($\tilde{\Delta}_A = +0.189$), while B accelerated ($y_B = -0.266$).
  - `2023-12-18`, $t_0 = 460\text{ s}$ (A=227 -> B=126, separation 97.3 ms): A slowed ($\tilde{\Delta}_A = +0.279$), while B accelerated ($y_B = -0.101$).
  - `2024-01-12`, $t_0 = 310\text{ s}$ (A=23 -> B=26, separation 224.6 ms): A slowed ($\tilde{\Delta}_A = +0.091$), while B accelerated steeply ($y_B = -0.684$).
- **Positive examples (preserved alongside counterexamples):**
  - `2024-01-01`, $t_0 = 370\text{ s}$ (A=638 -> B=385, separation 398.7 ms, $\hat{\Delta}_{\text{causal}} = 0.42 / 0.22\text{ s}$): A accelerated ($\tilde{\Delta}_A = -0.251$) and B also accelerated ($y_B = -0.236$, with weak prior trend $b_2 - b_1 = -0.062$).
  - `2024-01-11`, $t_0 = 250\text{ s}$ (A=490 -> B=411, separation 400.7 ms, $\hat{\Delta}_{\text{causal}} = 1.264\text{ s}$): A slowed ($\tilde{\Delta}_A = +0.220$) and B slowed ($y_B = +0.175$), though B was already slowing strongly beforehand ($b_2 - b_1 = +0.590$).

---

## Independent verification

Both cycles were verified end-to-end on the exact raw `.npy` slices (hash-pinned in [`experiments/pace-coupling.sha256`](../../experiments/pace-coupling.sha256), 120 files across 15 dates) by independent second implementations (`experiments/pace_coupling_check.py` and `experiments/pace_coupling_v2_check.py`) sharing zero code with the primary scripts — using chunked filtering, an explicit refractory greedy peak finder (no `scipy.signal.find_peaks`), FFT-based Pearson cross-correlation (no `np.correlate`), L-BFGS-B 3D localization (no `least_squares`), and SVD augmented ridge regression (no normal equations):

- **Cycle 1:** Exact match on all 12 dates — `30,998 / 30,998` sperm-whale peaks, `43 / 43` verified tracks, `26 / 26` scored windows, `0` key mismatches, `0.0` maximum difference in $y_B$ and $\tilde{\Delta}_A$, and agreement to 15 decimal places on $M_0$ (`0.211011484781141`), $M_1$ (`0.235223280640309`), saving (`−0.024211795859168`), permutation $p$ (`0.904`), and future-A placebo (`+0.042583` vs `−0.000328`). Decoy control: `0 / 0` tracks and `0 / 0` scored windows on both implementations across all 12 dates.
- **Cycle 2:** Exact match on all 9 dates for all `20,544 / 20,544` sperm-whale peaks and all `10 / 10` scored recipient windows — `0.0` maximum difference in $y_B$, $\tilde{\Delta}_A$, $b_1$, $b_2$, and $b_3$, and agreement to 15 decimal places on $M_0$ (`0.056496737056203`), $M_1$ (`0.059247642345604`), saving (`−0.002750905289402`), wins (`0/3`), and permutation $p$ (`0.768`). Three minor non-scoring solver-boundary differences occurred where TRF and L-BFGS-B landed on opposite sides of the 2.0 ms 3D closure seeding threshold on borderline clicks: (1) sequential integer track IDs shifted by 1–7 on `11-30`, `12-29`, and `01-11` while matching the exact same 10 physical windows (`max |dy| = 0.0`, `max |dda| = 0.0`), (2) `2023-12-29` had 6 verified tracks on TRF vs 5 on L-BFGS-B (the extra track produced 0 scored windows), and (3) `2023-12-19` decoy audio had 0 verified decoy tracks on TRF vs 1 on L-BFGS-B (0 scored decoy windows on both).
- **Important caveat:** This independent check verifies that the calculation on the exact same recordings is bug-free and exposes range-solver sensitivity on compact arrays; it is not an independent biological replication.

---

## Derived scored-window table and full official S09 archive checksums

To allow the entire forecast half (all LODO ridge, persistence, shift-permutation, future-A placebo, well-constrained causal, and post-hoc combined scores) to be verified offline without downloading gigabyte HDF5 files, all **36 scored windows** (26 Cycle 1 + 10 Cycle 2 — derived log-ICI summaries and arrival-lag estimates, no raw audio or coordinates) are committed in [`experiments/pace-coupling-windows.tsv`](../../experiments/pace-coupling-windows.tsv) (SHA-256 `4c8951690cc582f48b31fe582419d5ce4ee8eb3fa84763e6ab7258db56aa24ac`, derived from [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), CC BY 4.0) and verified in under 1 second by [`experiments/pace_coupling_replay_table.py`](../../experiments/pace_coupling_replay_table.py).

Full 64-character SHA-256 checksums for all 15 official S09 archive HDF5 files (including development date `2023-12-15`), `Recordings/recording_overview.xlsx`, and `BottomHydrophones/bottom_hydrophones.yaml` from the archive's `SHA256SUMS.txt` are pinned in [`experiments/pace-coupling-archives.sha256`](../../experiments/pace-coupling-archives.sha256):

| Date | Role | Official archive path | Full official SHA-256 |
| --- | --- | --- | --- |
| 2023-12-15 | Development (300–660 s) | `Recordings/2023-12-15--21-24-43--00-50-34.hdf5` | `c8599ac13e059055517d1f7d2928ae7d2514a901b1b86f5c6c98ce4d0c11d9c2` |
| 2023-11-30 | Cycle 2 (1200–1680 s) | `Recordings/2023-11-30--04-00-37--00-40-15.hdf5` | `3f985869e9f75ded477e5131ff8360eb1fbc9abc161cb41e4451c094fa3a28e9` |
| 2023-12-07 | Cycle 1 & 2 (2760–3240 s) | `Recordings/2023-12-07--08-22-00--01-15-10.hdf5` | `667c83d512c1d13a89de56d96d975b022f1c7c96ea26ea8b5a61201393d514d1` |
| 2023-12-11 | Cycle 1 & 2 (5400–5880 s) | `Recordings/2023-12-11--22-17-30--02-03-33.hdf5` | `ce55601a699404745fd34ce4908b5803422a4af863aef4567331db5280ae40a0` |
| 2023-12-18 | Cycle 1 (180–660 s) | `Recordings/2023-12-18--23-53-51--00-15-28.hdf5` | `34ce9e57700f5c3a3d6fa50dfb06e3a3b63291c9931ae3953c04458776e49c20` |
| 2023-12-19 | Cycle 1 & 2 (2400–2880 s) | `Recordings/2023-12-19--21-55-13--01-42-19.hdf5` | `7b5d85bd830bd8f319fc897bfac1aa5ef3e458f15f73628a507adff4d34ce254` |
| 2023-12-24 | Cycle 1 (2400–2880 s) | `Recordings/2023-12-24--23-05-40--01-02-52.hdf5` | `961e0fc0b51db784d8988dc7193167dcbb6abd21d70125c501f79778d0785eaf` |
| 2023-12-28 | Cycle 1 & 2 (2100–2580 s) | `Recordings/2023-12-28--17-08-10--01-16-10.hdf5` | `6502d9f48d2beeaf44535db137bf19bf8de6a7503053cd95c7f2d9b08f6c58ca` |
| 2023-12-29 | Cycle 1 & 2 (1200–1680 s) | `Recordings/2023-12-29--17-12-53--01-55-12.hdf5` | `98d05915c2fcf7a8b3009b1f43d43b21946e02bae41fc8f48a12221f4fa289a0` |
| 2024-01-01 | Cycle 1 / C2 calib (240–720 s) | `Recordings/2024-01-01--17-01-42--00-25-39.hdf5` | `8199b25415762b04c4ab6a07fdb3d7dcfaffe5590148326f75ed417ca50ab2b0` |
| 2024-01-02 | Cycle 1 (1200–1680 s) | `Recordings/2024-01-02--18-17-17--01-06-01.hdf5` | `4b3cdc976c4c9f83cc0bb6ebad4c5b9fcbf97b8a536cc4a4817cd00485c0d8bf` |
| 2024-01-04 | Cycle 1 & 2 (1200–1680 s) | `Recordings/2024-01-04--20-55-35--00-56-36.hdf5` | `9a33db74b2b6455d35e7f2d71337a4dfe17a89452cc2ff1345ff216d8f2f8576` |
| 2024-01-08 | Cycle 2 (300–780 s) | `Recordings/2024-01-08--16-57-00--00-51-16.hdf5` | `5777f32030273a95d9631b4210a69640755e1bcf39cbb2614e2204c1365ae258` |
| 2024-01-11 | Cycle 1 & 2 (3600–4080 s) | `Recordings/2024-01-11--08-00-48--04-35-27.hdf5` | `862dba21b0255a67903fda393c3476dba6085be47cfb3baa6aaa453fe20adbc9` |
| 2024-01-12 | Cycle 1 (3900–4380 s) | `Recordings/2024-01-12--09-40-29--01-18-54.hdf5` | `a454c91ec2011d9cf42cca7bec2c8620e5e3f9419d43310d5c843bd97d3cd170` |

*Revision (2026-12-22, after maintainer review):* Added the 36-window derived table (`experiments/pace-coupling-windows.tsv`), full 64-character official archive SHA-256 checksums (`experiments/pace-coupling-archives.sha256`), offline forecast replay script (`experiments/pace_coupling_replay_table.py`), and three wording clarifications in the opening summary ("lost on all 3 dates", 12 -> 41 tracks / ~3.4x across the 7 overlapping dates, and 8 of 14 test dates producing scored windows). Neither the frozen pre-registration plan nor any frozen scoring script or numerical result changed.

---

## What this cannot exclude

- **Weak or rare pace coupling:** With only 26 Cycle-1 windows (5 dates) and 10 Cycle-2 windows (3 dates), neither cycle had the pre-registered 100-window power needed to rule out a small positive or negative coupling effect.
- **Non-stationary / longer-timescale or bout-onset responses:** These tests fixed 10 s log-ICI windows with a 4 s guard during sustained echolocation trains; they do not test feeding-buzz onset, social codas, or minute-scale spatial convergence.
- **3D range on compact arrays:** On S09 deployments with baselines under ~250 m (`2023-12-18`, `2024-01-12`), far-field hyperbolic range — and therefore sound-arrival lag $\hat{\Delta}_{\text{causal}}$ — cannot be certified from 4-buoy TDOA alone without solver-agreement bounds.

## Next decisive test

To reach >= 100 causally verified paired windows across >= 5 independent dates without dropping tracks whenever a whale's narrow beam rotates off one surface buoy, freeze either:

1. **Multi-hour continuous S09 scans with a 3-of-4 buoy continuation tracker:** Initialize tracks only on strict 4-buoy 3D closure (`<= 2.0 ms`, preserving the `0` decoy false-positive rate), then allow 3-buoy TDOA continuation during temporary single-buoy beam dropouts across full 1–4.5 hour S09 recordings (`2023-12-19`, `12-24`, `12-29`, `2024-01-01`, `01-02`, `01-11`), keeping only wide-baseline arrays (`>= 300 m`) where independent 3D solvers agree on $\hat{\Delta}_{\text{causal}} \le 4.0\text{ s}$; or
2. **Synchronized multi-whale acoustic tags (DTAGs)** that record each whale's own click train and received neighbor clicks continuously regardless of sonar beam angle, paired with a pre-registered persistence baseline and reverse-time placebo.
