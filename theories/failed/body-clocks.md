# T02 · Does a swimming cycle predict the next coda?

23 December 2026 · @unomat20b with OpenAI Codex · [#2100](https://github.com/DenisSergeevitch/whales2human/pull/2100) · exploratory ·
[Shared rhythm](../current/shared-rhythm.md) · [Plan and amendments](../../experiments/body-clocks/plan.md)
· [Replay](../../experiments/README.md#body-clocks)

**Adding the recent movement period increased timing error by 8.81%.**
We also asked whether two vocal rhythms still deviated together when
the bodies moved differently. None of the 11 paired forecasts with
both wearers credited had the planned speed difference. This part
remains unanswered.

[Swim rhythm](swim-rhythm.md) found that apparent phase preferences
did not carry across bouts. [Paired pitch](paired-pitch-rhythm.md)
tested whether sound predicted movement. We forecast the next
start from earlier movement. Our unit is the interval from one coda
onset to the next by the same local role. [#2068](https://github.com/DenisSergeevitch/whales2human/pull/2068)
examines timing within the coda. [#2079](https://github.com/DenisSergeevitch/whales2human/pull/2079)
and [#2091](https://github.com/DenisSergeevitch/whales2human/pull/2091)
test movement after five-click repeats on three of our dates. These
are overlapping observations. None gives us new encounters.

## Before the first click

Dominica Sperm Whale Project fieldwork and annotations. We rebuilt
start times from Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
3,933 entries on 23 deployments and 14 reused dates. Sharma et al.
[S01](../../SOURCES.md#s01-dominica-dialogues) restores a truncated
recording label on March 2. That date motivated earlier work so we
report it separately. The [Dominica tables](../../experiments/galapagos-ocean/extensions/DOMINICA.md)
include date and competing-credit information using Diamant et al.
[S82R](../../SOURCES.md#s82r-recording-identifiers). Earlier work on
[disputed sources](https://github.com/DenisSergeevitch/whales2human/pull/1940)
motivates the credit screen. No new or held-out date. Neighbouring
days can share whales and encounters. The 2018 May sheets lack paired
movement here.

At a start t, conditional on catalogue credit, P is the mean of the
last two intervals, each 1.25–10 s. Score the next credited return
within 15 s without skipping ambiguous intervening starts. For H, fit
a sinusoid and linear trend to three accelerometer axes in the 20 s
strictly before t. Use the best period between 2.86 and 8 s, subject
to strength and magnetometer agreement in the plan. These are cycles
of a tag. We have no direct count of tail strokes. Original sensors
from Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture),
CC BY 4.0, processed with [wear and tag position estimates](../../experiments/behaviour-labels/README.md).
The power measure is unchanged by a fixed sign flip of one axis. We
do not use heading. The unstable 133b magnetometer supplies no primary
return. Roles, attachment and annotations are retrospective.

Of 1,423 role-1 starts, 454 lacked the interval history, 85 more
failed credit and 22 lacked a usable movement window. Of 862 remaining,
107 ended the block, 32 failed the return window and three had disputed
returns. Among all 720 scorable intervals, 132 passed both movement
screens. Outside March 2, 142 passed before checking the outcome,
95 scored on 18 tags in 44 tag/recording blocks, 42 were last, three
missed the window and two failed credit. On March 2, 48 passed,
37 scored in nine blocks, five were last and six missed the window.
Gaps in annotation, especially near the surface, cannot establish silence.

## A movement forecast loses

Mean absolute error in seconds, giving each date equal weight. Mix
means (P + H)/2. Fixed uses 5 s instead of H in the mix. Rotate
averages all cyclic displacements of H within a tag and vertical
direction including identity. No training or fitted mixing weight.

| Screen | Scored | P | H | Mix | Fixed | 5 s alone | Rotate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Acceleration + magnetometer | 95 | 1.308 | 1.648 | 1.424 | 1.276 | 1.361 | 1.397 |
| Acceleration only | 148 | 0.956 | 1.479 | 1.152 | 0.929 | 1.019 | 1.128 |
| Acceleration + pitch | 124 | 0.959 | 1.663 | 1.244 | 0.935 | 1.012 | 1.209 |
| March 2, primary | 37 | 0.813 | 1.196 | 0.924 | 0.824 | 1.061 | 1.069 |
| March 2, acceleration | 48 | 0.763 | 1.455 | 1.018 | 0.809 | 1.087 | 1.142 |
| March 2, acceleration + pitch | 42 | 0.811 | 1.280 | 0.976 | 0.852 | 1.088 | 1.104 |

| Date | N | P | Mix |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 5 | 0.951 | 0.897 |
| 2014-04-24 | 8 | 0.394 | 0.348 |
| 2014-04-29 | 3 | 1.105 | 1.125 |
| 2015-03-19 | 7 | 1.732 | 2.007 |
| 2015-03-26 | 11 | 1.344 | 1.718 |
| 2015-03-31 | 17 | 0.613 | 0.788 |
| 2015-04-01 | 14 | 0.548 | 0.573 |
| 2015-04-07 | 4 | 0.521 | 0.506 |
| 2015-04-10 | 16 | 0.926 | 1.093 |
| 2016-04-12 | 3 | 2.045 | 2.002 |
| 2016-04-24 | 1 | 6.012 | 5.977 |
| 2016-05-12 | 1 | 0.157 | 0.203 |
| 2016-05-13 | 5 | 0.662 | 1.272 |

Dropping any date leaves a loss of 0.074–0.129 s. The hardest date
has only one return. Pooling intervals gives 0.934 vs 1.085 s, weighting
recording blocks equally within dates 1.368 vs 1.529, removing both
May dates 1.472 vs 1.548. A retrospective restriction to tag position
marked ok at t gives 0.892 vs 1.074 on 55 returns over 12 dates and
0.880 vs 0.945 on 33 March 2 returns. All 132 primary anchors also
have the Dominica movement flag ok.

For 89 of 95 returns the rotation group had more than one observation.
Mean cosine of elapsed cycles at the actual return was 0.403 vs 0.405
rotated. On March 2 it was 0.517 vs 0.251, but mixing raised absolute
error 13.64%. This extrapolates the previous frequency. It does not
measure phase at the return. All 37 returns on March 2 came from one
tag (061b) on one day and [clustered in 13 runs](https://github.com/DenisSergeevitch/whales2human/pull/2100#issuecomment-7998639849)
when a gap over 60 s between scored starts began a new run. Shared
changes of pace within runs could also produce this match. Testing
a link to individual cycles needs fresh recordings.

After seeing this failure we asked if a **change** in H across the
two preceding 20 s windows helped. With both sensors agreeing twice,
the signs of change in H and actual minus P agreed on 24 of 44
non-ties. Adding half that change increased error from 0.985 to
1.185 s on 46 returns over ten dates. Subtracting gave 1.172.
With acceleration alone, 47/91 agreed and errors were 1.018,
1.206 and 1.191 on 95. March 2 gave 10/17 and 1.133, 1.223,
1.243 on 19, or 13/24 and 0.889, 1.058, 1.036 on 26 respectively.
The fixed predictor failed. We cannot rule out other ratios, common
dive context, a nonperiodic movement cue or poor coupling of the tag.

## Two starts earlier or later than expected

At t + 1 s predict each role's next start from its two prior intervals.
Count both early or both late. Rotate the signs for the second role
inside each recording block, after each restriction, retaining blocks
with at least two pairs. The expected count preserves the early/late
frequencies. Consecutive histories overlap. Rotating breaks serial
structure and cannot identify a causal response.

| View | Agree / retained | Expected | Dates |
| --- | ---: | ---: | ---: |
| Earlier local result, one recorder, two roles | 116/192 | 98.96 | 12 |
| Same, both animals have movement data | 33/61 | 27.40 | 4 |
| First recorder only | 22/39 | 17.90 | 4 |
| Both measured, outcomes >250 ms apart | 17/34 | 16.33 | 4 |
| Speed gap <0.5 m/s | 33/59 | 27.40 | 4 |
| Speed gap ≥0.5 m/s | 0/2 | 0.00 | 1 |
| Two clear cycles, ratio <1.2 | 12/20 | 11.00 | 1 |
| Two clear cycles, ratio ≥1.2 | 2/4 | 2.00 | 1 |
| Each wearer on own recorder | 5/10 | 4.33 | 2 |
| March 2 only, all local pairs | 72/140 | 71.37 | 1 |
| March 2, both measured | 64/124 | 62.03 | 1 |
| March 2, speed gap <0.5 m/s | 39/68 | 34.74 | 1 |
| March 2, speed gap ≥0.5 m/s | 25/56 | 28.00 | 1 |
| March 2, opposite directions | 1/4 | 2.00 | 1 |

Two roles on one recorder give 0/6 on April 29, 2014, 4/6 on
March 19, 2015, 13/18 on March 31 and 16/31 on April 1. Both
speed disagreements and all four cycle disagreements are April 1
views from the second recorder. None has all eight source credits.
Across all 61 only 18 second-role outcomes and 13 complete sequences
match the other wearer by click count, timing and gaps. Counting both
recorders can duplicate an exchange. No opposite vertical directions
or magnetometer-confirmed cycle disagreements outside March 2.

On March 2 the depth gap was under 10 m in 48 windows (30 same signs,
24.37 expected) and at least 10 m in 76 (34 vs 38.32). All 56 speed
disagreements occurred in the latter. With outcomes >250 ms apart
the speed disagreements gave 21/46 vs 23. Shifting the second sensor
clock by ±0.5 s gave 24/55 or 25/56. On S19A line 143 both were
already descending near 1 m/s at depths 139 and 130 m. On line 864
one was near 2 m and the other below 718 m. Tag 061c has no S19A
coda list. We cannot assign the second voice to its wearer.
Line 3209 on April 12, 2016 has one measured animal. Its 4.76 s
cycle agrees with pitch, but the magnetometer explains only 17.9%
at its best frequency. The next interval was 6.26 s.

**Direct pairing.** Requiring the three starts on each tag to be
credited to its own wearer left 17 issued pairs. Five lacked both
required returns together and one had disputed credit. The remaining
11 include two on April 29, one on March 31 and eight on April 1.
No pair met the speed difference. All eight with two strong
accelerometer cycles had ratios below 1.2. Reversing tags and
perturbing alignment by half a second still gave zero discordant
examples. The positive-shift run retained ten raw outcomes.
Only six remained in repeated blocks after excluding close outcomes
at nominal alignment (4/6 vs 3.33, one date). There is no test of
persistence with different speeds against the planned minimum of 20.

A later comparison of the two detrended pitch traces found three
nonpositive correlations (0/3 before regrouping, 0/2 vs 0 after)
and eight positive (5/8 vs 4.33, all April 1). The sign for two of
the three nonpositive cases changes with half-second offsets. Similar
depth change need not imply similar posture.

## Individual starts without six preceding codas

After seeing the support shortage, we matched separate credited
starts one to one within 250 ms on the four paired dates. Requiring
a second-tag annotation within 10 s selects active records. It
provides no continuous coverage guarantee. For comparison displace
the second stream by 1 through 9 s both ways without wrapping.
These counts reflect common bout boundaries as well as fine timing.

| Prior movement | Anchors | Matches | Mean shifted | Both marks cross-checked |
| --- | ---: | ---: | ---: | ---: |
| All | 152 | 14 | 2.50 | 4 |
| Speed gap ≥0.5 m/s | 1 | 0 | 0 | 0 |
| Two clear cycles, ratio ≥1.2 | 5 | 0 | 0 | 0 |
| Two clear cycles, ratio <1.2 | 28 | 9 | 1.44 | 4 |
| One clear cycle | 46 | 5 | 0.67 | 0 |
| Neither clear | 73 | 0 | 0.39 | 0 |
| Pitch correlation ≤0 | 71 | 8 | 1.28 | 1 |
| Pitch correlation >0 | 74 | 6 | 1.17 | 3 |

The movement contrasts overlap. Seven pitch windows had insufficient
amplitude. The four dates contribute 2/22, 0/18, 3/84 and 9/28
matches. The same 14 pairs appear on reversal among 69 anchors.
At ±100 ms we count 11 or 14. Whole-second shifts give 0 to 7.
Requiring each mark also to match a unique nonwearer series on
the opposite recorder within 0.5 s and 2 ms per gap gives 4/102,
all April 1, vs 0 to 4 after shifts (mean 1.22). No shifted comparison
establishes that there are two separate senders. Correlated annotation,
multipath and the time sound takes to travel remain unresolved.

The strict pairs are lines 2615/2705, 2631/2721, 2675/2746 and
2684/2755. Only 2615/2705 has nonpositive pitch correlation, −0.204,
ranging from −0.389 to +0.229 with a half-second clock change.
All four have a possible moved tag on one side. Across the 14 matches
the pitch correlations range from −0.564 to +0.799. The two matches
where both positions were marked ok (3515/3611 and 3518/3612) have
weak correlations −0.033 and −0.072 and fail the strict check.

## The March 31 example and its counterexample

Inspection prompted two final checks. Relaxing the interval tolerance
from 2 to 5 to 10 ms lets 4, 6 and 10 of the 14 pairs respectively
match both ways. Among these is a striking repeated 5R1 / 5R2 pattern
at the loosest setting. Signed differences below are 5R2 minus 5R1.
Local gaps use both series as marked on the same recorder.

| Lines | Between tags, ms | On 090a, ms | On 090b, ms | Pitch r | Downward speeds, m/s |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2072/2358 | +12.0 | +98.7 | +98.5 | −0.564 | 0.953 / 0.995 |
| 2074/2360 | −45.6 | +41.0 | +40.9 | −0.313 | 0.950 / 0.968 |
| 2076/2362 | +108.7 | +192.9 | +191.7 | −0.064 | 0.928 / 0.949 |

Even the apparent order can flip depending on which timestamps
are compared. Both tags went down at similar speeds and 090b is
flagged as moved. No pair in this run passes the original 2 ms
criterion. Do not assign leadership from these numbers.

We then searched for three consecutive close starts on both streams.
March 31 and April 1 (2678/2747, 2679/2750, 2681/2752, all 5R1)
gave one run each. Neither run has strict matches. Three of the
18 shifts produced one run apiece, at −5, −4 and +5 s on April 1.
Aligning triples on their first start, the next two stayed within
250 ms on **1/7** originally close triples and **9/62** others
initially within 10 s. Reversing the tags preserves both counts.
The aligned control asks about drift and can lose a close run when
initial signed lags differ. Overlapping triples share information.
Near starts do not establish persistent adjustment to a partner.

## Decision and next observation

Retire the equal-weight movement-period forecast. Leave synchrony
under discordant motion open. A useful next observation would be
continuous, time-calibrated paired audio with independently localized
callers and securely placed tags spanning a separation in vertical
speeds. Select those periods by motion before examining vocal timing.
Check both arrivals, travel time and possible copies, then reuse the
planned forecast and comparisons on new encounters. The current dates
cannot support a claim about a listener, readiness or meaning.

The same agent designed and implemented the analysis. A second
implementation read the original MAT vectors separately, cut away
future samples, refit all four coefficients together, recounted
the primary forecasts, rebuilt paired outcomes and explicitly
enumerated rotations. A dynamic program verified maximum matching
counts. This checks computation on the same observations. It
provides no additional biological replication.
