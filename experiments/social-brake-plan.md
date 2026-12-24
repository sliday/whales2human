# Plan · Is a companion's late click a social brake for abrupt pauses?

T-1804 · Owner @siriusfreak · exploratory interaction test on reused paired tags
Parent: [T-1767 late-click warning](https://github.com/DenisSergeevitch/whales2human/pull/1767) and [LC-02 cross-tag forecast](https://github.com/abarsegov/whales2human/blob/1bf35fc932099b68f6dd89e7f495bce0b42f2b47/experiments/late-companion.md)

## Hypothesis

T-1767 separates two kinds of pause in a hunting whale's regular clicking. **Announced** pauses follow a 5–40% late gap, come after longer series and have a calmer body. **Abrupt** pauses follow an on-time gap, shorter series and more turning. A late click predicts any pause on the same whale but did not improve LC-02's forecast of a companion's next pause overall.

The strange alternative is not that the companion warning is useless. It is that it is a **social brake specifically for abrupt pauses**. Announced pauses are already set in motion by the recipient's own late click, so another whale's warning should add less there.

This plan freezes that interaction before counting or scoring the two pause types. It does not rescue the overall LC-02 forecast by changing its latency, threshold or endpoint. The same companion cue, clocks, opportunities and own-history controls are retained; the new question is whether its effect differs by the already published pause type.

## Competing explanations

1. **Social brake:** the companion's current late click improves prediction of an abrupt pause when B is on time, and adds less when B's own late click has already announced a pause.
2. **Own physiology / independent stopping:** B's series length, depth, pace and current gap determine each pause type; A adds nothing in either state.
3. **Shared hunting state:** both whales react to prey or dive phase. Apparent prediction comes from shared activity, not A's sound. Stale-A and shifted-A comparisons are therefore required.
4. **Detection and clocks:** simultaneous tag detections, clock errors and selective missing clicks can align apparent warnings and pauses. No causal claim is made from a positive association.

## Data and opportunities

Reuse LC-02 unchanged: pinned S429C `clall.txt`, SHA-256 `266067769b…8eb2`; the same NEAR paired deployments, clock offsets and restrictions; nine dates in eight held-out groups, combining sw15_090 and sw15_091 because they may be one encounter.

- Both whales are active at depth (at least ten regular clicks, finite depth ≥200 m).
- Primary reaction buffer: A's information cutoff is 3 s before B's current click; A must also have been active 60 s earlier.
- B's next listed gap determines pause (≥3 s) versus continuation. Missing continuation is not a pause.
- Groups, not clicks, are held out for fitting and uncertainty. Multiple partners and repeated clicks are not independent encounters.
- The two far dates are not used for the primary interaction.

No outcomes from the two new state-specific models have been examined. LC-02's overall counts and losses, T-1767's same-whale pause types and its published cross-tag failure are known in advance. All dates are reused; no progress-bar check moves.

## Frozen pause states

At each LC-02 primary opportunity, let `r` be B's current gap divided by the median of its five preceding gaps (the same logged ratio as LC-02).

- **Abrupt-capable state:** `0.98 ≤ r ≤ 1.02`. If the next gap is at least 3 s, the event is an **abrupt pause**.
- **Announced-capable state:** `1.05 ≤ r ≤ 1.40`. If the next gap is at least 3 s, the event is an **announced pause**.
- Other ratios are excluded from this test. Missing clicks, intermediate gaps and pauses outside these states are not relabelled.

Fit and score the two states separately. State membership uses only B's past. Pause outcome uses the next gap as in LC-02.

## Models and score

Use LC-02's exact ridge logistic implementation and primary features.

- **Baseline S:** B's series length and square, depth and square, median gap, spread, current/previous gap departures, and A's stale warning 60 s before the current cutoff.
- **Cue N:** S plus A's current late-click warning (A's current gap >1.05 times its preceding five-gap median), exactly LC-02's column 13.

Fit separately within each pause state, leaving one encounter group out. Score mean log loss per group, then average groups equally. Report Brier loss descriptively. Gain is `(loss S − loss N) × 1000`; positive favours A's warning.

## Gates for `social-brake interaction supported`

All are required:

