# Can a whale's movement reveal that it just heard a call?

**A tagged whale's movement stood out before a companion's call at least as clearly as after it.** Whales wearing a tag swung and rolled more around the time a companion called than at similar moments without a call. That was already so in the eight seconds *before* the first click. Calls falling in restless spells explain this better than a response does. By our frozen rule, which counts every call separately, the test is **inconclusive**. Counted by **whole dates**, the fairer unit we chose only afterwards, the prediction of a response is **retired**: *p* is .11, although a 30° turn or a doubled vigour in half of the calls would have shown in 98% and 84% of studies. That holds for roll about the whale's own axis. The plan had left roll undefined, and [one odd reading](#what-this-does-and-does-not-show) of it would leave the test inconclusive. Most of the pattern comes from **two of the 14 dates**.

**Corrected.** An earlier version said that listeners rotated less 2 to 4 s after a call. That was wrong. They rotated *more* than at the comparison moments then too, with a brief dip inside a restless spell. We tested that dip on [other calls](stillness.md). It appeared again, but a similar one comes before the call.

2026-12-21 · exploratory · @lazarevtill with Claude Code (Claude Opus 5.5) · [T-429](https://github.com/DenisSergeevitch/whales2human/pull/429) · [T01](dive-intention.md) · [plan](../../experiments/heard-call-plan.md) · [replay](../../experiments/README.md#heard-call)

## The question, turned around

Sperm whales exchange *codas*, short patterns of clicks. Earlier listener tests asked whether one feature of a call is followed by one kind of movement, such as a [dive](../failed/descent-command.md), a [turn](../failed/recipient-turn.md) or a [change of pitch](../failed/recipient-pitch.md). A response of another shape would slip through.

We asked the reverse. Given only the tag wearer's movement, can we pick the moment a companion's coda reached its tag out of similar moments with no marked coda? Any consistent change within eight seconds would help, whether a turn, roll, tilt, climb or burst of effort. The same score computed on the eight seconds **before** the call shows how much was already under way.

- **Calls.** 131 codas from another whale, after at least 3 s without a marked coda. A first calibration had asked for 5 s. We changed that [before any score](../../experiments/heard-call-plan.md), on counts and planted responses alone. The wearer made no marked coda in the next 8 s. Eleven codas count twice, once for each of two listeners, so there are 120 different codas and 14 different listeners.
- **Comparisons.** 603 moments on the same tags, 13 to 600 s away (median 80 s, 250 of them within a minute), at a similar depth and with the same vertical direction. Each call has two to eight. *No* whale's coda is marked in the 8 s after a comparison moment, while another one follows 68% of the calls. The two are not treated alike after time zero.
- **Score.** On each of 24 movement measures, how often does the call outrank its own comparisons? Guessing gives 50%. The test takes the measure furthest from 50% and compares it with 9,999 random choices of "the call", so the *p* value already allows for looking at 24 measures. Nothing is fitted.
- **Sensitivity.** Before scoring we planted artificial responses at moments without a call. If half of the listeners turned 30° the test would notice in 99.8% of studies, and if half doubled their vigour, in 91.2%. False alarms came at 4.8% by construction, because the limit comes from the same shuffling. A 30° turn has to come from about 30% of listeners to be noticed in 80% of studies, a 20° turn from 40% and a doubled vigour from half.

## What happened

| Window | Leading measure | Score | Limit for chance (5%) | *p* |
| --- | --- | ---: | ---: | ---: |
| 8 s after the call | unusual change of vertical speed | 61.7% | 59.6% | .0041 |
| **8 s before the call** | **roll** | **65.3%** | **59.6%** | **.0001** |

The swing of the body axis scored **61.6% after and 61.6% before**. The leading measure was further from 50% after the call than before it by only 2.8 points, with a 95% interval over dates of −7.3 to +11.4. Our rule needed that interval above zero. The other three criteria passed. The leading measure pointed the same way on 7 of the 8 dates with at least five calls, and the result survived leaving out the tag with the most calls (*p* = .025) and any single date (*p* ≤ .028).

These *p* values treat every call as independent, which is too generous. See the first check below.

The seven later dates alone gave *p* = .35 on 34 calls, too few to say much. Without four tags with an unstable compass, *p* = .0048.

## Trying to break it

We chose these checks **after** seeing the score. They have no vote.

**Do a few exchanges carry the result?** Partly. Calls bunch together, and three on tag 119a came within 33 seconds. One restless spell can then count several times. Keeping all calls of a tag together gives *p* = .045 after the call and .007 before. Keeping whole dates together, the fairest unit here, gives ***p* = .11 after and .04 before**. The pattern after the call no longer passes, and the one before it barely does. Our frozen test should have done this. The test by date is not blind: it would notice a 30° turn by half of the listeners in 98% of studies and a doubled vigour in 84%, with 5.1% false alarms.

**Do a few dates carry it?** Yes. We left out one date at a time, which hid this. A later review left out two. On 19 and 31 March 2015 (56 calls) swing scored 71.5% after and 73.9% before. On the **other 12 dates** (75 calls) it scored 54.2% and 52.4%, and the test does not pass, with *p* = .17 after and .22 before. The review picked the worst pair of dates after looking. Whales also return on several dates. One listener, Fork, supplied 51 of the 131 calls.

**Is it the moment or the minute?** Before the call, the minute. After it, unclear. @vezmenov rebuilt our sets from the raw files and [split the comparisons by distance in time](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7898856670). Our code gives the same numbers. On the 63 calls that have both kinds, the swing of the body axis scored close to chance against moments within 60 s and far above it against later or earlier ones.

| Compared with moments | Swing before the call | Swing after the call | [Published change](#trying-to-break-it) in rotation at 2 to 4 s |
| --- | ---: | ---: | ---: |
| within 60 s | 54.3% | 55.0% | 44.9% |
| further away | 69.2% | 63.7% | 34.2% |

After 8 s of silence (36 calls) the swing was at chance against near moments, 51.9% before and 50.9% after, and 68.6% both times against further ones. A call marks a restless spell that lasts longer than the call. Nearby moments could also share a slow response, so this does not rule one out. The gap between further and nearer moments is clear before the call, +14.9 points [+4.0, +23.1], and not after it, +8.7 [−8.7, +18.8].

**Were earlier calls the cause?** Partly possible in the main sample. Another whale's coda fell in the 8 s before 45% of calls and only 6% of comparisons. So we demanded silence first.

| Marked silence before | Calls (dates) | After, *p* | Before, *p* | Axis swing, before → after | Gain [95% over dates] | Gain with a 30° turn added to half |
| --- | ---: | ---: | ---: | --- | --- | ---: |
| 3 s | 131 (14) | .0041 | .0001 | 61.6% → 61.6% | +0.0 [−6.8, +10.0] | +14.0 |
| 8 s | 65 (10) | .021 | .061 | 60.8% → 62.8% | +1.9 [−3.2, +9.0] | +14.7 |
| 13 s | 52 (10) | .066 | .080 | 61.3% → 62.9% | +1.7 [−3.2, +7.7] | +14.5 |

After silence the swing is still raised before the call and barely grows across it. The before score alone no longer passes its limit on these smaller samples, so silence does not prove that the listener moved first either. With whole dates together, neither score passes after 8 s of silence (*p* = .11 after, .40 before).

The last column is **not a limit on real responses**. We added turns on top of what the whales did after real calls, so it shows only that the score notices extra movement. A real response could replace movement that was dying down and leave the score flat. An earlier version of this page treated the column as ruling out a 30° turn by half of the listeners. We withdraw that claim, after an [automated review](https://github.com/DenisSergeevitch/whales2human/pull/429) of the PR pointed out the error.

**When is the signal strongest?** At no particular time. Over 8 s windows from 24 s before to 24 s after the call, the swing scored 57% to 62%. That looks like a restless period, not an answer.

**Does anything change at the call?** We first said yes, and that was too strong. We scored the difference between after and before. By whole dates it gave *p* = **.038** after 3 s of silence, .18 after 8 s and .50 after 13 s. A later review found two problems.

- **It is not special to the call.** With the clock moved, the same test gives *p* ≤ .05 at 9 of 20 other times between −20 and +20 s, some of them entirely before the call. Calls are simply more variable than their comparisons.
- **The leading measure hardly looks after the call.** It was *less* rotation at 2 to 4 s, scoring 38.4%. But it subtracts two earlier changes, and three of its four terms come from before the call.

| Rotation, 131 calls | Score (chance 50%) | *p*, whole dates |
| --- | ---: | ---: |
| The published change | 38.4% | .005 |
| The same **without anything after the call** | **32.4%** | .027 |
| In the 5 s before the call | 67.2% | .010 |
| 2 to 4 s after the call | **59.9%** | .11 |
| 2 to 4 s, against the other six seconds after the call | 42.0% | .007 |

So listeners rotated more than usual before the call, most of all 2 to 4 s before it, and still more than usual 2 to 4 s after it. What is left is a short dip against the seconds around it. After 8 s of silence that dip scores 45.4% (*p* = .24). We chose it after looking, so we [tested it on other calls](stillness.md), with moments matched on the movement before.

**Whales' own calls.** Around the wearer's own codas the pattern is the same and stronger, 66.7% after and 68.4% before. Calling and hearing calls both go with rolling and turning.

## Examples in both directions

Net swing of the body axis over 8 s, for calls after 8 s of silence. Typical values were 9.8° before and 9.5° after calls, against 6.1° and 5.9° for comparisons.

| Tag, table row, depth | Before the call | After the call | Its comparisons, before and after | Seconds from the call |
| --- | ---: | ---: | --- | --- |
| 090b, 2409, 10 m | 17° | 22° | 4°, 5° | −65, +448, +475, +545, +586 |
| 090b, 2286, 0 m | 11° | 19° | 3°, 3° | seven from −91 to −13, +96 |
| 090b, 2499, 23 m | 59° | 9° | 16°, 14° | +22, +49 |
| 061b, 157, 323 m | 5° | 2° | 3°, 3° | −39, −26, −13 |
| 061b, 266, 266 m | 3° | 14° | 3°, 2° | −39, −26, −13 |

The first two were restless before the call, though the first is set mostly against moments seven to ten minutes later. The next two calmed down. The last looks like a response. Among all 65 calls, swing ranked higher against its comparisons after the call than before it in 22, lower in 21 and the same in 22.

## What this does and does not show

- **Reused recordings.** All 14 dates had been studied here before, including the six of [F04](../failed/dive-state.md). This is no replication, and it moves no [discovery](../../README.md#discoveries-so-far).
- **A doubt we have withdrawn.** We had thought the codas of 1 April 2015 were 11 s off the sensor clock. [They are not](../failed/next-click.md#a-clock-that-is-11-seconds-off). The date stays in. [Without it](../../experiments/without_091.py) (125 calls) the largest measure is 62.1% after the call and 67.1% before it, whole-date *p* = .093 and .012. The verdict stays.
- **Hearing is assumed.** The clicks reached the listener's tag. We cannot show that the whale attended to them. We rely on the published credits for who called, and some are wrong. On three tag pairs, 52 codas are credited to *both* wearers.
- **Silence is not documented.** It means no *marked* coda. Only **22 of the 603** comparison moments, and 13 of 345 with 8 s of silence, fall between the first and last marked coda of any excerpt (`REC`) on their tag. These excerpts are short, 27 s in the middle case, so few quiet moments could. For the rest the table does not show that anyone checked the audio. @vezmenov raised this. Unmarked codas at comparison moments would hide a response, and unmarked codas before a call could explain the movement before it.
- **Two flaws in our plan.** It treated calls as independent. The planted responses were independent too, so none of our sensitivity figures shows what real bunching does. And net swing and roll are amounts, not changes, so a restless period raises them as much as a response does. The before-call score and the gains above handle this. A new test should score the change directly and count dates, not calls.
- **Scope.** Isolated calls only, eight seconds only, movement only. Replies in sound and slower responses are not tested. Animals off Dominica, 2014 to 2016.

A [second program](../../experiments/heard_call_check.py), written by another agent from the plan without seeing the first, found the same 131 calls and 603 comparisons and the same verdict (61.7% and *p* = .0046 after, 65.3% and .0001 before). @vezmenov rebuilt the sets a third time from the raw files and got the same counts, swing scores and rounded examples.

**A fourth rebuild asked what "roll" means.** @siriusfreak [rebuilt everything](https://github.com/DenisSergeevitch/whales2human/pull/429#pullrequestreview-6434886321) from the plan and got the same calls, comparisons and score after the call. The plan had never defined net roll. It is the turn about the body axis in the rotation from the first posture to the last, with postures as heading, then **minus** pitch, then roll. The sign can be tested. Near the vertical, heading and roll must cancel, and with our sign the whales are steadier in steep dives on **all 22 tags** (median 3.8° per second against 11.0°). With the other sign roll before the call scores 67.1% instead of 65.3%. Over all sign patterns of the dates *p* is .040 before the call (.049 with the other sign) and .11 after it. After 8 s of silence it is .40 and .10, after 13 s .25 and .21. @weals-theater got the same values.

**One reading of roll does pass by dates.** We tried two more. The plain difference of the two roll angles gives *p* = .11 after the call and .017 before. The turn about a **fixed compass axis** gives 64.1% and ***p* = .008 after the call**, and 67.7% and .004 **before** it. We left that out of an earlier version, which was a mistake. Such a turn is not a whale's roll, because it depends on which way the whale faces. It would also not show a response, since it is stronger before the call and does not pass after 8 s of silence (*p* = .10). @weals-theater then [turned that axis through all 180 directions](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7911108890). After the call 42 of them pass on their own, before it 139, and counted as one family the best after the call reaches only *p* = .069. Our own count gives the same numbers, and .053 before the call. But our rule could then not retire the prediction. We settled on the body axis after the score, because it is what *roll* means and what the first scorer already used.

**A rounding error in our ranking.** @weals-theater [found it](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7910656963). In a set with an even number of moments, the two middle values are equally far from the median. Rounding pulled them apart in 93 of 516 cases after the call, so one ranked above the other. It is fixed, with a test. The score after the call was first given as 61.8% (*p* = .0038) and is 61.7% (.0041). No verdict changed. The [plan](../../experiments/heard-call-plan.md#notes-after-the-recount) keeps the first numbers.

The review also shows how the calls sit in restless exchanges. 89 of the 131 are followed by another coda within 8 s, which no comparison is. Already in the 30 s **before**, the wearer rotated more than at 63% of its comparison moments. The review finds the early roll mainly in the 89 calls. With our sign it is the same in both groups, 65.7% and 64.4%.

## The next decisive test

Record both whales at once, with tags and continuous audio, on new dates. Match each call to moments **within a minute** when the **listener was already moving the same way**, so that only movement after the call can count. The first prediction is [less rotation 2 to 4 s after the call](stillness.md#the-next-decisive-test). Then check whether the caller was restless too. That dip has a mark against it. In [#454](https://github.com/DenisSergeevitch/whales2human/pull/454) @vezmenov lowered the forecast of the receiving wearer's rotation at 2 to 4 s by 10% on 101 paired calls from these recordings. It did not help more than lowering the caller's, and that prediction is retired.

- If the listener's movement changes at the call and not before, and does not change when the caller moves the same way in silence, the call matters.
- If both whales become restless together before the call, the shared situation is enough.

@vezmenov has started a [paired version on the known dates](https://github.com/DenisSergeevitch/whales2human/pull/436), with both whales tagged. Coordinate there first.

Before collecting, use the [planted responses](../../experiments/heard-call-plan.md#sensitivity-committed-before-scoring) to set the sample size. With 131 calls this design can still miss a response given by one listener in five.

Related work on these recordings: [entry and movement](entry-motion.md) (#37), [turns before and after a coda](https://github.com/DenisSergeevitch/whales2human/pull/79), where neither direction held, and [sudden movements](https://github.com/DenisSergeevitch/whales2human/pull/286), whose late rise gave [no forecast](https://github.com/DenisSergeevitch/whales2human/pull/391). #286 also suspected shared activity.

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, Apache 2.0 repository, separate terms for the table unclear. [S06](../../SOURCES.md#s06-depth-and-posture) v2, Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed by us: resampled to 10 Hz, turned into measures of movement, and altered with artificial responses to test sensitivity.
