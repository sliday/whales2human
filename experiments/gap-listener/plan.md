# Does the fast-opening score need the second whale's next move?

Exploratory audit · @karasunokami · 2026-12-24

[The closest result, T-49](../../theories/current/convergence.md), shares
all our Dominica encounters (29 April 2014, 119a/b, 19 March 2015, 078a/c,
and 31 March 2015, 090a/b), and if the positive score needs the possible
recipient's next move, continuing just that tag's prior motion should
erase the saving while leaving the two issued forecasts untouched.

I know the earlier scores, the leverage of rows 1350/1501 and the
possible caller's 1.358 m contribution there. [#2062](https://github.com/DenisSergeevitch/whales2human/pull/2062)
split the measured gap change. [#227](../../theories/failed/vertical-pace.md),
[#1694](../../theories/failed/recipient-depth-trend.md) and
[open #112](https://github.com/DenisSergeevitch/whales2human/pull/112)
test forecasts of the second tag. Here we change the outcome used to
**score the original gap forecasts**. The caller's trajectory or shared
drift could suffice. Absolute loss can give identical savings for
different amounts of closure. No replacement scores examined yet.

## Rebuild the original opportunities and forecasts

Follow [T-49's plan](../convergence-plan.md) and [implementation](../convergence.py)
at 88f3a6735. Verify the launch S01 dialogue CSV and twelve S06 v2
files against [their hashes](../inputs.sha256), and S19A against
[its ledger hash](../../SOURCES.md#s19a-retagged-deployment). Group
all views, including 078b, by [recording date](../../tools/encounters.csv).
Use only 16, 24 and 29 April 2014 and 2, 19, 26 and 31 March 2015.
No fitting or holdout. The labels reuse the same field work.

1. In S01 use REC deployment suffix, TsTo and gaps rounded to ticks
   of 0.1 µs. On each pair of same-day tags in lexical order link
   openings with four initial gaps each ≥15 ms, sum ≤2 s, each
   corresponding difference ≤1 ms. Bin right minus left onset in
   seconds by floor(offset + 0.5). Keep only a unique modal bin with
   ≥5 links. Report displaced bins (±1 through ±10 s). This is
   retrospective matching. Use local first arrival +2 s as decision
   t on each tag. Require agreement on fast (sum <500 ms). Reject a
   reused linked row, a different series' click through t within 2 ms
   of any of the five, or another start on either local record within
   1 s with four gaps each within 2 ms of its local opening and fifth
   mark by t. Retain other overlaps, flag another mark in [t−2,t].
2. Use 10 Hz S06 p and pitch in degrees, index zero at record start,
   replace p[0] by p[1]. End before 30 s short of release in seconds
   (106a 30655, 106b 32175, 114b 23390, 119a 33470, 119b 31620,
   061b 26830, 078a 35600, 085a 34260, 090b 32485), otherwise file
   end. Require finite data from index floor(10t)−2011 through
   floor(10t)+60 inclusive on both. In date, left onset, left file
   line order retain eligible pairs ≥6 s since the last retained
   start on each tag. At any instant take the median of its floored
   sample index and nine preceding samples, flooring median depth at
   zero. Every opening counts once.
3. Primary subset requires exactly one S01 role 1 (possible caller A),
   other non-focal (possible recipient B). Both must have exactly
   one S19A match on tag, onset and first four gaps at S01 precision
   among series of ≥5 clicks with Focal agreeing with role == 1.
   Abstain on direction otherwise. Agreement cannot establish direct
   paths, attachment throughout, hearing or identity. A third caller,
   echoes, copying and changing clock or propagation delays remain
   possible. Missing marks cannot certify silence.
4. At t forecast closure, current absolute depth gap g minus absolute
   gap at t+5 s. For lag 0 and lags 10,15,…,180 s build a state at
   t minus lag. Per tag take depth / 5 m, last two consecutive
   five-second signed changes each / 1.5 m, pitch / 10 degrees and
   count of S01 starts in [origin−12,origin−2) / 3. Add absolute gap
   / 2 m once. Find five earlier states nearest to lag 0 by summed
   absolute differences, ties to shorter lag. History h is their
   median subsequent five-second closure capped at g. Cue q is h on
   slow openings and min(g,h+0.5 m) on fast ones.

## Change only the future used for scoring

For any two endpoints x and y let c = g − |x−y|. Saving in metres is
|c−h| − |c−q|. Average within each date including all slow zeros, then
average the dates equally. Verify the observed 127 and 53 scores first.
Lock g, h, q, membership, roles and weights. In the 53 replace B's
endpoint with max(0,2z(t)−z(t−5)) where z is its own depth. Keep A's
observed future. This preserves motion through decision, including any
early response. Repeat substituting only A and then both. Repeat all
three replacements holding each replaced tag at its decision depth.
Report each loss of saving (observed minus single replacement) and
interaction (observed minus both single scores plus joint score).
These need not add linearly. Use unrounded scores for the sign test,
1e−9 m tolerance only for row comparisons.

Challenge the choice of continuation without choosing a decay rate.
Allow B's endpoint anywhere between hold and continuation, independently
per opening. The farthest endpoint from observed A gives minimum
saving. Clipping A's endpoint to that interval gives maximum saving,
since saving is nondecreasing in c. Average these row extrema to get
sharp bounds. They describe the stated set of synthetic outcomes, not
probabilities. As a separate ambiguity check on all 127, keep the 53
directions and on each other row try both choices of which **one**
tag to continue at full speed. Report lower and upper mean saving.
This cannot resolve a third source or errors in the 53 labels.

Report date counts, all omissions of one date, and every primary fast
line pair (S01 header = 1) with observed and substituted savings.
Count better/tied/worse against history and how often replacing B
changes closure versus saving (tolerance 1e−9 m). Inspect
1350/1501 directly. Independently recompute the directed contrasts
from original rows and tag files, checking the identity
saving = 2 × clip(c−h, 0, q−h) − (q−h).

## Decision and replay

The claim is necessity for the **sign** of this specific saving. With
a positive observed saving, a positive saving after replacing B refutes
that requirement for the specified continuation even if the size falls.
When observed saving is nonpositive the necessity test is inapplicable.
Otherwise a nonpositive replacement score is consistent with dependence on B.
Require the reverse substitution to retain positive saving and the
contrast to survive each date omission and holding B before treating
it as specific to B. Otherwise call specificity unresolved. Report any
sign changes over the interval. No significance claim with three dates.
An inability to recover T-49's sample and scores to published rounding
blocks interpretation. No substituted endpoint estimates a causal effect.

Use the [vertical gap inputs and environment](../README.md#vertical-gap).
From the repository root run
`"$D/gap-env/bin/python" -I experiments/gap-listener/score.py "$D"`.
Only new synchronized encounters with independently identified roles
and measured recipient behavior could establish transfer.
