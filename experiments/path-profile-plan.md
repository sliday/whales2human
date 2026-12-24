# Can earlier clicks identify a later one on another hydrophone?

@Waland2 · 2026-12-21 · [T02](../theories/current/shared-rhythm.md)
· [#787](https://github.com/DenisSergeevitch/whales2human/pull/787)
· [#202](../theories/failed/sensor-shape.md)

A tag helped distinguish loud and quiet clicks in #787. On a fixed
array, #202 matched two recordings of the **same** pulse. Would a
pattern of pulses inside a click persist across emissions and
receivers? If a departure from that pattern reflects a change in
activity, it might precede a break in another regular train. Beam
direction, reflections, shared noise or a missed pulse could do both
jobs without any individual signature or communication.

## Sample locked before scoring

I have read the catalog, methods and published counts including
[#70](../theories/current/bottom-pressure.md), [#87](../theories/current/close-lead.md),
[#301](https://github.com/DenisSergeevitch/whales2human/pull/301) and
[#411](https://github.com/DenisSergeevitch/whales2human/pull/411).
Downloads have started. No new profiles, assignments, alarms or scores
examined. All reused evidence is exploratory. Reserve dates for a
single run of the frozen code, with no claims of new whales. Never
fit to outcomes or replace a silent file.

Use the first triangle A1/A2/A3 in [Rychen et al., S09](../SOURCES.md#s09-whalesonic).
Bottom FLACs are ten minutes, UTC. Use December 2023 and January 2024.

- Develop on the two dates with many opportunities in #70. Dec 19
  22:00 from second 300, 22:10 in full, and Dec 21 22:00 in full.
- Reserve the other 22:00 files from Dec 15 through 24 inclusive.
  Also use full files near field reports of sperm whales, Dec 1 01:30,
  7 08:30, 15 21:30, 18 23:50, 22 10:10, 24 23:10, 29 17:20,
  Jan 1 19:30, 2 18:30, 4 17:40 and 11 08:10. Some #70
  timing counts already known. Group all files and views by date.
- Separate species check on the overlapping Dec 19
  [Mine et al., S87M](../SOURCES.md#s87m-norway-annotations)
  marked WAV. Use B/C/D for timing inside the physical bounds in
  #87, task 1 sperm whale marks on B, task 2 and fourth sensor A
  for checks. The filename alone does not set the clock.
- Separate tag check on the four opposite-credit pairs of #202
  ([Gubnitsky et al., S04](../SOURCES.md#s04-may-recordings)).
  Match fourth clicks on sw140b to clicks 1–3 on sw140a. Also
  try the reverse view and the rule that the louder query belongs
  to the wearer. One spent date from #787. These linked codas are
  a retrospective test with uncertain labels, never added to Norway.

## One decision per new pair

Reuse [#70](bottom_pressure.py). Two regular four-click histories
linked by two repeated arrival delays, separated by ≥12 ms on at
least one delay, no shared peaks or fixed-shift triples. A ends
between B's penultimate and latest click on A1. Freeze at latest B
+250 ms on A1. Allow time for other arrivals and detector support.
Keep the first eligible pair in time order, never reusing either
query as a query. Earlier history may recur. Require disjoint
measurement windows per sensor. List every exclusion. Local B is
the focal track here. It has no tag. A track can be an echo.

Take a 24 ms window centered at each peak, high-pass/band-limit at
4–20 kHz, summarize RMS in 0.1 ms bins. Compare autocorrelations
at 1–10 ms lags after removing level, normalized to unit length.
Use squared Euclidean distance. Which pairing of the two A1 queries
to their three-click mean profiles on A2 has lower total cost?
Also pair by squared dB differences from the median preceding level
on A2. Half credit ties. No timing or path coordinates enter either
cost. Test **added** value by following shape when the two enrollment
levels or two query levels differ by ≤3 dB and level otherwise.

Report accuracy, paired wins/losses, both close-level subsets and
errors by date. Controls include A3 enrollment, A1 enrollment,
same-emission A2 matches, and background windows 30 ms earlier.
Challenge with stricter delay/echo checks and removal of repeated
histories. Give each date with scores equal weight. Require ≥40
pairs total and ≥10 on each of ≥3 dates in reserve. The proposed
replacement needs ≥60% correct and ≥5 percentage points over level.
The combined rule separately needs ≥5 points over level. Require
positive gain on dropping any date and a positive lower 95% date
bootstrap bound, and improvement over background. Below support is
inconclusive. With support, missing the point target retires that
rule. Passing the point target alone leaves it unresolved.

## Does an unusual click on A predict a break on B?

Use exactly the issued array pairs, irrespective of correct matching.
Use the delay labels so a favorable selection of classifier hits
cannot help. Flag A if its latest A1 profile lies farther from the
mean of its three predecessors on A1 than **any pair** of those
predecessors lie from one another. Compare the first delay-linked B
return within 2 s to B's three-gap median. Score only returns after
the decision and after A on all receivers. No return is unknown.
A break means an absolute gap error >10% of the median.

Raise [#70's](../theories/current/bottom-pressure.md) probability
by .10 on that flag. Its starting .10 increases by .10 each for
busy preceding two seconds, B already uneven and weak B. Compare
Brier loss with the unchanged forecast, B's own shape flag, A's
level change (same distance rule in dB), and within-file circular
rotations of A's flags. Check B initially steady, earlier order
across sensors, possible missed/doubled returns, ambiguous delays
and missing-outcome bounds. B was already clicking. No claim that
A arrived at the animal before B changed.

Require ≥40 verified, ≥10 flags and ≥10 verified on each of ≥3
reserved dates. Require ≥.002 equal-date Brier saving, beating both
rivals, rotation tail ≤.05 and the same deletion and bootstrap
guard. Retire below the point target with support. Otherwise apply
the uncertainty rule above. Report development separately, including
failures and unsupported cases. Never promote an unidentified path
to evidence of a listener.

## Replay

Run `python -I experiments/path_profile.py INPUT dev --details` and
then `python -I experiments/path_profile.py INPUT reserve --details`
on verified inputs. Freeze the implementation before reserve.
Include source hashes, detector counts, ticks for every pair,
decisions, misses, returns and uncertainty. Check key counts and
scores independently from source windows. No recordings, positions
or human annotation tables in git.

## Checks added after the tag comparison, before any Norway profiles

[Initial code](https://github.com/Waland2/whales2human/commit/3075852af3b9ac2e7b5de9d041e41f9a3d35f952)
gave 2/4 tag links with profile, 0/4 by matching level across tags,
4/4 by louder focal and 1/4 by profile in reverse. At least one
near-full-scale window in every pair. No change to scoring or cutoffs.

- Repeat the bottom detector after shifting A2 by −1 or +1 second,
  counting pairs without measuring profiles. A shifted match need
  not be a false alarm in the real data. Compare scarcity.
- Check local A1 level, the subset with both level differences ≤3 dB,
  and complete receipt of A2 enrollment windows before even the
  first A1 query window. Compare forecasts and classifications after
  dropping repeated eight-click histories. Check indirect duplicates
  on the tag examples against the [#787 audit](https://github.com/Waland2/whales2human/blob/95a0c44073962e3de1c99c950e38ee2174cb9426/theories/failed/focal-band.md#can-the-same-coda-vote-twice).
- Check the actual calculations from raw samples with an independent
  [reader](path_profile_check.py) given source ticks. List every
  trial in JSON with `--details`. No re-selection by this check.
- Before bottom scoring, also check whether the marked WAV can
  support individual bottom **pairs**. Use #87's offset of 438.14030 s
  into Dec 19 22:10 and #70's ±5 s search. Require full search coverage,
  one alignment per history at the last mark with all four box centers
  agreeing within 4 ms, and disjoint marks. A screen only.

## After observing the development buoy matches

At [d84d238](https://github.com/Waland2/whales2human/commit/d84d23814c1d2480cd7eb5d3027ed4393c9287c5)
the marked WAV gave 12/13 vs 11/13 by level. This is one stretch.
Five pairs have disjoint eight-click histories (5 vs 4). Two flags,
one near the edge. The original buoy check stopped at classification.
Also list breaks on these marked histories as a descriptive check.
Some later clicks are already in the histories. No withheld inference.
Require 2.5 s left in the analyzed 270 seconds. Use the first
delay-compatible marked return within 2 s, with #87's ±4 ms on both
delays, unique at that time and the same order and break rules as on
the bottom. Do not pool, impute a missing return or apply a bottom
noise calibration to buoys. Publish the disjoint check and verify
profile decisions from the WAV separately.

## After the descriptive return check

The [covered](https://github.com/Waland2/whales2human/commit/cfdcb5adea4ff730ba3247840629ab4afccf5266)
flag at WAV tick 26699677 preceded a 1592.16 ms interval. The previous
three gaps were already shortening. Before inspecting the intervening
waveforms, check for a missed click between the decision and 12 ms
before the marked return, with no requirement to be near half-time.
Use all four buoy channels at the previous B delays, ±4 ms. Compare
the unscreened #87 peaks with a 2.3 times background, ±3 ms maximum
screen as in #70. Shift C ±20 or ±40 ms as controls. For candidates
on all four, report delay residuals and median normalized correlation
to the prior B pulse (1.2 ms template, ±0.4 ms, absolute maximum).
These are possible arrivals. Keep the original outcome.

## After the first bottom file

On Dec 19 22:00, profile 14/18 vs level 16/18. Brier .15667 vs
.18067 on 15 returns. All four breaks had possible earlier triples
on the relaxed detector. One is already disputed in #70. Apply that
study's stricter waveform challenge, unchanged, to every scored
bottom gap ≥1.6 periods. Test 0.65–1.35 periods with ≥0.5 period
left, requiring both delay residuals ≤0.30 ms and median correlation
≥.70. Compare A2 shifts ±20 and ±40 ms. Substitute the first
qualifying earlier arrival only in this sensitivity. Never revise
the forecasts. The other bottom files are still unscored.

## Independent receivers, after Dec 19 22:00 and Dec 21

The first bottom date's initial advantage reversed under the waveform
check (.10333 vs .10067). Dec 21 gave 25/30 matches vs 24/30 and a
small .00286 saving on 21 returns. Neither triangle B nor any reserved
outcome has been scored. Add one check of path assignment, never a
selection or an extra vote. Run the unchanged peak rule on B1–B3,
held outside assignment and forecasting. Look for both four-click
histories by a unique shift per train and sensor within ±3.5 s of A1
and residuals ≤4 ms. Require distinct peaks. For corroboration require
at least two common sensors with plausible inter-sensor delays (≤240
ms) and ≥12 ms difference between the trains' final delays across
those sensors. Compare disjoint windows centered 10 s earlier and
later with identical coverage. Require room for all three searches.
Failure to match cannot show absence.

The two files have 48 pairs, none yet corroborated by two extra
sensors. Also count whether the same unusual-click alarm repeats on
A2 and A3. This is a diagnostic of receiver dependence after the
first two development files. Never use agreement to change a score.

## Freeze for the reserved dates

On [both development dates](https://github.com/Waland2/whales2human/commit/ab21317850e30ea02a8002934e84a5afcd72fd75),
profile 48/64 vs 55/64 level and 55/64 combined. Forecast Brier
.17750 vs .18339, but B's own flag gave .17512 and substituting
waveform alternatives reversed the gain. The A3 and A1 profile
controls looked stronger (59 and 62). Add A3's own level comparison
and print paired uncertainty for both receiver checks. These are
secondary diagnostics. No receiver selection or change to the tests.
The reserve inputs are still downloading. File names, groups and
all decisions stay as planned.

## A withheld sensor for disputed development gaps

After the freeze, the [frozen scorer](https://github.com/Waland2/whales2human/commit/c2e39890429e5601a7953b594e08f58e4443d469)
gave eight development returns ≥1.6 periods. Four had earlier candidates on A1–A3.
The B1–B3 test required **both** trains. Can another hydrophone
corroborate just the recipient's intervening pulse? Use the
[logic of #70's buoy check](bottom_buoys.py) on the bottom array,
including C, which we have not yet analyzed. This is retrospective,
development only. Leave all frozen forecasts and reserve code unchanged.

- For each long gap look for B's four anchor clicks and original
  return on C (±1.5 s from A1) and B1, B2, B3 (±3.5 s). Use the
  initial peak detector. Set the offset at B's fourth click. Require
  exactly one offset with one peak at each other time within 4 ms.
  Repeat on A2 and A3 as a check on sensitivity at known receivers.
- Only then use the intervening pulse times, where available.
  On each aligned sensor use the weaker peak detector of #70.
  Require exactly one peak within 4 ms and none shifting the target
  by −40, −20, +20 or +40 ms. Report all alignments and control
  hits. One additional sensor passing would corroborate timing only.
  Missing alignments are inconclusive. No extra test on reserve.

## How specific were the two additional matches?

[The five-pulse alignment](https://github.com/Waland2/whales2human/commit/cb9c48ed8f7e88a8d2e0d0bea36d6a56cc801a45)
gave a sixth peak on B2 (Dec 19) and C (Dec 21). Two further checks
after observing this. No changes to selection, scores or thresholds.

1. Rebuild those two windows directly, including the five reference
   peaks. Apply the same sixth-peak rule every 10 ms from −400 to
   +400 ms around the expected time. Exclude zero from control
   counts. Report the full grid and the number as close in time as
   the observed peak. Controls overlap and were chosen afterwards.
   Also report waveform similarity to the previous click on that
   receiver by the #70 measure. Check each pairwise travel limit
   for the six arrivals using the channel layout and 1,469 m/s
   (nominal A triangle calibration in `bottom_hydrophones.yaml`).
   This can expose a conflict but cannot prove a direct path.
2. As a sensitivity only, substitute just these two earlier peaks.
   Keep the four-candidate sensitivity and primary results.

## Could one train mask the other?

On the first disputed row the stronger peak on A2 is about 902 ms
after A's last pulse there. The preceding gap on A1 was about 900 ms.
One possible explanation is A's next click, close enough on A2 for
the detector to suppress B. The support checks above substituted
an alternative **without** rerunning the original track assignment.

Test this retrospectively on all four development alternatives.
No reserve test. Use the four candidate triples already reported by
`--details` and locate the stronger peak within ±25 ms as before.

- Run the original tracker. Does that stronger peak belong to the
  next extension of A's exact four-pulse history? Report deviations
  from A's previous two arrival delays and A's three-gap median.
  Require both delay changes ≤3 ms as in #70. Also report how far
  the pulses are apart on each sensor. If the other pulse cannot be
  assigned to A, leave its origin open.
- Where the weaker peak clears the original 2.8 times background
  threshold, reinstate that peak alone. Keep the stronger peak
  and every other detection. Rerun from the start of the excerpt.
  Require an identical history through the decision. Does B's first
  subsequent extension use the candidate triple exactly? Does A's
  next extension change? A case failing these checks cannot show
  simple suppression by A. Show any lower-threshold case separately.

This diagnoses the detector on selected examples. Never adjust a
prediction or substitute a new headline score.

## Do the four arrival times fit a common point?

Both extra-receiver examples pass pairwise travel bounds. The
smallest margin is .72 ms, less than the reported 2.5–6.6 ms
UTC timing RMS. The separate search of the April Dominica array
also raised the issue of fixed clock offsets. A stronger diagnostic
on **only** the two already disputed development series follows.
The frozen reserve run is underway. No change to any score.

Use the four observed times for each of the six pulses (history,
candidate, later return). At the nominal 1,469 m/s and layout in
`channels.yaml`, do the three differences to A1 admit any common
point in 3D with straight rays? Eliminate the point to get a
quadratic in the range to A1. Check all nonnegative solutions by
direct substitution. Report all six results. Even an above-water
or otherwise unrealistic point counts in this necessary test.

As a sensitivity, shift each of the three other clocks relative to
A1 by whole milliseconds from −7 to +7, keeping the same shifts
for all six pulses on that date. Count settings admitting solutions
for all six. Report the smallest maximum shift on that grid, if
any. This is a scale comparison, neither a clock estimate nor an
error bound. Each pulse may have a different position. No inference
of depth, animal identity or motion. Do not adjust the recorded
times or rerun the forecasts on corrected times.

## 2026-12-23 · Review after scoring

Added a [short replay](README.md#replay-the-105-pairs-by-http-range)
from the same files and decision ticks, after the request on
[#834](https://github.com/DenisSergeevitch/whales2human/pull/834).
The byte windows were chosen using the recorded decisions. They
let readers remeasure the selected pairs. They cannot establish
that the detector found every eligible pair. The plan, detector,
forecasts and scored case table are unchanged.
