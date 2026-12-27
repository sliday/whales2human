# Norway `S101B` `ltab.csv` Sub-Phase Decomposition & Pseudo-Dive Fixed-Effects Audit

- **Status:** Pre-registered follow-up complete (`2026-12-27`, frozen plan [`eea7eeb53a`](../../experiments/norway-s101b-ltab-subphases/plan.md)).
- **Owner:** `@sliday` (with Gemini).
- **Verdicts (frozen rules):** **`NO_TERM_COMPENSATION`** · **`SUBPHASE_PAUSE_MIXED`** · **`CARRYOVER_NULL_BOTH`** · **`SUBPHASE_DJUMP_NULL_OR_SHARED`**.
- **Scope & listener caveat:** Single tagged male sperm whales (`S101B`); zero recipient, acoustic-exchange, discovery-table, or progress-bar change.

## Context & parent results

Follows [`research/norway-s101b-cross-ocean-buzz-timing`](https://github.com/sliday/whales2human/tree/research/norway-s101b-cross-ocean-buzz-timing) (`btab.csv` only, `3,045` pairs) and tests three open questions against Dominica `S590Z` ([`research/s590z-terminal-pause-and-comeback`](https://github.com/sliday/whales2human/tree/research/s590z-terminal-pause-and-comeback), [`research/s590z-buzz-phase-carryover`](https://github.com/sliday/whales2human/tree/research/s590z-buzz-phase-carryover); zero shared encounters). Uses [`S101B`](../../SOURCES.md#s101b-buzz-tables) `Data_Sheet_1.ZIP` (SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`), reading **`IsojunnoMiller_2018_btab.csv`** and **`IsojunnoMiller_2018_ltab.csv`** ONLY (`IsojunnoMiller_2018_data.Rd` never loaded). Credit Isojunno & Miller (2018), Mark Johnson, Peter Madsen, and the 3S crews/teams.

## Sample & sub-phase partition

- `btab.csv`: `3,715` valid buzz rows (`28` deployments / `23` dates; `645` pseudo-dives at `gap > 600 s`).
- `ltab.csv`: `103,294` raw rows (`6` skipped NA/non-finite), `100%` aligned to the `3,150` classified buzzes (`0` unmatched `ltab` rows; the `565` unmatched `btab` rows are exactly `buzztype == 'NA'`).
- Sub-phase split (`r_ref = p90(clickrate)`, `theta = 0.70 * r_ref`, `>= 4` bins, `r_ref > 0`):
  - `ramp_s`: `med = 1.31 s`, `p90 = 4.91 s`, `mean = 2.20 s` (`9.0%` zeros)
  - `plat_s`: `med = 7.46 s`, `p90 = 24.25 s`, `mean = 11.15 s` (`0.0%` zeros)
  - `term_s`: `med = 1.50 s`, `p90 = 5.50 s`, `mean = 2.32 s` (`1.0%` zeros)
  - `duration`: `med = 11.30 s`, `p90 = 32.53 s`, `mean = 15.67 s`
- Exclusions from `MAIN`: `28` `last_buzz`, `564` `no_subphase_k`, `14` `na_or_nonfin`, `0` `nonpos_domain`, `4` `nonpos_ibi`, `509` `gt_600s` → **`2,596` eligible `MAIN` pairs** (`28` deployments, `23` dates). `Q1` (`pausedurl <= 60 s`) uses `2,593` pairs; `Q2_log_pause_pos` uses `1,610` pairs (`23` deps); `Q3` uses `2,498` intra-dive pairs across `351` pseudo-dives with `>= 2` pairs.

## Headline results

### Q1 — `terminal_s → pausedurl` conservation (`NO_TERM_COMPENSATION` on `MAIN`)

| Outcome (`n = 2,593`, `28` deps) | `ramp_s` (`dep` 95% CI) | `plat_s` (`dep` 95% CI) | `term_s` (`dep` 95% CI) |
| --- | --- | --- | --- |
| `pausedurl` (`<= 60 s`) | **`+0.1916`** `[+0.0451, +0.4314]` | `-0.0074 [-0.0400, +0.0435]` | **`+0.0343`** `[-0.1365, +0.3036]` |
| `from_plat_end` (`term + pause`) | `+0.1916 [+0.0451, +0.4314]` | `-0.0074 [-0.0400, +0.0435]` | `+1.0343 [+0.8635, +1.3036]` |

- Identity check: `|β_fpe(term_s) - β_pause(term_s) - 1.0| = 6.661e-16`.
- **Crucial sensitivity split:** On Isojunno & Miller's audited subset **`S_FILT_TRUE`**, `term_s → pausedurl` snaps onto Dominica `S590Z`'s partial-compensation value (**`-0.2523 s/s [-0.4460, -0.0721]`** vs `S590Z` **`-0.2161 [-0.343, -0.077]`**), and `S_UNWEIGHTED` gives **`-0.0731 [-0.1503, -0.0121]`**.

### Q2 — Extensive vs intensive pause margin & next-buzz search wait (`SUBPHASE_PAUSE_MIXED`)

| Outcome | `log1p_ramp` (`dep` 95% CI) | `log1p_plat` (`dep` 95% CI) | `log1p_term` (`dep` 95% CI) | `depth_m` (`dep` 95% CI) |
| --- | --- | --- | --- | --- |
| `has_pause` (`2,596`) | `+0.0275 [-0.0015, +0.0521]` | `+0.0402 [-0.0179, +0.0935]` | `+0.0259 [-0.0317, +0.0907]` | `+0.000055 [-0.0000, +0.0002]` |
| `log_pause_pos` (`1,610`) | **`+0.1458`** `[+0.0868, +0.2224]` | `+0.1532 [-0.1264, +0.4345]` | `+0.0303 [-0.1826, +0.2304]` | **`-0.000240`** `[-0.0005, -0.0000]` |
| `log_pause01` (`2,596`) | **`+0.2061`** `[+0.0928, +0.3049]` | **`+0.2896`** `[+0.0062, +0.5765]` | `+0.1543 [-0.1092, +0.4208]` | `+0.000080 [-0.0004, +0.0005]` |
| `log_ttnb` (`2,596`) | **`+0.2592`** `[+0.1367, +0.3801]` | `+0.1963 [-0.1186, +0.5058]` | **`-0.7956`** `[-1.0100, -0.5617]` | **`-0.000717`** `[-0.0011, -0.0003]` |
| `log_next_ibi` (`2,596`) | `+0.1174 [-0.2102, +0.3700]` | `+0.0693 [-0.3440, +0.4494]` | **`-0.9624`** `[-1.2355, -0.6879]` | **`-0.000861`** `[-0.0014, -0.0004]` |

- **Two clear sub-phase asymmetries emerge:**
  1. **`ramp_s` consistently extends post-buzz pause** across `Q1_pause (+0.1916 s/s)`, `Q2_log_pause_pos (+0.1458)`, and `Q2_log_pause01 (+0.2061)`.
  2. **`term_s` sharply shortens the post-pause search interval** (`log_next_ibi = -0.9624 [-1.2355, -0.6879]`, `log_ttnb = -0.7956 [-1.0100, -0.5617]`), nearly 1-for-1 in log space — while `depth_m → log_ttnb` survives cleanly (`-0.000717`).
- On `S_FILT_TRUE`, `T_MAX`, and `S_UNWEIGHTED`, `log1p_plat` turns positive on `has_pause` (`+0.0780 [+0.0086, +0.1522]`, `+0.0301 [+0.0011, +0.0644]`, `+0.0825 [+0.0162, +0.1498]`) while remaining flat on `log_pause_pos` (`S_FILT_TRUE -0.0002 [-0.3201, +0.3473]`).

### Q3 — `ind` FE vs `dive` FE carryover (`CARRYOVER_NULL_BOTH`, strong dive-FE reversal!)

On the **exact same `2,498` intra-dive pairs** across `351` pseudo-dives (`>= 2` pairs/dive):

- **`z_log_dur_k → z_log_dur_{k+1}`:**
  - `ind` FE: `+0.1212 dep[-0.0187, +0.2511]`, `day[-0.0273, +0.2632]`, `LOIO[+0.0881, +0.1534]` (note `S_UNWEIGHTED`: `+0.1879 [+0.0954, +0.2667]`).
  - **`dive` FE:** flips **strictly negative** **`-0.1423 dep[-0.2885, -0.0098]`**, `day[-0.2938, +0.0008]`, `LOIO[-0.1699, -0.0917]`.
  - Negative across every sensitivity: `S_DAY_EQ -0.1500 [-0.3078, -0.0037]`, `S_GAP_300 -0.1789 [-0.3182, -0.0449]`, `S_GAP_1200 -0.0932 [-0.2478, +0.0380]`, `S_UNWEIGHTED -0.0638 [-0.1519, +0.0121]`, and unchanged at `-0.1423` across `T60`/`T80`/`T_MAX`/`ONLY_HALF_S`.
- **Full `3×3` `ind` FE vs `dive` FE carryover matrix (`2,498` pairs):**

| Predictor → Outcome | `z_log1p_ramp_{k+1}` (`ind` / `dive`) | `z_log1p_plat_{k+1}` (`ind` / `dive`) | `z_log1p_term_{k+1}` (`ind` / `dive`) |
| --- | --- | --- | --- |
| `z_log1p_ramp_k` | `+0.1318 [+0.0443,+0.2113]` / **`-0.1186 [-0.1809,-0.0565]`** | `-0.0253` / `+0.0016` | `-0.0899` / `-0.0921` |
| `z_log1p_plat_k` | `+0.0414` / `+0.0391` | `+0.1473 [+0.0336,+0.2671]` / **`-0.0991 [-0.1925,-0.0153]`** | `+0.0025` / `-0.0899` |
| `z_log1p_term_k` | `+0.0334` / `+0.0319` | `+0.2131 [+0.1480,+0.2708]` / `+0.0739 [-0.0063,+0.1414]` | `+0.2166 [+0.1046,+0.3327]` / **`-0.0962 [-0.2599,+0.0493]`** |

- **Interpretation (mirroring Dominica `S590Z`):** The positive `ind`-FE autocorrelation from `btab.csv` (`+0.1452`) is a **dive-level state artifact**, not positive buzz-to-buzz carryover. Note that with a median of `4` buzzes per pseudo-dive, standard Nickell downward bias contributes to the negative `dive`-FE point estimates (`-0.1423`, `-0.1186`, `-0.0991`, `-0.0962`).

### Q4 — `P3` `filtBool1 == TRUE` depth-jump diagnostic (`SUBPHASE_DJUMP_NULL_OR_SHARED`)

| Sample (`fe`) | `n` | `log_ttnb` | `log1p_ramp` | `log1p_plat` | `log1p_term` | `depth_m` |
| --- | --- | --- | --- | --- | --- | --- |
| `MAIN` (`ind`) | `2,596` | **`+0.3845`** `[+0.3192,+0.4513]` | `-0.0024` | `+0.5322 [+0.2409,+0.8312]` | `+0.3962 [+0.1221,+0.6687]` | `+0.000227` |
| `S_FILT_TRUE` (`ind`) | `1,537` | **`+0.3708`** `[+0.2901,+0.4563]` | `+0.0353` | **`+0.4804`** `[+0.1284,+0.8539]` | **`+0.4068`** `[+0.1304,+0.6859]` | `+0.000029` |
| `S_FILT_TRUE` (`dive`) | `1,437` (`284` dives) | **`+0.3947`** `[+0.3226,+0.4728]` | `+0.0106` | `+0.1138 [-0.1601,+0.4250]` | `+0.2458 [-0.0592,+0.5331]` | **`-0.001917`** `[-0.0026,-0.0014]` |

Both `plat` and `term` share the `ind`-FE depth-jump signal, and **both vanish under `dive` FE** while `log_ttnb` stays rock-solid (`+0.3947`) — explaining away the prior `S2_FILT_TRUE` `P3` reversal as a between-dive depth-excursion effect.

## Sensitivities (`T60`, `T80`, `T_MAX`, `ONLY_HALF_S`)

| Check (`n = 2,596`) | `Q1` `term_s` (`dep` 95% CI) | `Q2` `has_pause` `log1p_plat` | `Q2` `log_pause_pos` `log1p_ramp` / `plat` | `Q3` `dur_dive` |
| --- | --- | --- | --- | --- |
| `T60` | `+0.0570 [-0.1345, +0.3625]` | `+0.0370 [-0.0257, +0.0970]` | `+0.1597` / `+0.0680` | `-0.1423 [-0.2885, -0.0098]` |
| `T80` | `+0.0401 [-0.1262, +0.3283]` | `+0.0329 [-0.0251, +0.0838]` | `+0.1439` / `+0.1037` | `-0.1423 [-0.2885, -0.0098]` |
| `T_MAX` | `-0.0336 [-0.1446, +0.1467]` | **`+0.0301`** `[+0.0011, +0.0644]` | `+0.1179` / `+0.1063` | `-0.1423 [-0.2885, -0.0098]` |
| `ONLY_HALF_S` | `+0.0334 [-0.1375, +0.3250]` | `+0.0330 [-0.0219, +0.0873]` | `+0.1564` / `+0.1139` | `-0.1423 [-0.2885, -0.0098]` |

## Limitations & next decisive test

1. **Reused `S101B` archive:** Same `28` deployments as the parent `btab.csv` test.
2. **Pseudo-dives vs true dives:** `gap > 600 s` defines bouts (checked at `300 s` and `1,200 s`); true pressure-derived dive boundaries (`S148M`/`S243C`) can refine `Q3`.
3. **Nickell bias:** Negative `dive`-FE lag slopes (`-0.1423`) reflect both dive-level state confounding and finite-`T` Nickell downward bias (`med = 4` buzzes/dive).
4. **No listener claim:** Single-whale tag kinematics only.
5. **Next decisive test:** Test whether `log1p_term → log_next_ibi (-0.9624)` reflects **prey capture vs aborted pursuit** using true pressure-based dive phase and `S243C` click-echo ranges, and replicate the `log1p_term → log_next_ibi` vs `log1p_ramp → pausedurl` asymmetry in Dominica `S590Z`.

## Verification

- Frozen plan commit: `eea7eeb53a` (`experiments/norway-s101b-ltab-subphases/plan.md`).
- Unit tests: `test_score.py` → **`4/4 OK`** (`1.282s`).
- Independent zero-import verifier: `check.py` → **`CHECKED 10 quantities | MAX ABS DIFF: 6.141e-15`**.
