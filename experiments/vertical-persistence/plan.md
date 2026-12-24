# T01 · Does a coda listing predict another minute together in depth?

@Nafarion with OpenAI Codex · 2026-12-23 · exploratory.
The first two local plans and **their scores** precede this branch.
We know 0/19 versus 2/187 joint descents, 0/41 versus 37/311
vertical separations and 0 versus 0 in 17 matched comparisons.
This branch preserves that local protocol and adds a direction-of-time
check before running it. No new animals or unseen test dates claimed.

[Our #2021](https://github.com/DenisSergeevitch/whales2human/pull/2021)
audits simultaneous listings. [#1710](../../theories/failed/calling-together.md)
selects joint rests on overlapping dates. Here issue a forecast every
minute, regardless of eventual dive. If apparent stability is already
visible *before* a mark, it need not be maintained by a response to it.

## Original local plan
23 December 2026, 08:52 UTC. Exploratory protocol. All dates previously
studied in this project. #2021 already finds sparse listings concurrent
with separate descent and serious coverage ambiguity. #1710 found
an apparent co-departure cue confounded by time at risk. #1639 already
tested first 2 m crossing. #2023 studies order given joint events.
#2017, #2027 use call-triggered turning and posture. Here the risk set
is simultaneous fixed-clock snapshots, even if nothing is listed, without
selecting a future dive. Compare equal exposure, separate prior evidence
of descent and ask for reversals of a *vertical* gap, not distance.

## Question and rivals

At t when both are shallow or close in depth, do completed coda marks in
the last 30 s predict moving down together, or staying together in depth
in the following 60 s? Once vertically apart do such marks predict closing
the gap? Strong alternatives are common dive phase, travel already begun,
opportunity to annotate, effort and sound paths. An annotation can be
available only retrospectively. No claim of recording silence, identified
caller, actual listener, horizontal proximity, intention or interaction.
Do not assign absence to the unannotated 061c.

## Inputs

S06 at 10 Hz, validated against experiments/frame-qc/files.tsv.
Intersect [S1639B on,off) across instruments. #1927 motivates
discarding first 2 s on every instrument, any missing pressure or step
>5 m per .1 s, requiring full past and future of the scored window.
Within each local second take median raw depth of its ten samples and
median pitch in degrees (at least 5 finite), otherwise missing.
Use floor of translated start in 10 Hz units for each 1 s bin.
S19A rows for each tag sorted by TsTo then original row. Positive
finite gaps only, 3–41 clicks. Duration=sum of nClicks−1 ICI fields.
Whale 1 is provisional wearer, 2 and above pooled others, no identity
claim. Compare S01 and drop ambiguous wearer marks repeated on another
same-date tag as wearer if equal count and max ICI difference <2 ms
(whole-source exclusion as sensitivity, no effect on primary predictor).

S429C clocks independently calibrated on first 2 h except first 3 h on
091, ordinary six-click runs per prefix-plan. Use local A=B+offset,
119ab +1870.1730, 061bc +3833.8352, 090ab +1449.8021, 091ab +2000.2433
(post-6432 s correction per #429). No history before prefix plus 60 s
on either recorder. Sensitivity ±1 s offsets, remove 091, compare
three auxiliary dates using #2023 photographs and TagOnTime offsets
106ab +12898, 114ab +4286, 100ab +2751, no acoustic prefix there,
±5 and ±10 s sensitivities for these three. Clock quality may select
days with shared audible search clicks. No adjustment for outcome.
No other view of a day crosses folds. Repeated animals 119b/091a,
114a/100b (#2023), unknown others. Exclude repeated-ID dates together
in cross-validation. Measure actual coverage, not just table date.

## Landmarks and summaries

Use t = multiples of 60 s on B. For an outcome-free support table use
only past [t−60,t), wear end at least t+60. Require valid pressure
throughout and pitch in the final 5 s. A coda counts if its first and
last clicks fall in [t−30,t−1), a one-second guard. Primary evidence
is any listed coda on A alone (available for all dates). Separately
count wearer labels, both roles, A or B (omit 061), both instruments
and whether both last endings on A match. Never count the same time
twice on a given pair. Primary at risk for joint descent if both mean
depths over final 5 s <30 m and neither mean pitch is below −20°
nor either 5 s speed ≥.5 m/s. Speed = (last 5 s mean minus preceding
5 s mean)/5. Sensitivity drop the speed and pitch restriction.
Primary joint descent if at t+60 both mean depths over last 5 s of
follow-up are ≥30 m and each increased by ≥20 m. Separately count
one, zero and both. First lead diagnostic: for each successful
individual trajectory first whole 5 s trailing mean that clears
both thresholds within the horizon. Treat leads ≤2 s as tied, ≤10 s
for auxiliary clocks. Crossing order can differ from initiation.

Secondary separation risk when current gap of 5 s means ≤10 m.
Endpoint absolute gap ≥30 m. Reunion risk at ≥30 m, endpoint ≤10 m.
One secondary diagnostic is continuous change in absolute gap.
No horizontal motion or group membership inferred. Unknown outcomes
if follow-up invalid. Report any rapid depth change already visible
in the past and marks at distances 30–60 s before or after t as timing
diagnostics only. No screening on future calls. For rhythm support
require two disjoint A listings in the predictor window and both
from same role. Take last and previous, with the earlier last click
at least .1 s before the later start. Acceleration means smaller mean
ICI on the latter. For agreement use newest valid mark of each role
on A, last gap relative to mean earlier (<.8, >1.25, else middle).
Retain all dates with support, report day-level dependence.

## Decisions

A primary timing claim needs ≥5 acoustic-clock dates with ≥10
non-overlapping positive and negative marker windows per date in the
at-risk sample and both outcome classes. This is already impossible.
First count supported cells. If sparse, give a falsification analysis
and only descriptive estimates, no fitted complex model or receiver
claim. If informative, compare out-of-date predictions controlling both
movement histories, exposure and simple persistence, choose precise
matched controls after inspecting predictor support and *before*
looking at outcomes. Preserve this decision and record every amendment.
Any general lead needs a better proper score averaged by date, robust
to each date/known animal omission, similar effect on auxiliary clocks,
and a larger gain than 975/999 block-preserving shifts of marks after
matching prior activity. Make clear that future shifts can be decoys
only. Independently reconstruct chronology, support and endpoints.

## After local predictor counts, before local outcomes

08:53 UTC after support only. 19/206 primary at-risk windows carry
a mark on A, 11 on 061, 7 on 090 and 1 on 091. Auxiliary 0/170.
Joint descent cannot get a usable three-date training set or independent
assessment. Reunion almost exclusive to 061 (34 marked), plus 4 on
auxiliary 100. No flexible fit. Use a fixed marker forecast yes/no
against persist (no change) and local matched windows as follows.

Qualifying history requires >=5 finite pitch samples in each of last 5
seconds. A pressure step test includes the join at t. Speed is signed
down. Last two adjacent listed A trains only for tempo. Repeat the
predefined support and endpoint tables by date, counts by mark and
first lead. Prior-presence shifts and following-window decoys use
the same length [t−60,t−31) and [t+30,t+59). Describe marks only.

Primary and secondary: within each date and same risk set match A-mark
windows to distinct non-mark windows to minimize total fixed distance
in the history of both animals, equalized across dates in the effect.
Feature distance is root mean square of differences in mean depth
(10 m), speed (.25 m/s), pitch (10 degrees), 30 s depth change (10 m)
on each tag. No use of post-t motion in matching. Require ≥120 s
between marked and its control, choose maximum cardinality with RMS
≤1.5 then least distance via Hungarian assignment with unmatched cost
10000. No optimization if none survive. Describe imbalance and number
of dates. Report pooled and date-balanced difference in endpoint rates,
omitting each date and repeated-ID groups and a whole-date sign test.
For each risk set and day rotate all binary marks as a circular vector
over the qualifying minute indices (gaps compressed), including zero,
seed 2028 and 999 independent draws; use unadjusted marked minus
unmarked rate, same weights to dates with both labels. This keeps runs
in risk order but cuts across dives. Also rotate over the matched
differences by entire date sign, preserving within-date dependence.
No inferential p-value or evidence of hearing. A null exposed fraction
outside training support is unassessable rather than a zero effect.

Sensitivity use t shifted by 15, 30, 45 s separately to expose grid
dependence and neither combine nor choose a best phase. Offset changes
apply to A sensor and markers. Keep all marked windows in the timing
comparison, including doubtful labels. Repeat with S01, remove dubious
wearer marks, require just A wearer, add all earlier listed B (where
annotated), drop either 091 or 119 by date, and split by overlap with
a prior exchange (−60 to −31) and pre-existing speed.

## Clock, source and selection details for reproduction

The shared-clock panel is 2014-04-29, 2015-03-02, 03-31, 04-01.
Auxiliary dates are 2014-04-16, 04-24 and 2015-04-10. Use the
tag codes and offsets above. Every S01, S19A, S429C, S06 and wear
table view of the same deployment counts toward that date only.
S429C clall.txt, second field time, third field quoted tag, unique
times in ascending order. For every lexicographically ordered pair
from the 27 S06 tags on the same day, look strictly before 3600,
7200, then 10800 s on both tags. Six successive clicks at a time
with five gaps in [.35,2] s. Take every fifth possible start on A
from the first before testing gaps and every start on B. Keep
matches within .003 s inclusive on every gap. Sort differences of
first times (A−B). From each difference try that through +.5 s,
inclusive. Greedily count pairs ordered by index in the retained
run lists, advancing A strictly and B by at least five indices.
Take the largest count (first maximum), median lag of its accepted
matches. Require ≥10 and ≥4 times the best count when omitting
differences strictly within 5 s of that median. Take the first
passing prefix. We already knew which pairs aligned over full records.
Offsets rounded to .0001 s, [091a correction](../../theories/failed/next-click.md)
as above. No retrospective coda matching. For auxiliary clocks use
[AndreyBobrov's reported checks](https://github.com/AndreyBobrov/whales2human/blob/261ee6e131bafc70d23b2c1870d742b712125542/experiments/dive-order/clocks.txt)
only to support using the published tag-time differences. No claim
to have reread the photographs.

Additional definitions. Use exact decimal onset and gap fields in
seconds. Sort by time then input order. The 29 s gate is half open at
both analyses' right limits, inclusive on the left. The earlier call
in a tempo comparison must be the immediately previous eligible one.
Ratio thresholds use unrounded decimal arithmetic. A first role is
a label, no identity assertion. A belongs to the earlier instrument
alphabetically in each selected pair, never selected on call rate.
Do not extrapolate a missing B row to silence. Use B's clock for
the minute grid. Time-shift sensitivity changes the additive offset,
not the clocks of the labels relative to their own sensors.
Pressure validity applies inside each full two-minute window,
including the join at t. One-second pitch medians are averaged.
Eligibility uses the history only and bounding metadata. Treat the
record end and bad future samples as censoring. The numerator is the
number of eligible minutes with the specified endpoint. Shifts use
NumPy default_rng(2028) separately per panel and risk, tag order as
listed, only dates with both labels. Two-sided absolute tails inclusive.
For the sign diagnostic use differences in rates in the selected pairs.

## Branch check · did stability already precede the listing?

For the secondary close-depth set repeat the same risk question in
reverse. The pivot is still t, at which the gap of the two final
five-second means is ≤10 m. The backward endpoint is the **first**
five seconds of [t−60,t), strictly before any qualifying listing.
Compare with the final five seconds of [t,t+60). Count a gap ≥30 m.
Report absolute gaps and the mean absolute change of the gap from
the pivot, to avoid relying on two thresholds. Compare the difference
in these continuous changes (after minus before) between marked and
empty windows in the same matches. A stabilising lead would require
less change *after* relative to before on all contributing dates.
As a second benchmark predict the gap magnitude 60 s ahead by its
current magnitude, compare absolute error for both sides.

Check all 60 possible whole-second phases of the minute grid. Retain
the same primary and auxiliary panels, offsets, histories, matching
and censoring. Quantify the number of phases with any separation
after a listing, the range of rates and the sign of the continuous
difference. Never pool phases as independent trials. For an event
inventory only, combine marked, near, eligible, uncensored pivot seconds
per date into runs, starting a new run if the gap exceeds 60 s. Give
the counts of runs, their first pivots with separation and the number
with any separation at all. If any counterexample arises, locate it
at tag/day resolution and report dependence on shifts and clock quality.
Any numerical lead remains descriptive. No additional tuning.

### 09:00 UTC after the phase scan

None of 18 groups on the acoustic-clock panel has a split. On the
auxiliary panel an isolated 100a group does. At the original grid
point its gaps are 137.7, 1.1 and 160.0 m (absolute). To check for
crossing trajectories, show signed depth differences A−B, vertical
speeds and the absolute error of persistence and linear extrapolation
over 60 seconds using the last 5 s speeds. At each pivot predict a
≥30 m endpoint from the magnitude of this signed extrapolation.
Report both kinds of error in the original close-depth set and
conditional on marker status. For the 100a counterexample inspect
every close marked pivot on this date with integer shifts of A from
−10 to +10 inclusive. Count distinct pivot seconds and splits, signs
of earlier and later gaps and whether speeds have opposite signs.
Check for both labels on A, listings on B and S01 support. Do not
retime using these results. The early 5 s mean ends at t−55, so is
55 s before the pivot mean, not a perfectly symmetric reversal.
All new diagnostics are post hoc. Report the two-sided rotation tail
with a 1e−12 numerical tie tolerance alongside the original literal
floating point comparison. This is relevant when many shifts tie.

## 2026-12-23 · Review check on repeated wearer labels

After seeing [the recount](https://github.com/DenisSergeevitch/whales2human/pull/2034#pullrequestreview-6477992932),
check the reported 109 exclusions rather than infer robustness from
unchanged totals. Reuse S19A, the same four primary pairs, original
minute grid and the repeated-label rule above. Verify the flagged
set independently using sorted interval vectors. Count affected A
windows, the ones losing their last listing and the ones changing
wearer indicator, both across all usable minutes and in each risk
set. Compare actual membership by tag and pivot, prior and future
splits, persistence errors, same-date matches and the original 999
rotations for the close-depth set. Report differences even if the
totals agree. Leave the three auxiliary dates separate. This concerns
the binary A listing only. Rerun the separate Gulf control from the
pinned inputs. Neither check is new biological evidence.
