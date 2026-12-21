# T01 · The two whales already at depth

**The second whale's own pressure history accounts for all 12
stays and returns.** In the two cases where the fast opening beat
its earlier speed, this whale was already 589 and 890 m deep.
A long stay below 10 m is compatible with an ongoing ascent.

This is an exploratory challenge to @Takexito's
[#325](https://github.com/DenisSergeevitch/whales2human/pull/325).
It reproduces that result. The opening predicted 12/12 outcomes,
against 10/12 from the other whale's descent speed. The two
disagreements had been identified. [W02](../../discoveries/dive.md)
concerns the **caller**, a different outcome. [T01](dive-intention.md)
remains open.

[Plan and amendments](../../experiments/calf-stay-plan.md) ·
[Replay](../../experiments/README.md#calf-stay) ·
[Input hashes](../../experiments/calf-stay.sha256)

## The comparison

Use Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
role 1 as the provisional caller on tag A. Use an independently
measured pressure record on a different wearer B from Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture). Take A's first
eligible opening per excursion, with both animals deeper than 10 m
at click five. A first-to-fifth interval under 500 ms predicts no
five-second visit by B to ≤10 m starting over the next 20 minutes.
This is survival below a threshold **conditional on the selected
moment**. It does not test who initiated a dive.

Compare B downward speed ≥0.9 m/s from six to one second before
click one. The planned addition was a median pitch ≤−45° in the
last second of that span. A separate rival uses a qualifying speed
on either animal. The [post-score check](../../experiments/calf_posture.py)
also predicts a stay if B meets its speed threshold **or was deeper
than 50 m** one second before the first click. These comparisons
use the same 12 opportunities. No claim for this cutoff on new data.

| Date | Fast and stayed | Slow and returned | Correct by B speed | With pitch | Either speed | B speed or depth |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 0 | 1 | 1 | 1 | 1 | 1 |
| 19 Mar 2015 | 1 | 0 | 0 | 0 | 1 | 1 |
| 31 Mar 2015 | 4 | 3 | 6 | 6 | 7 | 7 |
| 1 Apr 2015 | 3 | 0 | 3 | 3 | 3 | 3 |
| Total | 8 | 4 | 10 | 10 | 12 | 12 |

Only March 31 has both types of opening. Dropping each represented
date leaves one or two wins over pitch and none over either-speed.
The proposed posture explanation failed. Pitch thresholds of −30°
and −60° gave 9 and 10 correct with speed. B's depth >50 m, time
since a sustained shallow visit ≥60 s and peak depth >50 m in the
last minute gave 10, 8 and 10 alone, then 12, 11 and 12 with
speed. A single depth cut even separates this small sample after
inspection. The deepest prior measurement among returns was 21.20 m
and the shallowest among stays 43.35 m. This gap is descriptive.

## Where the opening beat B's speed

Times are on each tag. Rows include the S01 header. Positive speed
is down. Pitch and depth are prior measurements. The right column
is the first sustained shallow visit after the fifth click.

| Row | A → B | First four gaps, total | A speed | B speed | B pitch | B depth | Next visit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1532 | 078c → 078a | 266.26 ms | 1.32 | 0.38 | −23.4° | 588.69 m | 2,185.7 s |
| 2061 | 090a → 090b | 290.19 ms | 1.20 | −1.04 | +41.6° | 889.54 m | 2,096.5 s |

B had left its last sustained shallow visit 461 and 718 s before
the pre-onset reading. In the first minute after click five, B's
depth went from 589 to 623 m on 1532 and from 888 to 838 m on 2061.
On 2061 every ten-second step was upward. Neither whale began a
five-second run of downward speed ≥0.9 m/s in that minute.

## Would the sound have arrived?

Neither disagreement has a corresponding B annotation. The nearest
B onset was 14,200 s earlier on 1532 and 2,380 s later on 2061.
There is no claim of continuous annotation or of silence. The
first four gaps could not be independently timed on B in either
case. The timing check below uses **estimated** clocks.

If A's onset were its emission time and the clocks aligned exactly,
the depth difference alone would constrain arrival. Compare A at
click one to the closest B depth sampled from the mapped first
through fifth. At the nominal [S06](../../SOURCES.md#s06-depth-and-posture)
1,536 m/s, a vertical path of 456.3 or 522.7 m takes **30.8 or
50.1 ms longer** than the observed opening. Even at 1,600 m/s
with 20 m subtracted, the excess is 6.4 and 24.0 ms.

This calculation does **not** establish late arrival. Pressure is
smoothed and sampled at 10 Hz. The nearest matching clock anchors
are 20,334 s earlier and 2,778 s later. The aligned peaks span
−14.75 to +48.25 ms and −91.8 to +68.5 ms around their medians.
Arrival differences include propagation and possibly drift. They
are not bounds on clock error. A tag is also offset from the sound
source. The forecasts can be evaluated at the recorder without
knowing when or whether the other whale heard the opening.

Six other cases have a unique B non-wearer prefix within 200 ms
and each of four gaps matching within 2 ms. None has a competing
B mark within 2 ms. Twenty alignments displaced by one through
ten seconds either way gave zero matches. Calibration uses the
same annotations, so this is a check on the join. Substituting
B's own observed onset, fifth click and interval gives **6/6**
for tempo, B speed, speed with pitch and speed with depth alike.

## Selection and clock checks

Use trailing five-sample medians of pressure. For the six dates
of #325, 634 role-1 rows had five or more clicks. Exclude 73
conflicts, 17 without coverage, 150 shallow, 354 later in their
excursion and nine with contested wearer credit. Across tags
109 rows had equal-length role-1 counterparts within 2 ms on every
gap. Block both credits through the cue as in #325. The 31 remaining
events gave 38 possible recipients. Exclude 15 without clocks,
one with contested history, three without coverage and seven
shallow. No cases on April 16 2014 or April 10 2015.

Calibrate by the median difference in the unique modal second with
at least five equal-length links matching the first four gaps.
The [script](../../experiments/calf_stay.py) reports every peak.
Using only the first five marks for conflict checking through click
five retains the same 12, as do ±1 s changes to B's clock. The
whole-call duplicate check, fitted offsets and coverage checks
remain retrospective. Varying the outcome threshold to 5 or 15 m
without reselecting gives the same labels. Shifting only the B
speed and 50 m depth readings together by ±1, ±5 or ±30 s still
gives 12/12. Positive shifts can use future data and are stress
checks only.

## The excluded 2016 pair

Use the [S-T18](../../SOURCES.md#s-t18-tag-wearers) adult and calf
deployments on May 12 2016. Following
[#295](https://github.com/DenisSergeevitch/whales2human/pull/295)
and [#305](https://github.com/DenisSergeevitch/whales2human/pull/305),
subtract 7,446.3355 s on 133a. All 52 multi-click adult starts
and 157 calf starts now match Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment). Keep the S01
single. Both the four-gap modal rule and nine mutually unique
adult-to-calf matches give calf time minus adult time −109.238 s.
The uncorrected rule gives −7,555.5735 s and one shallow exclusion.

Of 31 prospective calls three conflict, one is shallow and 24
are later. All three eligible openings come from 133a. We [verified pitch](../failed/within-tag-turn.md#pitch-correction)
in the 12.5 Hz calf file on 21 December 2026. The required
1,205 s follow-up excludes the final uninterrupted shallow interval
as in #325. Usable calf coverage ends at file second 16,785.76.

| Row | Fast | Mapped calf second | Reason for abstaining |
| --- | --- | ---: | --- |
| 3590 | Yes | 178.10 | Already shallow, −0.28 m |
| 3597 | No | 16,258.25 | At 193.72 m but only 528 s of usable follow-up |
| 3611 | Yes | 20,144.00 | Past usable coverage |

Neither clock shift nor prefix check recovers a case. Thus the
2016 pair gives **no transfer score**. The rule has no advantage
over the shared movement comparison on the original dates.
A new test needs independently synchronized pairs with both tempos
while the recipient is still in the same narrow depth and motion
range, and direct evidence of arrival on its tag.
