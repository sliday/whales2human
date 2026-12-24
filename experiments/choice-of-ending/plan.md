# T02 · Does the other history tell us which alternative?

@Nafarion with OpenAI Codex · 2026-12-23 · **exploratory**.
Local analyses and a second reconstruction precede this branch.
We already know 24/30 apparent matches, 26/30 baseline choices
correct, 205 conflicts, 1,126 targets and no stable benefit from
longer other history. We have also seen the third-role barrier,
shared-click and exact conflict-count audits. This first commit
records what was done and a new stress test. It does not register
any earlier result as held out.

Closest is [our #1853](../../theories/current/intervening-call.md)
on the same dates. To separate copying from changing to an already
likely alternative, hold the probability of leaving the favourite
fixed, then ask which way the whale turns. A second view fits a
longer history without imposing a direction. [#1887](https://github.com/DenisSergeevitch/whales2human/pull/1887)
and [#1898](https://github.com/DenisSergeevitch/whales2human/pull/1898)
ask about openings, [#1966](https://github.com/DenisSergeevitch/whales2human/pull/1966)
about count and [#1997](https://github.com/DenisSergeevitch/whales2human/pull/1997)
about a later stopping risk. Here every score is for one of four
possible endings, given a retrospectively valid three-click prefix
or its earlier part. No listener identification or count forecast.

## Shared inputs and definitions

Adapted from [#1853](../intervening-call/plan.md) and [#1841](../fourth-return/run.py).
- S19A rows Whale 1 (wearer label) and 2 (pooled other) only, Tag by REC.
  Restore sw061b00 subsections from S01 via unique REC chars 7–9 among
  sw061b marks within .0001 s of TsTo as in half-second/sections.py.
  TsTo onset and first nClicks−1 ICI fields. Dates from tools/encounters.csv.
  Use #1846 roster 106a 114b 119a 061b 078a 085a 090a for early,
  091a 097a 100b 103a 115b 133a 134a later, each with sw prefix.
  Across *all* tags same date mark both valid Whale 1 trains disputed
  if counts agree across tags and each gap differs strictly less than
  .002 s, using decimal seconds. Break at either disputed row.
- S04 27 launch worksheets each its own block. First sheet from row two,
  sorted nonempty click times E onward, skip empty series, count must
  equal A. Omit any sheet with B outside numeric 1 (wearer) and 0 (other).
  Exclude sw140b_Coda_27 and sw143a_Coda_8 (#152). Use sw140b May 20 and
  sw143a May 23 2018. Repeat with sw140a replacing sw140b.
- Dates in tag order above are 2014-04-16, 04-24, 04-29,
  2015-03-02, 03-19, 03-26, 03-31 (early), 04-01, 04-07,
  04-10, 2016-04-12, 04-24, 05-12, 05-13 (late).
  S04 is May. Keep views of any one date together. Reader also checks
  S62R and S05, excluded from analysis. Use IDN on role 1 in S19A
  except 0000 and 9999, assigned at tag level. No identity inferred for
  blanks, S04 or role 2. Across encounters overlap of animals remains
  possible. In particular May is two reused dates, not a new population.
- Sort inside each block by onset then input row. Worksheet intervals
  are differences of consecutive sorted times. Valid means 3–41 clicks
  with positive finite gaps. Define ending ratio as final gap divided
  by the mean of all earlier gaps. Class from decimal ratio rounded
  half-even to nine places, 0 below .8, 2 above 1.25, 1 otherwise.
  Log ratios are unrounded. Histories are scanned newest first
  separately per role, stop at the first unfinished call of that role,
  cap at three usable calls per role. Only onset steps in (0,10] s
  continue a segment. History uses onsets no older than 30 s.
  Disputed labels are screened using the full archive. This is a
  conditional test given supplied segmentation, identity proxies and
  admissible starts. It is not an online detector.

## Local study 1 · direction, recorded here after the results
## Forecast unit and historical information

Use #1853 blocks, splits and ending classes. Prune
at omissions and invalid marks, resets at nonincreasing times and
gaps >10 s, max age 30s. D is each valid supplied role 1 onset
with a previous own start P within this history, P ended >=100ms
before D onset. A is the most recent other start in history only
if it too ended by the same cutoff. Do not skip unfinished calls.
Without A, train on D and keep its base forecast. Role, valid marks,
annotation ends of past calls and disputes are given retrospectively.
Issue at D click 3. No later timing, count, movement or type in
forecasts. Outcomes 0,1,2 for compressed, even or extended ending if
there is any future click, class 3 if D ends immediately. STOP3 keeps
the already measured D2–D3 gap out of the future classes. Earlier
completed 3-click calls remain valid past classes.

## Baseline

For every test date, learn only on early rows excluding that date,
its ±1 day neighbours and test wearers when named. Give each training
day equal weight normalized to mean 1 across rows. Multinomial logistic
ridge, all 4 logits, penalty 4 (loss plus 2 times sum of squares) on
standardized features and intercept, population s.d. floor (replace
s.d. <1e-8 by 1). Predictors at D3: log first, second and sum,
absolute log ratio, first and second log squared, log product
interaction (log first times log second), log(P first/D first),
log(P second/D second), log last P gap relative to mean earlier,
log P duration, log click count P, indicators P=0 and P=2, frequency
of P class among up to three preceding completed own calls including
P (stop at incomplete), P time since onset, previous counts of
own/other starts and trailing run of own starts, indicator A usable,
A age at D (30 absent), indicator A is more recent than P. Prefix
forecasts fixed under nulls. Check prefix erasure.

## Primary correction and rival

M = most probable continuing class among 0..2, smallest wins ties.
Primary conflict: P=M, A present and A differs from M. Do not drop
third outcomes or STOP3. Compare to baseline on all role starts,
leaving non-conflicts unchanged. Reweight A by 1.5 renormalizing
only continuing classes; keep STOP3 mass constant. Rival: generic
change, reweight *both* non-M continuing classes by the same common
factor such that the TOTAL mass on non-M is identical to directional.
Thus only the division of alternative mass differs. Show A, M,
third class and STOP counts, expected and observed A shares among
A/third, and log losses in nats, averaged per day then across days
including days without conflict. Also Brier and conditional on 4+
as diagnostics. Count actual informative conflicts (A/third) and
earliest disjoint triples (nonoverlap by call slots including P and A).
Phase rotations: circularly shift sequence of available A class labels
within each contiguous segment of other starts (all valid other calls
in a segment between resets), same shift for repeated references to
the same A, 999 shifts seed 1853. Recompute conflicts, mass and loss
each time. These are conditional feature disruptions, not plausible
new conversations. Check independent shifts of the other classes
within segments in groups by duration (<.5 sec vs >=.5).
Also inspect role reversal, #1853 strict and alternate tag, test/train
date removal, named wearer omissions, and attributed later vs earlier
A (more recent than P). No invented identities for anonymous datasets.
A reverse-in-time diagnostic may use the first subsequent other ending
in the same segment within 30 s; never include it in prediction.
No result can establish correction, intention or hearing.

## Reading

A lead must reduce log loss vs base AND generic on each panel and
beat 975/999 rotations of the generic-vs-directional gain in each,
survive date and animal removal, and not be matched by the future
control. Need at least 10 disjoint informative cases on each of
five dates per evaluation panel, and no day >40% informative.
Assess attainable resolution before reporting scores. Record exact
counts if sparsity precludes inference. Post-score developments
must be identified. All prior tests make this exploratory.

## Local study 2 · history, recorded here after the results

## Fixed examples

Same D and splits as study 1, P usable, 4 outcomes including
STOP3. Same denominator for all clocks and models. Issue at onset,
D2 and D3. Freeze all history features as of D onset each time.
Use the above history and reset rules to collect the last 3
completed own and last 3 completed other starts separately. The most
recent of each precedes any older by construction. No use of D length,
D end, annotation type, current count beyond 3, future or other
clicks after the anchor. Train only on early days excluding test day,
neighbour and named test animals, same four-class standardized ridge
4 as study 1. Compare separately refitted nested models in
bits per mark (log loss divided by ln2), equal weights on each day.

## Sequence of predictors

G: timing only (features 15:22 of correction zero-based, time since P,
counts of both roles, trailing own run, A present and its age/default
and recency), counts of completed own and other histories capped at
3. With D2 add log first gap and square. With D3 also log second,
square, product of logs, log sum, absolute log ratio. All subsequent
models have the corresponding clock's G.
- P adds log first and second gap of P, relative ending log,
  indicators of compressed/extended class, and whether 3 clicks.
- H adds mean of same 6 descriptors across up to two older own
  histories; use zeros if no older. Presence already controlled in G.
- A adds latest other 6 descriptors, zeros when absent.
- L adds mean across the two older other calls as in H.
- I adds interaction features: share of available other ending classes
  matching P, that share times fraction of available own classes
  matching P, and that share times absolute difference between log
  first gap D and P (last interaction only for D2, D3). Missing share 0.
  Refit all coefficients each time. A small sample may lose to a
  simpler model; no fitted gain threshold hunting.

## Reading

Primary test is L vs H on each clock. Secondary compare L vs A,
I vs L, H vs P and each model's own score along the prefix. Require
a positive extra partner gain of >=.05 bits (#1111 yardstick) on every
panel at a clock, robust to deleting each date and named wearer,
and >983/999 perturbations (three clocks). Fixed fitted forecasts
on test dates under circular shifts of all other descriptors in each
reset segment (seed 1853) keeping times and slot IDs fixed and repeated
uses consistent; recompute summaries. Calibrate as a stress test of
label specificity only. Show own contribution using same disruption
to all historical own descriptors, test D and slots unchanged. Show
late March 2 training removal, strict, reverse roles, label-preserving
and minimum tag views per #1853, equal-event pooling, raw accuracy and
Brier alongside. Evaluate all-clock comparison after selecting D
with >=3 other histories, report size and disjoint spans. In a second
fit use only the last A when assessing extra own history so order of
feature addition is visible. No causal or semantic interpretation.

## Clarifications and known follow-ups

Use natural logs except where converting loss to bits. In both
analyses training means and population SD use the same weights as
the loss. Fit by L-BFGS-B from zero with 2000 iterations at most.
Study 1 uses relative loss tolerance 1e-14, gradient tolerance 1e-9,
study 2 uses 1e-13, 1e-8. Generic is conditional on A too. Disjoint
spans use earliest finish first, block slots inclusive from earlier
of P and A through D. Diagnostic PA omits older histories from L.
All shifts include zero and use NumPy default_rng. Only other
rotations are relevant to specificity. Own rotations can substitute
the target itself and use the future, never score them as forecasts.
The future diagnostic restricts to A present and another role-2 start
within the next 30 seconds of the same segment. A timing covariate
(age or completed status) can already carry information about a partner.

The strict view disputes either role across tags for the same pattern
match. Minimum and labelled take alphabetically first and last tag by
date respectively (labelled uses sw133a over sw133b, minimum uses
sw140a over sw140b). Two excludes S19A Tag/REC with any Whale >2.
Reversed predicts role 2, retaining the same tag ID screen. The
original reader drops roles >2 before segmenting. Following
[#1909](https://github.com/DenisSergeevitch/whales2human/pull/1909),
also reinsert every such row in its original section as a hard break.
A separate collision check breaks at both calls when adjacent click
times across valid marks in a block are within .001 s inclusive and
from different trains. Keep the original two-role filter in that pass.

Post hoc: in informative conflicts compare the other class to the
larger model probability of the two alternatives (lowest index if tied).
Count head-to-head disagreements and changes of four-way argmax.
For each segment enumerate circular shifts of all other classes.
Show whether A can change to the third class for that D, also when
requiring the entire segment's conflict mask to stay fixed. Tabulate
the fraction giving at least as many informative hits as observed by
convolving integer frequencies across segments, with and without
the fixed mask. Count other alternatives already completed within
the past window. These checks diagnose variation, not plausible
counterfactual conversations.

## Additional check specified on this branch

An unchanged fitted model can lose badly after shifting its inputs
even if it has merely fitted local coincidences. Refit the full L
model on displaced training descriptors as well, preserving tag,
date, segment and nuisance timing, using the third-role barrier
version. For each segment rotate all six other descriptors together
by one random offset (uniform from zero to size minus one, in original
block traversal order). Use 999 draws from NumPy default_rng(2021),
same shift for every appearance, training fold and prefix within a draw.
Keep target, completed-slot indices and own history fixed. Use the
same H baseline, exclusions, standardization, models and three clock
criterion as study 2. Compare H minus L in bits per mark, date-balanced.
Report strict wins, median and central 95% reference range per panel.
No inference from shifted labels as forecasts. Fail if the original
lead does not survive across all panels or shifts. No threshold
selection among the clocks. This is a stress test on known dates.

2026-12-23 08:48 UTC, reconciliation after scoring. An independent
reader screened **all** valid marks including extra roles before
reducing to roles 1 and 2 in the collision audit. The initial port
used only roles 1 and 2 in that screen. Keep both. The barrier pass
always restores extra roles as hard breaks regardless of collision.
For the enumeration report both the absolute hit count tail and
the hit fraction tail conditional on at least one informative case.
They differ when shifts change the number of conflicts.

## Original post hoc component check, already run locally

After audit 03:26 UTC. The exploratory L to I improvement on late
onsets is large and survives deleting any one date. Does it really
need a combination? Is the change concentrated in starts that have
no A and thus cannot carry that cue? Fix the exact folds and perform
a nested ablation. First add only the fraction of agreements of A
history with P. Then add the *product* with own agreement. At D2
and D3 additionally add the product with the absolute first log-gap
difference (the original I). Compare also to the agreement indicator
of the last A alone. Decompose log score by absence vs presence of A,
latest only vs multiple, and individual test day, keeping original
weights. Compare the amount contributed by a missing-case forecast.
A local refit need not imply an effect of that cue. Check a negative
control: at training and test replace other agreement by the fraction
of own earlier endings (including P) equal to P. This still encodes
own persistence and missing A. Also report a simple recent-history
copy rule with a smoothed training marginal: give 3/4 to repeating
the previous *four-class* own label including STOP3, plus 1/4 to
class frequencies over training days (one pseudocount per class
after equal-day weighting). Descriptive, no new threshold.

For this component check, P repeats as STOP3 if it has just three
clicks, otherwise by its class. The fake share is zero without A.
In the fraction tail, condition on a positive trial count **after**
rotation. For unrestricted shifts the comparator is 24/30. The
denominator changes, so the absolute hit count answers a different
question. A train's 'past' alternatives include any other-role onset
in the same segment within 30 s whose end is at least .1 s before D.

## Recount notes after review, 2026-12-23

These details describe the code already run. The original write-up
left multiple readings open. The cutoffs of 975, >983 and .05 bits
in the two local studies are post hoc. The local 03:26 ablation
and repeat check first appeared publicly in ca07f8e42, after the
initial plan d8d3630e0. Only the additional refitted displacement
test was specified on this branch before its calculation.

* In both studies on a training fold with N starts and K dates,
  each start on day d gets w = N/(K times the number of training
  starts that day). Center and scale with the weighted population
  mean and SD, replacing SD below 1e-8 with one. Minimize the **sum**
  of w times negative natural log probability of the observed class
  plus 2 times the sum of squared parameters, including intercepts.
  Fit four logits with no reference column suppressed.
* Immediately before D at t, use starts at t−30 through strictly
  before t since the latest reset. Count all surviving earlier
  starts by role in this window, even unfinished ones. Count the
  trailing own run backward only inside that list, stopping at the
  first other start. Separately, per role, take at most three most
  recent calls, stopping if one ended after t−.1. This completion
  rule governs shape availability, including P and A.
* Use the loader order S19A (Early then Later), then S04. Sort keys
  lexicographically by (ISO date, Tag, REC, section) or (ISO date,
  worksheet file stem). Sort rows within key by onset, then input
  line. After all exclusions and resets above, visit segments in
  that order, adding an other-role sequence on its first valid
  other start. Include all such sequences even without an eligible
  D or any reference to their labels. The main pass has 133, 57,
  12 sequences, including 16, 9, 0 singletons.
* In study 1 start one NumPy default_rng(1853) for the whole run,
  continuing through all three panels. For each nonempty sequence
  of n other starts in order, call rng.integers(n, size=999) once,
  including n=1. In replicate b read slot j from (j + draw[b]) mod n
  everywhere that slot occurs. Zero shift is allowed. For the
  duration variant restart at 1853 and within each segment do this
  first for durations ≥.5 s, then for those below .5 s, skipping
  empty subsets. Count a win only when shifted date-balanced gain
  is less than observed gain minus 1e-12. Ties do not win.
* In study 2 fixed-fit shifts restart at 1853 for each clock and
  each target role. As above, visit the nonempty sequences of the
  selected role by first start, moving whole descriptors with a
  vector of 999 offsets per sequence. Use the same strict tolerance.
  The separate refitted test uses one default_rng(2021), replicate
  outermost, then a scalar rng.integers(n) for each nonempty other
  sequence in the same order after restoring barriers. Share the
  mapping across all clocks and folds. Compare observed > shifted
  directly in that test.
* The future diagnostic needs A and the first valid other onset
  strictly after t through t+30 inclusive before the next reset.
  Recompute the conflict under each candidate. Leave both forecasts
  at baseline without the required candidates or on a non-conflict.
  Score all D, including zeros of the gain. The matched past version
  also needs both candidates. For the extra restricted comparison
  keep only starts with both, recomputing equal-date weights among
  retained starts before scoring. Future marks are diagnostic only.

Run review.py for the post-review sensitivity checks. For mean
loss divide training weights by N before fitting, leaving the
penalty unchanged. Separately replace only the two counts and
trailing run by counts back to the segment reset. For concentration
remove a test date from the aggregation with predictions held fixed.
For the extra tag check use the same full same-day #1853 match set,
including any valid role on another tag of the same click count
with each gap differing by strictly less than .002 s. These
matches alone do not identify the sender or verify arrival.
