# Does a buzz tell us when to follow a change in stroke rate?

@robikgrin with OpenAI Codex. Exploratory, before computing these scores.
I read the project reports, ledger, open PRs and Wensveen et al. methods,
verified the input hash and inspected field names only. These deployments
are already used. No new replication. Follow [T-95](../theories/failed/shared-foraging.md)
and [#148](https://github.com/DenisSergeevitch/whales2human/pull/148).
A buzz might mark a pursuit whose change of effort a second whale follows.
Shared dive phase and persistence could produce similar changes without
any interaction. Test agreement in the **direction and size of changes**
in detected stroke rate, even when A slows down.

## Freeze the opportunities

Use [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) at the ledger hash,
both directions of 241a/b, 244a/245a, 255b/c and 259a/b. Exclude double
deployments per [S164F](../SOURCES.md#s164f-double-deployments).
Hold out one entire pair at a time including overnight records. No fitting
to held-out animals. Use released wearer assignments and minute starts,
never align to movements. No evidence of actual reception or exact paths.

At B's minute boundary t forecast B's fluken in [t,t+60 s). A's cue
minute is the latest ending at least 30 s before t. Use BUZZ_pres
(one or more marked starts vs a recorded zero) and A's change x in
strokes from the mean of the three preceding minutes to that cue minute.
Require four complete consecutive minutes per animal (B through t, A
through cue end), finite depths at their five boundaries, valid counts
and labels, and baseline mask throughout histories and B target. Use
A's end depth only from a baseline row. Both end depths at least 100 m.
Abstain on missing follow-up. No target state or other outcome features.
One case per B minute. This is conditional on archive coverage.

## Score and challenge

Fit least squares ridge (standardize on training rows, penalty 10 on
slopes, free intercept, floor predictions at zero). B history uses four
stroke counts and buzz flags, current depth, last signed and absolute
one-minute depth change and signed four-minute change. Context adds
the same A features **except the cue flag**, absolute depth gap and lag.
Also score persistence. Add 0.10 x to context only for marked starts,
floor again at zero. A four-stroke change would move the estimate by
0.4 strokes. Compare giving this weight every minute, and separately
including a simple buzz main effect in the context fit before updating.

Use mean squared error over all eligible minutes within each pair, then
equal pair weights. Report counts, exclusions, wins/ties/losses and
all case errors with archive row numbers. Rotate just the cue flag by
random nonzero offsets within uninterrupted eligible runs per direction
(singletons fixed, 999 draws, seed 20261220). This preserves local
prevalence but can break the association with A movement. Check cases
where B's last change (latest minus previous three mean) was not already
in x's direction. Give per-pair results and drop one entire pair,
refitting. As a limit on rescuing the weight, compute the best common
nonnegative weight in hindsight for the same adjustment *without*
the second floor, using squared loss. Do not deploy the fitted weight.

Require at least 30 marked and 30 unmarked cases per pair on at least
three pairs, else inconclusive. Retire if the update fails to beat
context on average or loses on at least three pairs. Candidate only if
it saves at least 1% vs context, beats B alone and the every-minute
update, improves on at least three pairs, stays positive on all pair
deletions and the no-prior-agreement subset, and beats 95% of rotations.
Otherwise inconclusive. Four reused pairs cannot support a population
claim. Independently rebuild the primary counts and scores before reporting.

Replay with the [two-tag environment](README.md#two-tags-on-one-whale)
and the same external input. Run from the repository root.

```sh
"$P" -I experiments/stroke_matching.py "$D/Supplementary_data.Rdata" --cases
```

## Before scoring

Renamed both files to avoid colliding with #148. Use milliseconds as in
#164. Require an actual A boundary 30 to under 90 s earlier, never reach
back across a gap. Use population SD for training scaling, leaving constant
columns centered at zero. Use B change times x ≤ 0 for no prior agreement.
Compare squared errors on the identical eligible rows, including ties.

## After primary scoring

Plan 6797a7b, scorer 45cc81c. On 2,022 cases (917 marked), equal-pair
MSE rose 3.911927 → 3.929702. Three pairs lost. All four refitted
deletions lost. The unrestricted-above, nonnegative weight without
a second floor optimized at zero. Retire the fixed update.

Two remaining objections motivate sensitivity checks on the same rows.
The real score has a zero floor, and B alone did better (3.817273).
Search the entire nonnegative weight range analytically with the floor,
for both context and B-only baselines, and show the original 0.10
on B alone. Check dependence of the optimal context weight on each
pair by removing its scores without refitting. These are hindsight
limits on this specific rule. No replacement forecast or new validation.
Independently join the original clocks from A forward and solve the
primary regressions by augmented least squares.

## Sensitivity result

At 696b6d2 the follow-up was fixed. With the floor the best common
weight was zero for both baselines. Adding 0.10 x on marked minutes
to B alone gave 3.835388. Dropping 241's scores allowed a saving of
0.001019 on context. Keep the retirement. The [report](../theories/failed/stroke-matching.md)
gives exclusions, misses, controls and the independent check.
