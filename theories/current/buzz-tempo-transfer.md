# T-1400 · Cross-ocean buzz-tempo transfer unresolved; exploratory online trigger on pre-segmented Dominica buzzes held

22 December 2026 (revised 23 December 2026 after review) · `@Against61` · [#1400](https://github.com/DenisSergeevitch/whales2human/pull/1400) · Parent: [T-590 Tempo and the next pause](tempo-pause.md) (`#590`, `@weals-theater`) · [Frozen plan](../../experiments/buzz-tempo-transfer-plan.md) ([commit `793b34dd2`](https://github.com/Against61/whales2human/commit/793b34dd2)) · [Independent verification & checks](../../experiments/buzz-tempo-transfer-checks.md) · [Replay](../../experiments/README.md#cross-ocean-buzz-tempo-transfer-and-online-causal-detector)

**Summary & frozen verdicts (with review qualifications):**
1. **Primary Test 1 — Cross-ocean transfer (Dominica DSWP → Norway `S101B`, 28 male tags, 3,144 buzzes): frozen verdict `Fails transfer`, but cross-ocean transfer remains *unresolved*.** Under the pre-registered 0.5-s binned rate (`log_rate_bin05`), equal-tag MSE on $\ln(1 + \text{pause})$ changed from `1.710888` to `1.711176` (`gain = -0.000288`, `-0.02%`, 95% tag-bootstrap CI `[-0.48%, +0.54%]`, `12/28` tags improved, within-dive cyclic rotation `p = 0.9795`). Crucially, however, **`log_rate_bin05` had no predictive signal on Dominica itself** (`DSWP LOO -0.12%`, `10/20` whales, slope `-0.016`), so its failure off Norway does not settle cross-ocean transfer. The pre-registered peak-rate check (`S5`: `DSWP max_click_rate_hz → Norway rMax`, `3,676` buzzes, `28` tags) retains DSWP's slope (`-0.390`) and gives `-0.71%` with 95% CI `[-4.64%, +2.75%]` (inconclusive under the 1% rule, `rot p = 0.9940`); post-hoc, removing Norway's zero pauses (`pausedurl > 0`, `2,245` buzzes, `27` tags) yields **`+3.58%`** (`95% CI [+1.60%, +6.40%]`, `22/27` tags), though within-dive rotation still fails (`p = 0.9155`). Similarly, fitting `bin05` inside Norway alone gives `+3.97%`, which collapses under rotation (`p = 0.9465`), time-reversed placebo (`+0.0772` backward vs `+0.0699` forward), and 3D movement + prior-pause controls (`+0.44%`, `p = 0.9735`).
2. **Primary Test 2 — Exploratory online trigger on pre-segmented Dominica DSWP buzz trains ($\tau = 0.50\text{ s}$, 20 whales, 3,140 triggers): frozen verdict `Online forecast holds` (*exploratory*; pre-segmented annotated buzzes plus one appended regular click, not continuous real-time audio).** Because [T-590](tempo-pause.md) already trained on these DSWP events, this LOO-individual test is **exploratory**. Running a zero-lookahead silence detector (`g_buzz = 0.25 s`, `K_min = 10`, `tau = 0.50 s`, scoring all 45 premature internal-gap closures honestly) over each annotated buzz click train plus its single appended next regular click reduced equal-individual MSE on remaining silence ($P_{\text{rem,reg}}$) from `0.344203` to `0.322181` (**`+0.022022`, `+6.40%`**; 95% individual-bootstrap CI `[+3.83%, +9.41%]`; `16/20` whales; leave-one-individual-out `[+0.019294, +0.024156]`; within-dive rotation `p = 0.0005`; forward-minus-backward placebo `Delta = +0.022617`, 95% CI `[+0.011919, +0.035148]`, or `+0.016767`, 95% CI `[+0.009440, +0.024103]` across all `2,897` consecutive triggers). **Two key caveats:** (a) the gain depends on dropping pauses under `0.50 s` — on **all** `3,649` DSWP buzzes retrospectively, equal-individual LOO MSE changes by **`-1.92%`** (`0.403454 → 0.411188`, 95% CI `[-8.28%, +2.90%]`, `15/20` whales, driven by outlier whale `W020`; `+3.40%` on the other 19 whales); (b) `avg_depth_m` is whole-buzz mean depth and leaks future information at the `45` premature triggers, though dropping depth entirely still gives **`+6.75%`** (`0.348116 → 0.324634`, 95% CI `[+3.77%, +9.84%]`, `rot p = 0.0005`).
3. **Secondary ocean check — Azores (`S744A / S-AZORES-ECHO`, 1 whale, 27 dives):** Failed both retrospective zero-shot transfer (`-11.03%`, `105` buzzes across `24` dives, rotation `p = 0.8830`; within-Azores LOO `-4.00%`, slope `+0.019`, unchanged after prey-echo controls) and 100% blind unannotated online transfer on `CLclean` (`-192.48%` at `g_buzz = 0.25 s`, `154` triggers across `22` dives; `-11.25%` post-hoc at `g_buzz = 0.10 s`). Because all 27 dives belong to one animal, Azores is reported as a single-whale check rather than a population test.

**Scope and progress bar:** Feeding buzzes are biosonar prey pursuits and the outcome is the **same whale's** next echolocation click, not a social coda or a listener response. Consistent with [T-590](tempo-pause.md) and [T-1176](../failed/last-buzz.md), **no published discovery changes and no translation progress-bar check moves.**

---

## 1. Question, provenance, prior exposure, and reproduction guard

[T-590](tempo-pause.md) showed on Dominica tags ([S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes), Zaffina et al. 2026) that adding a buzz's log median click rate to duration, depth, pre-buzz vertical velocity and buzz order reduced out-of-sample equal-tag MSE on $\ln(1 + \text{pause})$ from `0.330244` to `0.319247` (`+3.33%`, `9/10` CETI 2024 tags, rotation `p = 0.0016`). Two open questions remained:

1. Does this fixed Dominica model transfer zero-shot to **independent populations and oceans** — high-latitude foraging males off **Norway** ([S101B](../../SOURCES.md#s101b-buzz-tables), Isojunno & Miller 2018, 28 tags; boundary-audited with [S299R](../../SOURCES.md#s299r-regular-search-trains), Isojunno et al. 2021, 15 tags) and an Eastern North Atlantic deployment off the **Azores** ([S744A](../../SOURCES.md#s744a-azores-click-trains) / [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces), Tønnesen et al. 2020, 1 whale, 27 dives)?
2. Does the Dominica forecast survive replacing retrospectively annotated buzz endpoints with a **causal silence-timeout trigger** that fires after $\tau = 0.50\text{ s}$ of silence with zero click lookahead past `t_fire`?

**Provenance and prior-exposure disclosure:** The full protocol, cohort definitions, harmonized covariates, online state machine, and decision gates were frozen in [buzz-tempo-transfer-plan.md](../../experiments/buzz-tempo-transfer-plan.md) (`793b34dd2`) and the primary scorer plus five synthetic self-tests were committed (`e7a7d0b5c`) **before downloading any external file**. One post-freeze wiring fix (`train_target_key="pause"` in `evaluate_transfer` for Sensitivity S2 and Azores 3f) and all review-driven revisions are logged in [buzz-tempo-transfer-checks.md](../../experiments/buzz-tempo-transfer-checks.md); the frozen plan and checksum manifest remain untouched. All 8 external files matched their pinned SHA-256 digests in [buzz-tempo-transfer.sha256](../../experiments/buzz-tempo-transfer.sha256).

- **Correction on Norway prior exposure (disclosed after review):** Section 3 of the frozen plan stated that zero same-whale rate–pause scores had been inspected on Norway `S101B`, citing [T-956](../failed/tempo-return.md) (`#956`, `@Shalimov04`) only as a cross-whale test. In fact, `T-956`'s **`Own rate`** column already scored each recipient whale's own 0.5-s median buzz click rate against its wait to the next regular train (`S299R`) on **four** of the 28 Norway tags (`sw17_182a`, `sw17_182b`, `sw17_186a`, `sw17_186b`; July 1 MSE `1.51880 → 1.72469` on 31 returns, July 5 MSE `3.08444 → 3.03698` on 74 returns). The other 24 Norway tags — including the 21 solitary tags scored separately in Sensitivity S4 — had no prior same-whale rate–pause scores.
- **DSWP prior exposure:** Because [T-590](tempo-pause.md) already trained on DSWP `buzz_events.csv` (and audited `buzz_clicks.csv`), Primary Test 2 (DSWP LOO online trigger) is explicitly **exploratory**, not an independent-sample confirmation.

**T-590 reproduction guard (`DSWP → CETI 2024`):** Using the unchanged weighted ridge regression ($\lambda = 0.01$, free intercept, equal group weights), `3,649` DSWP training events (`20` individuals) scored on `227` CETI 2024 events (`10` tags) reproduced T-590 to six decimal places: equal-tag MSE `0.330244 → 0.319247` (`+0.010996`, `+3.33%`, MAE `1.8955 → 1.8343 s`, Brier `> 6 s` `0.088785 → 0.085037`, slope `-0.344712`, `9/10` tags, L1O `[+0.009420, +0.013483]`, 1,999-draw rotation `p = 0.0030` and exact T-590 9,999-draw `p = 0.0016`). Dropping vertical velocity to the harmonized 3-feature baseline `BASE_HARM = [log_duration, depth_m, log_order]` preserved the transfer (`0.328987 → 0.317911`, `+3.37%`, `9/10` tags, slope `-0.342764`, `p = 0.0030`).

---

## 2. Primary Test 1 — Cross-ocean transfer (Dominica DSWP → Norway `S101B`)

### Cohort reconciliation
- **DSWP training (`log_rate_bin05`):** Of `3,686` rows in `buzz_events.csv`, `36` lack `post_buzz_pause_s` and `4` have `median(bin_rates) = 0` across complete 0.5-s bins, leaving **`3,646` training buzzes** across `20` individuals (`243` dives). (`B03168` has 10 zero-second click gaps and missing `median_click_rate_hz`, but valid 0.5-s bin counts; excluding it gives `3,645` rows and changes Norway transfer gain by `7e-5`, keeping `-0.02%`.)
- **Norway `S101B` test (`IsojunnoMiller_2018_btab.csv` + `ltab.csv`):** Of `103,294` rows in `btab.csv`, `99,579` have blank/`NA` `ind`, leaving `3,715` buzzes across `28` tags. Sequential exclusions: `-3` missing `pausedurl`, `-3` missing `depth_mean`, `-565` with `< 2` complete 0.5-s `ltab` bins (`duration == 0.5`, `clickrate > 0`) inside `[sfromtot, sfromtot + duration]`, leaving **`3,144` eligible buzzes across `28` tags (`557` dives; `425` multi-buzz dives)**.

### Main Norway results, sensitivities, and post-hoc peak-rate checks

| Test / Sensitivity | N (tags) | Equal-tag MSE (base → full) | Gain (rel %) | Pooled gain | Wins | 95% tag-boot CI (rel %) | Rot p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reference: DSWP LOO (`BASE_HARM + bin05`) | 3,646 (20) | `0.402911 → 0.403379` | `-0.000467` (`-0.12%`) | `-0.000533` | 10/20 | `[-0.30%, +0.01%]` | `0.3905` |
| **Primary: Zero-shot DSWP → Norway (`bin05`)** | **3,144 (28)** | **`1.710888 → 1.711176`** | **`-0.000288` (`-0.02%`)** | **`-0.003905`** | **12/28** | **`[-0.48%, +0.54%]`** | **`0.9795`** |
| Within-Norway LOO (`BASE_HARM + bin05`) | 3,144 (28) | `1.733168 → 1.664380` | `+0.068788` (`+3.97%`) | `-0.029245` | 15/28 | `[-2.89%, +10.89%]` | `0.9465` |
| Within-Norway LOO (full 3D motion + `prior_pause`) | 2,617 (28) | `1.387112 → 1.380949` | `+0.006163` (`+0.44%`) | `-0.000565` | 20/28 | `[-1.46%, +2.12%]` | `0.9735` |
| S1: Exclude `pausedurl == 0` (`bin05`) | 1,951 (24) | `1.986455 → 2.014070` | `-0.027616` (`-1.39%`) | `-0.020870` | 1/24 | `[-1.82%, -0.96%]` | `0.7695` |
| S2: `S299R` true next valid RC delay (`bin05`) | 880 (15) | `1.609408 → 1.607617` | `+0.001792` (`+0.11%`) | `-0.011402` | 6/15 | `[-0.66%, +1.14%]` | `0.7920` |
| S3: Quality-filtered (`filtBool1 & classified`) | 1,891 (28) | `1.616898 → 1.618691` | `-0.001793` (`-0.11%`) | `-0.003089` | 11/28 | `[-0.61%, +0.53%]` | `0.3210` |
| S4: 21 untouched solitary tags only (`bin05`) | 2,040 (21) | `1.712248 → 1.710869` | `+0.001379` (`+0.08%`) | `-0.002379` | 10/21 | `[-0.52%, +0.81%]` | `0.9395` |
| S5: Peak rate (`DSWP max_rate → Norway rMax`) | 3,676 (28) | `1.760248 → 1.772819` | `-0.012571` (`-0.71%`) | `-0.060976` | 11/28 | `[-4.64%, +2.75%]` | `0.9940` |
| S6: Non-empty 0.5-s bin DSWP training | 3,144 (28) | `1.711418 → 1.712795` | `-0.001378` (`-0.08%`) | `-0.008349` | 12/28 | `[-0.96%, +0.98%]` | `0.9775` |
| *Post-hoc:* S5 without `pausedurl == 0` (`rMax`) | 2,245 (27) | `2.624964 → 2.531060` | `+0.093904` (`+3.58%`) | `+0.055681` | 22/27 | `[+1.60%, +6.40%]` | `0.9155` |
| *Post-hoc:* S5 on `S299R` true RC delay (`rMax`) | 1,038 (15) | `1.678190 → 1.734274` | `-0.056084` (`-3.34%`) | `-0.095356` | 6/15 | `[-8.78%, +0.62%]` | `1.0000` |

- **Why the frozen verdict is `Fails transfer` yet cross-ocean transfer stays *unresolved*:**
  - Under the frozen rule, Primary Test 1 returns **`Fails transfer`** (`gain = -0.000288 <= 0`, 95% rel CI `[-0.48%, +0.54%]` strictly below `1.0%`; equal-tag MAE `12.6804 → 12.6776 s`, Brier `> 6 s` `0.304707 → 0.304544`, L1O `[-0.001875, +0.001061]`, placebo `fwd = +0.002552` vs `bwd = -0.003885`, `Delta = +0.006437 [-0.0197, +0.0341]`).
  - However, **`log_rate_bin05` had no predictive signal even on Dominica itself** (`DSWP LOO -0.12%`, `10/20` whales, trained slope `-0.0163` vs `-0.3447` for `log_rate_med`). Thus Primary Test 1 had almost no trained signal to transfer, and its failure off Norway says little by itself about cross-ocean generality.
  - Peak-rate transfer (`S5`: `DSWP max_click_rate_hz → Norway rMax`, `3,676` buzzes) **does** keep DSWP's full negative slope (`-0.3898`), yet its zero-shot CI (`-0.71%`, 95% CI `[-4.64%, +2.75%]`, `11/28` tags, `rot p = 0.9940`) spans the `1.0%` threshold and is **inconclusive** under the frozen 1% rule (`bin05`-matched subset `+0.45%`, `rot p = 0.9645`).
  - Moreover, when zero pauses (`pausedurl == 0`, including 100%-zero tags) are excluded post-hoc from `S5` (`2,245` buzzes, `27` tags), zero-shot equal-tag MSE actually **improves by `+3.58%`** (`2.624964 → 2.531060`, 95% CI `[+1.60%, +6.40%]`, `22/27` tags, placebo `Delta = +0.1101`), yet **within-dive cyclic rotation still fails (`p = 0.9155`)** and evaluating `S5` on `S299R` verified next `RC` delays reverses the sign (`-3.34%`, `6/15` tags, `rot p = 1.0000`).
- **Shared-state confounding inside Norway:** Fitting `BASE_HARM + log_rate_bin05` inside Norway gives `+3.97%` equal-tag gain (`-0.7216` slope), but pooled MSE worsens (`-0.029245`), the bootstrap CI spans zero (`[-2.89%, +10.89%]`), within-dive rotation fails (`p = 0.9465`), the time-reversed placebo predicts the *preceding* pause better than the following pause (`bwd = +0.077183` vs `fwd = +0.069929`; `Delta = -0.007255`, 95% CI `[-0.0358, +0.0185]`), and adding Norway's 3D movement (`vspeed_mean`, `log1p(odba_rms)`, `sqrt(pitch_var)`) plus `prior_log_pause` drops the gain to `+0.44%` (`rot p = 0.9735`). Within-Norway LOO on `rMax` also loses (`-0.75%`, `rot p = 0.9985`). Together, while no within-dive negative tempo–pause signal is established off Norway, the absence of raw per-click median rates in `S101B` leaves true cross-ocean transfer **unresolved**.

---

## 3. Primary Test 2 — Exploratory online trigger on pre-segmented Dominica DSWP buzzes

### Detector reconciliation (`g_buzz = 0.25 s`, `K_min = 10`, `tau = 0.50 s`)
Because DSWP releases pre-segmented buzz click trains (`buzz_clicks.csv`) and `post_buzz_pause_s` rather than continuous unsegmented dive click streams, this test appends a single next regular click at `T_reg = t[-1] + post_buzz_pause_s` to each annotated buzz and runs the zero-lookahead silence-timeout trigger over `3,686` buzzes:
- `-36` buzzes missing `post_buzz_pause_s`
- `-1` buzz with non-strict zero click intervals (`B03168`, 10 zero-second gaps; including it via `inf` reciprocal yields `3,141` triggers and LOO gain `+0.022044`)
- `516` buzzes did not trigger because `post_buzz_pause_s < 0.50 s` (`0` failed `K_min = 10`)
- **`3,133` triggered buzzes yielded `3,140` online triggers across `20` individuals (`243` dives, `242` multi-trigger dives):** **`3,095` clean closures** (`t_fire = t_end + 0.50 s`) and **`45` premature internal-gap closures** (`gap >= 0.50 s` inside a buzz, scored honestly against both `P_rem_reg` and `P_rem_any`).

### Online trigger results, sensitivities, and post-hoc controls (exploratory on DSWP)

| Test / Variant | Events / Triggers (`clean / prem`) | Equal-ind MSE (base → full) | Gain (rel %) | Pooled gain | Wins | 95% ind-boot CI (rel %) | Rot p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| *Post-hoc:* All-pause retrospective LOO (`P >= 0`) | 3,649 (all 20 whales) | `0.403454 → 0.411188` | `-0.007735` (`-1.92%`) | `+0.003609` | 15/20 | `[-8.28%, +2.90%]` | `0.0005` |
| *Post-hoc:* All-pause retro LOO excl. `W020` | 3,608 (19 whales) | `0.356261 → 0.344161` | `+0.012100` (`+3.40%`) | `+0.010141` | 16/19 | `[+1.56%, +5.29%]` | `0.0005` |
| **Primary (exploratory): `P_rem_reg` (`tau=0.50 s`)** | **3,140 (`3,095 / 45`)** | **`0.344203 → 0.322181`** | **`+0.022022` (`+6.40%`)** | **`+0.020292`** | **16/20** | **`[+3.83%, +9.41%]`** | **`0.0005`** |
| *Post-hoc:* `P_rem_reg` (`tau=0.50 s`) **without `depth_m`** | 3,140 (`3,095 / 45`) | `0.348116 → 0.324634` | `+0.023482` (`+6.75%`) | `+0.019991` | 15/20 | `[+3.77%, +9.84%]` | `0.0005` |
| *Post-hoc:* `P_rem_reg` (`tau=0.50 s`) + `prior_log_pause` | 2,557 | `0.325246 → 0.301563` | `+0.023683` (`+7.28%`) | `+0.019386` | 17/20 | `[+4.27%, +9.91%]` | `0.0005` |
| Secondary target: `P_rem_any` (`tau=0.50 s`) | 3,140 (`3,095 / 45`) | `0.341568 → 0.323352` | `+0.018216` (`+5.33%`) | `+0.013638` | 15/20 | `[+2.31%, +7.78%]` | `0.0005` |
| O3a: Clean closures only (`tau=0.50 s`) | 3,095 (`3,095 / 0`) | `0.336779 → 0.315400` | `+0.021380` (`+6.35%`) | `+0.018588` | 15/20 | `[+3.67%, +9.07%]` | `0.0005` |
| O3b: Matched retrospective (`P >= 0.50 s`) | 3,108 | `0.258133 → 0.239855` | `+0.018277` (`+7.08%`) | `+0.013801` | 15/20 | `[+3.41%, +9.79%]` | `0.0005` |
| O1a: `tau = 0.30 s, g = 0.25 s, K = 10` | 3,523 (`3,456 / 67`) | `0.456078 → 0.461416` | `-0.005339` (`-1.17%`) | `+0.005880` | 15/20 | `[-6.95%, +3.90%]` | `0.0005` |
| O1b: `tau = 1.00 s, g = 0.25 s, K = 10` | 2,889 (`2,855 / 34`) | `0.311082 → 0.270086` | `+0.040996` (`+13.18%`) | `+0.013618` | 14/20 | `[+1.64%, +23.98%]` | `0.0005` |
| O2a: `tau = 0.50 s, g = 0.2785 s, K = 10` | 3,140 (`3,095 / 45`) | `0.344248 → 0.322492` | `+0.021756` (`+6.32%`) | `+0.019675` | 16/20 | `[+3.74%, +9.19%]` | `0.0005` |
| O2b: `tau = 0.50 s, g = 0.25 s, K = 5` | 3,141 (`3,096 / 45`) | `0.344208 → 0.323214` | `+0.020993` (`+6.10%`) | `+0.019393` | 15/20 | `[+3.37%, +9.20%]` | `0.0005` |
| O2 combined (`g = 0.2785 s, K = 5`, verifier) | 3,142 (`3,096 / 46`) | `0.344677 → 0.323625` | `+0.021052` (`+6.11%`) | `+0.018956` | 15/20 | `[+3.43%, +9.03%]` | `0.0005` |

- **Primary Test 2 detail:** Equal-individual MAE improved from `2.2070` to `2.0724 s` (`-0.135 s`), Brier `> 6 s` from `0.138833` to `0.133370`, fitted slope `-0.727111` (`z = -0.145002`). Leave-one-individual-out range stayed tightly positive across all 20 whales: **`[+0.019294, +0.024156]`** (dropping dominant `W002`, `n = 418`, gave `+0.022078`; dropping `W020`, `n = 19`, gave `+0.019294`; worst individual `W019`, `n = 86`, `-0.01852`).
- **Time-reversed placebo:**
  - Physically adjacent triggered buzzes (`n = 2,557` pairs, `20` whales, primary script): `fwd = +0.025414` (slope `-0.7099`) vs `bwd = +0.002797` (slope `-0.1880`), **`Delta = +0.022617`**, 95% CI **`[+0.011919, +0.035148]`**.
  - All consecutive online triggers within dive (`n = 2,897` pairs, `20` whales, blind verifier): `fwd = +0.019342` vs `bwd = +0.002576`, **`Delta = +0.016767`**, 95% CI **`[+0.009440, +0.024103]`** (`+0.017287` excluding the 7 same-buzz pairs).
- **Mandatory disclosures (status, input scope, short pauses, and depth look-ahead):**
  1. **Exploratory status:** Because [T-590](tempo-pause.md) already trained on DSWP, all four frozen gates pass (`Online forecast holds`) as an **exploratory** check rather than an independent holdout test.
  2. **Pre-segmented input, not continuous real-time audio:** Because only annotated buzz click trains plus one appended regular click were supplied, this test checks silence-timeout closure and premature internal gaps, **not** false triggers on regular search clicking (which failed severely on unsegmented Azores `CLclean` below).
  3. **Dependence on excluding pauses `< 0.50 s`:** On **all** `3,649` DSWP buzzes retrospectively, equal-individual LOO MSE worsens (`-1.92%`, 95% CI `[-8.28%, +2.90%]`, `15/20` whales) because of outlier whale `W020` (detailed in §5.2 below). Conditioning on `pause >= 0.50 s` (retrospective O3b `+7.08%`, online Primary `+6.40%`) removes those short-pause errors.
  4. **Depth look-ahead at premature triggers:** `avg_depth_m` in `buzz_events.csv` is averaged over the entire annotated buzz, so it is unavailable at the `45` premature internal-gap closures (`1.4%` of triggers). Dropping `depth_m` completely from the baseline (`[log_duration, velocity, log_order]` vs `+ log_rate_on`, post-hoc) slightly *increases* the gain to **`+6.75%`** (`0.348116 → 0.324634`, 95% CI `[+3.77%, +9.84%]`, `15/20` whales, L1O `[+0.019466, +0.026202]`, `rot p = 0.0005`, placebo `Delta = +0.024037 [+0.011873, +0.038535]`), confirming the online gain is not carried by depth look-ahead.

---

## 4. Secondary independent ocean check — Azores (`S744A / S-AZORES-ECHO`, 1 whale)

All `27` dives belong to one tagged sperm whale (`sw17_196a`). Of `27` dives, `1` has no buzzes (Dive 16); across `26` active dives (`108` annotated buzzes), `-1` lacks any following `CLreg` (Dive 17 buzz 1, empty `CLreg`) and `-2` lack a preceding `CLreg <= buzz_start` (Dive 18 buzz 1, Dive 27 buzz 1), leaving **`105` annotated buzzes across `24` dives** (`20` multi-buzz dives). On raw unannotated `CLclean`, the blind online detector (`g_buzz = 0.25 s`, `K_min = 10`, `tau = 0.50 s`) fired `164` triggers (`-8` missing causal `CLreg_depth`, `-2` missing `P_rem_reg_blind`), leaving **`154` blind triggers across `22` dives**.

| Azores Check | N (dives) | Equal-dive MSE (base → full) | Gain (rel %) | Wins | 95% dive-boot CI (rel %) | Rot p |
| --- | --- | --- | --- | --- | --- | --- |
| 3a: Zero-shot retrospective (`DSWP → Azores`) | 105 (24) | `0.924899 → 1.026870` | `-0.101971` (`-11.03%`) | 7/24 | `[-16.81%, -5.30%]` | `0.8830` |
| 3b: Within-Azores LOO-dive (`BASE_HARM`) | 105 (24) | `0.402404 → 0.418503` | `-0.016099` (`-4.00%`) | 7/24 | `[-6.85%, -1.10%]` | `0.4825` |
| 3c: Within-Azores LOO (`+ has_prey_echo`, 55 vs 50) | 105 (24) | `0.410561 → 0.423413` | `-0.012853` (`-3.13%`) | 9/24 | `[-6.05%, -0.82%]` | `0.3680` |
| 3c2: Within-Azores LOO (`+ log_min_prey_range`) | 50 (18) | `0.508316 → 0.525934` | `-0.017618` (`-3.47%`) | 11/18 | `[-13.98%, +4.37%]` | `0.5130` |
| 3d: Zero-shot blind online (`CLclean`, `P_rem_reg_blind`) | 154 (22) | `1.009526 → 2.952682` | `-1.943155` (`-192.48%`) | 1/22 | `[-254.42%, -132.73%]` | `1.0000` |
| 3e: Zero-shot blind online (`CLclean`, `P_rem_any`) | 154 (22) | `0.877262 → 2.584171` | `-1.706910` (`-194.57%`) | 2/22 | `[-249.96%, -142.74%]` | `1.0000` |
| 3f: Zero-shot blind online (audit target `CLreg`) | 154 (22) | `0.935067 → 2.971625` | `-2.036559` (`-217.80%`) | 2/22 | `[-275.46%, -161.38%]` | `1.0000` |

On `3a`, the time-reversed placebo (`82` pairs, `20` dives) gave `fwd = -0.120413` vs `bwd = +0.011500` (`Delta = -0.131913`, 95% CI `[-0.219797, -0.043519]`). Restricting `3b`/`3c` to the `22` echo-scored dives (`103` buzzes, omitting Dives 21 and 23 where `echo_per_click` is `NaN`) gave the same negative result (`-4.18%` and `-2.95%`, `rot p = 0.8210` and `0.5015`).

---

## 5. Post-hoc diagnostics (explicitly exploratory)

All post-hoc figures below are computed reproducibly by [experiments/buzz_tempo_transfer_diagnostics.py](../../experiments/buzz_tempo_transfer_diagnostics.py):

1. **Why 0.5-s binning erased DSWP's signal (`-0.343 → -0.016`) and Simpson's reversal in Norway:**
   - On Dominica DSWP, click-weighted `median(1 / ICI)` (median `54.19 Hz`, IQR `48.82–60.00 Hz`) tracks peak rate `max_click_rate_hz` closely (`r = 0.9373`, median `60.00 Hz`) because dense fast pursuit clicks dominate click count. Time-weighted 0.5-s bin median (`log_rate_bin05`, median `36.00 Hz`, IQR `24.00–46.00 Hz`) weights slower ramp/tail intervals equally in time and correlates only `r = 0.4248` with `log_rate_med`, shrinking DSWP's LOO slope from `-0.3447` to `-0.0163` (`DSWP LOO gain -0.12%`, `10/20` whales, `rot p = 0.3905`).
   - On Norway `S101B`, decomposing the raw correlation between rate and $\ln(1 + \text{pause})$ shows **Simpson's reversal** on both metrics:
     - `log_rate_bin05` (`3,144` buzzes): pooled `r = -0.0656`, between-dive (`557` dives) **`r = -0.2116`**, **within-dive (`3,012` events) `r = +0.0383`**.
     - `log_rate_rmax` (`3,676` buzzes): pooled `r = -0.0169`, between-dive (`640` dives) `r = -0.0820`, **within-dive (`3,528` events) `r = +0.0697`**.
   - This explains why even the positive `+3.58%` zero-shot gain on `S5` without zero pauses (`2,245` buzzes, `27` tags, `22/27` wins) still fails within-dive cyclic rotation (`p = 0.9155`): any negative slope off Norway lives across dives/tags rather than within dives.

2. **Individual `W020` (`D030`) drives all-pause retro LOO (`-1.92%`), `O1a` (`tau = 0.30 s`), and `O1b` (`tau = 1.00 s`):**
   - Across the other `19` DSWP whales, median click rate is `54.26 Hz`. `W020` (`44` buzzes across `4` dives on deployment `D030`) clicks far slower (`median 34.37 Hz`, max `41.57 Hz`) with bimodal pauses (median `0.438 s`, 90th percentile `12.914 s`, baseline MSE `1.283`, ~4× typical).
   - Because the uncentered negative slope predicts `5–7 s` pauses for `W020`'s slow buzzes, including its `< 0.50 s` short pauses causes `W020` to pull equal-individual LOO negative both on **all pauses retrospectively** (`-1.92%` all 20 vs **`+3.40%`**, `16/19` whales, 95% CI `[+1.56%, +5.29%]` excluding `W020`) and at **`tau = 0.30 s`** (`-1.17%` all 20, `W020 n = 36` `gain = -0.3067`, vs `+0.010522` across the other 19 whales). Conversely, at `tau = 1.00 s`, only `W020`'s long `8–22 s` pauses remain (`n = 14`, `gain = +0.6004`), inflating the 20-whale mean from `+0.011556` (19 whales) to `+0.040996` (`+13.18%`).
   - At the frozen threshold **`tau = 0.50 s`**, the exploratory gain holds both with (`+0.022022`, `+6.40%`) and without `W020` (`+0.019294`, 19 whales), without `depth_m` (`+6.75%`), and after adding `prior_log_pause` (`+7.28%`, `rot p = 0.0005`).

3. **Why Azores `S744A` failed retrospectively (`-11%`) and blew up blind online (`-192.5%`):**
   - On annotated Azores buzzes (`105` events), Tønnesen et al.'s `CLreg` resumes almost immediately after buzz end: **median pause is `0.181 s` (IQR `0.163–0.244 s`)**, vs `2.96 s` on DSWP, `3.82 s` on CETI 2024, and `3.40 s` on Norway. Combined with slightly lower Azores buzz rates (`median 46.39 Hz` vs `54.19 Hz`), Dominica's frozen model systematically over-predicts pauses (`MAE 2.26 → 2.44 s`), and within-Azores LOO shows zero negative link (slope `+0.019`, `rot p = 0.483`).
   - Defining annotated-buzz overlap as **interval overlap** between a blind trigger's observed fast-click span `[t_start, t_last]` (`t_last = t_fire - 0.50 s`) and any of the **`108` annotated buzz spans `[buzz_start, buzz_end]`** in the same dive:
     - At the frozen threshold **`g_buzz = 0.25 s`** (`154` retained blind triggers): **`48/154` triggers had zero overlap with any annotated buzz** (`median rate 4.40 Hz`, IQR `4.13–4.82 Hz` — fast regular search trains, not feeding buzzes), while **`106/154` overlapped an annotated buzz** (`median rate 45.35 Hz`, IQR `36.30–55.19 Hz`). Extrapolating DSWP's `-0.727` slope down to `4.4 Hz` produced the `-192.48%` zero-shot MSE blow-up (and a positive `+0.3705` within-Azores LOO slope separating `45 Hz` buzzes from `4.4 Hz` search trains).
     - Tightening the detector post-hoc to **`g_buzz = 0.10 s`** (`> 10 Hz` floor) eliminated every non-buzz trigger: **all `104/104` retained blind triggers (`22` dives) overlapped an annotated buzz (`0/104` non-overlapping**, `median rate 46.61 Hz`, IQR `38.36–55.51 Hz`). Zero-shot loss fell from `-192.48%` to **`-11.25%`** (`0.7429 → 0.8265`, 95% CI `[-35.26%, +5.33%]`, `rot p = 0.3525`), matching the retrospective check, while within-Azores LOO at `g_buzz = 0.10 s` still lost (`-4.23%`, 95% CI `[-16.11%, +2.70%]`, `rot p = 0.8740`). *(An earlier draft mistakenly reported `81/154` and `31/104` non-overlapping by testing point `t_fire` against only the `105` depth-filtered buzzes; corrected after review.)*

---

## 6. Independent verification and next open test

A strictly blind verifier implemented [buzz_tempo_transfer_check.py](../../experiments/buzz_tempo_transfer_check.py) from scratch using augmented SVD/QR ridge regression without reading `buzz_tempo_transfer.py` or its outputs. Every primary metric, cohort count, sensitivity, bootstrap CI, leave-one-out range, and rotation p-value matched to six decimal places; two minor definition differences and all post-review corrections are documented in [buzz-tempo-transfer-checks.md](../../experiments/buzz-tempo-transfer-checks.md).

**What remains open:**
1. Test a **rate-gated (`g_buzz <= 0.10 s`) strictly causal online detector** (with strictly past-only depth, or without depth) on **unsegmented continuous Dominica 2024+ raw click streams** — an independent sample never used to train `T-590` — to verify whether the exploratory `+6.40%` / `+6.75%` DSWP gain survives continuous search clicking and short pauses.
2. Settle **cross-ocean transfer** on independent non-Caribbean archives that release **per-click buzz timestamps** (allowing click-weighted `median(1 / ICI)` rather than 0.5-s time bins) and test whether **within-individual rate centering** removes outlier leverage (such as `W020` / `D030`).
