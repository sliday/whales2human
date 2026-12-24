# W02 follow-up · Will another whale stay down for 20 more minutes?

**Five fast clicks went with long trips, but the listener's own descent
predicted them better.** On seven dates off Dominica the tagged whale
stayed down for at least 20 more minutes after **8 of 9 fast openings**
attributed to other whales and **3 of 25 slower ones**. Predicting from
the opening got 30/34 trips right. Predicting from how fast the wearer
was already descending got 32/34.

[W02](../../discoveries/dive.md) made this forecast for the *caller*.
We reproduced its 42/45 for sound and 43/45 for speed from the original
files, then changed whose call we use. Of our 34 trips, **25 are also
W02 trips** on the same tag. Those comparisons use different calls on
one excursion. This exploratory test extends the [three-minute
return question](https://github.com/DenisSergeevitch/whales2human/pull/53)
to W02's original horizon, with one decision per excursion.
[Whether a call precedes departure](../current/dive-intention.md) remains open.

## Six disagreements

We predict at the fifth arrival on the recipient's tag while deeper than
10 m. Fast means under 500 ms from first to fifth. The competing forecast
requires descent of at least 0.9 m/s from six seconds to one second before
the opening. A return starts with five continuous seconds at 10 m or
shallower. See the [plan](../../experiments/long-return-plan.md) and
[implementation choices](../../experiments/long-return-checks.md).

| Dialogue row | Span (ms) | Earlier descent (m/s) | Earlier pitch | Stayed down | Correct forecast |
| ---: | ---: | ---: | ---: | :---: | --- |
| 152 | 179 | 0.86 | −74° | Yes | Sound |
| 233 | 192 | 0.59 | −86° | Yes | Sound |
| 224 | 868 | 1.53 | −61° | Yes | Movement |
| 463 | 393 | 0.00 | +1° | No | Movement |
| 1241 | 507 | 0.94 | −84° | Yes | Movement |
| 3341 | 980 | 1.34 | −84° | Yes | Movement |

In both apparent wins for sound the wearer was already pointing steeply
down before the first click. In the fast miss, row 463, it was nearly
level and returned just **11 seconds** after click five. Pitch is the
trailing second's mean ending one second before onset. In hindsight the
smallest earlier downward speed on a long trip (0.590 m/s, row 233)
exceeded the largest on a short trip (0.452 m/s, row 941). We kept the
original cutoff. This separation describes the selected sample.

| Date | Tag | Long after fast | Long after slow | Sound correct | Speed correct |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 1/1 | — | 1/1 | 1/1 |
| 2014-04-24 | 114b | — | 1/2 | 1/2 | 2/2 |
| 2014-04-29 | 119b | — | 0/2 | 2/2 | 2/2 |
| 2015-03-02 | 061b | 3/4 | 2/6 | 7/10 | 8/10 |
| 2015-03-19 | 078a | — | 0/2 | 2/2 | 2/2 |
| 2015-03-26 | 085a | 2/2 | 0/8 | 10/10 | 10/10 |
| 2015-03-31 | 090b | 2/2 | 0/5 | 7/7 | 7/7 |

The [planned](https://github.com/Waland2/whales2human/commit/6dae52c7553a2adf6554f42a693f59b2b3d73004)
test required ≥12 trips, ≥3 dates and ≥3 of each tempo and outcome.
The sample cleared those floors. Giving each date equal weight, sound
scored **88.57% vs 97.14%** for speed, a loss of 8.57 percentage points
against a required gain of five. Dropping one date at a time left losses
of 1.67–10 points. Even switching perfectly to sound on just the two
speed errors would save only 2.86 points. This sample left little room
to improve. Only two dates separated the forecasts. Both favored speed,
a pattern as extreme in that direction in 1/4 whole-date sign assignments
(all 128/128 including ties were at least as favorable to sound).

## Why did the probabilities improve?

For each trip, the five closest trips on other dates vote on a long
absence. Match on depth, pitch, preceding speed, time since the last
shallow visit and recent annotated starts by both roles. Add one long and
one short vote to avoid certainty. Double the resulting odds after fast
clicks and halve them after slower ones. The mean squared probability
error (Brier, lower is better) fell by **.020419**, clearing the separate
.01 requirement. It still fell by .014929–.028515 after dropping each
date and refitting.

But the history vote already classified 34/34 correctly. We added
[two checks after seeing this](../../experiments/long-return-control.md).
First apply the same change in odds in the direction of the majority
vote, ignoring tempo. This did even better on the main sample. Then use
only speed, depth, pitch and time since the last visit ending about one
second **before click one**. That majority still got 34/34. Selecting
the occasions to score still depends on a marked opening and eligibility
at five. This cannot forecast when a call will occur.

| Sample | Trips | Sound / speed correct | History Brier | With tempo | More confident in history | Earlier motion correct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 34 | 30 / 32 | .040816 | .020397 | .013930 | 34 |
| Other tags substituted | 36 | 32 / 34 | .069388 | .036269 | .082506 | 34 |
| No interleaved mark | 33 | 29 / 31 | .043149 | .021375 | .014908 | 33 |
| 12 April 2016, 103a | 5 | 2 / 5 | .020408 | .039867 | .005917 | 5 |
| Previously scored dates | 9 | 8 / 8 | .142857 | .086314 | .178049 | 8 |

The confidence check **lost** to tempo with alternate tags and on the
previously scored dates. In the alternate run, tempo corrected the
history vote for row 3292, the only trip on 106b. The earlier motion
vote missed 3292 and 515. These variants reuse dates and change the
selected trips. They are never added to the main sample.

Rotating the opening labels cyclically within date gave only 2/700
arrangements as favorable as observed for each score. But these rotations
can move a fast label from a descent to an ascent. Also preserve the
wearer's prior descent class and only 10 trips can exchange labels,
all on March 2. Now 3/21 arrangements do as well for each score. The
mean Brier gain under these shifts was .018572. With so few movable
trips this check cannot separate a weak tempo effect from shared activity.

## Two later checks

We [froze both checks](https://github.com/Waland2/whales2human/commit/764ae14ac3816d5dbe1e2b1356cf1da8a8947434)
before scoring the later dates. Neighbors came only from the seven main
dates. Neither later sample reaches the planned support floor.

* On the separate [103a deployment](../current/entry-motion.md), all
  five openings were slow. Three preceded long absences
  ([S19A](../../SOURCES.md#s19a-retagged-deployment) rows 3121, 3151 and
  3182). Before each call the wearer was already descending faster
  than 1.2 m/s. This challenges the slow prediction without testing a
  difference between tempos. Row 3221 has no further depth >10 m after
  the coverage window. Requiring that extra evidence leaves 1/4 correct
  for tempo and 4/4 for speed. All primary cases pass that check.
* On [F04's spent dates](dive-state.md) the long counts were 3/3 fast
  and 0/1 slow (April 1, 2015), 1/1 fast (April 7), 1/1 fast and 1/2
  slow (April 10) and 1/1 fast (April 24, 2016). Speed missed 2772,
  sound missed 3115. Tempo helped the probability for 3358, the only
  trip on 115b, from .286 to .444. Both were below half. Omitting that
  date reduces the .056544 Brier gain to .008204. May 12 had no eligible
  trip on 133a. May 13 had no 10 Hz file. These dates were never used
  to choose settings.

## Sources and coverage

The [Sharma et al. dialogues](../../SOURCES.md#s01-dominica-dialogues)
use acoustic direction, channel delays and click properties to help
assign calls. Role 1 is treated as the wearer and higher local roles as
other sources. The [Jacobs et al. tags](../../SOURCES.md#s06-depth-and-posture)
measure the potential recipient's movement independently of this labeling.
We used one tag per date as in [F05](fast-listener.md), the first eligible
fifth arrival per excursion, and required 60 s of history and 1,205 s of
pressure follow-up. Discard competing clicks within 2 ms and possible
copies using only arrivals through click five. No silence inferred.

| Sample | Marked clicks / calls | Wearer / short other | Conflict / extra interleaving | History / follow-up missing | Shallow / repeat | Trips |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 13,891 / 2,453 | 860 / 271 | 138 / 0 | 0 / 75 | 323 / 752 | 34 |
| Alternate | 12,950 / 2,326 | 902 / 268 | 114 / 0 | 0 / 0 | 280 / 726 | 36 |
| Isolated | 13,891 / 2,453 | 860 / 271 | 138 / 480 | 0 / 53 | 175 / 443 | 33 |
| 103a | 659 / 134 | 47 / 38 | 1 / 0 | 0 / 0 | 4 / 39 | 5 |
| Spent | 2,376 / 444 | 162 / 2 | 27 / 0 | 2 / 0 | 34 / 208 | 9 |

All 34 primary prefixes have a unique non-focal match in
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment). This is a
second table of the same recordings. In 17 the median spacing of pulses
*within* clicks differed from the wearer's reference by >0.10 ms.
On these, sound got 15/17 and movement 17/17. Both sound-only wins
were in the less distinct half. Pulse spacing can overlap between
whales. A non-focal label does not establish a unique caller, direct
path, sound travel time or hearing. For 103a the same table supplies
the original labels. We lack reliable paired caller movement and
cannot separate shared dive phase from communication.

**Rounding correction.** An independent decimal check found one pulse
spacing tie in the isolated run. Row 950 differed by exactly 0.10 ms.
Binary floating point originally put it above the boundary (sound 18/20,
speed 20/20 in that subset). Exact decimals give 17/19 and 19/19. No
forecast, primary count or other audit assignment changed.

**Close movement votes.** The [#1696 reanalysis](../../experiments/stay-close-vote.md)
scores forecasts when the earlier movement neighbors voted 3–2. The tempo
update raised Brier loss from 0.074380 for an equally strong confidence-only
update to 0.169587 on the three qualifying excursions. Fast openings and
returns each appear on one date, below the planned floor.

**Decision.** Retire this fixed accuracy prediction. The probability
gain depends on the comparison. Seek new paired tags where independently
identified callers produce both tempos at similar listener speeds and
postures. Compare both animals' preceding movement before crediting the
sound with new information.

[Replay and independent check](../../experiments/README.md#twenty-minute-listener-forecast)
· [Decisions](../../experiments/long-return.csv)
· [PR #211](https://github.com/DenisSergeevitch/whales2human/pull/211)
· @Waland2 with OpenAI Codex
