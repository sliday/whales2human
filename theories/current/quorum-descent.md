# T-1416 · Non-wearer pulse-interval clusters before descent (Bousquet et al. 2011 quorum test)

**Verdict: Inconclusive (low power, exploratory, reused dates) on the shallow cohort; no forecast gain in a mixed all-depth cohort.** Conditioning on coda-active shallow windows (`depth < 20 m`, at least two clean non-wearer codas with valid pulse intervals in the trailing `300 s`, spaced `>= 60 s`), counting non-wearer **pulse-interval clusters** `V_ipi` (clustered at exact `0.10 ms` IPI tolerance, excluding codas within `0.10 ms` of the wearer's median focal IPI) did **not** improve out-of-sample forecasting of deep-dive onset (`20 → >= 300 m` within `900 s`) beyond total coda count/rate and wearer kinematics (`depth`, vertical speed, `pitch`, `roll`, time since last `>= 100 m`). Across **92 shallow anchors on 8 dates** (`7` informative dates with both `V_ipi = 1` and `V_ipi >= 2`; `38` dives; `21/92` fail the not-already-descending rule), leave-one-date-out log-loss changed from `0.86445` to `0.87551` (`ΔLL = −0.01106`, date-bootstrap 95% CI `−0.08091` to `+0.05442`), and the fitted slope for `log2(V_ipi)` was **negative in 8 of 8 folds** (weak-ridge OR `0.465`, CR1 date-clustered 95% CI `0.158–1.368`). Across **all depths (`n = 189`, `14` dates)**, where `97` anchors are already at `>= 20 m` and `72` of those are already inside a dive reaching `>= 300 m`, adding `log2(V_ipi)` produced **no forecast gain in a mixed cohort** (`LL 0.42706 → 0.44597`, `ΔLL = −0.01891`, CI `−0.04637` to `−0.00259`, within-tag IPI shift `p = 0.9950`); because most anchors in that cohort are not pre-departure, this result does not test or retire departure quorum. **Post hoc**, applying the exact same clustering, window, and spacing to the wearer's own codas (`Focal == 1.0`, true caller count `= 1`) still produces `>= 2` pulse-interval clusters in **`45/189` windows (`23.8%`)** and **`33/77` windows (`42.9%`)** with `>= 11` codas; therefore `V_ipi` measures pulse-interval clusters rather than distinct callers, and **a null result for pulse-interval clusters does not test the number of distinct callers.**

[Frozen plan (commit `79e6c76a5`, before reading any S06 `.mat` file; unchanged)](../../experiments/quorum-descent-plan.md) · [Primary scorer (unchanged)](../../experiments/quorum_descent.py) · [Zero-shared-code checker](../../experiments/quorum_descent_check.py) · [Post-hoc check script](../../experiments/quorum_descent_posthoc.py) · [Offline replay](../../experiments/quorum_descent_replay_table.py) · [Derived table](../../experiments/quorum-descent-rows.tsv) · [SHA-256 manifest](../../experiments/quorum-descent-archives.sha256) · [PR #1416](https://github.com/DenisSergeevitch/whales2human/pull/1416) · @meowfield · parent [T01](dive-intention.md) · sources [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture), [S-BQ11](../../SOURCES.md#s-bq11-quorum-calls)

## Why this does not duplicate earlier tests

| Prior work | Difference from T-1416 |
| --- | --- |
| [W02 / T-211](../failed/long-return.md) | Single-caller fast five-click opening (`<500 ms`), not a pulse-interval cluster count. |
| [T-474](chorus-dive.md) | Tests `1+1+3` coda *type* with callers pooled; no IPI clustering, pitch, or roll. |
| [T-514](surface-chorus.md) | Binary "any non-focal call in 30 s" at wearer surface calls (186/193 = 1); no cluster count. |
| [T-446](audience-identity.md) | Predicts `1+1+3` coda *type* from unverified local `Whale` labels, not dive onset from pulse-interval clusters. |
| [PR #128](https://github.com/DenisSergeevitch/whales2human/pull/128) | Forward 10 s grid points vs mostly unannotated silence (161/207 stays had 0 clusters; 0/21 dives vs 0.67 expected); no rate/kinematics model or session-swap/future controls. |
| [PR #155](https://github.com/DenisSergeevitch/whales2human/pull/155) | Dive-anchored 2 min window where only 2/78 dives had *any* annotated non-wearer coda; no count/rate or pitch/roll model. |
| [PR #1405](https://github.com/DenisSergeevitch/whales2human/pull/1405) | Binary coda presence before 10 joint surface departures; no quorum count. |

By conditioning on `>= 2` clean non-wearer codas in `[t0 − 300 s, t0]`, T-1416 compares multi-cluster windows against single-cluster windows **within annotated active periods** rather than against unannotated silence. All 14 S19A/S06 dates have been examined in earlier repository studies, so this analysis is **exploratory (reused dates)**; no progress-bar check moves.

## Funnel, depth split, and plan reconciliation

- S19A rows read: `3,933` (`3,919` valid gap sums, `11` recovered via T-416 `Duration`-matched positive gaps, `3` unknown end).
- `1` tag skipped before depth loading: `sw133b` (zero `Focal` labels).
- Non-wearer exclusions: `2` unknown end, `4` missing IPI, `840` within `0.10 ms` of the wearer's median focal IPI (exact `Fraction` arithmetic).
- Candidate coda-active anchors (`>= 2` clean non-wearer codas in trailing `300 s`, spaced `>= 60 s`): **`197`** (`1,225` too close, `85` `< 2` clean non-wearer codas; `V_ipi` `{1: 57, 2: 57, 3: 11, 4+: 72}`).
- Sensor exclusions: `6` outside sensor history, `2` possible release follow-up (`t0 + 900 s > last_below_20m`).
- Scored: **`189` all-depth anchors across `14` dates** (`59` dives):
  - **Shallow (`depth < 20 m`): `92` anchors across `8` dates** (`38` dives, `54` non-dives, `7` informative dates):
    - **`71`** pass the not-already-descending rule (`v_speed_10s < 0.5 m/s` and `pitch_mean_10s > −20°`; `27` dives).
    - **`21`** (`21/92`) fail the not-already-descending rule (`v_speed_10s >= 0.5 m/s` or `pitch_mean_10s <= −20°`; `11` dives).
  - **Deep (`depth >= 20 m`): `97` anchors** (`21` with `Y_dive = 1`, `76` with `Y_dive = 0`):
    - **`72` of `97`** are **already inside a dive that reaches `>= 300 m`** (`49` before peak / descending or at bottom, `23` after peak / ascending; `15` have `Y_dive = 1` for a *subsequent* dive starting within `900 s` after resurfacing).
    - **`25` of `97`** are inside a `>= 20 m` excursion peaking `< 300 m` (`6` with `Y_dive = 1`).
    - **`0` of `97`** are in an incomplete end-of-record `>= 20 m` excursion.

All `23` source SHA-256 digests (`S19A` + `22` `S06` `.mat` files) matched existing repository manifests identically; see [quorum-descent-archives.sha256](../../experiments/quorum-descent-archives.sha256).

### Reconciliation with the frozen plan (left unchanged)

1. **Why the frozen plan lists `200` candidates while the run produced `197`:** The predictor-only inventory in [plan section 3](../../experiments/quorum-descent-plan.md) (line 55) used IEEE-754 binary `float` arithmetic, whereas the frozen scorer ([quorum_descent.py](../../experiments/quorum_descent.py)) and independent checker ([quorum_descent_check.py](../../experiments/quorum_descent_check.py)) used exact `Fraction` / `Decimal` arithmetic as specified in plan section 4, item 3. In S19A, **`19` non-wearer codas** differ from their tag wearer's median focal IPI by *exactly* `0.10 ms` (`1/10`). In binary float, `abs(ipi - ref)` evaluates to `0.10000000000000009 > 0.10`, letting those `19` boundary codas past the wearer-exclusion screen and yielding `200` candidates (`V_ipi`: `{1: 56, 2: 57, 3: 13, 4+: 74}`, `V_gt272`: `{0: 16, 1: 83, 2: 51, 3: 13, 4+: 37}`, `O_overlap`: `{0: 162, 1: 38}`). Exact rational arithmetic excludes all `19` boundary codas and yields **`197`** candidates (`V_ipi`: `{1: 57, 2: 57, 3: 11, 4+: 72}`, `V_gt272`: `{0: 16, 1: 86, 2: 48, 3: 12, 4+: 35}`, `O_overlap`: `{0: 159, 1: 38}`; `sw085a`: `20 → 18`, `sw090b`: `18 → 17`). Reproduced in [quorum_descent_posthoc.py](../../experiments/quorum_descent_posthoc.py).
2. **Which spacing rule in plan line 71 applied:** Plan section 4, item 4 (line 71) contains an unfinished drafting aside ("wait: actually evaluate...") followed by the bold fixed rule. The frozen scorer ([quorum_descent.py](../../experiments/quorum_descent.py#L481-L492)) applied the **depth-blind qualifying-anchor spacing rule**: clean non-wearer codas sorted by `(t_end, t0, line)` are skipped if `t_end - last_anchor_t0 < 60.0 s`, then checked for `>= 2` clean non-wearer codas in `[t_end − 300.0 s, t_end]` (with `t0 <= t_end`), and `last_anchor_t0` is updated only when a qualifying anchor is accepted. Filtering to `depth_m < 20.0 m` for the primary shallow cohort happens *after* this depth-blind `60 s` spacing.

### Post-hoc one-caller control (why `V_ipi` does not count distinct callers)

After scoring (requested during PR #1416 review and verified in [quorum_descent_posthoc.py](../../experiments/quorum_descent_posthoc.py)), we applied the exact same `0.10 ms` clustering, `300 s` causal window, `60 s` greedy spacing, and `>= 2` codas rule to the **tag wearer's own codas** (`Focal == 1.0`, where the true number of callers is `1`) across the `22` focal-labeled tags (`21` tags / `14` dates contributed windows).

| Wearer window size (`N`) | Windows | `V_ipi >= 2` (`0.10 ms`) | `V_tol15 >= 2` | `V_tol20 >= 2` | `V_gt272 >= 2` | `O_overlap = 1` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `N = 2` | 86 | 3 / 86 (3.5%) | 2 / 86 | 2 / 86 | 3 / 86 | 0 / 86 |
| `N = 3–5` | 6 | 3 / 6 (50.0%) | 3 / 6 | 2 / 6 | 2 / 6 | 0 / 6 |
| `N = 6–10` | 20 | 6 / 20 (30.0%) | 5 / 20 | 4 / 20 | 5 / 20 | 0 / 20 |
| `N >= 11` | 77 | **33 / 77 (42.9%)** | 25 / 77 | 19 / 77 | 31 / 77 | 0 / 77 |
| **All (`>= 2` codas)** | **189** | **45 / 189 (23.8%)** | **35 / 189** | **27 / 189** | **41 / 189** | **0 / 189** |

On one whale alone, `V_ipi` produces `>= 2` pulse-interval clusters (`{1: 144, 2: 31, 3: 10, 4+: 4}`) in **`45/189` windows (`23.8%`)** and **`33/77` windows (`42.9%`)** with `>= 11` codas purely from within-whale IPI measurement spread — spread that within-tag circular IPI shifts preserve. By contrast, physically simultaneous overlap `O_overlap` occurred in **`0/189` wearer windows** because one whale cannot produce two overlapping codas at once. Consequently, `V_ipi` counts **pulse-interval clusters**, not distinct callers, and **a null result for pulse-interval clusters does not test the number of distinct callers.**

### Shallow cohort breakdown by date (`depth < 20 m`)

| Date | Anchors | Dives / n | `V_ipi = 1` | `V_ipi >= 2` |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1 | 1/1 | 0/0 | 1/1 |
| 2014-04-29 | 5 | 3/5 | 0/1 | 3/4 |
| 2015-03-02 | 22 | 6/22 | 2/2 | 4/20 |
| 2015-03-19 | 13 | 4/13 | 1/2 | 3/11 |
| 2015-03-26 | 17 | 5/17 | 0/2 | 5/15 |
| 2015-03-31 | 25 | 12/25 | 3/8 | 9/17 |
| 2015-04-01 | 3 | 3/3 | 2/2 | 1/1 |
| 2015-04-10 | 6 | 4/6 | 2/2 | 2/4 |
| **Total** | **92** | **38/92** | **10/19 (52.6%)** | **28/73 (38.4%)** |

Descriptively (not adjusted for kinematics or rate), dive onset occurred after `10/19` (`52.6%`) at `V_ipi = 1`, `15/31` (`48.4%`) at `V_ipi = 2`, `3/5` (`60.0%`) at `V_ipi = 3`, and `10/37` (`27.0%`) at `V_ipi >= 4` (median `N_nw`: `2, 2, 9, 19`). For physically simultaneous overlapping non-wearer codas (`O_overlap`, `|ΔIPI| > 0.10 ms`), shallow dives followed `3/19` (`15.8%`) overlapping windows vs `35/73` (`47.9%`) non-overlapping windows.

## Out-of-sample LODO CV and falsification controls

Models use date-equal ridge logistic regression (`λ = 5.0`), training-only standardization, and strict Leave-One-Date-Out folds keeping all tags on the same date together.

| Cohort | `n` (dates / info) | `LL(M0)` → `LL(M1)` | `ΔLL` (date-equal) | `ΔBrier` | Info dates up | Coef `> 0` folds | Reading |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary: shallow `< 20 m`, `Y_dive`** | 92 (8 / 7) | 0.86445 → 0.87551 | **−0.01106** | −0.00195 | 4/7 | **0/8** | **Inconclusive (low power)** |
| Secondary A: all depths (`92 < 20 m`, `97 >= 20 m`, `72` inside `>= 300 m` dives) | 189 (14 / 11) | 0.42706 → 0.44597 | −0.01891 | −0.00626 | 1/11 | 3/14 | **No forecast gain in a mixed cohort** |
| Secondary B: not descending (`< 20 m`, `v10 < 0.5`, `pitch > −20°`) | 71 (8 / 6) | 0.91659 → 0.91782 | −0.00123 | +0.00219 | 3/6 | 0/8 | Inconclusive (low power) |
| Secondary C: shallow, `Y_long` (`>= 20 min` below `10 m`) | 92 (8 / 7) | 0.54197 → 0.53084 | +0.01113 | +0.00460 | 5/7 | **0/8** | Inconclusive (opposite sign) |
| Secondary D: shallow, 1 tag/date | 67 (6 / 5) | 0.86142 → 0.87056 | −0.00914 | −0.00177 | 3/5 | 0/6 | (descriptive) |
| Secondary E: shallow, post-skip removed | 89 (7 / 6) | 1.02497 → 1.04422 | −0.01925 | −0.00620 | 3/6 | 0/7 | (descriptive) |

*Note on Secondary A (all depths):* The frozen primary script printed `FAILED (EXPLORATORY, REUSED DATES)` for Secondary A under its generic `ΔLL <= 0` and CI-upper `< +0.010` rule. That label does **not** test or retire departure quorum because `97/189` anchors are at `>= 20 m` and `72/97` are already inside a dive reaching `>= 300 m`. The accurate reading is **no forecast gain in a mixed cohort**.

* **Do not confuse negative-slope `ΔLL > 0` with quorum support.** On `Primary`, `M0_rate` (`+0.01012`), `M0_kin` (`+0.02821`), `M0_compact` (`+0.00296`), `λ = 30.0` (`+0.01432`), `V_gt272` (`+0.00881`), `O_overlap` (`+0.03914`), `V_tol15` (`+0.02877`), `V_tol20` (`+0.04851`), and Secondary C `Y_long` (`+0.01113`, OR `0.422`, CR1 95% CI `0.183–0.973`, shift `p = 0.0439`, perm `p = 0.0519`, swap `p = 0.1045`) all had **`0/8` positive folds**: more pulse-interval clusters (and overlap) pointed toward *fewer* imminent deep dives or long excursions, opposite to the Bousquet et al. (2011) departure-quorum direction. Nine of the 12 `Y_long = 1` anchors come from just two dates (`2015-03-02`: 6, `2015-04-01`: 3; `0/25` on `2015-03-31`).
* **Primary falsification controls (`n = 92`):**
  * Leave dominant date (`2015-03-31`) out: `ΔLL = +0.03325` (still negative slope).
  * Within-tag IPI circular shift (`1,000` draws): null median `+0.01042`, p95 `+0.07753`, **`p = 0.7892`**.
  * Date × `N_nw` bin permutation (`1,000` draws): null median `−0.00315`, p95 `+0.03342`, **`p = 0.6603`**.
  * Cross-date session swap (`200` draws): null median `−0.00821`, p95 `+0.03510`, **`p = 0.5920`**.
  * **Future-quorum control (`+900..+1200 s`):** Full-sample `ΔLL = +0.10667` — nearly 10× larger than the pre-decision cue. This is a diving-coverage artifact: future non-wearer codas were present in only **`5%` (`2/38`) of `Y_dive = 1`** windows vs **`46%` (`25/54`) of `Y_dive = 0`** windows because diving whales move underwater. On the non-empty future subset (`n = 27`), `ΔLL = −0.00790`.
  * **Past-dive time-mirror placebo (`[t0 − 1200, t0 − 300)`):** `y_past = 0` on all `72` covered shallow anchors (`158` all-depth anchors), because whales near the surface rarely began a `300 m` dive `5–20 min` earlier; the mirror score is therefore undefined (`nan`). (As noted in review, an undefined mirror placebo should be treated as inconclusive rather than passing Gate 6; here Gate 6 already failed on the future-quorum control.)
  * **Planted-effect power (frozen script checked gates 1, 2, 3, 5 only):** `OR = 1.5: 0.24`, `OR = 2.0: 0.34`, **`OR = 3.0: 0.56`**, **`OR = 5.0: 0.80`**. (Computing full power across all six gates would lower these estimates further.) Because power at `OR = 3.0` is below `80%` and the date-bootstrap CI upper bound (`+0.05442`) exceeds `+0.010`, the frozen primary verdict is `INCONCLUSIVE (LOW POWER, EXPLORATORY)`.
  * **Ridge calibration diagnostic:** With `12` features on `92` shallow rows and date-equal weights (giving `1`- and `3`-row dates full weight), `λ = 5.0` overfits (`LL(M0) = 0.86445`, `AUC = 0.390`). Regularizing more strongly lowered `LL(M0)` (`λ = 1: 0.94866`, `λ = 5: 0.86445`, `λ = 10: 0.82638`, `λ = 30: 0.77320`). On the mixed all-depth cohort (`n = 189`), `M0` calibrated cleanly (`LL = 0.42706`, `AUC = 0.720`) and adding `log2(V_ipi)` produced no forecast gain (`−0.01891`, CI `−0.04637` to `−0.00259`).
* **Frozen primary gates:** `G1=False`, `G2=False`, `G3=False`, `G4=False`, `G5=True`, `G6=False`.

## Independent verification

- Zero-shared-code implementation ([quorum_descent_check.py](../../experiments/quorum_descent_check.py)) using `Decimal` arithmetic, sliding-window causal 5-sample median, and a Cholesky-based Newton solver reproduced **`189/189` anchors (`92` shallow) with `0` mismatches** and identical 5-decimal LODO scores (`Primary`: `0.86445 → 0.87551`, `ΔLL = −0.01106`, `0/8` positive folds; `All depths`: `0.42706 → 0.44597`, `ΔLL = −0.01891`, `3/14` positive folds).
- Post-hoc verification script ([quorum_descent_posthoc.py](../../experiments/quorum_descent_posthoc.py)) reproduces the one-caller wearer control (`45/189` windows with `V_ipi >= 2`; `33/77` at `N >= 11`; `0/189` `O_overlap`), the `200` (binary float) vs `197` (exact `Fraction`) candidate reconciliation (`19` exact-`0.10 ms` boundary codas), and the `189`-anchor depth/dive split (`92` shallow [`71` not-descending, `21` failing not-descending], `97` at `>= 20 m` [`72` already inside `>= 300 m` dives, `25` in `< 300 m` excursions]).
- Offline table replay ([quorum_descent_replay_table.py](../../experiments/quorum_descent_replay_table.py)) reproduces all LODO metrics, bootstrap CIs, permutations, swaps, secondary cues, and the shallow/deep split from [quorum-descent-rows.tsv](../../experiments/quorum-descent-rows.tsv) without re-downloading S06 or S19A.

## Limits and next decisive test

**Later audit** · [#2089](https://github.com/DenisSergeevitch/whales2human/pull/2089) · [Does actual overlap add information?](../failed/overlap-packing.md) Only 12 of these 92 shallow windows could switch overlap status when durations and pulse measurements cycled across fixed end times. The planned incremental forecast failed.

- **Pulse-interval clusters do not establish caller count:** As shown in the post-hoc one-caller check (`45/189` wearer windows split into `>= 2` clusters, `33/77` at `>= 11` codas), `V_ipi` can grow from measurement spread within a single whale. In addition, [T-748](audio-ipi.md) showed ~22.5% of non-wearer table IPIs at `<= 2.72 ms` on `sw061b` contain errors. Therefore a null result for `V_ipi` does **not** test the number of distinct callers, and departure quorum remains open rather than failed or retired.
- **Reused dates, pre-descent contamination, and low power:** Only `8` dates contributed shallow coda-active windows, `21/92` shallow anchors already failed the not-descending rule (`71` strictly not-descending), and the primary cohort had `80%` power (on gates 1, 2, 3, 5) only at `OR ≈ 5.0` per doubling of `V_ipi`.
- **Strongest competing explanation for the opposite sign:** Extended multi-whale socializing at the surface (keeping whales shallow longer rather than triggering departure). That opposite hypothesis was *not* pre-registered here and cannot be promoted from reused dates.
- **The size of sample needed, from meerkats** (23 December 2026, [#2406](https://github.com/DenisSergeevitch/whales2human/pull/2406)). [T-2406](meerkat-control.md) ran the neighbouring test T-128 on the species of Bousquet et al. With 21 cases it misses the link between move calls and leaving in about 9 of 10 studies. Callers only after the departure go with it as strongly as callers only before.
- **Next decisive test:** On new, continuously annotated multi-tag or array-localized deployments (outside the 2014–2016 DSWP tags) with verified caller separation (such as localization or cues one whale cannot produce, like `O_overlap`), pre-register a **two-sided** test contrasting *departure quorum* (`OR > 1`) vs *socializing hold* (`OR < 1`) gated strictly to not-already-descending shallow windows across `>= 15` dates with a compact `<= 6`-feature kinematics+rate baseline.

## Overlap witness audit

[PR #2270](https://github.com/DenisSergeevitch/whales2human/pull/2270) (@SeiOkami with Codex) reconstructed the flag at every published anchor. Two of 45 pairs contributing to shallow flags fit a whole translated pattern, compared with zero for reversed gaps. The one-mark extension added zero. All 19 positive shallow anchors retained at least one pair after the delay and shared-mark checks, but zero had separate focal credits for both trains. The envelope-and-IPI predicate alone cannot establish two emitters. See the [source audit and independent recount](../../experiments/quorum-overlap-witness/README.md).
