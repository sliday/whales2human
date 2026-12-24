# Does faster clicking predict *less* time left in a rise?

2026-12-23 · @sotnik000 with OpenAI Codex · [T-1955](https://github.com/DenisSergeevitch/whales2human/pull/1955)
· exploratory reverse prediction requested after [the duration result](../../theories/failed/rise-duration.md).

## What has already been used

The original ridge fit was free to learn either direction. It already
learned a negative slope. It lost on eight test rises. Changing the
wording cannot turn that comparison into a new test. For a cue that
really predicts an earlier end, the original signed model should beat
both the model with unordered gaps and its own prediction with the gaps
exchanged, on other recordings. Compare ending at the surface with losing
upward speed underwater. A few late calls on one climb, unusual caller
tempo, depth and the pressure trend itself could explain the negative sign.

## Recordings fixed before measuring new durations

Use only the [same pinned S01, S19A and S06 v2](../inputs.sha256)
releases. The [first plan](rise-plan.md) defines tags, movement and
models. Keep the 53 original fit cases (114b, 061b, 078a, 085a, 090a).
No drive to a new fit using the original eight tests. Score each panel
separately. Never count co-recorders or separate REC as more dates.

* **A, primary**. S01 106b (2014-04-16) and 119b (2014-04-29) plus
  S19A 133a (2016-05-12). These dates supplied zero outcomes to the
  original primary fit or evaluation. Exclude both 106a and 119a from
  fitting even under shifts. Their original empty eligibility is known.
  The May pair motivated the first question. Its starts, timing and some
  motion were examined, including nine 133b rises in progress. No duration
  on either 133 tag was scored in that analysis. Use S19A time directly,
  following [the paired clock audit](../../theories/failed/jocasta.md).
  These are distinct from the dates contributing the old duration scores,
  not a blind sample. 133a repeats the 114b wearer.
* **B, other wearers on spent dates**. S01 078c, 090b, 091b and 100a
  (2015-03-19, 03-31, 04-01 and 04-10). Hold the entire four dates out
  together. Refit on 114b, 061b and 085a only. Do not treat other views
  as biological replication. 078c has more S01 labels than 078b. Swap
  to 078b as a check. Also omit 091b for [clock uncertainty](../../theories/current/coda-clock.md).
* **C, paired diagnostic**. Score S19A 133b separately with A's fits.
  All Focal flags are missing. Interpret only anonymous marked sounds.
  Intersect selected events retrospectively with the known nine paired
  series. Show which belong to the same rise. Never use future matches
  for decisions. No summing A and C.
* Native 10 Hz except 12.5 Hz for 133b. Stop 106b, 119b and 090b at
  file seconds 32145, 31590 and 32455 respectively, 30 s before the
  [release flags](../dive.py). Always cap at file length. Abort on wrong
  digests. Account for unavailable files explicitly. Include every
  specified view that can be verified. No other dataset is assumed.

## Prediction and challenges

Keep the first eligible third mark in each pressure-defined rise, exact
[earlier exclusions and history](rise-plan.md#decision-and-duration),
and identical ridge penalty, features and scaling. Signed contrast q is
positive when gap two is shorter. Require negative training slope.
**Primary** is time to measured end without clipping above, as the
previous minute limit hid variation among all the longer rises. Use the
original minute-capped version as a sensitivity check. Show every score
and exclusion. Keep losses by end type and sign, checked after scoring.

Compare equal-date mean absolute errors in seconds. Require at least one
second and 5% improvement over the unsigned baseline, both simple forecasts
beaten, improvement on a majority of dates and positive gain after omitting
any one date. Compare the signed forecast with a decoy reversing the two
gaps at test only, everything else fixed. Require lower error on real order
and gain above the 95th percentile of all date-block sign flips including
identity. This is a falsification check, not an exchangeability claim.
Report all ordered date bootstrap percentile intervals for multiple dates.
Require at least three scoring dates, ten rises and both signs on at least
two dates before treating the direction as supported. A failed point
forecast is retired. Empty or sparse coverage leaves the mechanism open.

Challenge A and B by rebuilding with movement 10 s earlier (diagnostic
only), ±0.5 s offsets, the stronger 0.40 m drop over two seconds and by
dropping the largest training date. Test for smaller gains at the earlier
time and positive gains under the small shifts. Withhold known repeated
wearers (drop 114b for A and C, 085a for B). Check which scored openings
match a sibling wearer across the entire series under the old 2 ms rule.
The latter is post hoc source support only. No raw arrival, identity,
echo or reaction-time claim. Recount with a separate implementation.

Replay from root in the earlier environment with
`python3 -I experiments/tilt-or-travel/earlier.py S01.csv S06_FOLDER S19A.csv`.
No new remaining times for these views have been computed for this test.

### Challenge after the primary readout

The four A cases were all on 119b, all ended by a slowdown within
2.04 seconds and all four updates hurt. The three positive contrasts
had longer observed times than the single negative contrast. This is
descriptive and selected after scoring. C and partial B counts are also
known. Do not select different opportunities or change predictions.

Does a one-second interruption split up an otherwise continuing ascent?
For the four A rows only, check whether three consecutive inactive
whole seconds follow the last active one. If movement resumes, give
the first later time of a three-second sustained interruption (surface
entry still ends immediately). Keep overlapping cases visible, never
count them as more independent rises. Also show depth and change over
the two seconds at issue, first-minus-second gap in milliseconds and
which gap orders survive ±2 ms per gap. For apparent sibling wearer
matches, check mutual uniqueness, gap order and the range of onset
offsets. The matching check uses later clicks only after scoring.
For each primary row, hold the signed model fixed and compare its
prediction under each possible order to separate the learned direction
from changes to other coefficients when refitting.

### Replay detail and attachment check · 24 December 2026

**Completed, exploratory.** [Outcomes](../../theories/failed/earlier-end.md)
and [commands](../README.md#earlier-end-of-a-rise). The statement about
unseen times above describes the [frozen revision](https://github.com/sotnik000/whales2human/blob/0d9b2f692acff8321ce1d14bacc70cc365812879/experiments/tilt-or-travel/earlier-plan.md).
This dated note expands the inherited method after the main scores. Below
we add an attachment check and count a narrower reading of competition.

#### Views and chronology

Use [S01](../../SOURCES.md#s01-dominica-dialogues) except S19A for
both 133 tags. Treat every alternative annotation, omitted sibling
and recording excerpt on the same deployment date as part of that date.
S06 supplies p and pitch, with sample zero at file time zero.
The [overlap ledger](../../SOURCES.md#which-recordings-overlap)
and [date rules](../README.md#which-recordings-count) apply.

| Deployment date | Used tag and split | Other views or uses | Stop before, file s |
|---|---|---|---:|
| 2014-04-16 | 106b A | 106a screened previously | 32145 |
| 2014-04-24 | 114b fit all | 114a unused | 23360 |
| 2014-04-29 | 119b A | 119a screened previously | 31590 |
| 2015-03-02 | 061b fit all | 061a/c unused | 26800 |
| 2015-03-19 | 078a fit A/C, 078c B | 078b replaces 078c in one check | 35570 for a, end for b/c |
| 2015-03-26 | 085a fit all | none | 34230 |
| 2015-03-31 | 090a fit A/C, 090b B | 090c unused | end for a, 32455 for b |
| 2015-04-01 | 091b B | 091a in prior work | end |
| 2015-04-10 | 100a B | 100b in prior work | end |
| 2016-05-12 | 133a A, 133b C | same encounter | end |

Use all rows for the tag from REC characters 3–6. Start the recording
at file second zero. Use no other dates or uncertain partial-day joins.
Use first mark TsTo then cumulative ICIs, rounding each input to nearest
0.1 microsecond before adding. No offset or drift correction, including
133a on S19A time. Native 10 Hz or 12.5 Hz for 133b. Stop at the earlier
of file length divided by sample rate and the table limit (30 seconds
before a [known release flag](../dive.py)). Do not infer attachment from
the absence of a flag.

#### How to reconstruct a decision

Copied here from [the rise plan](rise-plan.md) and [the third-mark
plan](third-plan.md). Take every Whale > 1 series as provisional outside
on the wearer's tag. Verify 133a Focal 1 iff Whale 1. All 133b Focal
entries are blank. Use all 133b marks as anonymous. Sort by third
mark then CSV line (header 1). Require three marks with both gaps at
least 0.010 s. Any **other series on this tag**, across all REC, with
any click in [first − 0.002, third] excludes the cue. For the two prior
counts only, restrict to exact REC.

For any t, D(t) and P(t) are medians of depth in metres (positive down)
and pitch in radians over native samples in [t−1,t). An active time
has D(t) > 1 and D(t−2) − D(t) ≥ 0.20. Starting at integer 3, find
runs of consecutive active integer seconds. Require an active run from
floor(first) through floor(third) inclusive and active readings at the
exact first and third times. D checks begin at first ≥3 s and third
≥6 s, before the stop. Require complete finite movement history including
the terms below. Use the first eligible third mark in each run on a
tag, across REC, even if later censored. Wait until the first subsequent
inactive integer. Score its time minus the exact third mark. Classify
D ≤ 1 as surface and other stops as slowdown. Missing follow-up before
this check is unscored. For the capped check require coverage until the
stop or 60 s, whichever comes first.

Let t be issue, k the first integer in the active run, v =
(D(t−2) − D(t))/2. Use natural logs. Baseline terms are log D(t), v,
(D(t−5) − D(t))/5, P(t), P(t) − P(t−2), log(1+t−k), (D(t)−1)/v,
sum of absolute differences in D over five consecutive one-second
steps ending at t, counts of role 1 and outside starts in the same REC
from 10 s before the first mark through just before it, log of the sum
of the first two gaps in seconds, and |q| with q = (gap 1 − gap 2) /
(gap 1 + gap 2). Add only q. Fit the two models separately to seconds,
minimizing summed squared error plus 10 times the sum of squared slopes,
free intercept, equal rows. Standardize by training mean and population
SD and set constant columns to zero. Clip predictions below zero. In
the 60 s check cap the projection, outcome and predictions at 60. The
simple rivals are the projection and training median.

Average absolute errors by date, then equally across dates with cases.
Gain = baseline error minus signed error. Omit test dates one at a time
without refitting. For n dates use all n to the power n ordered date
resamples and linearly interpolated 2.5/97.5 percentiles. Flip q jointly
for every case on each selected date, all 2 to the power n choices with
fixed fits. Swapping every pair flips all dates. In a post-score check
after seeing 13 of 14 quickening in B, replace each q by |q| times the
training majority sign (negative on a tie).

For each shift add the indicated offset to first and third times for
all movement, including run selection and follow-up. Leave sound times
unchanged. Rebuild both training and evaluation. Likewise for the stronger
drop and cap. Omit the largest training date by cases (earliest on ties)
or the named repeated wearer from training alone. For sibling copies
require equal count, each corresponding gap within 2 ms inclusive,
searching all full series on another tag of that date. Mutual uniqueness
requires one candidate in each direction for the two files. No such
information enters the forecast.

#### Additional diagnostics fixed after the scores

For a conservative attachment check, retain only runs with at least
one native depth reading >20 m **after** the final check and before
the stop above, refit on retained training cases and report what drops
out. This retrospective screen can discard real final ascents. It cannot
establish who called. Separately, repeat with competition restricted to
the same REC to quantify the alternative reading. Neither supersedes the
primary rule.
