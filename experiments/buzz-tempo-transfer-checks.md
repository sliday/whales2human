# T-1400 · Verification log, post-freeze disclosure, and blind cross-check

Parent report: [T-1400 Cross-ocean buzz-tempo transfer and online trigger](../theories/current/buzz-tempo-transfer.md) · Frozen plan: [buzz-tempo-transfer-plan.md](buzz-tempo-transfer-plan.md) · Primary scorer: [buzz_tempo_transfer.py](buzz_tempo_transfer.py) · Independent blind verifier: [buzz_tempo_transfer_check.py](buzz_tempo_transfer_check.py) · Post-hoc diagnostics: [buzz_tempo_transfer_diagnostics.py](buzz_tempo_transfer_diagnostics.py).

## 1. Chronological provenance & post-freeze disclosure

1. **Frozen plan commit (`793b34dd2`):** Committed `experiments/buzz-tempo-transfer-plan.md` and `experiments/buzz-tempo-transfer.sha256` and opened draft PR [#1400](https://github.com/DenisSergeevitch/whales2human/pull/1400) before downloading any external file. Both files remain untouched.
2. **Pre-scoring primary scorer commit (`e7a7d0b5c`):** Committed `experiments/buzz_tempo_transfer.py` after all 5/5 synthetic self-tests (`--test`) passed and pushed to `fork` before downloading any external file.
3. **One post-freeze wiring bug fix (disclosed transparently):** On the first run against verified real data, `evaluate_transfer` passed `target_key="rc_pause"` to both `fit_ridge(train_rows, ...)` and `summarize_losses(test_rows, ...)`, causing `KeyError: 'rc_pause'` on Norway Sensitivity S2 (and identically for Azores 3f `target_key="rem_reg_ann"`), because DSWP training rows always store their target under `"pause"`. We added an optional `train_target_key` parameter to `evaluate_transfer` (`train_target_key="pause"` on S2 and Azores 3f). **Zero changes** were made to Primary Test 1, Primary Test 2, Azores 3a–3e, any feature definition, any exclusion rule, or any frozen decision threshold.

## 2. Synthetic self-tests (both independent implementations)

| Self-test (Section 6) | Primary (`buzz_tempo_transfer.py --test`) | Blind verifier (`buzz_tempo_transfer_check.py`) |
| --- | --- | --- |
| 1. Online causality invariance | PASS (bit-for-bit identical at `t_fire`) | PASS (bit-for-bit identical at `t_fire`) |
| 2. Premature-closure & short-pause accounting | PASS (2 triggers: 1 premature + 1 clean; short pause 0) | PASS (exact `t_fire`, `P_rem_reg`, `P_rem_any`) |
| 3. World A (true causal) | `slope_z=-0.2342`, `+27.63%`, `rot_p=0.0005`, `Delta=+0.05732` → `Online forecast holds` | `slope=-0.657`, `+35.98%`, `rot_p=0.0020`, `Delta=+0.0709` → PASS |
| 4. World B (shared dive confound) | `+16.40%`, `rot_p=0.1760`, `fwd=+0.0338 vs bwd=+0.0318` → rejected (`Inconclusive`) | `+47.96%`, `rot_p=0.9280`, `fwd=+0.1605 vs bwd=+0.1632` → rejected (PASS) |
| 5. World C (pure null) | `-0.07%`, `rot_p=0.9980` → `Fails online causal gate` | `-0.08%`, `rot_p=0.9780` → PASS |

## 3. Primary vs. strictly blind independent verifier comparison

The blind verifier (`buzz_tempo_transfer_check.py`) was written from scratch by an isolated subagent that received **only** `buzz-tempo-transfer-plan.md`, `buzz-tempo-transfer.sha256`, and the external verified input path (never inspecting `buzz_tempo_transfer.py` or its outputs). It replaced normal-equation solves with augmented SVD least squares (`np.linalg.lstsq`) cross-checked per fit against reduced QR (`max |diff| < 1e-11`).

| Metric / Test | Primary (`buzz_tempo_transfer.py`) | Blind Verifier (`buzz_tempo_transfer_check.py`) | Match status |
| --- | --- | --- | --- |
| **8/8 SHA-256 checksums** | 8/8 PASS | 8/8 PASS | Exact |
| **0. T-590 Guard (`DSWP → CETI 2024`)** | `227/10`, `0.330244 → 0.319247` (`+3.33%`), CI `[+0.004709, +0.016518]`, `rot p=0.0030` | `227/10`, `0.330244 → 0.319247` (`+3.33%`), CI `[+0.004709, +0.016518]`, `rot p=0.0030` (`0.0016` at 9,999 draws) | Exact (6 dp) |
| **DSWP `bin05` LOO** | `3,646/20`, `0.402911 → 0.403379` (`-0.12%`), `rot p=0.3905` | `3,646/20`, `0.402911 → 0.403379` (`-0.12%`), `rot p=0.3905` | Exact (6 dp) |
| **1. Primary Test 1 (`DSWP → Norway S101B`)** | `3,144/28`, `1.710888 → 1.711176`, `gain=-0.000288` (`-0.02%`), rel CI `[-0.48%, +0.54%]`, L1O `[-0.001875, +0.001061]`, `rot p=0.9795`, `Fails transfer` | `3,144/28`, `1.710888 → 1.711176`, `gain=-0.000288` (`-0.02%`), rel CI `[-0.48%, +0.54%]`, L1O `[-0.001875, +0.001061]`, `rot p=0.9795`, `Fails transfer` | Exact (6 dp) |
| **1. Norway placebo (`n_pairs=2,617`)** | `fwd=+0.002552`, `bwd=-0.003885`, `Delta=+0.006437` `[-0.019692, +0.034097]` | `fwd=+0.002552`, `bwd=-0.003885`, `Delta=+0.006437` `[-0.019692, +0.034097]` | Exact (6 dp) |
| **Within-Norway LOO (`BASE_HARM`)** | `3,144/28`, `1.733168 → 1.664380` (`+3.97%`), `rot p=0.9465`, placebo `Delta=-0.007255` | `3,144/28`, `1.733168 → 1.664380` (`+3.97%`), `rot p=0.9465`, placebo `Delta=-0.007255` | Exact (6 dp) |
| **Within-Norway LOO (full movement + prior)** | `2,617/28`, `1.387112 → 1.380949` (`+0.44%`), `rot p=0.9735` | `2,617/28`, `1.387112 → 1.380949` (`+0.44%`), `rot p=0.9735` | Exact (6 dp) |
| **Norway S1 (`pausedurl > 0`)** | `1,951/24`, `1.986455 → 2.014070` (`-1.39%`), `rot p=0.7695` | `1,951/24`, `1.986455 → 2.014070` (`-1.39%`), `rot p=0.7695` | Exact (6 dp) |
| **Norway S2 (`S299R` true RC delay)** | `880/15`, `1.609408 → 1.607617` (`+0.11%`), `rot p=0.7920` | `880/15`, `1.609408 → 1.607617` (`+0.11%`), `rot p=0.7920` | Exact (6 dp) |
| **Norway S3 (`filtBool1 & classified`)** | `1,891/28`, `1.616898 → 1.618691` (`-0.11%`), `rot p=0.3210` | `1,891/28`, `1.616898 → 1.618691` (`-0.11%`), `rot p=0.3210` | Exact (6 dp) |
| **Norway S4 (21 solitary tags)** | `2,040/21`, `1.712248 → 1.710869` (`+0.08%`), `rot p=0.9395` | `2,040/21`, `1.712248 → 1.710869` (`+0.08%`), `rot p=0.9395` | Exact (6 dp) |
| **Norway S5 (peak `max_rate → rMax`)** | `3,676/28`, `1.760248 → 1.772819` (`-0.71%`), `rot p=0.9940` | `3,676/28`, `1.760248 → 1.772819` (`-0.71%`), `rot p=0.9940` | Exact (6 dp) |
| **Norway S6 (non-empty bins DSWP)** | `3,144/28`, `1.711418 → 1.712795` (`-0.08%`), `rot p=0.9775` | `3,144/28`, `1.711418 → 1.712795` (`-0.08%`), `rot p=0.9775` | Exact (6 dp) |
| **2. Primary Test 2 (`DSWP Online tau=0.50 s`, `P_rem_reg`)** | `3,140/20` (`3,095` clean / `45` prem), `0.344203 → 0.322181`, `gain=+0.022022` (`+6.40%`), rel CI `[+3.83%, +9.41%]`, L1O `[+0.019294, +0.024156]`, `rot p=0.0005`, `Online forecast holds` | `3,140/20` (`3,095` clean / `45` prem), `0.344203 → 0.322181`, `gain=+0.022022` (`+6.40%`), rel CI `[+3.83%, +9.41%]`, L1O `[+0.019294, +0.024156]`, `rot p=0.0005`, `Online forecast holds` | Exact (6 dp) |
| **2. DSWP Online placebo** | `n=2,557` (adjacent triggered buzzes): `fwd=+0.025414`, `bwd=+0.002797`, `Delta=+0.022617` `[+0.011919, +0.035148]` | `n=2,897` (all consecutive triggers): `fwd=+0.019342`, `bwd=+0.002576`, `Delta=+0.016767` `[+0.009440, +0.024103]` | Reconciled (§4.1) |
| **2. Online `P_rem_any`** | `3,140/20`, `0.341568 → 0.323352` (`+5.33%`), `rot p=0.0005` | `3,140/20`, `0.341568 → 0.323352` (`+5.33%`), `rot p=0.0005` | Exact (6 dp) |
| **O3a / O3b (clean-only / retro `P>=0.50`)** | `3,095`: `+6.35%` (`0.0005`); `3,108`: `+7.08%` (`0.0005`) | `3,095`: `+6.35%` (`0.0005`); `3,108`: `+7.08%` (`0.0005`) | Exact (6 dp) |
| **O1a / O1b (`tau=0.30 / 1.00 s`)** | `3,523`: `-1.17%` (`0.0005`); `2,889`: `+13.18%` (`0.0005`) | `3,523`: `-1.17%` (`0.0005`); `2,889`: `+13.18%` (`0.0005`) | Exact (6 dp) |
| **O2a / O2b (`g=0.2785` / `K=5`)** | `3,140`: `+6.32%` (`0.0005`); `3,141`: `+6.10%` (`0.0005`) | `3,140`: `+6.32%` (`0.0005`); `3,141`: `+6.10%` (`0.0005`) | Exact (6 dp) |
| **3a. Azores zero-shot retro** | `105/24`, `0.924899 → 1.026870` (`-11.03%`), `rot p=0.8830`, placebo `Delta=-0.131913` (`n=82`) | `105/24`, `0.924899 → 1.026870` (`-11.03%`), `rot p=0.8830`, placebo `Delta=-0.131913` (`n=82`) | Exact (6 dp) |
| **3b. Within-Azores LOO** | `105/24`, `0.402404 → 0.418503` (`-4.00%`), `rot p=0.4825` | `105/24`, `0.402404 → 0.418503` (`-4.00%`), `rot p=0.4825` | Exact (6 dp) |
| **3c / 3c2. Azores prey-echo controls** | `has_prey_echo`: `105/24`, `-3.13%` (`0.3680`); `log_min_prey_range`: `50/18`, `-3.47%` (`0.5130`) | `has_prey_echo`: `105/24`, `-3.13%` (`0.3680`); `log_min_prey_range`: `50/18`, `-3.47%` (`0.5130`) | Exact (6 dp) |
| **3d. Azores blind online (`P_rem_reg_blind`)** | `154/22`, `1.009526 → 2.952682` (`-192.48%`), `rot p=1.0000` | `154/22`, `1.009807 → 2.954413` (`-192.57%`), `rot p=1.0000` | Reconciled (§4.2) |
| **3e / 3f. Azores blind (`P_rem_any` / `CLreg`)** | `154/22`, `-194.57%` / `-217.80%`, `rot p=1.0000` | `155/23`, `-175.89%` / `-197.19%`, `rot p=1.0000` | Reconciled (§4.2) |

## 4. Exact reconciliation of the two minor definition differences

1. **DSWP Online time-reversed placebo pair count (`2,557` vs `2,897`):** In `buzz_tempo_transfer.py`, a non-triggered short-pause buzz (`pause < 0.50 s`, `516` events) resets `prev_rem_reg = NaN`, keeping only physically adjacent buzzes that both triggered (`2,557` pairs: `Delta = +0.022617`, 95% CI `[+0.011919, +0.035148]`). In `buzz_tempo_transfer_check.py`, every consecutive online trigger `(k_on - 1, k_on)` within a dive is paired (`2,897` pairs: `Delta = +0.016767`, 95% CI `[+0.009440, +0.024103]`; `2,890` distinct-buzz pairs: `Delta = +0.017287`). Both definitions pass with 95% CIs strictly above zero and leave the frozen verdict unchanged.
2. **Azores blind online `k_online` increment and `154` vs `155` on secondary targets (`3d`, `3e`, `3f`):** On `CLclean`, `8` raw triggers occurred before the first `CLreg` in a dive (`drop_no_prior_depth`). `buzz_tempo_transfer.py` incremented `k_on` over retained triggers and evaluated `3e`/`3f` on the `154`-trigger `3d` table (`22` dives), whereas `buzz_tempo_transfer_check.py` incremented `k_on` over all raw online triggers (shifting `3d` MSE by `0.0017`, `-192.48%` vs `-192.57%`) and retained `1` extra dive-end trigger (`155` triggers across `23` dives) that lacked `P_rem_reg_blind` but had `P_rem_any` and annotated `CLreg > t_fire`. Both implementations show the exact same `-176%` to `-218%` failure and `rot p = 1.0000`.

## 5. Post-review revisions and reproducible diagnostics (2026-12-23)

Following maintainer review on [#1400](https://github.com/DenisSergeevitch/whales2human/pull/1400) (`PRR_kwDOWam1Nc8AAAABgTSe1g`), we preserved the frozen plan and primary scripts untouched, committed [experiments/buzz_tempo_transfer_diagnostics.py](buzz_tempo_transfer_diagnostics.py) to make every post-hoc check reproducible, and made five revisions:

1. **Test 1 framing & Norway peak-rate checks:** Kept frozen verdict `Fails transfer` for `log_rate_bin05` while stating clearly that cross-ocean transfer remains **unresolved**, because `log_rate_bin05` had no gain on Dominica itself (`-0.12%`, `10/20` whales), peak-rate `S5` (`-0.71%`, 95% CI `[-4.64%, +2.75%]`) is inconclusive under the 1% rule, and post-hoc `S5` excluding `pausedurl == 0` gives `+3.58%` (`2.624964 → 2.531060`, 95% CI `[+1.60%, +6.40%]`, `22/27` tags) while still failing within-dive rotation (`p = 0.9155`; `S5` on `S299R` true RC delay `-3.34%`, `rot p = 1.0000`).
2. **Test 2 wording, exploratory label & all-pause retro LOO:** Removed "real-time" from the title and verdict, stating explicitly that Test 2 runs on **pre-segmented annotated DSWP buzzes plus one appended regular click** and is **exploratory** (since `T-590` trained on DSWP). Added all-pause retrospective DSWP LOO (`3,649` buzzes, `20` whales: `0.403454 → 0.411188`, **`-1.92%`**, 95% CI `[-8.28%, +2.90%]`, `15/20` whales; `+3.40%` on the 19 whales excluding `W020`), documenting that the `+6.40%` online gain depends on dropping pauses `< 0.50 s`.
3. **Azores overlap audit bug fixed and committed:** Replaced the earlier unversioned point-in-filtered-buzz check (`81/154`, `73/104`) with exact interval overlap of `[t_start, t_last]` against all `108` annotated `[buzz_start, buzz_end]` spans in [buzz_tempo_transfer_diagnostics.py](buzz_tempo_transfer_diagnostics.py): **`48/154` non-overlapping** (`median 4.40 Hz`) and `106/154` overlapping (`median 45.35 Hz`) at `g_buzz = 0.25 s`, and **all `104/104` overlapping (`0/104` non-overlapping)** at `g_buzz = 0.10 s`.
4. **Prior exposure disclosure (`T-956`):** Disclosed in the report and ledgers (without editing the frozen plan) that [T-956](../theories/failed/tempo-return.md) (`#956`, `@Shalimov04`) previously scored `Own rate` (0.5-s median buzz rate vs `S299R` regular-train wait) on four of the 28 Norway tags (`sw17_182a/b`, `sw17_186a/b`).
5. **Depth look-ahead disclosure:** Disclosed that whole-buzz `avg_depth_m` is unavailable at the `45` premature internal-gap closures in Test 2, and added the depth-free LOO check in `buzz_tempo_transfer_diagnostics.py`: dropping `depth_m` gives `0.348116 → 0.324634` (**`+6.75%`**, 95% CI `[+3.77%, +9.84%]`, `15/20` whales, L1O `[+0.019466, +0.026202]`, `rot p = 0.0005`, placebo `Delta = +0.024037`).
