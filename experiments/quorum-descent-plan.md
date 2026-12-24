# Frozen Plan · Quorum of Distinct Non-Wearer Callers Before Descent

Track: `[NEW]` → to be assigned `T-<PR#>` upon draft PR creation (parent track: [T01 · Dive intentions](../theories/current/dive-intention.md)).
Owner: `@meowfield` (autonomous research run using Antigravity).
Status: **Frozen before downloading or reading any S06 depth, pitch, roll, or dive-outcome file.**
Data status: **Exploratory (reused dates).** All 14 deployment dates in S19A/S06 have been examined in earlier repository analyses (W02, F04, T-474, T-514, T-446, and open PRs #128, #155, #1405). This plan fixes a distinct, non-duplicative test and records the outcome regardless of direction.

## 1. Anti-duplication audit

Before choosing this hypothesis, we audited merged theories, `theories/failed/`, `LITERATURE.md`, `discoveries/published.md`, and open PRs against `DenisSergeevitch/whales2human:main`:

| Prior work | Status | Unit & prediction moment | Cue tested | Outcome | How this test differs |
| --- | --- | --- | --- | --- | --- |
| [W02 / T-211](../theories/failed/long-return.md) | merged | 1st eligible 5-click opening per excursion | Single caller fast vs slow opening (`<500 ms`) | 20-min stay below 10 m | Single-caller tempo cue, not multi-caller quorum. |
| [T-474](../theories/current/chorus-dive.md) | merged | 60 s-gap coda bouts (`>=3` codas, 1 tag/date) | All-`1+1+3` coda *type* (callers pooled) | Dive onset `20→300 m` within `900 s` | Tests coda type, not distinct caller count; does not separate voices or use pitch/roll. |
| [T-514](../theories/current/surface-chorus.md) | merged | Wearer shallow codas (`<10 m`) | Binary: any non-focal coda in prior `30 s` (186/193 = 1) | Remaining surface time | No voice separation or caller count; near-zero no-cue contrast. |
| [T-446](../theories/current/audience-identity.md) | merged | Wearer next coda onset | Distinct unverified `Whale` role labels in prior `60 s` | Next coda is `1+1+3` | Predicts coda *type*, not descent/dive; uses local `Whale` labels (not physical IPI clusters). |
| [PR #128](https://github.com/DenisSergeevitch/whales2human/pull/128) | open draft | 10 s surface grid points (`<=10 m`), first quorum per stay | Binary `>=2` IPI-cluster voices in prior `120 s` vs `0–1` (mostly unannotated silence: 161/207 stays had 0 voices) | Reach `30 m` within `120 s` | 0/21 vs 0.67 expected; compares quorum against mostly silent/unannotated grid points; no `N_nw`/rate/pitch/roll model, no LODO forecasting, no session-swap/future-quorum controls, no `IPI > 2.72 ms` screen. |
| [PR #155](https://github.com/DenisSergeevitch/whales2human/pull/155) | open draft | Dives after `>=3 min` surface stays (78 scored) | Count of IPI-cluster voices in final `120 s` before dive vs matched earlier surface stays | Dive-anchored comparison | Only 2/78 dives had *any* annotated voice in the final `120 s` (mostly 0 vs 0 due to sparse surface annotation); no total coda count/rate control, no pitch/roll/vertical-speed model, no out-of-sample forecast. |
| [PR #1405](https://github.com/DenisSergeevitch/whales2human/pull/1405) | open | 10 joint surface departures (Norway/paired tags) | Any listed coda in last `60 s` before departure | Joint vs solo departure | Binary presence before joint departure; no multi-caller quorum count. |

**Why this test fills the remaining gap (Bousquet, Sumpter & Manser 2011, [S-BQ11](../SOURCES.md#s-bq11-quorum-calls)):**
Instead of comparing rare multi-voice windows against mostly unannotated silence (PRs #128 and #155), we condition on **coda-active pre-decision windows containing at least 2 physically non-wearer codas with valid pulse intervals (`IPI`)**. That directly tests the core Bousquet et al. prediction: *holding total coda count/rate and the listener's own kinematics constant, does splitting those same calls across more distinct non-wearer voices improve out-of-sample forecasting of descent onset?*

## 2. Question, hypothesis, and competing explanations

- **Acoustic distinction:** Number of *distinct* non-wearer voices `V_ipi` (clustered by per-coda median inter-pulse interval at `0.10 ms` tolerance, excluding non-focal codas within `0.10 ms` of the wearer's median focal IPI) in the causal trailing `W = 300 s` window `[t0 - 300 s, t0]`.
  - Pre-registered physical robustness variants (secondary, do not alter primary verdict):
    - `V_gt272`: same clustering restricted to `IPI > 2.72 ms` (above the empirical error band found in [T-748](../theories/current/audio-ipi.md)).
    - `O_overlap`: binary indicator of physical time overlap between two non-wearer codas whose median IPIs differ by `> 0.10 ms` (impossible for one whale to produce simultaneously).
    - `V_pair`: sample-size-invariant Simpson probability that two distinct clean non-wearer codas in `[t0 - 300 s, t0]` differ in median IPI by `> 0.10 ms`.
    - `V_tol15` and `V_tol20`: clustering tolerances `0.15 ms` and `0.20 ms`.
- **Caller:** Physically distinct non-wearer voices recorded on the tagged whale's acoustic tag ([S19A](../SOURCES.md#s19a-retagged-deployment)). No individual whale identity or range is claimed.
- **Recipient:** The tag wearer (`Focal == 1.0`). Attachment is bounded by W02 suspected release flags (stopping `30 s` earlier) plus an automatic trailing-surface flatline censor (`last_below_20m`).
- **Prediction time `t0`:** The exact end time of a completed clean non-wearer coda (`t0 = TsTo + sum(ICI)`), fully causal (no look-ahead waiting for bout closure). Anchors on the same tag are greedily spaced at least `60 s` apart (earliest eligible coda end starts the spacing clock).
- **Behavior and horizon:**
  - **Primary outcome `Y_dive`:** New deep-dive onset in `(t0, t0 + 900 s]` — a downward crossing from `< 20 m` to `>= 20 m` that subsequently reaches `>= 300 m` before returning above `20 m`.
  - **Secondary outcome `Y_long`:** Long excursion (`>= 1200 s` continuous stay deeper than `10 m` after `t0`, matching W02's 20-min threshold).
- **Unit of comparison:** Pre-decision shallow anchor (`depth_m < 20.0` at `t0`), grouped strictly by recording **date** (all tags deployed on the same date always share the same CV fold).
- **Expected direction:** Positive (`β_V > 0`): more distinct non-wearer voices predict higher probability of deep-dive onset within `900 s`, yielding positive out-of-sample log-loss gain `ΔLL = LL(M0) - LL(M1) > 0`.
- **Strongest competing explanations:**
  1. *Total call count / rate / acoustic excitement:* more codas yield more distinct IPI clusters by chance (`corr(V, log1p(N_nw)) ≈ 0.76–0.79` in predictor-only audit). Controlled by putting `log1p(N_nw)`, `nw_rate_per_min`, `log1p(N_own)`, and `own_called_60s` inside `M0`.
  2. *Wearer's own prior kinematics and surface recovery clock:* depth, vertical speed, pitch, roll, and time since last deep sample (`>= 100 m`) predict departure without hearing callers. Controlled by putting all of them inside `M0`.
  3. *Shared slow session / date drift:* calling group size and dive rate covary by date or encounter. Controlled by strict Leave-One-Date-Out (LODO) CV, date-equal weighting, leave-dominant-date-out refit, date-stratified permutation, cross-date session swap, within-tag IPI circular shift, future-quorum control, and past-dive time-mirror placebo.
  4. *IPI measurement errors:* [T-748](../theories/current/audio-ipi.md) showed ~22.5% non-wearer table IPI errors on `sw061b`, concentrated at `<= 2.72 ms`. Addressed via secondary cues `V_gt272` and physical overlap `O_overlap`.
  5. *Annotation coverage:* missing annotation is not silence. By requiring `>= 2` clean non-wearer codas in `[t0 - 300 s, t0]`, we compare multi-voice vs single-voice *among annotated active windows* rather than against silent gaps.

## 3. Data and overlap audit (checked before scoring)

- **Sources:**
  - [S19A](../SOURCES.md#s19a-retagged-deployment): `dswp-2014-2016-retagged-maor-2025.csv` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`), 23 tags, 14 dates (2014–2016). `sw133b` has zero `Focal` labels (157 blank) and is excluded before reading depth.
  - [S06](../SOURCES.md#s06-depth-and-posture): Jacobs et al. (2024) v2 `prh` `.mat` files (`p`, `pitch`, `roll`, `fs` at 10 Hz or 12.5 Hz) for the 22 focal-labeled tags, verified by full 64-character SHA-256. The 4 extra S06 `.mat` files (`sw15_061a`, `sw15_061c`, `sw15_090c`, `sw16_115a`) have zero rows in S19A and `DominicaCodas.csv` and are unused.
- **No non-reused Dominica dive+coda dataset exists publicly:** Verified in `LITERATURE.md` and `SOURCES.md` (Zaffina et al. S590Z has no codas; Hersh et al. S782M has no caller or start times; S04 May 2018 has no released depth/pitch/roll tags; S09 WhaleSonic has moored hydrophones with no tags). Therefore **all 14 dates are reused and this study is explicitly exploratory**.
- **Predictor-only inventory (computed BEFORE downloading any S06 `.mat` file):**
  - Across 22 focal-labeled tags on 14 dates, at `W = 300 s` spaced `>= 60 s` with `>= 2` clean non-wearer IPI codas: **200 candidate anchors** (across all depths, before depth/follow-up filtering), **12 of 14 dates** have both `V_ipi == 1` and `V_ipi >= 2`, `V_ipi` distribution `{1: 56, 2: 57, 3: 13, 4+: 74}`, `V_gt272` `{0: 16, 1: 83, 2: 51, 3: 13, 4+: 37}`, `O_overlap` `{0: 162, 1: 38}`.
  - Same-date multi-tag pairs (`sw106a/b`, `sw114a/b`, `sw119a/b`, `sw078a/b/c`, `sw090a/b`, `sw091a/b`, `sw100a/b`) always stay in the same LODO fold.

## 4. Exact eligibility, exclusions, and abstentions

1. **Tag eligibility:** Must have at least one `Focal == 1.0` coda with valid median IPI (`wearer_ref_ipi`) and a matching S06 `.mat` file with `p`, `pitch`, `roll`, `fs` in `{10.0, 12.5}`. Also require `max_usable_depth >= 300.0 m` (so the tag is capable of registering `Y_dive = 1`, avoiding T-474's `sw133b` floor bug).
2. **Release and clock-skip handling:**
   - Truncate usable record `30 s` before W02 suspected release times (`sw061b: 26830`, `sw078a: 35600`, `sw085a: 34260`, `sw090b: 32485`, `sw106a: 30655`, `sw106b: 32175`, `sw114b: 23390`, `sw119a: 33470`, `sw119b: 31620` s).
   - Also compute `last_below_20m` on the usable record; if `y == 0` and `t0 + 900 > last_below_20m`, exclude as `possible_release_followup` (avoids ghost no-dives like `sw103a` floating at the surface).
   - `sw091a` (skip at `6432 s`) and `sw078c` (skip at `16346 s`) are kept in primary and excluded post-skip in a pre-registered sensitivity.
3. **Coda parsing (no silent zero-gap filling):**
   - For each coda with `2 <= nClicks <= 41`, check `ICI1..ICI(nClicks-1)`. If all are positive, `t_end = TsTo + sum(ICI)`.
   - If any required gap is `<= 0` or missing, recover ONLY if the row holds exactly `nClicks - 1` positive values among `ICI1..ICI40` whose sum matches `Duration` within `1e-6 s` (per T-416 `--positive-gaps` audit). Otherwise mark `end_unknown` (cannot anchor; excluded from overlap calculation; still logged in exclusion counts).
   - Per-coda median IPI uses positive values `< 65535.0` across `IPI1..IPI40` in exact `Fraction` arithmetic.
   - Clean non-wearer coda: `Focal == 0.0`, valid median IPI, and `|IPI - wearer_ref_ipi| > 0.10 ms` (strictly greater in exact `Fraction` arithmetic).
4. **Anchor eligibility:**
   - Candidate: completed clean non-wearer coda ending at `t0`, spaced `>= 60.0 s` after the previously accepted candidate anchor on the same tag (regardless of depth, wait: actually evaluate spacing among *shallow* qualifying anchors OR all qualifying anchors? Fixed rule: **among all qualifying coda-active anchors (`>= 2` clean non-wearer codas in `[t0 - 300 s, t0]`), space `>= 60 s`**, then filter `depth_m < 20.0` for primary shallow cohort — simple, depth-blind selection!).
   - Must have `>= 60 s` of finite causal sensor history (`p`, `pitch`, `roll`) ending at `t0` (`k0 = floor(fs * t0 + 1e-9)`). First sample `p[0]` replaced by `p[1]` to avoid startup spike (as in T-474/T-514). Depth uses causal 5-sample median filter ending at `k`.
   - Follow-up: if any dive onset (`20→300 m`) starts in `(t0, t0 + 900 s]`, `Y_dive = 1` (requiring full observation to the `300 m` peak); otherwise require `t0 + 900 <= last_below_20m` and no unresolved incomplete crossing `>= 20 m` at end of record, else abstain as `incomplete_followup`.
   - **Primary cohort:** `depth_m < 20.0 m` at `t0`.
   - **All-depth cohort (secondary A):** all anchors regardless of `depth_m`.
   - **Not-already-descending sensitivity:** `depth_m < 20.0 m`, `v_speed_10s < 0.5 m/s`, `pitch_mean_10s > -20°`.

## 5. Models, scoring, and controls

- **Date-equal Leave-One-Date-Out (LODO) CV:** Every held-out date `d` gets all tags from date `d`. Training weights set total weight per training date equal (`w_i = n_tr / (D_tr * n_d)`). Features are standardized (`(x - μ)/σ`, `σ = 1` if constant) using training rows ONLY.
- **Estimator:** L2 ridge logistic regression minimizing `Σ w_i [log(1+e^{z_i}) - y_i z_i] + (λ/2) ||β||²` (intercept unpenalized), solved by Newton-Raphson (50 iters, tol `1e-10`), fixed **`λ = 5.0`** (with `λ ∈ {1.0, 10.0, 30.0}` sensitivities).
- **Predictors:**
  - `M0_rate` (4): `log1p(N_nw)`, `nw_rate_per_min` (`N_nw / max(span_s, 10) * 60`), `log1p(N_own)`, `own_called_60s` (`1` if any wearer coda ended in `[t0-60, t0]`).
  - `M0_kin` (8): `depth_m`, `v_speed_60s`, `v_speed_10s`, `pitch_mean_10s` (deg), `cos_roll_10s`, `sin_roll_10s`, `roll_std_10s` (circular SD, deg), `min_since_deep` (min since last sample `>= 100 m`, capped at `60.0`).
  - `M0 = M0_rate + M0_kin` (12 predictors).
  - `M1 = M0 + [log2(V_ipi)]` (13 predictors; `V_ipi >= 1` so `log2(V_ipi) >= 0`).
  - Also report `M0_rate → M0_rate + log2(V_ipi)` and `M0_kin → M0_kin + log2(V_ipi)` separately, plus `M0_compact` (6 predictors: `log1p(N_nw)`, `log1p(N_own)`, `depth_m`, `v_speed_60s`, `pitch_mean_10s`, `roll_std_10s`).
- **Primary metric:** Date-equal held-out log-loss gain `ΔLL = mean_d [mean_{i∈d} (LL(M0)_i - LL(M1)_i)]` (nats/anchor; `> 0` favors quorum model). Also report `ΔBrier`, `AUC(M0)` vs `AUC(M1)`, date-cluster bootstrap 95% CI (`10,000` draws), unpenalized / weak-ridge (`λ=0.5`) OR per doubling of `V_ipi` with date-clustered CR1 95% CI, and full per-date breakdown.
- **Required falsification controls (fixed RNG seed `20261222`):**
  1. **Within-tag IPI circular-shift null (`1,000` draws):** Keep all timestamps, `N_nw`, `N_own`, kinematics, and `Y_dive` fixed; circularly shift each tag's clean non-wearer IPI vector by a random nonzero offset `s ∈ [5, M-5]` (or `[1, M-1]` if `2 <= M <= 10`), recompute `V_ipi`, and re-run full LODO CV. Preserves each tag's voice repertoire and local voice-switching autocorrelation!
  2. **Date-stratified permutation null (`1,000` draws):** Permute `log2(V_ipi)` within each `(date, N_nw_bin)` stratum (`{2, 3–5, 6–10, 11+}`), preserving date base rates and marginal `V` vs `N_nw` relationship.
  3. **Cross-date session-swap control (`200` draws):** Replace each anchor's `log2(V_ipi)` with that of a random anchor from a *different* date in the same `N_nw_bin` (or any other date if empty), re-running full LODO CV.
  4. **Future-quorum control (`V_fut`):** Clean non-wearer `V_ipi` in `(t0 + 900 s, t0 + 1200 s]` (strictly post-horizon). Evaluated both on the subset with `>= 1` clean non-wearer coda in that future window and on the full primary cohort (`0` if empty; coverage difference by `Y_dive` reported explicitly).
  5. **Past-dive time-mirror placebo (`Y_past`):** Same `M0` vs `M1` LODO CV predicting whether a deep-dive onset occurred in `[t0 - 1200 s, t0 - 300 s)` (strictly before the cue window).
  6. **Planted-effect power analysis (`200` draws each at `OR ∈ {1.5, 2.0, 3.0, 5.0}` per doubling of `V_ipi`):** Simulate outcomes from `sigmoid(logit(clip(p_M0, 0.02, 0.98)) + ln(OR) * (log2(V_ipi) - mean(log2(V_ipi))))` and record pass rate on the primary gates (`ΔLL > 0.010`, date consistency, fold sign, leave-dominant-date-out; plus shift-null power check on 50 draws if runtime permits or analytical/permutation check).

## 6. Frozen verdict rule

**Support floor (Primary shallow cohort):**
- `>= 40` scored anchors,
- `>= 6` dates with both `V_ipi == 1` and `V_ipi >= 2`,
- `>= 10` positives (`Y_dive = 1`) and `>= 10` negatives (`Y_dive = 0`).
If the support floor is NOT met → **`INCONCLUSIVE (EVIDENCE GAP)`**.

**If the support floor IS met:**
- **`SUPPORTED (EXPLORATORY, REUSED DATES)`** iff ALL 6 pass:
  1. `ΔLL > +0.010` nats/anchor
  2. Positive `ΔLL` on `>= 70%` of informative dates (dates with both `V_ipi == 1` and `V_ipi >= 2`)
  3. Positive `log2(V_ipi)` coefficient in `>= 80%` of LODO folds
  4. `p_shift < 0.05` AND `p_perm < 0.05` AND `ΔLL_obs > p95(session_swap)`
  5. `ΔLL > 0` after dropping the single dominant date (most primary anchors) and refitting
  6. `ΔLL_obs > ΔLL_future` (on the future-quorum full-sample control) AND NOT `ΔLL_past >= ΔLL_obs`
- **`FAILED (EXPLORATORY, REUSED DATES)`** if NOT supported AND planted-effect power at `OR = 3.0` per doubling of `V_ipi` (on the primary non-null gates 1, 2, 3, 5) is `>= 80%` (or if `ΔLL <= 0` and upper bound of the date-bootstrap 95% CI is `< +0.010`).
- **`INCONCLUSIVE (LOW POWER, EXPLORATORY)`** otherwise (reporting power curve across `OR ∈ {1.5, 2.0, 3.0, 5.0}`).

No progress-bar check in `assets/progress.json` can move on reused exploratory dates regardless of verdict.

## 7. Reproducibility and derived artifacts

- `experiments/quorum_descent.py`: streams each S06 `.mat` file one at a time via Mendeley presigned zip HTTP Range (or reads `--s06-dir`), verifies full 64-character SHA-256 checksums, discards raw `.mat` immediately, prints complete audit counts/models/controls, and writes `experiments/quorum-descent-rows.tsv` (derived per-anchor scalar features and binary outcomes only; zero raw audio, sensor traces, or coordinates).
- `experiments/quorum-descent-archives.sha256`: full 64-character SHA-256 digests of every source file consumed.
- `experiments/quorum_descent_check.py`: independent zero-shared-code verification script (separate Decimal/float parsing, independent Cholesky solver, independent feature & outcome reconstruction).
- `experiments/quorum_descent_replay_table.py`: `< 5 s` offline replay reproducing every reported model score, bootstrap CI, date-stratified permutation, session-swap, and verdict directly from `experiments/quorum-descent-rows.tsv` without re-downloading archives.