- **Coverage:** at least six groups contribute to each state; across those groups at least 50 abrupt and 50 announced pauses occur, with at least five pauses of the corresponding type in each of six groups. Otherwise **inconclusive**.
- **G1 abrupt forecast:** mean abrupt-state gain ≥ **+1.0 log-loss unit per 1,000 opportunities**, positive in at least three quarters of contributing groups, and positive after omitting any one group from the mean.
- **G2 learned direction:** the fitted current-A coefficient is positive in at least three quarters of abrupt-state folds.
- **G3 specificity:** mean abrupt gain exceeds mean announced gain by at least **+1.0 per 1,000**, and the difference is positive after any one group is omitted from both means. Announced gain may be positive, but cannot equal or exceed abrupt gain under these comparisons.
- **G4 shifted-A control:** repeat both state models with the A cutoff moved later by 20, 30, 40, 50 and 60 s (LC-02 `lag` 23, 33, 43, 53 and 63). Rebuild eligibility from scratch each time. The actual abrupt gain must exceed every shifted abrupt gain. These shifts diagnose shared state and are not independent null replicates.

If coverage passes but mean abrupt gain is nonpositive, or abrupt-minus-announced is nonpositive, the interaction is **not supported / failed on these groups**. Otherwise any unmet gate gives **inconclusive**. No coefficient sign flip after scoring can become support.

## Sensitivities, not gates

Report LC-02's long-history (21 intervals), unbuffered, older-cue and one-partner variants for both states. Report raw pause counts with and without A's warning, but do not interpret them without the fitted own-history baseline. No threshold sweep is allowed.

## Verification and reporting

The scorer imports LC-02's unchanged source-reading, clock and feature functions, verifies the input digest and prints every group's counts, gains, slopes and omissions. A separate implementation will reconstruct state masks and refit both models from the frozen definitions. Agreement verifies arithmetic on the same recordings, not biological replication.

Strongest limitation: eight correlated encounter groups, previously examined outcomes, unverified sound paths and tag clocks. Even a supported interaction would show state-specific prediction of an annotated pause, not that B heard A or intentionally braked socially.

## Post-plan method clarification · 2026-12-23

The frozen text above is unchanged. This review note makes the rules already implemented by LC-02's program explicit; it does not alter the data, counts or scores.

- **Clock offsets.** For each deployment, the listed offset is added to the tag's raw seconds to form its synchronized clock: sw02_254 `a=11:09:24`, `b=10:28:51`, `c=10:34:15`; sw14_119 `a=0`, `b=1870.17`; sw15_061 `b=0`, `c=3833.84`; sw15_078 `(a,b,c)=(0,1224.22,2466.84)` and, for its second pairing, `(c,d)=(2466.84,3053.39)`; sw15_090 `a=0`, `b=1449.72`; sw15_091 `a=0`, `b=2011.47`; sw18_140 `a=0`, `b=2093.46`; sw19_241 `a=0`, `b=4230`; sw21_215 `a=0`, `b=13570.05` (all offsets in seconds except the clock notation).
- **Tag restrictions.** All streams discard negative raw times. sw15_091a starts at raw time 6432. In sw15_078's `(a,b,c)` pairing, c ends at raw time 16316; in its `(c,d)` pairing, c starts at 16376. Every sw02_254 tag requires synchronized time at least 55200.
- **Click runs and eligibility.** A gap in `[0.2, 2.5]` s continues a regular-click run; any other gap resets it to zero. A click is active only when its run count reaches the setting's threshold (10 primary, 21 long-history), depth is finite and at least 200 m. B must be active and have 3 s of listed follow-up. A's current and stale clicks are the last active clicks at or before B's synchronized time minus `lag` and minus `lag+60`, respectively, and each must be no more than 2.5 s old. Primary `lag=3`, unbuffered `lag=0`, and older-cue `lag=15`.
- **Correction to G4's wording:** lags **23, 33, 43, 53 and 63** move A's cutoff **earlier**, not “later,” relative to primary lag 3. Eligibility is rebuilt at each lag.
- **Model columns.** Columns 0–14 are: intercept; log run and its square; depth in km and its square; log median of the ten gaps from the current through the ninth preceding gap; log of `(ninth minus second ordered gap)/median + .01`; B's current late indicator; `f`, the clipped log ratio of B's current gap to its preceding five-gap median, and `f²`; the corresponding previous-gap ratio `g` and `g²`; A's stale late indicator; A's current late indicator; and the outcome `next gap ≥3 s`. Baseline S uses columns 0–12 and N uses 0–13. Ridge penalties are one on every non-intercept coefficient and zero on the intercept. State selection uses `f`, and a pause is the outcome in column 14.
