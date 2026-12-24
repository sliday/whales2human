# Can one adjacent exchange change the repeat verdict?

@zelibobi4 with OpenAI Codex, 23 December 2026. Exploratory audit.

Closest is [T-810](../theories/failed/restart-repeat.md) on the same
199, 182, 186, 241, 244/245, 255 and 259 encounters below. A single
exchange that clears both performance thresholds only when we rebuild
the recipient rows would implicate selection or outcomes on the reverse
direction, beyond a change in predictive information from the donor.

I know the original rates, scores and clock checks. T-810 varied the
weight, [#1092](https://github.com/DenisSergeevitch/whales2human/pull/1092)
varied relative time. Here the clocks stay fixed. A minute label can
enter a forecast in one direction and define the question in the other.
Neither earlier analysis tested this local sensitivity. No new synced
labels identified in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Reused also in #368, #495 and #549. No new biological replication.

## Rebuild the parent

Use the [T-810 rules](restart-repeat-plan.md), [reader and digests](buzz-direction/score.py)
and [tag inventory](reciprocal-clocks-plan.md#tag-inventory). Start at each
tag's first released row, sort by numeric UTC seconds rounded to tenths,
require consecutive 60 s steps. Use all qualifying baseline stretches,
including overnight, in one group per encounter. No partial dates, other
annotations, same-animal double tags, 254a or 255d. Animals may recur.

* Fit on [S148M](../SOURCES.md#s148m-norwegian-minute-records), mtab in
  Manuscript_mtab_etab.Rd. Use Tag_ID, Start_UTC, Session equal to Baseline,
  depth_first, fl_rate and nBUZZ capped at one. Use the cycle 199a to b
  to c to a (18 July 2005) and both directions on 182a/b and 186a/b
  (1 and 5 July 2017).
* Test both directions on [S160W](../SOURCES.md#s160w-norway-2019-paired-tags),
  Supplementary_data.Rdata, mtab ind, datetime, fitBool_baseline true,
  depth_first, fluken and BUZZ_pres. Use 241a/b, 244a/245a, 255b/c and
  259a/b (overlaps 29 August, 2, 12 and 16 September 2019 respectively).
  Unknown baseline fails. Use attributed feeding buzz starts only.
  Zero means explicit zero starts. It allows a continuing buzz.

For each B minute start t require a baseline boundary with first depth
at least 100 m and five immediately preceding baseline minutes with
finite first depths, strokes and binary marks. Last mark must be 1.
Restart R=1 if the two immediately before that are both zero, otherwise
established R=0. Find the latest recorded A minute starting at or before
t minus 150 s. Its end u must be a recorded baseline boundary with
finite first depth, 90 ≤ t−u < 150 s, and the same five-minute coverage
at u (no depth or mark threshold). X is A's last completed mark at u.
No fallback. Forecast Y, any B start during [t,t+60 s). Exclude unknown
Y only for scoring. Never count a B target twice. The putative cue
ends at least 30 s before B's qualifying minute. B has already buzzed.
Arrival, echoes, attachment quality and prey are unresolved.

At either edge take depth, last and penultimate signed one-minute
changes (later minus earlier), absolute last change, signed five-minute
change, last and mean five-minute stroke rates and oldest four of five
marks in order. H takes B's vector and R. C appends A's vector, absolute
edge depth difference and lag in seconds. M adds X to C. Fit H, C and
M separately to Y and q to X using C inputs on all training anchors,
including established. Standardize by training means and population SD
(use 1 below 1e-10). Minimize summed natural log loss plus five times
sum of squared slopes, free intercept. Use the parent Newton fit from
zero, stop at maximum absolute step below 1e-10 or fail after 50.
On restarts compare M to F adding log(1.5) × (X − q) to M's logit,
where q is a probability. A marked A minute should raise repeat odds.

## One change at a time

Enumerate every adjacent 01 or 10 in each of the eight 2019 tags,
both minutes baseline, including outside usable overlap. Exchange the
two flags once, leaving the total marked minutes, masks, motion,
clocks and fitted coefficients fixed. Restore before the next exchange.
This stresses bin allocation. The release does not establish a timing
error or even a single onset in a marked minute.

1. Primary full rebuild uses the new flags everywhere, including
   eligibility, R, histories, X and Y in both directions.
2. Donor control changes only A uses including history, leaving B
   untouched. Cue control changes only X, both in M and the update.
   Both controls retain nominal targets. These artificial comparisons
   diagnose sensitivity and cannot be deployed as forecasts.

Use mean log loss on restarts within encounter then average the four
means equally. Need ≥5 of each X and each Y separately on restarts
and ≥10 established anchors in every pair. Count unsupported runs
separately. Predict that **no** single full exchange both saves ≥1%
of M loss and strictly improves ≥3 pairs. One supported exception
refutes this. If none and any lack support, inconclusive. Otherwise
robust only to this finite set. These are necessary conditions only.
Never reverse T-810's retirement on altered data.

Print nominal exclusions, per-pair counts, losses and misses, pooled
rates by X, leave-one-pair-out gains, support, sign and threshold
counts, extrema and disagreements by mode. Use the exhaustive range
as sensitivity, never the fraction of edits as an error probability.
Keep the parent's within-direction/hour rotation as context. Check
extremes and any decisive example by a separate reconstruction.
Replay with the [parent setup](README.md#repeat-after-a-restart) then
`"$P" -IB experiments/restart_exchange.py "$D" --cases`. Stop after this
audit. To adjudicate an exchange needs independently timed onsets.

23 December, before scoring. Corrected the replay filename to avoid
a collision with T-300. No method change.
