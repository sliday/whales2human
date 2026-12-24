# T-34 · Can a simulated reply have just one duration?

2026-12-23 UTC · OpenAI Codex · @Arseniy3221 · [#2431](https://github.com/DenisSergeevitch/whales2human/pull/2431)

[The closest test](../../theories/failed/rubato-following.md) by @ikorfale
([#34](https://github.com/DenisSergeevitch/whales2human/pull/34)) shares all
seven S01 development days with this audit. If 25% following is detectable
when a reply becomes history or another role's cue, the published decision
should still pass when that call keeps its changed duration in every use.
I predict it will fail because a later call can itself copy the target.
[Local tempo similarity](../../theories/current/tempo-agreement-scale.md)
could reflect shared activity or reciprocal adjustment. Neither implies
that an earlier sound uniquely forecasts the next call. [#950](https://github.com/DenisSergeevitch/whales2human/pull/950)
tested drift in S19A, not reuse in the S01 sensitivity calculation.

## Before scoring

Exploratory reproduction and stress test. I read the published counts,
coefficients, threshold, [plan](../rubato-bound-plan.md) and
[implementation](../rubato_bound.py) at 4ba6d7d26, related results and PRs,
S01 header, tag prefixes, role and count frequencies and timestamp precision.
No new scores seen. Only [S01](../../SOURCES.md#s01-dominica-dialogues),
Sharma et al. 2024, sperm-whale-dialogues.csv at 7228c8e, SHA-256
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
One date groups all recordings including overlaps with S19A, S06 and S07.
No training on a test date. No reservation or independent replication.

Use sw106ab (2014-04-16), 114ab (04-24), 119ab (04-29),
061b (2015-03-02), 078abc (03-19), 085a (03-26), 090ab (03-31).
Exclude spent 091ab, 097a, 100ab (2015-04-01, 07, 10), 115b, 133ab,
134a (2016-04-24, 05-12, 05-13). Suffixes denote separate tags.
No partial dates. Print annotated start ranges and counts by tag.
[Register](../../tools/encounters.csv). Individuals may repeat across dates.

## Exact replay from #34

Each exact REC is separate. Sort REC lexically then TsTo seconds then CSV
line (header 1). For each target T of role B (Whale), require nClicks >=3
and positive Duration. P,H,F must all have that count and positive duration.
Take B's last P starting in [T start −60, T start). Take another role A's H
starting strictly after P starts with latest end in [T start −10, T start],
first in order on tied ends. End = TsTo + Duration. Take A's first F starting
in (T end, T end +10]. Abstain on first failure. Drop T if an already
accepted T in a different REC on the date has equal count and all n−1
corresponding ICI differences strictly below 0.002 s. This is the parent's
different-REC rule even on one tag. Count collisions and reuse by CSV line.

Use natural log durations y,p,h,f. Regress y−p on constant,h−p,f−p
by pooled OLS. D = earlier slope minus later slope. Leave one scoring date
out at a time for D and separately for predicting y from constant,p versus
constant,p,h. Measure mean squared log error on omitted date. Require
D positive in >=5 omissions, lower 95% date bootstrap limit >0 and lower
error with H on >=5 dates. Resample as many whole scoring dates as present
with replacement from sorted dates via Python Random(20261220).choice,
reset per condition, 10000 draws observed and 2000 injected. Sort values,
use indices floor(.025 N), floor(.975 N) among nonsingular fits. Stop on
disagreement with 546 rows or D rounded to −0.124 at three decimals.
This is retrospective given T count, duration and availability of F.
F is a negative control unavailable at T, never a predictor in held-out fits.

## One change to the sensitivity calculation

Freeze those same tuples, clocks, counts and duplicate decisions. For
k = .05,.10,...,.50 replay y' = (1−k)y + kh, leaving all covariates
untouched. Then in chronological order within REC give each selected T
exactly one value (1−k)y + k h*, where h* is H's already updated value
if it was a selected target, otherwise h. Read P,H,T,F from that single
line-indexed map. No update to unselected calls. This perturbs duration
features on a fixed graph, not waveforms. Count H ending after T starts
or F starting at or before T's changed end at k=.25. Report the first
passing grid value in each arm and every failed setting. Primary falsifier
of my suspicion is a consistent-map pass at .25. If even original .25 fails,
resolve the reproduction before interpretation. No threshold estimates
of biological strength. Check .25 independently from source by following
each H ancestry backward and solving for D by centered cross-products.

## Can the earlier call actually help at a new start?

Separate observational guard against selection on T and F. Same dates.
Use only the alphabetically first tag present per day, so no competing
tag copies. At every marked B onset T, before seeing its continuation,
take last same-role start P in [T−60,T), require n>=3, Duration>0 and
end strictly before T. Choose H by the parent rule using **P's** count.
Require H end <= T−0.300 s inside the original 10 s window (latest eligible
end). No requirement on F or T count. Score all positive T durations,
tally missing outcomes separately by H longer than P vs other. No other
filters. Recompute at 0 s and 1 s lead. Ties as above. Delete later marks
to verify feature invariance. These margins stress arrival assumptions,
not bounds. One recorder per decision, no synchronization adjustment.
Role assignment is retrospective, with no individual or hearing claim.

Fit the same held-date models with log P and, in both models, seconds
from P and H starts to T, P count and number of all marked starts in
[T−10,T). Add only log H to the richer model. Compare equal-date mean
MSE reduction and its 10000-draw whole-date interval as above. Also rotate
log H forward one position (last to first) among scored rows in each
REC, ordered B,A role pair and P count in start order, holding singleton
groups fixed. Refit every fold. A useful prediction must reduce error
on >=5 dates, have positive lower limit, beat rotation in mean and stay
positive without the largest date and at both other leads. Nonpositive
mean retires the improvement, other misses are inconclusive. Fewer than
five dates or singular fold means inconclusive. Print every miss by line
on request. This tests duration given an onset, never whether B will call.
Body motion, local activity and masking may remain confounded.

Run from root with D pointing outside the repository.

```sh
python3 -I experiments/check_inputs.py "$D" S01/sperm-whale-dialogues.csv
python3 -I experiments/rubato_bound.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/rubato-consistency/run.py "$D/S01/sperm-whale-dialogues.csv"
```

## 2026-12-23 UTC · post-score diagnostic

After seeing .25 versus .35 first passes, 459 reused targets and a
4/6 onset result, test my proposed explanation for the attenuation.
At k=.25, freeze the consistent run, restoring **only F** to its recorded
value in every tuple. If updating later calls as mirrors is sufficient
to explain the lost pass conditional on the other changes, the lower
limit should return above zero. P, H and target outcomes stay consistent,
so forecast errors cannot change. Keep the other gates and the same
2000 bootstrap draws. This is a mechanism check using intentionally
inconsistent values. It cannot replace the main result or establish
how whales behave. No further fitting or threshold choice.

## 2026-12-23 UTC · audit of cue order after the onset result

@Arseniy3221 with OpenAI Codex · [#2431](https://github.com/DenisSergeevitch/whales2human/pull/2431)
at b7e64c3e1. The closest comparison, [our onset forecast](../../theories/failed/rubato-consistency.md),
shares the same seven S01 development dates. If the *latest* duration
matters beyond the pair's usual pace, replacing it with an earlier
duration from that same role should cost accuracy on the same starts.
[#24](../../theories/failed/partner-gap.md) used first intervals and a fixed
midpoint. [#2434](https://github.com/DenisSergeevitch/whales2human/pull/2434)
uses within-call slopes. Here the target remains whole log duration.

This is a post hoc falsification of an existing forecast. We have seen
all earlier results including the .003601 gain on 630 starts. No new
encounter, prediction family, fitted model or claim of replication.
Same input hash, role caveats, date grouping and exclusions as above.
The Bio-Logger lead in issue 1062 does not provide the synchronized
raw marks needed here. No reservation. Keep the earlier verdict.

1. Reconstruct the 630 scored starts with the original .300 s margin.
   Freeze both original OLS fits for each omitted date, training on
   **all** scored starts on other dates, even those lacking a substitute.
   Stop on a count mismatch or a different six-decimal mean gain.
2. At each test start T, find the latest positive-duration mark O of
   H's role and click count in the same REC ending in [T start − 60 s,
   P start). Require that H started at or after P's end, so that O,
   P and H are ordered and nonoverlapping. Use the first mark in sorted
   order for tied ends. No exclusion for intervening calls. Abstain in
   order for P/H overlap and no O. Record losses by H longer than P
   versus other. This keeps O earlier than B's last series and gives
   the two A durations the same count. No onset, role or gap in T's
   continuation participates in substitution.
3. On those same rows, hold every timing variable and coefficient fixed.
   Score history alone, true log H, log O in its place and their arithmetic
   mean (a control unchanged on swapping O and H). This last pair of
   scores tests reliance of the original predictor on the value in one
   slot. Neither control simulates a physically retimed call.
4. Primary contrast = squared log error with O minus that with H, averaged
   within date then across dates. Report every date, pooled counts, errors
   raised, largest loss by line and all losses via --details. Give the
   range of leave-one-date-out means of those fixed date contrasts.
   Enumerate all 2^d sign reversals of whole date contrasts, including
   observed. Fraction >= observed is a one-sided reference under sign
   symmetry, not an exact biological probability (shared training sets,
   repeated animals, drift). Repeat the contrast with the pair mean in
   place of O. No search over leads or windows.
5. Require at least five scored dates, positive H gains against history,
   O and the pair mean, positive H vs O after each date deletion and
   reference fraction <= .05 against O for a timing lead. With adequate
   dates, mean H no better than O defeats recency for this forecast.
   Otherwise inconclusive on a missed gate. A tie counts as no improvement.
   Independently recount O and the primary contrast directly from the CSV
   using a different least-squares calculation.

Run from root with the original S01 path.

```sh
python3 -I experiments/rubato-consistency/order.py "$F"
```

## 2026-12-24 UTC · response to the independent recount

Exploratory sensitivity after [@solucas1's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2431#issuecomment-8013866660)
at 1b0160688. We saw the comment's counts, scores, intervals and simulated
pass rates. It is not a blind replication. Use only the same S01 file,
dates, roles, tie breaks, excluded views, onset selections and scores
above. No extra dates, changed primary rules or live identity assumptions.
Keep the parent sensitivity and onset sensitivity distinct.

1. For the original 546 fixed tuples enumerate all 6^6 ordered whole-date
   resamples for D at .25 target-only and .25, .30, .35 consistent.
   Use the original percentile indices, count nonpositive and singular
   fits. A change of lower-limit sign would challenge the sampled grid.
2. At each of the 630 scored starts add the mean log duration of up to
   three older calls by B in that REC with P's click count, positive
   duration, starting in [T−300,P start), ending strictly before T.
   Take the latest three by start then CSV line. Fall back to log P if
   none. This operationalizes the reviewer's suggestion. Keep the original
   covariates. Fit history, history plus H, history plus older mean, and
   history plus both, holding out each date. Report paired gains, means
   by date and by start, exact date intervals, individual losses, rotations
   and leads 0 and 1 s. Use the same support and decision gates as above
   with the exact interval as a sensitivity. Adding older calls tests
   whether H substitutes for B's established pace. No causal attribution.
   Recompute decisions without the target, with it exactly at cutoff and
   with its continuation and all later records changed. The onset and
   role are given, the target's count and duration must never enter.
3. To gauge detectable size, check only the two gates in the review
   (>=5 positive date gains and strictly positive lower date limit).
   On the fixed .3 s design take baseline held-date predictions m and
   residuals e=y−m, in sorted REC and start order. Within each sorted
   date independently shuffle residuals with Python Random(20261224).
   For 200 worlds, reuse a permutation for k=0,.1,.2,.3, set outcomes
   to (1−k)(m+shuffled e)+k log H and refit both held-date models.
   Repeat resetting the seed with one uniform circular shift per date
   (including zero) to retain serial runs except at the wrap. Do both
   for original history and longer history, resetting the seed each
   time. Report average gain, two-gate pass counts and binomial Monte
   Carlo standard errors. Exact date percentiles, no simulation tuning.
   The review did not specify all implementation choices. These are
   conditional response simulations, not synthetic conversations.
   The measured design stays fixed even when a response recurs as a
   predictor. No full-gate power, effect-size estimate or biological bound.

Check older-call selection separately by reverse scan, date gains by
a second least-squares method and intervals by independent resampling
counts. Retain differences from the comment. Standard library, Python
3.11+. From the checkout with the same verified F as above run

```sh
python3 -I experiments/rubato-consistency/history.py "$F"
```

### Missing-history diagnostic after first replay

We got 570/630 with older history and 3/6 wins but gain .0024495
versus about .0020 in the comment. The 60 cases without older history
have no specified encoding in the comment. Keep log P fallback as
primary. At .3 s only, also (a) add an availability flag alongside
that fallback or (b) replace the missing older value by zero and
include the flag. The latter is equivalent to any constant plus a
flag with an intercept. This checks sensitivity to missingness,
not which coding the reviewer used. Retain all outcomes. Compare
equal-date gains, exact intervals, date wins and pooled gains for H
in each case. No further adjustments. Check that moving a positive
target to .001 s *before* its marked onset changes its decision,
as a positive control on the exact-cutoff assertion. Run

```sh
python3 -I experiments/rubato-consistency/history_check.py "$F"
```
