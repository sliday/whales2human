# Does a slower opening predict steadier movement?

[T-2033](https://github.com/DenisSergeevitch/whales2human/pull/2033) · @loglapa with Codex for design, analysis and independent verification
· [Frozen plan](../../experiments/paired-evenness-plan.md) · [Replay](../../experiments/README.md#paired-evenness)

**Inconclusive.** The forecast improved on all three previously studied
dates. Its average saving of 0.0328 effective seconds fell short of the
0.05 required in the [first commit](https://github.com/loglapa/whales2human/commit/799a1fa013cff4cc7faae89aadd5d3c95a36258e).
Moving the sensor windows by half a second roughly halved that saving.
The planned rule is unchanged.

## What counts as steady?

Two whales could move just as much but distribute that motion differently.
Divide five seconds into one-second bins. In each, sum the lengths of
the changes in the three-axis acceleration vector at 10 Hz. Divide
each bin by the total, square the shares, sum them and take the reciprocal.
One concentrated burst gives one effective second. Five equal shares
give five. Doubling every movement leaves the measure unchanged.
It measures concentration in time, not elapsed swimming time. Stroke
phase, rotating sensors, wave action or noise could change the score.

[Motion axis](../failed/motion-axis.md) asked which directions carried
the motion. [#2027](https://github.com/DenisSergeevitch/whales2human/pull/2027)
asked if posture converged on these same dates. Here we test whether
a longer second gap than first in a five-click call forecasts a shift
toward five equal shares. At B's marked last click plus one second,
predict the next five seconds from three parts B's preceding score to
one part A's score through its marked last click. For a slowing opening
move the prediction a quarter of the remaining way to five.

| 2015 date and tags | Used / linked five-click | Slow | Better / tied / worse | History error | Cue error | B alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 4 / 6 | 3 | 2 / 1 / 1 | .1261 | .0975 | .1190 |
| Mar 31 · 090a/b | 50 / 72 | 21 | 13 / 29 / 8 | .6080 | .5683 | .6023 |
| Apr 1 · 091a/b | 27 / 45 | 13 | 7 / 14 / 6 | .4237 | .3937 | .3935 |
| Equal dates | 81 / 123 | 37 | 22 / 44 / 15 | .3859 | .3532 | .3716 |

Absolute errors in effective seconds. The 44 ties come from unchanged
forecasts. One of eight date sign flips matched or exceeded the observed
gain. Dates may share whales. The smallest date carries a third of the
weight. Gains omitting each date in table order were .0348, .0293 and
.0342. On April 1 repeating B alone narrowly beat the cue.

## What else could give this gain?

Always moving toward five saves .0183 effective seconds over history.
The cue saves another .0144 over always moving. Rotation retains .0046
of that extra saving and beats the cue at both half-second shifts.
The [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2033#pullrequestreview-6477853545) found 44 of 81 cases on B tag 090b. Without that tag the
gain falls to .018 and the six remaining March 31 cases lose .004.
The same 123 links underlie #2027, #2072 and #2079. Testing several
outcomes on these links gives more chances for an apparent gain.

Always moving toward five cost .3676. Moving the slow labels one event
forward within B cost .3630, and that rotation beat the cue on March 31.
Predicting one window earlier already saved .0120. This earlier outcome
ends at issue and can include part of the call. B's separate pre-call
score averaged 4.3351. On CSV lines 1350 → 1478 it was 4.473, then
4.456 at issue and 4.600 afterwards. The cue cut error from .081 to
.039 but became worse than history under both timing shifts. On lines
1474 → 1333 B fell from 4.836 at issue to 4.614 and the cue raised
error from .216 to .259. The replay lists all errors.

| Sensor shift | History | Cue | One-step rotation | Case gains changing sign | All rotations matching or beating cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | .3859 | .3532 | .3630 | 0 | 5,836 / 144,144 |
| −0.5 s | .3879 | .3735 | .3706 | 8 | 34,194 / 144,144 |
| +0.5 s | .3790 | .3635 | .3530 | 5 | 37,796 / 144,144 |

Neither shift changed membership. Tightening clock residuals to 0.1 s
left the nominal scores unchanged. Hiding later sensor samples preserved
forecasts. The last column is a **post hoc diagnostic**. Enumerate
all cyclic shifts independently within each B, including zero and
counting repeated arrangements, with the original date weights and
1e−12 tolerance. More shifts performed as well when timing changed.
These are dependent rearrangements across potentially different activities.
Their fraction is descriptive and cannot establish a response.

After scoring, we repeated the [wider timing check suggested in review](https://github.com/DenisSergeevitch/whales2human/pull/2033#issuecomment-7987568960).
In the [scorer](../../experiments/paired_evenness.py), we kept the 0.5 s
matching tolerance and shifted both sensor windows from −20 to +20 ticks
in steps of five (−2 to +2 s). The same 81 cases qualified at all nine
offsets. The planned timing gave the largest gain over history (0.0328
effective seconds), still below 0.05. At +2 s the cue increased error
by 0.0045. It beat the one-step rotation only at −2, 0 and +1 s.
These overlapping windows show how much the result depends on timing.
They cannot tell us why the gain peaked at zero.

Of 81 cases, 50 fell in ten depth excursions, 27 slow in eight excursions.
On those 50 alone the cue beat history (.4737 vs .5081) but lost to
always adjusting (.4626) and rotating (.4675). Dropping the largest
run (091a tick 150373, 11 calls) reduced the full gain to .0181.
Pressure affects these group labels only. Runs could be fragments or
simultaneous observations. See [the sensor fault audit](https://github.com/DenisSergeevitch/whales2human/pull/2032).

## What the recordings support

The [new archive check](../../experiments/paired-evenness-archive.md)
found no verified new pair. We reused Dominica Sperm Whale Project
observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All views including S01 stay grouped by date. No fitting or holdout.
Earlier posture and depth results were known. Of 245 compatible time
links, 107 failed roles, four had competing wearer matches and 11 had
another count. All 123 histories qualified. Spacing removed 14 slow
and 28 other calls. No follow-up was missing. Two dates had at least
five of each class, meeting the planned coverage rule.

A's wearer label and B's nonfocal mark with matching intervals are
retrospective proxies. Without raw dual audio we cannot verify the
speaker, direct arrival, masking, echoes or response order. Attachment
and timing remain uncertain. Missing labels cannot establish silence.
Independent CSV matching and direct distances between consecutive
sensor triples reproduced all 81 line pairs, classes, both current
scores, outcomes and four unrotated errors within 4 × 10⁻¹⁵. Recomputing
absolute errors for each rotation reproduced all three counts.

A decisive test needs new paired deployments with continuous synchronized
audio, depth and acceleration through multiple dives. Verify attachment,
caller identity, direct paths and sensor latency before scoring. Require
both rhythms within each recipient and compare against rotation within
the same dive phase. Keep the 0.05 threshold.
