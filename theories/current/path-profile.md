# Can pulse shape tell us who clicked or when another train will change pace?

[T-834](https://github.com/DenisSergeevitch/whales2human/pull/834)
· [T02](shared-rhythm.md)
· @Waland2 with OpenAI Codex · 2026-12-21
· [Replay the example or all 105 pairs from short S09 excerpts](../../experiments/README.md#replay-the-105-pairs-by-http-range)

**Inconclusive.** On the [animal tags](#the-tag-labels), the shape
of the pulses inside a click matched 2 of 4 pairs across tags.
The louder click carried the tag wearer's label in all four.
Those labels can conflict between tags.

On separate recordings from a fixed array, shape and loudness
each matched **31 of 41** pairs of clicks across microphones.
Using shape when levels were close got **37/41**. Earlier levels
from the same microphone got **38/41**. Only one of 15 reserved
dates supplied ten pairs.

An unusual pulse on one path preceded a break in the other train's
pace in **4 of 7** cases, against **8 of 24** without the flag.
The forecast lost on the busiest scoring date. Shifting the flags
within recordings did at least as well in 120 of 672 rotations.

**What looked like a pause.** In a Dec 19 development file
the detector reported 1,480 ms in a train with a typical gap
of 739 ms. It ignored a quieter peak beside a louder one.
Counting the quieter peak
gives two ordinary gaps of 729 and 751 ms. A fourth hydrophone
recorded a pulse just **0.28 ms** from the time predicted using
five other arrivals. On 21 December a separate example agreed within
**0.16 ms**, yet [failed a joint travel-time check](../../experiments/path-profile-audit.md#can-four-arrival-times-come-from-one-point)
at the recorded times. These are [checks on detection](../../experiments/path-profile-audit.md#two-earlier-pulses-also-appear-on-a-fourth-recorder).
We cannot establish that two sperm whales made the two trains or
that one reacted to the other.

[Plan before scoring](https://github.com/Waland2/whales2human/blob/8a15d996cacbb480a1c3448b0f74921bf95626a7/experiments/path-profile-plan.md)
· [Frozen scorer](https://github.com/Waland2/whales2human/commit/c2e39890429e5601a7953b594e08f58e4443d469)
· [Methods and challenges](../../experiments/path-profile-audit.md)
· [Case table](../../experiments/path-profile.csv)
· [Replay](../../experiments/README.md#later-clicks-across-receivers)

## What counts as a match or a break?

[Rychen et al., S09](../../SOURCES.md#s09-whalesonic) recorded sound
on seven underwater microphones. A and B are two series of arrivals
at three of them, A1–A3. We use [#70](bottom-pressure.md)'s repeated arrival
delays to link pulses **before** comparing their sound. Each path
needs four regular clicks. A ends inside B's last gap on A1.
Reject shared peaks, similar delays, fixed shifts, overlapping
windows and reused queries. Detection still depends on loudness.
Echoes and other species can pass.

- **Match both new clicks to their histories.** Compare each fourth
  click on A1 with the first three on A2. A normalized autocorrelation
  of the 24 ms amplitude envelope captures the relative spacing of
  pulses inside a click. Scaling the entire waveform by a positive constant
  leaves that shape unchanged. Compare the closest assignment by
  shape with one by received level. Use shape in the combined rule
  when the two reference levels or the two new levels differ by
  ≤3 dB. [#202](../failed/sensor-shape.md) matched two recordings
  of the same pulse. Here the emissions and the microphones differ.
- **Forecast the other path.** At B's fourth click +250 ms on A1,
  predict whether B's next gap differs from its three-gap median
  by >10%. Keep the first matched B return within two seconds of
  that fourth click, after the decision and after A on all three
  receivers. Otherwise the outcome is unknown. Use the delay
  assignments even when the classifier gets the pair wrong.
- **Challenge the explanation.** Start with B's earlier pace and
  signal strength and how busy A1 was. Raise the probability of
  a break by .10 if A's latest profile on A1 is farther from its
  three-click mean than any two of those earlier profiles are
  apart. Try B's own change or A's level instead. Smaller Brier
  score means less error in predicted probability.

[Full rules](../../experiments/path-profile-audit.md#decision-rules)
require ≥40 cases with ≥10 on each of ≥3 dates. Give each scoring
date equal weight. Matching needs a five-point gain over level.
Forecasting needs ≥10 scored flags, a .002 saving, a win over
both rivals and a rotation tail ≤.05. Both need positive gains
under date deletion and at the lower 95% bootstrap limit.
There was no fitting or threshold change.

## The tag labels

In [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
a focal mark credits the animal wearing the tag. A non-focal
mark attributes the sound to another source. A coda is a short
sequence of clicks. Of [#202](../failed/sensor-shape.md)'s 22 timing
links between tags on 20 May 2018, nine credit both wearers, two
neither and eleven exactly one. We paired codas crediting opposite
wearers without reuse in each window. Three had no partner.
Compare each fourth click on tag b with clicks 1–3 on a. Score
once per pair of codas. This assumes one focal coda in each pair.
It cannot classify an isolated click with an unknown caller.

| Files a/b | Sheet rows a → b | Profile correct on b | Reverse view | Views near full scale |
| --- | --- | --- | --- | ---: |
| 15/19 | 7,10 → 7,8 | no | no | 1 |
| 15/19 | 13,18 → 10,14 | yes | yes | 1 |
| 16/21 | 21,22 → 17,18 | yes | no | 4 |
| 16/21 | 19,20 → 15,16 | no | no | 3 |

Level matching across tags fails all four. It pairs loud with loud,
which can reverse the answer when the microphone moves to the other
animal. The combined rule never switches. On the query tag the louder
fourth click has the focal label **4/4**. Within one tag both shape
and level match 4/4. Even the background control gives 3/4
across tags in the main direction. Every pair has at least one
window at ≥.999 absolute amplitude.

**Do the links stay unique?** Extend [#787's audit](https://github.com/Waland2/whales2human/blob/95a0c44073962e3de1c99c950e38ee2174cb9426/theories/failed/focal-band.md#can-the-same-coda-vote-twice)
to a [recount](../../experiments/path_profile_check.py) on all 21
worksheets for that day. Include unlabelled rows. Among 671 rows
with four or more marks there are 25 candidate links with equal
length and each gap within 2 ms. Three rows in a16 have two
candidates apiece. Rows 20, 21 and 24 also align with b38 row 7,
b27 row 58 and b7 row 21 respectively. That leaves 19 unique
links, each within 15 ms of the median offset of the others
in its file pair (9 in a15/b19, 10 in a16/b21). Nine still
credit both animals. Dropping both
affected pairs without rematching leaves **1/2 for profile vs
2/2 for louder focal**. The alternatives could be coincidences.
Possible clipping and uncertain credits limit this retrospective
check. See also [#749](https://github.com/DenisSergeevitch/whales2human/pull/749)
on caller assignment and [#919](https://github.com/DenisSergeevitch/whales2human/pull/919)
on competing peaks.

Could Dominica's array assign these calls independently? The
[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) public
[v2 inventory](https://data.mendeley.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2)
lists 30 WAVs from April 13, 2018, 37 days before the tag pair.
Its 27 sensor files are from 2014–2016. None overlaps this exchange.

## What happened on the reserved dates?

The [original plan](../../experiments/path-profile-plan.md#sample-locked-before-scoring)
fixed [19 ten-minute files](../../experiments/path-profile.sha256) on
15 further UTC dates in December 2023 and January 2024. Eight files
continue the 22:00 series and eleven sample times near field reports.
We kept all views from one date together. No files were replaced.
This is an exploratory test within one deployment. The archive
contains several species. We knew some timing counts from #70
and had read [#301](https://github.com/DenisSergeevitch/whales2human/pull/301)
and [#411](https://github.com/DenisSergeevitch/whales2human/pull/411).
We held out the new profile comparisons and forecasts.
Treat the dates as used.

[Twelve files](../../experiments/path-profile-audit.md#reserved-recordings)
had no qualifying pairs. The others supplied 41 pairs with 220
distinct reference-channel peaks on 36 local paths. Shifting A2
by a second either way gave zero pairs. None of 40 pairs with
coverage on B1–B3 had both histories independently confirmed
there with distinct delays.

### Did profile help beyond received level?

Seven dates had pairs. Dec 7 supplied 27/41. It alone reached
ten, short of the three dates required. Intervals below are the date bootstrap and
the ranges on deleting one date, in percentage points over level.

| Rule | Right | Equal dates | Gain | 95% interval | Drop one date |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier levels on A2 | 31/41 | 71.30% | — | — | — |
| Profile from A2 | 31/41 | 82.01% | +10.71 | −10.71 to +42.86 | −4.17 to +16.67 |
| Combined | 37/41 | 91.27% | +19.97 | +2.12 to +48.54 | +6.64 to +23.30 |

Profile and level each won eight disagreements. Removing **one**
pair (Dec 22 at B tick 25738368) reverses the equal-date difference.
Combined won eight disagreements and lost two. With either level
difference ≤3 dB, profile beat level 17 to 11 of 20. With neither
close it lost 14 to 20 of 21. The six with both close all came from
Dec 7 (5 vs 1). When references were close the score
was 13 vs 9 of 16. When queries were close it was 9 vs 3 of 10.
Both counts include those six.

| Check | Pairs | Profile | Level | Combined |
| --- | ---: | ---: | ---: | ---: |
| Disjoint histories | 22 | 17 | 16 | 21 |
| Tighter delay and echo screen | 17 | 14 | 13 | 17 |
| All A2 references before either query | 40 | 31 | 30 | 36 |

The same emissions across receivers scored 29/41 by shape.
Background scored 18/41. Using earlier clicks on A3 gave 37 vs 28.
Staying on A1 gave 40 vs 38. These checks use different inputs.
Earlier A1 levels alone match the profile's 17/20 in the close
subset. Within one microphone a stable signal path could suffice.

### Did A's change predict B's next interval?

We could score **31** returns on four dates. Ten were missing,
two of them flagged. A's latest click preceded B's anchor on all
three receivers for every scored return. Only one of nine A1 flags
repeated on both A2 and A3. At Dec 7 tick 6189029, both
profile and level from A2 misassigned the clicks and B continued
at 1,101.68 ms against its 1,108 ms median.

| Scored date | Returns | Baseline | With A | With B | A level |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dec 1 | 4 | .39000 | .32500 | .39000 | .35750 |
| Dec 7 | 21 | .24238 | .24524 | .23905 | .25190 |
| Dec 18 | 4 | .03250 | .03250 | .05250 | .05250 |
| Dec 24 | 2 | .26000 | .20500 | .30500 | .20500 |
| Equal dates | 31 | .23122 | .20193 | .24664 | .21673 |

Adding A saved .02929. The date bootstrap interval was −.00143
to +.06000. Dropping one date gave +.01738 to +.04000.
Across all 41 issued pairs, including
the three dates with no verified return, the bounds are +.00683
to +.03540. Only seven flags had verified returns. The rotation
tail was .1756, above the .05 limit.
An [exact recount](../../experiments/path_profile_rows.py) after
scoring gives 120/672 (4 × 21 × 4 × 2 rotations including ties).
The six returns on Dec 1 and 24 account for the improvement.
On Dec 7, the baseline did better. Four of seven flags followed
an already uneven B.

When B was steady, 2/3 flagged gaps broke pace vs 1/11 others.
But both flagged breaks had a possible intervening pulse. Among
the 20 returns without such a pulse, 1/4 vs 6/16 broke pace.
Pooled Brier rises from .23650 to .23950 with A. This exclusion
uses future samples and cannot guide the forecast.

Of four gaps ≥1.6 periods, one passed the stricter waveform
[challenge](../../experiments/path-profile-audit.md#what-if-the-detector-missed-other-returns).
On Dec 1 at B tick 1021083 the median was 370.44 ms.
An earlier peak at 1037913 gives 336.60 ms instead of 687.42.
Correlations .855, .836, .752. On A1 a stronger peak fell 21.6 ms
later. On A3 the candidate was only 2.73 times background.
No displaced control passed. Substituting this one pulse gives
.18943 with A vs .20622 baseline, .22164 with B and .19173 by level.

## What could fool us?

On the [two development dates](../../experiments/path-profile-audit.md#what-happened-on-the-two-development-dates),
profile matched 48/64 vs 55/64 for both level and combined. The
[overlapping buoy recording](../../experiments/path-profile-audit.md#a-human-marked-exchange)
with sperm whale marks from [Mine et al., S87M](../../SOURCES.md#s87m-norway-annotations)
gave 12/13 vs 11/13. Only five pairs had disjoint histories.
No pair met the separation test on a fourth buoy.

On 49 measured development returns the baseline scored .18339.
Adding A improved it to .17750, but B's own history gave .17512.
Four earlier pulse candidates passed the waveform check. Counting
all four reversed the improvement (.15845 with A vs .15720).
Counting just the two that [also align on another receiver](../../experiments/path-profile-audit.md#two-earlier-pulses-also-appear-on-a-fourth-recorder)
removed 61% of it (.16560 vs .16792). These checks were prompted
by the data. The original scores stand.

### How a pulse on one path hid a return on another

[One-file replay](../../experiments/README.md#later-clicks-across-receivers)
· [Rychen et al., S09](../../SOURCES.md#s09-whalesonic) ·
`2023-12-19--22-00-00.flac`. Use 50 kHz ticks from file start.

Call the two apparent trains A and B. A change on A raised the
predicted chance of a break on B from .20 to .30.
At B tick 28286776 its last three gaps were 746.22, 739.06 and
721.62 ms. The detector counted 28360779 as B's next click. It keeps
only the highest peak within 25 ms either way. Two pulses can be far enough apart
on one microphone and too close on another.

| Sensor | Earlier B candidate | Next A | A minus B | B kept? |
| --- | ---: | ---: | ---: | --- |
| A1 | 28323250 | 28325652 | 48.04 ms | yes |
| A2 | 28329139 | 28330291 | 23.04 ms | **no** |
| A3 | 28331683 | 28334080 | 47.94 ms | yes |

On A2, B's candidate was 9.56 times background, above the 2.8
cutoff. A's peak was **5.19 times stronger still** in RMS amplitude.
The next A pulse kept A's previous delays to .14 ms. Each delay of
B's candidate agreed within .10 ms. Swapping the peaks on A2 misses
both expected delays by more than 22 ms.

[After seeing the times](../../experiments/path-profile-plan.md#could-one-train-mask-the-other),
we restored just the weaker peak to the detector. We kept the
stronger peak. Replaying from the start of the excerpt preserved
both histories and A's next triple. B's first return was now
**729.48 ms** after the anchor (vs 1,480.06 ms), consistent with
its prior pace. Scanning the raw peaks by delay alone gives the
same result. This is an exact change in the detector's output.
Whether either pulse travelled directly from a whale remains open.

## What would settle this?

The combined rule is worth a new test only with independent
assignment and enough dates. Compare it to levels on both the
same and a different receiver. Keep the spent dates out.

Use two identified animals with both tags and a simultaneous array.
Withhold one receiver. Mask level, bind candidate first arrivals to
the two position histories, abstain on ambiguous paths and verify
the disputed returns before revealing forecasts. Compare against
the recipient's earlier movement, activity, pace and shared noise on
new encounters. Keep unassigned clicks in the coverage counts.

A concrete lead is 29 August 2019. [Kvadsheim et al., S164F](../../SOURCES.md#s164f-double-deployments),
Tables 3.4, 3.5, 3.8 and 3.12, document two separate sightings
(`Sw19_241a` and `Sw19_241b`). The CEE01 baseline overlaps the
Delphinus run `CEE19007` from 13:30 to 16:43 UTC. The focal designation
refers to the experiment. Individual clicks lack independent labels. The [Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
[analysis release](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904)
lists no separate raw audio streams. This remains a lead, with no
verified public set of synchronized tag and array recordings here.
