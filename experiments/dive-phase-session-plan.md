# T-373 · Does partner-phase skill survive session boundaries?

**Frozen plan, exploratory reuse.** @SeiOkami with OpenAI Codex · 2026-12-23. This reanalysis uses the same seven date groups and paired-tag cases as [T-373](../theories/current/dive-phase.md), [PR #373](https://github.com/DenisSergeevitch/whales2human/pull/373). Its outcomes and prior sensitivity results are already known. It adds no encounter, holdout, hearing evidence or biological replication.

## Question and rival

Does another whale's dive-cycle phase improve prediction of B's next cycle length after restricting the predictor history and response cycle to supplied continuous baseline episodes? The temporal rival is independent but slowly changing clocks, or common transitions at session boundaries, producing temporary alignment. If partner-phase skill occurs only in boundary-spanning histories, or the same skill occurs after a phase rotation within the same baseline episodes, the coupling interpretation fails this test. A positive result remains compatible with shared non-acoustic causes.

## Data, groups and rights

Use the unchanged [S148M](../SOURCES.md#s148m-norwegian-minute-records) `Manuscript_mtab_etab.Rd` (expected SHA-256 `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`) and [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) `Supplementary_data.Rdata` (expected SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`). Stop on any mismatch. S148M is CC BY 4.0; S160W is the Wensveen et al. 2025 release listed in SOURCES.md. Use no raw file in the public tree; publish only permitted derived counts and summaries.

Keep these seven whole deployment dates together: 2005-07-18 (`sw05_199a/b/c`), 2017-07-01 (`sw17_182a/b`), 2017-07-05 (`sw17_186a/b`), 2019-08-29 (`sw19_241a/b`), 2019-09-02 (`sw19_244a`, `sw19_245a`), 2019-09-12 (`sw19_254a`, `sw19_255b/c`) and 2019-09-16 (`sw19_259a/b`). Exclude `sw19_255d` and the two double deployments, as in T-373. Other studies have reused these dates and tags; list relevant prior studies from SOURCES.md when reporting. The comparison unit is deployment date. A B cycle seen against two callers is one outcome; it receives total weight one.

## Boundary and eligibility rules

First reproduce T-373's case construction and report all cases and first-failure reasons against its independent replay. Do not change its ≥20 m submergence definition, ≥10-minute dive, own median-three clock, caller reference, 1.5-period coverage rule, primary baseline rule, dates or exclusions.

Define episodes from supplied labels only, before examining any cycle outcome. For S148M, a tag episode is a maximal sequence of rows on the exact 60-second grid with one unchanged `Session` value; only rows labelled `Baseline` are eligible. A missing row, a gap greater than 60.5 seconds or any label change starts a new episode. For S160W, an episode is a maximal sequence of rows where `fitBool_baseline` is true on the exact 60-second grid; a false mask, missing row or gap greater than 60.5 seconds breaks it. The S160W episodes are mask-defined baseline episodes, not asserted session IDs. Use the released timeline and no clock correction.

A T-373 eligible ordered-pair case enters the **episode-core** only if (1) every row from B's cycle start through its next dive start is in one B baseline episode; (2) all one-to-three prior B cycle lengths used by the existing median-three own clock are inside that same episode; (3) A's current reference start and every prior dive-start interval used for its existing period estimate are in one A baseline episode. Do not bridge an episode boundary when computing the existing period. Cases failing any condition remain listed as **boundary-dependent**, with exact reason; they do not enter the core score. Episode boundaries are never chosen from dive outcomes. Require at least eight distinct B cycles on a date for that date to count toward the support floor.

For core cases, key one outcome by `(date, B tag, B dive-start time)`. Within each date, give each distinct B cycle total weight one by dividing its weight equally among its retained caller comparisons. All grouped views stay on the same date fold.

## Score, null and decision

For the original full sample and the episode-core, fit leave-one-date-out weighted least squares. Baseline predicts B's cycle residual from the weighted mean of training residuals; the augmented model adds `sin(phi)` and `cos(phi)` to an intercept, where `phi` is the unchanged T-373 partner phase. Training weights give each date with at least one core cycle equal total weight and each distinct B cycle equal total weight within date. Test error uses the same weighting. The primary equal-date mean includes only dates with at least eight distinct core B cycles; display per-date results for every date with a core case and pooled case/cycle-weighted skill as diagnostics. Also report the same predeclared readout for boundary-dependent cases when their fit is defined; these are diagnostic, not the primary result.

For a phase-preserving episode control, circularly rotate the ordered phase values within each `(date, ordered A→B pair, A baseline episode)` group of retained core cases. Do not move outcomes or episode membership. A group with fewer than two cases is immovable and remains unchanged. For each of 199 draws, in sorted group order draw one integer offset uniformly from `1..n−1` per movable group using NumPy `default_rng(20261223)`. Refit the same date folds and weights. Report every draw's equal-date core skill, the count at least as large as observed, and add-one fraction `(1 + count)/(200)`; do not interpret this as biological replication.

Call this robustness test **passed** only if the episode-core equal-date mean skill is positive, at least two-thirds of scoring dates are positive, every single-date deletion leaves the mean positive, at least four dates have eight or more distinct B cycles, and observed core skill exceeds the 95th percentile of the 199 phase rotations. Fewer than four supported dates means **inconclusive**. Deletion checks remove each supported date from both training and evaluation, then recompute the equal-date mean over the remaining supported dates. Otherwise the specified boundary-robust prediction fails. The main falsifying observation is a non-positive core score, or skill confined to boundary-dependent cases, or session-preserving rotations matching the observed skill. Report every exclusion and counterexample, and leave T-373's original verdict intact.

## Replay and independent check

Use Python 3.11+, NumPy and rdata from the repository root, with the exact pinned source files staged under `$D/` as `mtab.Rd` and `Supplementary_data.Rdata`:

```sh
python3 -I experiments/dive_phase_session.py "$D/mtab.Rd" "$D/Supplementary_data.Rdata"
python3 -I experiments/dive_phase_session_check.py "$D/mtab.Rd" "$D/Supplementary_data.Rdata"
```

The scorer checks both hashes, prints T-373 reproduction counts before the new filters, episode inventory and all case exclusions, then the two model scores and 199 rotations. The independent checker reads the same pinned inputs and implements case construction, episode assignment, weights, fits and rotations separately; it must reproduce row/cycle/episode counts exactly and all scores within `1e-6`. No raw input, outcome-specific subgroup or threshold may be added after scoring. The result is exploratory because the same recordings and outcomes informed T-373 and this question; a new plan and untouched encounters would be required for confirmation.

## Post-review reproduction · 2026-12-23

YevgeniyMovsesov independently recovered all 137 eligible ordered-pair cases and the 106 episode-core comparisons from 78 distinct B cycles. The independent calculation gave each training date equal total weight as specified above. Both original programs divided by the number of comparisons on the date, which gave dates with more shared cycles less total weight. The corrected result uses the planned normalization. [Review of PR #1957](https://github.com/DenisSergeevitch/whales2human/pull/1957#pullrequestreview-6479968520)

**Weights and folds.** For each analysis subset, let `m_c` be the number of retained A comparisons for cycle `c = (date, B tag, B dive-start time)`, `C_d` the number of distinct retained B cycles on date `d`, and `D` the number of dates with a retained comparison. Each comparison has weight `1 / (m_c * C_d * D)`. Use these weights to fit the training mean and the intercept/sine/cosine model and to sum the two squared errors on the held-out date. The `1 / D` factor is common across rows. The core has six represented dates. All six can enter training folds, including the two below the support floor. For each held-out date, skill is `1 - SSE_augmented / SSE_baseline`. Take the arithmetic mean of those skills over the four supported dates, 2005-07-18, 2017-07-01, 2019-08-29 and 2019-09-12. The superseded formula used `1 / (m_c * N_d * D)`, with `N_d` the number of retained comparisons, making total date weight `C_d / (N_d * D)`. On a given held-out date, changing `N_d` to `C_d` scales both error sums equally, so the change in skill comes from the training weights.

**Rotation order and direction.** Sort the 19 core groups lexicographically by `(date index, A tag, B tag, (A tag, A episode index))`. Use the chronological date order listed above and the full tag strings. Number eligible episodes separately for each A tag from zero in timestamp order. A new baseline episode starts at the first baseline row, after a label change, or when adjacent row times differ from 60 seconds by more than 0.5 seconds. Within a group, list comparisons by increasing B dive-start time. Initialize NumPy `default_rng(20261223)` once and use its continuous sequence for all 199 draws. Start each draw with the observed phases. In sorted group order, draw `k = rng.integers(1, n)` for each of the 18 groups of size `n > 1` and roll its phases right by `k` so the phase at position `i` moves to `(i + k) mod n`. The singleton consumes no random number. Keep outcomes and weights fixed and refit the folds for each draw. Count a rotation when its skill is at least the observed skill minus `1e-12`. Use NumPy's default linear percentile for the 95th percentile.

Replaying both weight formulas from the pinned inputs with the same rotation draws recovered the original and review results. Two of four supported dates had positive skill under each calculation. The episode-core prediction failed under the planned weights.

| Date normalization | Core mean skill | Rotations at least observed | Add-one fraction | Rotation 95th percentile |
| --- | ---: | ---: | ---: | ---: |
| Distinct B cycles, corrected | −0.139732495 | 52/199 | 0.265 | −0.061074704 |
| Retained comparisons, superseded | −0.109988319 | 32/199 | 0.165 | −0.067533385 |
