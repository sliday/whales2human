# Pre-registered Plan · Does T-590's buzz-tempo pause forecast survive cross-ocean transfer and strictly real-time online detection?

Owner: `@Against61` · Branch: `research/buzz-tempo-online-transfer` · Parent: [T-590 Tempo and the next pause](../theories/current/tempo-pause.md) (`#590`, `@weals-theater`) · Frozen **before** downloading or reading any external input file.

## 1. Scientific question and scope

[T-590](../theories/current/tempo-pause.md) trained on Dominica Sperm Whale Project tags (`S590Z` DSWP 2014–2018, 3,649 buzzes, 20 whales) and reported that a faster median click rate inside a feeding buzz predicted a **shorter** post-buzz pause (`ln(1 + seconds)`) on Dominica CETI 2024 tags (227 buzzes, 10 tags; equal-tag MSE `.330244 → .319247`, −3.33%, 9/10 tags improved, within-dive cyclic rotation `p = 0.0016`).

Two decisive open questions remain untouched ([current theories index](../theories/current/README.md)):

1. **Cross-ocean independent population transfer:** Does the fixed DSWP buzz-rate model transfer zero-shot to **completely independent populations and oceans** — specifically high-latitude foraging males off **Norway** ([S101B](../SOURCES.md#s101b-buzz-tables), Isojunno & Miller 2018, 28 tags; audited with [S299R](../SOURCES.md#s299r-regular-search-trains) on 15 tags) and an Eastern North Atlantic deployment off the **Azores** ([S744A / S-AZORES-ECHO](../SOURCES.md#s744a-azores-click-trains), Tønnesen et al. 2020, 27 dives)?
2. **Strictly real-time online causal detection:** `T-590` issued its forecast at the *retrospectively annotated end of the buzz*, which requires looking into the future to know no fast click will follow. When we replace the annotated endpoint with a **strictly online causal end-of-buzz detector** firing after $\tau = 0.50\text{ s}$ of silence (with zero lookahead past $t_{\text{fire}}$, scoring premature interruptions honestly), does faster buzz click rate still predict shorter **remaining** silence on Dominica DSWP (leave-one-individual-out CV) and zero-shot on the unannotated Azores raw click stream (`CLclean`)?

**Explicit progress-bar scope:** Feeding buzzes are biosonar prey pursuits, not social codas, and the outcome is the **same whale's** next echolocation train (not a listener). Consistent with `T-590` and `T-1176`, **no translation progress-bar check moves** regardless of outcome.

## 2. Prediction vs. rival matrix

| Axis | Primary hypothesis (`H_tempo`: real-time foraging tempo link) | Rival 1 (`H_dive`: shared dive state / slow autocorrelation) | Rival 2 (`H_retro`: retrospective endpoint / annotation artifact) | Rival 3 (`H_motion`: movement, depth, or prey-range confounding) |
| --- | --- | --- | --- | --- |
| **Acoustic cue & availability** | Log click rate of current buzz, available strictly by $t_{\text{fire}} = t_{\text{last}} + \tau$ (online) or $t_{\text{end}}$ (cross-ocean table transfer). | Same buzz click rate, correlated with dive-level foraging state. | Same click rate, coupled to retrospective buzz-end cuts / internal-gap merging. | Same click rate, tracking depth, 3D maneuvering (`odba_rms`, `pitch_var`), or prey proximity (`echo`). |
| **Recipient & target** | Same tagged whale; target $y = \ln(1 + P)$ (post-buzz pause $P$ or remaining pause $P_{\text{rem}} = t_{\text{next\_reg}} - t_{\text{fire}}$). | Same target. | Same target. | Same target. |
| **Expected direction** | Negative slope on `log_rate` (faster clicks → shorter pause), equal-group MSE gain $\ge 1.0\%$. | Positive apparent gain pooled across dives, but **no asymmetry** vs predicting *preceding* pause $P_{k-1}$ and weak within-dive rotation. | Positive gain retrospectively, but **collapses** under strictly online causal trigger $t_{\text{fire}} = t_{\text{last}} + \tau$ once premature closures and $P \ge \tau$ conditioning are included. | Gain **vanishes** once Norway movement controls (`odba_rms`, `vspeed_mean`, `pitch_var`, `prior_pause`) or Azores prey-echo proximity enter the baseline. |
| **Disagreement test** | (1) Zero-shot DSWP → Norway (`28` tags) and Azores (`26` active dives); (2) Within-dive cyclic rotation + forward-minus-backward placebo $\Delta_{\text{fwd-bwd}} > 0$; (3) Strictly online causal trigger at $\tau = 0.50\text{ s}$ on DSWP LOO and blind Azores `CLclean`. | Time-reversed placebo ($P_{k-1}$ predicted by buzz $k$'s rate) + within-dive cyclic rotation. | Head-to-head comparison of retrospective vs online causal detector on identical DSWP and Azores click streams. | Within-Norway LOO-tag CV with full movement controls (`odba_rms`, `vspeed_mean`, `pitch_var`, `prior_pause`); Azores echo-adjusted sensitivity (`sw17_196a_echo.mat`). |

## 3. Data provenance, overlap audit, and prior exposure

All 8 external inputs are pinned by SHA-256 in `experiments/buzz-tempo-transfer.sha256` and kept outside the repository. **Zero bytes of any input file were downloaded or inspected before this plan commit.**

| Source ID | Collection & Population | Files | Overlap / Independence Status | Prior Exposure |
| --- | --- | --- | --- | --- |
| [S590Z](../SOURCES.md#s590z-dominica-feeding-buzzes) | Dominica DSWP (2014–2018, 20 whales, 243 dives) + CETI 2024 (10 tags, 19 dives) | `manifest.csv`, `dswp/buzz_events.csv`, `dswp/buzz_clicks.csv`, `ceti2024/buzz_features.csv` | **Training / development only** (`DSWP`); `CETI 2024` used strictly as an unmodified `T-590` reproduction guard (never tuned). | `T-590` summary numbers published in `theories/current/tempo-pause.md`. Raw DSWP click-stream online scores never computed. |
| [S101B](../SOURCES.md#s101b-buzz-tables) | Norway foraging males (Isojunno & Miller 2018, 28 tags across multiple seasons) | `Data_Sheet_1.ZIP` (`IsojunnoMiller_2018_btab.csv`, `IsojunnoMiller_2018_ltab.csv`) | **Completely independent ocean, population, and sex** from Dominica (`S590Z`). 7 paired tags (`199a/b/c, 182a/b, 186a/b`) were used for *cross-whale* tests (`T-119`, `T-153`, `T-956`); 21 solitary tags were never scored for pause prediction. | Schema verified from existing local scripts (`buzz_pause.py`, `tempo_return.py`). **Zero same-whale rate–pause scores inspected.** |
| [S299R](../SOURCES.md#s299r-regular-search-trains) | Norway 3S regular-train annotations (Isojunno et al. 2021, 15 tags overlapping `S101B`) | `Supplement_data.csv` | Same Norway tags as a subset of `S101B`; used strictly for pre-registered audit of `pausedurl == 0` boundary artifacts (`rc.start - b.end`). | Schema verified from `experiments/buzz_regular.py`. Zero rate–pause scores inspected. |
| [S744A / S-AZORES-ECHO](../SOURCES.md#s744a-azores-click-trains) | Azores (`sw17_196a`, Tønnesen et al. 2020, CC0, 1 whale, 27 dives, 108 buzzes) | `sw17_196a_data.mat`, `sw17_196a_echo.mat` | **Completely independent ocean and deployment** from Dominica and Norway. All 27 dives belong to **one whale** (caveated explicitly; dives are correlated clusters, not independent animals). | Schema verified from `count_dispersion_azores.py` and `sonar-prefix/assay.py`. **Zero post-buzz pause scores inspected.** |

## 4. Exact methods (frozen before reading inputs)

### 4.1 Model and scoring rule (exact `T-590` ridge regression)
- Target: $y = \ln(1 + P)$ for pause $P \ge 0$ s (or remaining pause $P_{\text{rem}} \ge 0$ s). Secondary binary target: $\mathbf{1}[P > 6\text{ s}]$.
- Group weights: $w_i = \frac{1}{G \cdot n_{g(i)}}$ giving equal total weight to each group $g$ (`individual_id` on DSWP; `ind` on Norway; `dive_no` on Azores) and equal weight to events within a group.
- Weighted standardization on the **training set only**: $\mu_j = \sum w_i x_{ij}$, $\sigma_j = \sqrt{\sum w_i (x_{ij} - \mu_j)^2}$, $\bar{y} = \sum w_i y_i$, $z_{ij} = (x_{ij} - \mu_j)/\sigma_j$.
- Ridge solution with free intercept and $\lambda = 0.01$ (matching `experiments/tempo_pause.py` line 110):
  $$\beta_z = (Z^\top W Z + 0.01\,I)^{-1} Z^\top W (y - \bar{y}), \qquad \hat{y} = \max\Bigl(0,\; \bar{y} + \sum_j \frac{\beta_{z,j}}{\sigma_j}(x_j - \mu_j)\Bigr).$$
- Primary score: Equal-group-weighted MSE on $\ln(1 + P)$ (`gain = MSE_base - MSE_full`; positive = `log_rate` improves forecast). Report equal-event MSE, MAE in seconds (`|expm1(pred) - P|`), binary `> 6 s` Brier score, and relative MSE reduction `100 * gain / MSE_base`.

### 4.2 Part 1 — Cross-ocean zero-shot transfer (Dominica DSWP → Norway `S101B` & Azores `S744A`)
To eliminate cross-archive sign or sensor mismatches, zero-shot transfer uses strictly sign-invariant physical covariates harmonized identically across all collections:
- **`BASE_HARM` (3 features):**
  1. `log_duration = ln(buzz_duration_s)` (requires `> 0`)
  2. `depth_m`: positive depth below surface in meters (`avg_depth_m` on DSWP; `depth_mean` on Norway `S101B`; `CLreg_depth` at the latest finite regular click `<= buzz_start` in the same dive on Azores `S744A`)
  3. `log_order = ln(1 + k)`: 1-based buzz order within dive (`buzz_order_in_dive` on DSWP; 1-based buzz index within `dive_no` on Azores; on Norway `S101B`, sort finite `sfromtot` buzzes per `ind` chronologically and start a new dive whenever `sfromtot[i] - (sfromtot[i-1] + duration[i-1]) > 600.0 s`).
- **Matched rate predictors (`FULL_HARM = BASE_HARM + [log_rate]`):**
  - **DSWP → Norway `S101B` (Primary Cross-Ocean Test):**
    - On **Norway `S101B`**: read `IsojunnoMiller_2018_btab.csv` (non-empty `ind`, finite `sfromtot`, `duration > 0`, `pausedurl >= 0`, finite `depth_mean`). Read `IsojunnoMiller_2018_ltab.csv` rows with `abs(duration - 0.5) < 1e-6` and finite `clickrate > 0`. Match complete 0.5-s bins to buzz `b` on the same `ind` using integer milliseconds (`b_start_ms <= bin_start_ms` and `bin_start_ms + 500 <= b_end_ms`), requiring `>= 2` matched full 0.5-s bins (`median(rates) > 0`). Set `log_rate_bin05 = ln(median(rates))`.
    - On **Dominica DSWP training (`buzz_clicks.csv`)**: bin each buzz's click times `t` into non-overlapping complete 0.5-s bins `0 <= floor(t / 0.5) < floor(duration / 0.5)` (`m = floor(duration / 0.5)` bins, with bin rate `count / 0.5` Hz for every complete bin including empty interior bins as `0` Hz; non-empty-bin median reported as sensitivity), requiring `m >= 2` and `median(bin_rates) > 0`. Set `log_rate_bin05 = ln(median(bin_rates))`. Fit on DSWP (`BASE_HARM` vs `BASE_HARM + log_rate_bin05`) and score **zero-shot** on all eligible Norway tags (28 tags).
  - **DSWP → Azores `S744A` (Secondary Cross-Ocean Check, 1 whale / 26 active dives):**
    - Exact `T-590` per-click median rate `log_rate_med = ln(median(1 / diff(CLbuzz)))` (requiring `>= 2` strictly increasing finite clicks and `duration = marks[-1] - marks[0] > 0`). Pause `P = min(CLreg > marks[-1]) - marks[-1]` within the same dive (omit buzzes with no following `CLreg` in the dive; report count). Fit on DSWP (`BASE_HARM` vs `BASE_HARM + log_rate_med`) and score **zero-shot** on Azores.

### 4.3 Part 2 — Strictly real-time online causal end-of-buzz forecast
Lock a deterministic finite-state click-stream detector with **zero lookahead past $t_{\text{fire}}$**:
- Primary parameters: fast-gap threshold `g_buzz = 0.25 s`, activation streak `K_min = 10` consecutive gaps `< g_buzz`, closure silence timeout **`τ = 0.50 s`**.
- State machine on strictly sorted clicks `t[0] < t[1] < ... < t[N-1]`:
  - Start `state = IDLE`, `streak = 0`, `buzz_start_idx = None`.
  - For each `j = 1 .. N-1` with `gap = t[j] - t[j-1]`:
    - If `IDLE`: if `gap < g_buzz`, set `buzz_start_idx = j - 1` when `streak == 0`, increment `streak`, and enter `ACTIVE` when `streak >= K_min`; else reset `streak = 0, buzz_start_idx = None`.
    - If `ACTIVE`: if `gap >= tau`, **FIRE ONLINE** at `t_fire = t[j-1] + tau`. Compute online features strictly from `t[buzz_start_idx : j]`: `duration_on = t[j-1] - t[buzz_start_idx]`, `rate_on = median(1 / diff(t[buzz_start_idx : j]))`, `log_rate_on = ln(rate_on)`, `log_duration_on = ln(duration_on)`. Reset `state = IDLE, streak = 0, buzz_start_idx = None`.
- **On Dominica DSWP (`buzz_clicks.csv` + `post_buzz_pause_s`, leave-one-individual-out CV across 20 whales):**
  - For each DSWP buzz with finite `post_buzz_pause_s >= 0`, form the click stream `t[0..n-1]` plus the observed next regular click at `T_reg = t[n-1] + post_buzz_pause_s` (`t[n] = T_reg`).
  - Run the state machine over `j = 1..n`. Every internal gap `>= tau` (`j < n`) fires **honestly** as a premature trigger (`is_premature = True`), while `j == n` fires iff `post_buzz_pause_s >= tau` (`is_premature = False`). Buzzes that never reach `K_min` or have `post_buzz_pause_s < tau` without an internal gap `>= tau` do not trigger (all counts reconciled!).
  - Primary online target at `t_fire`: **remaining silence until next regular click** $P_{\text{rem,reg}} = T_{\text{reg}} - t_{\text{fire}} \ge 0$. Secondary online target: **remaining silence until ANY next click** $P_{\text{rem,any}} = t[j] - t_{\text{fire}} \ge 0$.
  - Base features at `t_fire`: `log_duration_on`, `depth_m` (`avg_depth_m`), `pre_buzz_vertical_velocity_m_s`, `log_order` (online trigger count within dive, or buzz order for single-trigger buzzes; primary uses exact online trigger count `k_online` within dive!). Compare `Base` vs `Base + log_rate_on` in **leave-one-individual-out CV** (20 individuals).
- **On Azores `S744A` (`CLclean`, 100% blind unannotated dive stream, zero-shot from DSWP online model!):**
  - Run the exact same state machine on `CLclean` of each dive (ZERO buzz annotations used!).
  - When it fires at `t_fire = t[j-1] + tau`:
    - `depth_m` = latest finite `CLreg_depth` at or before `t[buzz_start_idx]` (strictly past-only).
    - `k_online` = 1-based count of online triggers so far in this dive.
    - Primary blind target `P_rem_reg_blind`: time from `t_fire` to the first click `t[m]` (`m >= j`, `m < N-1`) whose following interval `t[m+1] - t[m] >= g_buzz` (omit if none exists before dive end). Secondary targets: `P_rem_any = t[j] - t_fire` and annotated `min(CLreg > t_fire) - t_fire`.
  - Score **zero-shot** using the frozen DSWP online harmonized model (`[log_duration_on, depth_m, log_k_online]` vs `+ log_rate_on`).

### 4.4 Controls, rivals, and pre-registered sensitivities
1. **T-590 reproduction guard:** Verify exact `DSWP → CETI 2024` `.330244 → .319247` (`227` events, `10` tags) before scoring transfer targets.
2. **Within-dive cyclic rotation (`1,999` draws, seed `20261222`):** Hold the fitted model fixed and cyclically shift `log_rate` within each dive (preserving dive-level means and all base covariates). One-sided `p = (1 + sum(null_loss <= obs_loss + 1e-12)) / 2000`.
3. **Time-reversed placebo (shared dive-state rival):** On consecutive in-dive pairs `(k-1, k)` with finite pauses `(P_{k-1}, P_k)`, fit/evaluate `BASE_HARM` vs `BASE_HARM + log_rate(k)` predicting **previous pause** $P_{k-1}$ vs **following pause** $P_k$. Report `gain_fwd`, `gain_bwd`, and `Delta_fwd_bwd = gain_fwd - gain_bwd` (with tag/individual bootstrap 95% CI).
4. **Within-Norway full movement + history LOO-tag CV (28 tags):** Compare `Base_full_NO = [log_duration, depth_m, vspeed_mean, log1p(odba_rms), sqrt(pitch_var), log_order, prior_log_pause]` vs `+ log_rate_bin05` (with `odba_rms >= 0, pitch_var >= 0` finite).
5. **Pre-registered Norway sensitivities:**
   - S1: Exclude `pausedurl == 0` (removes zero-pause boundary artifacts).
   - S2: Replace `pausedurl` with true next valid `RC` train delay (`rc.start - b.end`, `ClickN >= 5`, `200 * ClickN <= rc_dur_ms`) from `S299R` (`Supplement_data.csv`) on the 15 covered tags.
   - S3: Quality-filtered subset (`filtBool1 == TRUE` AND `buzztype != NA`).
   - S4: **21 completely untouched solitary Norway tags** (excluding the 7 paired tags `sw05_199a/b/c`, `sw17_182a/b`, `sw17_186a/b`).
   - S5: Peak click rate transfer (`log(max_click_rate_hz)` on DSWP → `log(rMax)` on Norway).
6. **Pre-registered Online sensitivities:**
   - O1: Silence thresholds `τ = 0.30 s` and `τ = 1.00 s`.
   - O2: Fast-gap threshold `g_buzz = 0.2785 s` (Zaffina et al. literal rule) and `K_min = 5`.
   - O3: Clean-closure-only diagnostic vs all triggers (quantifying cost of premature interruptions) and matched retrospective vs online comparison on `P >= tau`.
7. **Pre-registered Azores prey-echo rival (`sw17_196a_echo.mat`):**
   - Compare Azores leave-one-dive-out CV with `has_prey_echo` (whether any `prey_interpol` trace overlaps `[buzz_start - 5 s, buzz_end]` or `echo_per_click > 0` during the buzz) and `log(min_prey_range_m)` (when available) added to baseline!

## 5. Frozen decision criteria

### Primary Test 1 — Cross-Ocean Transfer (Dominica DSWP → Norway `S101B`, 28 tags)
- **Minimum support:** $\ge 15$ tags and $\ge 500$ eligible buzzes (otherwise `Insufficient support`).
- **`Transfer holds`:** ALL FOUR hold:
  1. Equal-tag MSE gain $> 0$ AND relative MSE reduction $\ge 1.0\%$,
  2. 95% tag-bootstrap CI (10,000 draws, seed `20261222`) strictly $> 0$,
  3. Within-dive cyclic rotation $p \le 0.01$ (1,999 draws), AND
  4. Equal-tag gain stays $> 0$ after dropping any single tag AND forward gain exceeds backward placebo gain (`Delta_fwd_bwd > 0`) on consecutive within-dive pairs.
- **`Fails transfer`:** Equal-tag MSE gain $\le 0$ AND upper bound of 95% tag-bootstrap CI $< 1.0\%$ relative MSE gain (ruling out a $\ge 1\%$ gain), OR backward placebo gain $\ge$ forward gain with forward gain $\le 0$.
- **`Inconclusive`:** Any intermediate outcome (e.g., positive gain $< 1\%$, CI spanning $0$ and $1\%$, or fails rotation / leave-one-tag-out / forward-vs-backward check).

### Primary Test 2 — Strictly Real-Time Online Causal Forecast ($\tau = 0.50\text{ s}$, Dominica DSWP LOO-individual CV)
- **Minimum support:** $\ge 15$ individuals and $\ge 1,000$ online triggers.
- **`Online forecast holds`:** ALL FOUR hold on remaining silence to next regular click (`P_rem_reg`):
  1. Equal-individual MSE gain $> 0$ AND relative MSE reduction $\ge 1.0\%$,
  2. 95% individual-bootstrap CI strictly $> 0$,
  3. Within-dive cyclic rotation $p \le 0.01$, AND
  4. Forward gain exceeds backward placebo gain (`Delta_fwd_bwd > 0`).
- **`Fails online causal gate`:** Equal-individual MSE gain $\le 0$ with 95% CI upper bound $< 1.0\%$ relative gain, OR backward placebo gain $\ge$ forward gain with 95% CI upper bound on `Delta_fwd_bwd <= 0`.
- **`Inconclusive`:** Otherwise.

*(Azores `S744A` has 1 whale across 26 active dives, so both retrospective and blind online Azores checks are reported as pre-registered secondary single-whale ocean checks with leave-one-dive-out CIs and never decide cross-population transfer alone.)*

## 6. Pre-scoring synthetic self-tests (required to pass before reading real data)

1. **Online causality invariance:** Perturbing any click strictly after `t_fire` produces bit-for-bit identical trigger times and online features at `t_fire`.
2. **Premature-closure accounting:** Synthetic buzzes with internal gaps $\ge \tau$ trigger honestly at `t_j + tau` and report exact `P_rem_reg` and `P_rem_any`.
3. **World A (true causal tempo effect):** Planted negative slope on `log_rate` → recovers negative slope, $\ge 1\%$ MSE gain, rotation $p \le 0.01$, and `Delta_fwd_bwd > 0`.
4. **World B (shared dive-state confound):** Dive-level latent factor drives both rate and pauses with zero causal within-dive effect → within-dive rotation $p > 0.05$ and backward placebo matches forward gain.
5. **World C (pure null):** Zero rate effect → near-zero gain, rotation $p > 0.05$.

## 7. Independent verification requirement

After implementing and running the primary scorer (`experiments/buzz_tempo_transfer.py`), launch a strictly blind independent verifier subagent that receives **only** this frozen plan (never reading `buzz_tempo_transfer.py` or its outputs) to write `experiments/buzz_tempo_transfer_check.py` from scratch and cross-check every cohort count, zero-shot MSE, rotation p-value, backward placebo, online trigger count, and Azores check.
