# Does most of the gain still locate starts if B's history changes?

23 December 2026 · @zelibobi4 with OpenAI Codex · exploratory audit

Closest is [T-1208](../../theories/current/buzz-placement.md) on the same
199, 182, 186, 241, 244/245, 255 and 259 encounters. If the majority
timing gain and three winning pairs survive recomputing the next five
forecasts after each alternative start, freezing B's observed history
cannot alone account for that split.

I know the parent's 81% placement share, clock reversal and pre-cue
imbalance, [T-547](../../theories/current/buzz-within.md),
[T-1230](../../theories/current/buzz-history.md) and the separate
restart analyses #810, #1092 and #1962. T-1208 explicitly scored a
fixed list. Its arithmetic is not in dispute. Here an alternative
start changes the recent activity used by later forecasts. The rival
is that apparent timing information mostly reflects predicting how
many minutes contain starts once B's own persistence is respected.
No fresh outcomes, split, reservation or independent replication.
Checked LOG, SOURCES, open PRs and #1062. No new synchronized
wearer records with verified arrival identified there.

## Reconstruct the forecasts

Copy the [parent sample](../buzz-placement/score.py), [fit](../buzz-within/score.py)
and [release checks](../buzz-direction/score.py). Use the same
[tag inventory](../reciprocal-clocks-plan.md#tag-inventory) with these
eligibility rules. Use all ordered distinct tag pairs within each group,
including all six directions on 199. Join overnight rows to their group.
No other tags, 254a, 255d, double deployments, partial dates or alternate
annotations. The same animal might occur on different dates.

* Train on [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  Manuscript_mtab_etab.Rd, mtab Tag_ID, Start_UTC, Session equal to
  Baseline, depth_first, fl_rate, nBUZZ capped at one. Use 199a/b/c
  (18 July 2005), 182a/b and 186a/b (1 and 5 July 2017).
* Evaluate [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
  Supplementary_data.Rdata, mtab ind, datetime, fitBool_baseline true,
  depth_first, fluken and BUZZ_pres. Use 241a/b, 244a/245a, 255b/c and
  259a/b (overlaps starting 29 August, 2, 12 and 16 September 2019).
  Keep both directions together. No new evidence of source identity.

Sort each whole tag from its first row on UTC seconds rounded to tenths.
Require consecutive 60 s steps and known baseline masks for every
included minute. At B minute start t with finite first depth ≥20 m,
predict a marked feeding buzz start in [t,t+60 s). A zero allows an
ongoing buzz. Require the previous five B minutes complete. Select
the latest A minute starting ≤t−90 s after any clock offset, require
its end 30 to under 90 s before t. Require that minute and the four
before it complete. Complete means baseline, finite first depth and
stroke measure, known binary start flag. Never fall back. Score only
baseline B targets with known flag. Count exclusions by step and
follow-up losses by A flag X. Check truncating later marks. Use study
wearer assignments. Neither source resolves hearing here. Pre-existing
activity, echoes, movement, prey and unverified arrivals limit inference.

H uses B's current first depth, signed changes over one and five
minutes (later minus earlier), previous and five-minute mean strokes,
last and penultimate flags and sum of five flags. C appends A's first
depth in the cue minute, one- and four-step changes to that depth,
cue and five-minute mean strokes, sum of the four flags before X,
flag immediately before X, absolute gap between those A and B depths
and lag from cue end in seconds. Fit H and C to B's outcome, q to
X with C inputs. Give training rows weight one divided by the number
of eligible donors for that B minute. Standardize by weighted training
mean and population SD (replace SD below 1e-10 by one). Minimize
weighted summed natural log loss plus five times squared slope norm,
free intercept, Newton from zero until largest absolute step <1e-10
or fail after 50. Add log(1.5) × (X − q probability) to H or C logits
to give D or F. A mark should raise the chance of B starting.

## Change only the histories in the score decomposition

Within each direction, break at every missing scored minute. Initialize
each stretch with B's five actual prior flags, oldest first. Hold timing,
motion, eligibility and A inputs fixed. For every binary B sequence
recompute H, C and q at each step from the current five flags, then
append that step's proposed flag and discard the oldest. Multiply the
model probabilities of the proposed outcomes. These are probabilities
under a specified unidirectional replay with fixed covariates, not a
joint model of movement and both animals. Never feed B's eventual total
into a live forecast.

For a stretch with k positive minutes, count loss is minus log summed
probability of all paths with k starts (positive minutes). Sum paths
by last five flags and running total. Placement loss is observed path
negative log probability minus count loss. All-zero or all-one stretches
give zero placement loss. Reproduce the parent's fixed version by using
the observed history on every path. Require identical ordinary losses.
Independently verify the path sums and the original source joins.
Output every stretch and use T-1208's case file for all individual
forecasts and misses (threshold ≥0.5).

Sum each loss per encounter, divide by all scored minutes there and
average the four means equally. Require ≥20 mixed stretches across
≥3 pairs and positive ordinary H minus D saving or call inconclusive.
Predict **strictly more than half** that ordinary saving in placement
and strictly positive placement saving on at least three pairs.
Retire this majority prediction if either fails. Otherwise report it
only for the nominal replay. Report all four omissions and central
95% of the 256 ordered four-pair resamples (linear quantiles).

Challenge generalization with T-1208's guards. Require positive
placement savings on every omission, C versus F, D over reversing X
within each stretch (keep original A history, recompute q along each
B path), and H versus D when shifting A alone by −15 or +15 s and
rebuilding eligibility with training fixed. Any failure blocks a
robust timing claim. These are stresses, not measured error bounds.
Report B's last complete pre-cue activity by X. Stop after the audit.
Next need new synchronized arrivals and prey measurements.

Use [T-1208's replay](../README.md#placing-buzzes-within-a-dive), then
`"$P" -IB experiments/buzz-feedback/score.py "$D" "$D/placement.csv"`.
