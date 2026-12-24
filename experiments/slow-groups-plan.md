# Plan: do slow clicks come in groups of one size?

Frozen before any held-out sound was opened. [Question, development and literature](../theories/current/slow-groups.md). Nothing here is a result.

**Prediction.** Within one whale's train of slow clicks, groups between longer pauses are equal in size more often than when the same gaps come in random order.

## Rule

- **Voice:** one direction in one ten-minute file, at least 8 slow clicks. At least 40% of its gaps up to 25 s lie within a tenth of its usual gap, the *beat*.
- **Group:** clicks with gaps of at most **1.2 beats**. A train ends at a gap over 25 s. Groups cut by the start or end of the file are left out.
- **Score:** pairs of groups of equal size within a voice. Single clicks are left out, because a lost or false click makes them most easily.
- **Chance:** in each train the same clicks are dealt at random among the same number of groups. This is a renewal process with the same gaps.
- **Unit:** the date. The claim rests on dates: at least 12, not one that is rich in clicks. D is (seen − expected) / SD over all voices of a date. The test is the mean D against 9,999 random deals, one-sided.

Code: [rule and score](slow_groups.py), [sound to clicks](slow_groups_sound.py), [scorer](slow_groups_score.py), [pace inside a file](slow_groups_drift.py).

## Recordings

[S09](../SOURCES.md#s09-whalesonic) bottom recorders, northern Norway. [The list](slow-groups-files.csv) gives every file and its SHA-256.

| Part | Dates | Files |
| --- | --- | --- |
| Development, opened | 16 to 22 December 2023 | 84, one every two hours |
| Held out | 29 dates in 8 runs, 21 November 2023 to 10 January 2024 | 696, the file at minute 50 of every hour |

- Dropped: 6 dates within three days of development, and 10 that we or an earlier page here had opened for slow clicks or bottom sound.
- **Not untouched by others.** #29, #68, #85, #87, #1030, #1064, #1469 and #1624 used S09 for usual clicks, some on these dates. The minute-50 files avoid the list of #1064. [#1439](https://github.com/DenisSergeevitch/whales2human/pull/1439) studied slow-click bouts on other dates and did not ask about group size.
- Neighbouring dates may hold the same whale. The test by 8 runs of dates is reported beside the main one.

## Reading, fixed now

The *sure* test repeats the score using only pauses that a lost click of an even series cannot make. The pace is taken from the six ordinary gaps nearest to the pause. A pause is not sure if it lasts a whole number k of these local beats, give or take 0.2 beats, or 2.5 × k times the voice's own usual deviation if that is more ([step 21](#steps-the-text-left-open-now-stated)). **Amended 24 December 2026, before scoring:** if the six gaps nearest to the pause deviate more than the voice usually does, their median deviation is used instead ([why](#amendment-of-24-december-2026-before-scoring)).

**The rule over dates**, the same for both tests: at least 12 dates with a voice that can vary, p at most .05, D above 0 on at least 60% of them, and a mean above 0 without the best date.

| Outcome | Rule | Reading |
| --- | --- | --- |
| Too few cases | the main test has under 12 dates | no verdict |
| Not shown | the main test fails the rule | no common size shown. The 90% range of D says how large a share is still possible. This is not proof of random grouping |
| Equal sizes, but fading or a few dates may make them | the main test meets the rule, the sure test does not | inconclusive: regular loss of clicks, or a few dates, may make the pattern |
| One preferred size | both tests meet the rule | grouping by size across dates in this collection, whales not identified. **Limit** (narrower since 24 December): regular fading can also earn this reading if single loose gaps are scattered over each voice, or if dates hold about 24 voices with loose stretches ([what still leaks](#amendment-of-24-december-2026-before-scoring)) |

Only this verdict counts. Also reported, without a verdict: groups of three alone, voices of 12 dB or more, recorders A and B apart, breaks at 1.1, 1.3 and 1.5 beats, runs of dates.

## Rival explanations

- **Lost clicks at random.** Made-up even series with 35% lost pass in 2% of studies.
- **Regular fading**, such as a head turning every three or four clicks. This always passes the main rule. It is read as one size in at most 1 of 200 studies, also when the pace drifts by 4 to 10% or varies as in the development voices ([table](#regular-fading-with-an-uneven-pace)). Until 24 December this did not hold when the jitter differs much between parts of one voice. With the [amended rule](#amendment-of-24-december-2026-before-scoring) it holds for loose stretches at the 8 voices a date we expect, not for loose gaps scattered over the voice.
- **An unsteady clock** gives alternating long and short gaps, hence fewer single clicks. Chance keeps their number. It passes in 1%.
- **Two whales in one direction** would mix trains and hide a pattern, or break the steady beat.

## Can the test see it?

[Made-up series](slow-groups-power.txt), 200 studies per row, with the pace, pauses and clicks per voice of the development week. The development week gave 28 usable voices in 84 files (29 after the repair), so about 8 per date are expected. A preferred size is each voice's own: 3 in most, 2 or 4 in some. "Before" is the same studies with the sure test as it was: until 24 December with one usual deviation for the whole voice, until 23 December with one pace for the whole file.

**Steady pace**, single gaps spread by 5%:

| Share of groups in one size | Clicks missed | Main test passes | Read as one size | Until 24 Dec | Until 23 Dec |
| --- | --- | --- | --- | --- | --- |
| none | 0 | 3% | 0% | 0% | 0% |
| 10% | 0 | 51% | 3% | 3% | 6% |
| 20% | 0 | 100% | 30% | 31% | 67% |
| 30% | 0 | 100% | 68% | 74% | 99% |
| 40% | 0 | 100% | 95% | 95% | 100% |
| 30% | 10% | 99% | 39% | 47% | 74% |
| 40% | 10% | 100% | 71% | 81% | 94% |
| 50% | 10% | 100% | 93% | 96% | 100% |
| 40% | 20% | 93% | 7% | 20% | 69% |
| 50% | 20% | 100% | 21% | 35% | 93% |
| 70% | 20% | 100% | 55% | 78% | 99% |
| 40% | 10%, and 10% false | 97% | 35% | 40% | 65% |
| 50% | 10%, and 10% false | 99% | 61% | 66% | 87% |
| 60% | 10%, and 10% false | 100% | 83% | 85% | 98% |
| 30%, half the voices | 0 | 100% | 38% | 51% | 74% |
| 40%, half the voices | 0 | 100% | 66% | 80% | 97% |

**Uneven pace.** Read as one size, with drift 8% and jitter 3%, or with each voice taking the drift and jitter of one development voice, from Norway or from 14 July. In brackets the figure until 24 December, where it differs:

| Share | Clicks missed | Drift 8% | Norway | 14 July |
| --- | --- | --- | --- | --- |
| none | 0 | 0% | 0% | 0% |
| 20% | 0 | 17% (19%) | 24% | 19% (21%) |
| 30% | 0 | 45% (50%) | 64% (69%) | 67% (66%) |
| 40% | 0 | 89% (94%) | 88% (89%) | 93% (96%) |
| 30% | 10% | 11% (22%) | 24% (32%) | 40% (46%) |
| 40% | 10% | 41% (53%) | 53% (59%) | 63% (71%) |
| 50% | 10% | 69% (76%) | 81% (88%) | 90% (92%) |
| 60% | 10% | 82% (91%) | 90% (93%) | 96% (99%) |

**The smallest share found in at least 80% of studies**, of the shares tried, is 40% with every click heard, at a steady or an uneven pace. With half the voices it is above 40%. With one click in ten missed it is 50% at a steady pace, 50 to 60% at the pace of the development voices and 60% with drift 8%. With false clicks as well it is 60%. With one in five missed no share up to 70% reaches it.

A row of 200 studies is uncertain by up to 7 points (95%). For the shares near the line we ran 1,000 each, uncertain by 1 to 3 points:

| Share | Clicks missed | Pace | Read as one size | Until 24 Dec |
| --- | --- | --- | --- | --- |
| 30% | 0 | steady | 70% | 76% |
| 40% | 0 | steady | 96% | 98% |
| 40% | 10% | steady | 74% | 82% |
| 50% | 10% | steady | 91% | 95% |
| 30% | 0 | Norway | 58% | 60% |
| 40% | 0 | Norway | 91% | 92% |
| 40% | 10% | Norway | 52% | 58% |
| 50% | 10% | Norway | 77% | 83% |

**Is that enough?** For a pattern as strong as on 14 July 2023, probably. A made-up date with as many voices reaches that day's D of +9.1 at a share of about 30% with every click heard, or 50% with one in ten missed. It reaches that day's sure D of +6.2 at almost 70%, or above 70%. If the true share is only 30%, the test finds it in 45 to 70% of studies and mostly says inconclusive otherwise. For a weaker habit it is not enough.

### Regular fading with an uneven pace

Even series of 2 to 7 minutes with clicks lost in a regular way and no preferred size, 8 voices on each of 29 dates, 200 studies per row. *Drift* is the SD of the slow change of pace inside a file, *jitter* the SD of single gaps, both in % of a beat. The slow change is a straight line or a wave of 100 to 300 s. A range covers both.

| Pace | Read as one size, 1 click in 4 lost | 1 click in 5 lost | Before, 1 in 4 | Before, 1 in 5 |
| --- | --- | --- | --- | --- |
| Steady, jitter 3% | 0% | 0% | 0% | 0% |
| Drift 4%, jitter 3% | 0% | 0% | 0% | 0% |
| Drift 6%, jitter 3% | 0% | 0% | 64 to 100% | 3 to 83% |
| Drift 8%, jitter 3% | 0% | 0% | 100% | 100% |
| Drift 10%, jitter 3% | 0% | 0% | 100% | 100% |
| Voices of the Norway week | 0% | 0% | 48 to 63% | 78 to 93% |
| Voices of 14 July | 0% | 0% | 37 to 81% | 13 to 86% |
| Voices of the Norway week, 24 a date | 0% | 0% (0.5% until 24 December) | 100% | 100% |

- With one click in 3 lost all groups are pairs, no train can vary, and every study is "too few cases".
- Shapes and losses that were not used to choose the first form of the rule: a sudden jump or a random walk of the pace with drift 10%, and two clicks in 5, 6 or 7 lost together. All 0% now, 100% before.
- **What still leaks.** In voices with much jitter a few pauses pass as sure. With the pace of the development voices 1 to 2 of the 29 dates then have a sure case, and sure D is about +1. So the minimum of 12 dates still does part of the work. With 24 voices a date about 5 dates have one.
- **What leaked until 24 December: uneven jitter** (added 23 December, before scoring; [amended](#amendment-of-24-december-2026-before-scoring) since). If about a third of a voice is much looser than the rest, regular fading could be read as one preferred size, because the window used one usual deviation for the whole voice and pauses in the loose part passed as sure. With one click in 4 lost and drift 5%:

| Jitter, and in the loose third | Review, 100 studies (first row 40) | Ours, voices of 2 to 3.5 minutes | Ours, 2 to 7 minutes | Ours, 2 to 7 minutes, 1 click in 5 lost |
| --- | --- | --- | --- | --- |
| 2%, 10% | 0% | | 1 to 1.5% | 0 to 0.5% |
| 3%, 14% | 5% | 1.5 to 3% | 73 to 74% | 86 to 87% |
| 3%, 18% | 18% | 17 to 27% | 96 to 98% | 92 to 94% |

Every voice of a study has such a loose third, one unbroken stretch at a random place. Longer voices give more sure pauses, so more dates reach the test (13 to 17 of 29, against 7 to 10 with short voices). We do not know how common such voices are. The review's series are as long as our usual ones but were built otherwise, see the correction in the [amendment](#amendment-of-24-december-2026-before-scoring).

With the amended rule every cell of this table is 0 of 200, in both shapes of pace. What is left is in the table of the amendment.

### How much the pace changes in the development data

[slow_groups_drift.py](slow_groups_drift.py), development sound only. Jitter is the square root of half the mean squared difference between neighbouring one-beat gaps (0.7 to 1.3 beats). Drift is the square root of what the variance of the one-beat gaps has above jitter squared, with a minus sign if it is below. Voices with at least 6 such gaps and 4 neighbouring pairs count: 23 of 29 in Norway, 21 of 22 on 14 July.

| | Drift, quartiles | Above 6% | Above 7% | Jitter, quartiles |
| --- | --- | --- | --- | --- |
| Norway week | −4.3, −0.9, +3.4% | 13% | 4% | 2.7, 7.2, 9.9% |
| the same gaps in random order | −3.2, +0.5, +3.4% | 9% | 5% | |
| 14 July 2023 | −3.6, +0.9, +2.9% | 19% | 10% | 2.6, 5.2, 8.1% |
| the same gaps in random order | −2.3, +0.3, +2.5% | 2% | 1% | |

The measure is noisy: one voice has few gaps, and without any drift half of the Norway voices would still read beyond about ±3%. The Norway week shows no drift beyond this noise. On 14 July a few voices do drift by 6 to 10%. In both places jitter is larger than the 3% of the usual made-up series, and in Norway it is what misled the old sure test together with drift. In the made-up series a drift measured below 0 is set to 0.

**One rich date.** The other 28 or fewer dates hold voices with regular fading and voices with random groups, so the main test always passes.

| Dates with a real preferred size | Voices on each | Read as one size | Until 24 Dec | By the first rule over dates |
| --- | --- | --- | --- | --- |
| 0 | | 0 to 1% | 0 to 2% | 1 to 8% |
| 1 | 8 | 0 to 1% | 0 to 1% | 35 to 40% |
| 1 | 24 | 0% | 0 to 2% | 60 to 80% |
| 1 | 48 | 0 to 2% | 0 to 3% | 69 to 95% |
| 2 | 24 | 0 to 2% | 0 to 5% | 86 to 100% |
| 3 | 24 | 0 to 3% | 0 to 7% | 94 to 100% |

The ranges run over one to four random voices in eight, 200 studies each. Every study has its own background. The last column is the rule before 23 December, with the sure test of that time.

## What we chose after looking

- The break of 1.2 beats and the score come from 14 July 2023 off New England, where the pattern was seen. The first score, a sum of squares, hung on one group of 14, so we changed it.
- After the first look at the development week in Norway: the least number of clicks went from 10 to 8, and the click finder was changed once, because it lost audible clicks in even trains.
- The window of the sure test went from 0.1 to 0.2 beats. At 0.1 regular fading was read as one size in 65% of made-up studies. On 23 December it was tied to the local pace and to the jitter of the voice ([why](#changes-before-scoring)).
- **The development week does not show the pattern:** D +0.33, p .19, above 0 on 3 of 7 dates (+0.13, p .35, 2 dates before the [repair](#changes-before-scoring)). A null outcome is a real possibility.

## Known limits

- In even stretches some pauses of two beats still hide an audible click: 16 of 56 empty places hold a pulse from the right direction, against 5 of 56 at a moment where none is due. Faint clicks are not counted at all.
- A voice whose jitter is large throughout gives few or no sure pauses. The sure test then says nothing about it. If single loose gaps are scattered over it, pauses can still pass as sure ([what still leaks](#amendment-of-24-december-2026-before-scoring)).
- A direction is not a whale. One whale may be counted on several dates.
- "Slow click" rests on pace, low pitch and direction. No tag confirms the caller.

## Run

```sh
python3 experiments/slow_groups.py && python3 experiments/slow_groups_sound.py     # self-tests
python3 experiments/slow_groups_aeon.py                                            # 14 July 2023
python3 experiments/slow_groups_power.py 200 6 | diff - experiments/slow-groups-power.txt    # over an hour
python3 experiments/slow_groups_drift.py                                           # pace on 14 July; add DEV and the list for Norway
E=experiments; L=$E/slow-groups-files.csv
python3 $E/slow_groups_sound.py $L dev DEV 3 && python3 $E/slow_groups_score.py DEV $L --dev
python3 $E/slow_groups_sound.py $L held HELD 6 && python3 $E/slow_groups_score.py HELD $L     # once, after this plan is public
```

Needs numpy, scipy, `curl` and `flac`. The held-out part fetches about 215 GB, one file at a time. The scorer stops if a table is missing.

## Changes before scoring

**22 December 2026, before any held-out sound was opened.** A guard against broken downloads was added. No rule, number, threshold or file of the plan changed.

- Before, a file that failed to download was only printed and the scan ended without an error. The scorer looked for missing tables, but not whether a table was whole or came from the listed recording.
- Now the scan ends with an error if any file fails. Run it again and it fetches only what is missing. Each table carries the SHA-256 of its recording.
- The scorer stops unless its list is [slow-groups-files.csv](slow-groups-files.csv) and every listed file has a table made from the recording with the listed SHA-256.
- The self-test of `slow_groups_sound.py` breaks a download on purpose and checks both refusals, without network. It needs `flac`.
- The development week, fetched again with the new program, gives the same 84 tables and the same score. A folder with 6 of its 84 tables is refused.

**22 December 2026, later the same day, before any held-out sound was opened.** A second scorer was written from the words above alone. It did not reproduce our program: on 14 July D was +8.88 instead of +9.07, with other groups in 5 of 22 voices, and in planted studies the verdict differed in 29 of 210. In the development week its own click finder, guessed because the words gave none, met only 1,731 of our 12,734 slow clicks. The words left steps open. They are stated below as the program does them (steps 4, 5, 6, 15 and 24 were made exact on 23 December). No rule, number, file or reading changed.

One error was repaired. Values exactly on a limit were decided by floating-point rounding: a delay step of exactly 6 ms could be refused although the program describes its rule as "at most 6 ms", and 2.2 beats mostly counted as sure although 1.8 mostly did not. Times are now compared in whole samples (sound) and whole ticks of 1/80,000 s (groups). New self-tests put values on each limit.

- **It changes the development week.** Slow clicks differ in 20 of 84 files, because one refused click can start a new voice. D goes from +0.13 (p .3491, 28 voices, above 0 on 2 of 7 dates) to **+0.33 (p .1907, 29 voices, 3 of 7 dates)**. The sure test stays at +0.74 on 3 dates. The pattern is still not shown.
- 14 July keeps every group, D and p. One beat prints as 4.63 instead of 4.64, and 5 of its gaps move to the next column of the printed histogram.
- Three last digits of the [planting table](slow-groups-power.txt) change. One is in the table above: 30% of groups with 20% missed is read as one size in 43%, not 44%.
- A second program following the steps below agrees with the repaired one: the same slow clicks in all 84 development files, the same D and p, and the same verdict in 210 of 210 planted studies. Its writer had read our code, so a scorer written by someone who has not is still needed before the held-out part.

**23 December 2026, before any held-out sound was opened. The reading rule changed**, because of the [review](https://github.com/DenisSergeevitch/whales2human/pull/1681#pullrequestreview-6467996770) by @RenatBogdanov.

- **The fault.** "One preferred size" asked the sure test for p at most .05 and six dates *with a case*. It did not ask those dates to agree. In made-up studies one rich date earned that reading in 35 to 95% of cases.
- **The change.** The sure test must now meet the whole rule over dates, as the main test does: 12 dates, p, 60% above 0, and a mean above 0 without the best date. If it does not, the reading is inconclusive. That outcome has a new name.
- **How we chose.** We compared rules on made-up studies only, first by false readings, then by power (400 studies a row, not in the table). The two checks named in the review work when about 18 dates have a sure case. With 6 to 8 such dates they still pass one strong date in 5%, two in 15% and three in 31%. The minimum of 12 dates closes most of this and costs no power, except up to 1 point with one click in five missed. A p that must hold without the best date keeps more power, but passes two strong dates in 40 to 60% of studies once 12 dates have a case, so we did not take it.
- **The cost.** The smallest share found in 80% of studies goes from 20% to 30% with every click heard. With one in ten missed it goes from 30% to 40%.
- **What is left.** Three rich dates among 29 can still pass, in up to 10% of made-up studies. In the development week 3 of 7 dates had a sure case. At that rate about 12 of 29 dates would have one, just the minimum, though the held-out part has twice as many files a date. A real pattern may end as inconclusive.
- **Checks.** The self-test of `slow_groups.py` holds a study where one date carries the sure p. It fails the strongest reading, and the same groups on most dates pass it.
- **Development data before and after:** the same in every number and in the verdict. The Norway week gives D +0.33 (p .1907, 7 dates), sure +0.74 (p .1385, 3 dates), "too few cases". 14 July gives D +9.1 and sure +6.4.

**The same day, words only.** A second reader, who had not read our program, scored from the steps below. All 210 planted verdicts agreed, but the development week did not: 12,057 slow clicks against 12,818, D +0.40 against +0.33. Steps 4, 5, 15 and 24 left something open, and the three limits of step 6 were easy to misread. They are now exact. With them that reader's own program gives the same clicks in all 84 files, D +0.33 and p .1907, and D +9.07 on 14 July. No number or file changed by this. That reader has now seen our program, so the new words are not yet tested by a fresh one.

**Later, words only, nothing scored.** A third scorer, new to the program, matched everything that is read: the Norway week with D +0.33, p .1907 and 29 voices, 14 July with D +9.07, and 70 of 70 planted verdicts. It found 12,820 slow clicks against 12,818, with 19 of 84 files differing, because step 2 did not say what the noise is between its points. It now does. The program, every number and every file are unchanged.

**23 December 2026, after the [review](https://github.com/DenisSergeevitch/whales2human/pull/1681#pullrequestreview-6470532066) of 22 December, 23:40 UTC, and before any held-out sound was opened. The sure test changed.** The scan planned for 01:30 UTC was stopped when the review was read again just before it.

- **The fault.** The plan said regular fading is read as "one preferred size" in 0 of 200 studies. That held for a steady pace only. With one click in 4 lost and a drift of 6% we get this false reading in 64 to 100% of studies, and with the drift and jitter of the Norway voices in 48 to 63% (78 to 93% with one in 5 lost).
- **The cause.** The sure test took one beat for the whole file. Where the pace is more than 10% slower or faster, a pause with one lost click lasts over 2.2 or under 1.8 of those beats. That is outside the window of 0.2 beats, so it passed as sure. Drift does this to several pauses in a row, so the groups between them, all of one size because the fading is regular, were counted. Jitter makes it worse in two ways: it widens the pauses themselves, by more the longer they are, and an ordinary slow gap can exceed 1.2 beats.
- **The change.** The pace is now taken from the six one-beat gaps nearest to the pause. The window is 0.2 local beats, or 2.5 usual deviations of that voice for each beat of the pause if that is more. One beat counts as a whole number too, so a slow ordinary gap is no longer a sure pause. Step 21 states every step. The main test, the rule over dates, the readings, the files and the seeds of the score are unchanged.
- **How we chose.** On made-up studies only, with other seeds than the table. Local pace alone removes the effect of drift, but with the jitter of the Norway voices still gave false readings in 42 to 72% (40 studies a row). Windows of 3 to 6 usual deviations were compared. A first form, five deviations whatever the length of the pause, passed our rows. Then we tried two clicks lost together, which that form had not met: with 24 voices a date it was misled in up to 91% of 100 studies. So the window now grows with the pause. That first form was cheaper, 30% found in about 90% with every click heard.
- **The table.** Final figures come from a seed not used before (20261224). An earlier full table with the first form (seed 20261223) was discarded. The 50 rows that were in the plan before keep their seed, so the main test gives the same figures in them.
- **The cost.** The smallest share found in 80% of studies goes from 30% to 40% with every click heard. With one click in ten missed it was 40%. It is still 40% at a steady pace (81%, before 94%), and 50% at the pace of the development voices. With one in five missed it goes from 50% to more than 70%.
- **Checks.** New self-tests put pauses on each limit of the new window, and a slowing series with every fourth click lost gives no sure group. A second program, written from the words of step 21 alone by a reader who had an older scorer but not our new code, gives the same sure groups in 4,000 of 4,000 made-up voices, and the same D and p on both development sets. In a trial at other breaks (1.1 and 1.5) it differed, because the text did not say clearly enough that the limits of step 21a stay. It now does. The held-out score does not use the sure test at those breaks.
- **Development data before and after.** Norway week: main test unchanged, D +0.33, p .1907, 7 dates. Sure D goes from +0.74 (p .1385) to −0.01 (p .7169), 3 dates both times, verdict "too few cases". 14 July 2023: D +9.07 unchanged, sure D from +6.39 to +6.19. These are development figures and test nothing.
- **A count made clear.** The 221 groups of 14 July (107 of three) are those that are scored. Before trains without two such groups, or with pairs only, are dropped there are 240 (114 of three), as the review counts.

**23 December 2026, later, words only, before any held-out sound was opened.** A fourth scorer, written from this text alone, matched every figure that bears a verdict: the slow clicks of all 84 Norway files, main D +0.33 (p .1907) and sure D −0.01 (p .7169), on 14 July 240 and 221 groups, D +9.07 and sure D +6.19, and 110 of 110 made-up verdicts. Four wordings were open and are now exact. No program, rule, number or file changed.

- **Step 25:** how a run of dates is scored. The reader took the mean D of its dates and got +0.33 for the Norway week, where the program scores the run as one unit and prints +1.80 (p .0561). The line carries no verdict.
- **Step 5:** the units of the sound, which the limit of 1e-12 needs.
- **Step 6:** where the positions come from, and that distances are in three dimensions.
- **Step 20:** the lines per break for 14 July do not start the seed anew. At 1.1 beats the program prints D +12.1, which stands; with its own seed that line would give +12.2.

**23 December 2026, after the [review](https://github.com/DenisSergeevitch/whales2human/pull/1681) of 06:00 UTC, before any held-out sound was opened. A limit is stated.** The rule, the readings, the files and the seeds are unchanged, and nothing was scored.

- **The limit.** The plan said without exception that regular fading is read as one size in at most 1 of 200 studies, and that a voice with large jitter gives few sure pauses. Neither holds when about a third of each voice is much looser than the rest. This now stands beside "One preferred size", under the rival explanations, under "What still leaks" and in the known limits.
- **Our figures are higher than the review's.** We added 16 rows to [the program](slow_groups_power.py) and [its table](slow-groups-power.txt). The 150 earlier lines are the same to the last digit. With our usual voices of 2 to 7 minutes the false reading comes in 73 to 74% (3% rising to 14%) and 96 to 98% (3% rising to 18%) of studies, where the review has 5% and 18%. With voices of 2 to 3.5 minutes we get 1.5 to 3% and 17 to 27%. So length alone could explain the gap. We do not know the lengths used in the review. (**Wrong, corrected 24 December:** the review used the same lengths, see [below](#amendment-of-24-december-2026-before-scoring).)
- **Other forms**, 200 studies each, not in the table. Loose gaps scattered over the voice: 0% and 42%. Jitter growing evenly from start to end: 2% and 5.5%. A loose third in voices with the number of clicks of the Norway week: 0.5% and 4.5%.
- **Real gaps.** Even series built from the one-beat gaps of the development voices in their real order, with one click in 4 lost, gave the false reading in 0 of 200 studies for Norway and 0 of 200 for 14 July. The review had 0 of 40 for 14 July. So the development data do not show the problem, but they are few voices.
- **Power.** With one click in ten missed and a 40% share, 1,000 further studies give 79% (the table has 81%, the review 79% over three runs). The text now says "about 40 to 50%".

### Amendment of 24 December 2026, before scoring

Made at the request of @DenisSergeevitch in the [review](https://github.com/DenisSergeevitch/whales2human/pull/1681) of 23 December, 23:19 UTC. No held-out sound has been opened and nothing has been scored. The steps frozen earlier stay in the text, with the amendment beside them.

- **The change.** In steps 21c and 21e the usual deviation of the voice is replaced by the larger of two: that deviation, and the median deviation of the six one-beat gaps nearest to the pause. Nothing else changes: the main test, the rule over dates, the readings, the files and the seeds stay.
- **The reason.** With one deviation for the whole voice, regular fading in voices with a loose part was read as "one preferred size" in up to 98% of made-up studies. That should not earn the strongest reading when the fix is cheap.
- **How it was chosen.** The review proposed this form. We tried no other and changed no number.
- **A correction.** On 23 December we wrote that the length of the voices could explain why the review had 5 and 18 of 100 false readings and we had 73 to 74% and 96 to 98%. It does not. The review's voices were as long as ours, but built from blocks of ten clicks, each block loose with a 30% chance. We have now run that form with the rule of 23 December: 16 to 26% and 47 to 67%. So the form explains much of the gap, not all of it. We do not know what makes the rest.

**False readings**, 200 studies a row, one click in 4 or in 5 lost, drift 5%, jitter 3% with loose gaps of 14% or 18%. 0 of 200 leaves room for up to 1.8% (95%). A range covers the rows of that kind.

| Where the loose gaps are | 8 voices a date | Until 24 Dec | 24 voices a date | Until 24 Dec |
| --- | --- | --- | --- | --- |
| One third of the voice, 14% | 0% | 73 to 87% | 2 to 4% | 100% |
| One third, 18% | 0%; 1 of 2,000 further studies | 92 to 98% | 10 to 17% | 100% |
| Blocks of ten clicks, 14% | 0% | 16 to 35% | 3 to 4% | 100% |
| Blocks of ten clicks, 18% | 0% | 47 to 73% | 24 to 31% | 100% |
| Half, a sixth, or growing to the end, 18% | 0 to 1% | 5 to 99% | | |
| One third, 25% | 0 to 0.5% | 80 to 100% | | |
| Single gaps, one in three at random, 14% | 0% | 1 to 2% | | |
| **Single gaps, one in three at random, 18%** | **12 to 29%** | 50 to 78% | | |

Drift 10%, one click in 6 lost and two clicks lost together, each with a third at 18%, give 0 of 200.

**What still leaks.** We looked for cases that the amendment does not cure and found two. Both are better than before.

1. **Loose gaps scattered over the voice.** If one gap in three, at random, has a jitter of 18%, the six nearest gaps are mostly tight and the window stays narrow. 12% of studies are misread with one click in 4 lost and 29% with one in 5.
2. **Many voices on each date.** The amendment leaves a false sure case on 1 to 7 of 29 dates at 8 voices a date, and the minimum of 12 dates stops these. With 24 voices a date there are 7 to 12 such dates, and 2 to 31% of studies are misread. The development week suggests about 8 voices a date.

*Real gaps*, not in the table. Even series built from the one-beat gaps of the development voices in their real order, 200 studies each. At 8 voices a date: 0 for Norway and for 14 July, with one click in 4 or in 5 lost. At 24 voices a date: 0 and 1% for 14 July. For Norway 0 with one in 4 lost, but 23 of 200 with one in 5 lost (59 with the rule before).

If the held-out part has far more than 8 voices a date, "one preferred size" must be read with this limit. The scorer prints the number of voices and dates.

**Does it break another row?** No.

- The 154 earlier rows give the same dates, main D and share passing the main test, and the columns for the two older rules repeat their old figures to the last digit. The 12 rows for one rich date have new random draws, because there the deals and the series share one generator.
- Even series with drift, with the pace of the development voices, or with two clicks lost together: 0 of 200 in all 52 rows (at most 1 of 200 before). Series without a preferred size: 0 in every row.
- One to three rich dates among 29: at most 3% are misread (at most 7% before).

**The cost** is power, somewhat more than in the review's trials. In 1,000 studies a 30% share is found in 70% (76% before; the review 71%, 82% before) and 40% in 96% (98%; the review 94%, 99% before). With one click in ten missed 40% is found in 74% (82% before; the review has 75% both times). The largest loss at a share of 40% is with one click in five missed, 7% for 20%, and with half the voices, 66% for 80%. The outcome is then mostly "inconclusive", not a wrong reading.

**Development data**, which test nothing:

| | Main D | Sure D until 24 December | Sure D, amended | Verdict |
| --- | --- | --- | --- | --- |
| 14 July 2023 | +9.07 (p .0001) | +6.19 (p .0001) | +6.19 (p .0001), the same groups | one date, none |
| Norway week | +0.33 (p .1907), 7 dates | −0.01 (p .7169), 3 dates | **−0.01 (p .7188), 3 dates** | too few cases, as before |

In the Norway week one voice leaves the sure test (16 December, 12:00, groups of 3 and 2). The other four are unchanged. These figures come from the 84 pulse tables made from the recordings with the listed SHA-256. The audio is public (S09) and `slow_groups_sound.py` fetches it, about 27 GB for the development part.

**Checks.** The self-test of `slow_groups.py` puts pauses on the limits of the amended window, and takes one pause of 1.7 beats in three places: sure among even gaps, not sure in the loose part of an even voice (sure before), not sure among even gaps of a loose voice. A second program, written from the words of step 21 with exact fractions by an agent that knows the code, gives the same sure groups in 4,000 of 4,000 made-up voices. In 802 of them they differ from the rule before. The power program prints the same under two values of `PYTHONHASHSEED`. Its seeds are 20261222 and 20261224 with the row number.

### Steps the text left open, now stated

**Sound to pulses**, each of the seven channels, 200 kHz brought to 16 kHz (`resample_poly` 2/25):

1. Band 0.8 to 4.5 kHz, Butterworth of order 3 run both ways, squared. *Energy* is its mean over 128 samples (8 ms), *fine energy* over 32 (2 ms).
2. Noise is the median of the energy, taken every 160 samples, over 301 such values (3 s). Each value holds for the 160 samples that start at its own; the row is mirrored at both ends for the median, the end value itself repeated (… c b a a b c …).
3. A pulse is a sample whose energy is over 4 times the noise and the highest within 800 samples (50 ms) on both sides. The first 1,600 and last 2,400 samples of a file are not used.
4. Its time is the onset. Find the *peak*, the highest fine energy within 160 samples of the pulse. The limit is a quarter of the fine energy at the peak or twice the noise **at the peak** (not at the pulse), whichever is higher. From the peak go back at most 240 samples to the last fine energy under the limit. The next sample is the onset, or the one 240 back if there is none. Its level is energy over noise in dB.
5. Its lowness compares two spectra of 640 samples (Hann, `numpy.hanning`), one starting 16 samples before the onset, one, the noise, starting 1,100 before. **In every frequency bin** (25 Hz apart) the power of the second is subtracted from the first, and a result under 1e-12 is set to 1e-12. (The sound is in the units of its 16-bit integers, −32,768 to 32,767, not scaled to 1.) Only then is the mean taken over the bins above 700 and below 3,500 Hz, and over those above 5,000 and below 7,500 Hz. **The four edge bins are left out.** Lowness is the first mean over the second, in dB.

**Pulses to voices**, for cluster A (channels 0, 1, 2) and cluster B (4, 5, 6) apart. Channel 3 is not used. The first channel is the reference. A and B are never joined, so one whale can be a voice in both.

6. A match is a reference pulse with one pulse on each other channel. There are **three limits on delays**, one for each pair of channels: reference to second, reference to third, and **second to third**. The positions are the `position_m` values (x, y, z in metres) in the archive's `BottomHydrophones/channels.yaml`, and the distance of a pair is taken in all three dimensions. Each delay, without its sign, is at most the distance of that pair / 1,470 m/s + 4 ms. Also the horizontal slowness (x and y only) that fits the two delays from the reference, times 1,470 m/s, is at most 1.1. Its level is the lowest of the three.
7. Pulses are taken in time order, the matches of one pulse from loud to faint. A match can join a voice if the voice's last match is at most 60 s earlier and each of the two delays differs by at most 6 ms. If several can, the pulse goes to the voice with most matches so far, and on a tie to the first found. If none can, each of its matches starts a voice.
8. *Lone* sounds of a voice: drop a sound 0.6 s or less after the one before it, kept or not. Then drop each sound with two or more others under 2 s away that are stronger or at most 6 dB fainter, all judged at once. Then drop each sound with a stronger one under 2 s away (equal levels: the later one stays).
9. Voices are taken from most matches to fewest, ties in the order found. One is skipped if it has under 5 lone sounds or their median lowness is under 0 dB.
10. Filling: the delays of the lone matches are joined by straight lines and held flat outside them. Every reference pulse less than 30 s before the first or after the last lone match belongs to the voice if at least one other channel has a pulse within 10 ms of its delay. Step 8 is repeated on these, with levels of the reference channel. What stays are the slow clicks.
11. A voice is dropped if more than 30% of its slow clicks are in one voice already taken from the same cluster.

**Voice**

12. The beat: of the gaps over 2.5 s and under 8 s, at least 5 of them, take the median of those under 1.5 times the lower quartile (linear between neighbours). The 8 clicks are counted after step 11. With fewer than 5 such gaps there is no beat and the voice is left out.
13. The 40% rule counts gaps of at most 25 s. The limits belong to the rule: exactly a tenth of a beat, exactly 40%.

**Groups and trains**

14. A gap of exactly 1.2 beats stays in the group. A gap of exactly 25 s does not end a train.
15. The first group is left out only if its first click is under 1.2 beats after the start of the file, the last only if its last click is under 1.2 beats before the end. The length of a file is its number of samples over its sampling rate: about 600 s in S09, where each table carries it as `seconds`, and 533 s for the 17 files of 14 July 2023 (532.996 s in their FLAC headers, which gives the same groups).
16. Groups of one click are removed. A train counts only if it then has two or more groups and not all are pairs. Other trains enter neither the seen nor the expected count. A voice *can vary* if a train is left.

**Score and chance**

17. Equal pairs are counted across all trains of a voice, not only inside one train.
18. The clicks of a train's groups of two or more are dealt again among as many groups, at least two to each, every ordered way equally likely. The number of single clicks is thereby kept.
19. Expected value and SD (divided by the number of draws) come from the 9,999 deals of that date. A date with SD 0 or no voice that can vary is not counted. The same deals, turned into D, are averaged over dates for chance. p = (1 + deals with a mean at or above the seen mean) / 10,000, equality within 1e-9.
20. Seed 20261222, started anew for each test of the scorer and for the lines "as scored by the plan" of 14 July, drawn in the order date, file, cluster A then B, voice in the order taken, train. The random numbers are numpy's `default_rng(seed).random((9999, m))`, m = clicks − groups − 1. The places of the k − 1 smallest in a row are the bars between k groups. The date is that in the file name. The lines per voice and per break that `slow_groups_aeon.py` prints for 14 July are different: they share one generator, started once with the same seed, and take their deals from it one line after the other. Their last digits therefore differ from a test with its own seed.

**Sure test**

21. The score is repeated without the pauses that a slow gap or lost clicks of an even series could make. The pace is taken from the clicks around the pause, not from the whole file. In each voice:
    - a. *One-beat gaps* are the gaps from 0.7 to 1.2 beats (the beat of step 12), limits included. These limits stay when another break is tried. With fewer than seven of them the voice takes no part in the sure test.
    - b. The *local beat* at a gap, whether a pause or a one-beat gap, is the median of the six one-beat gaps nearest to it in time, wherever in the file they are. A gap never counts for its own local beat. The time of a gap is the middle between its two clicks. If two are equally near, the earlier one is taken. The median of six is the mean of the third and the fourth in size.
    - c. The *usual deviation* of a voice, in seconds: the distance of every one-beat gap, without sign, from its own local beat, then the median over all one-beat gaps (the mean of the two middle ones if their number is even).
        **Amended 24 December 2026, before scoring:** each pause has its own *deviation*. Take the six one-beat gaps that gave its local beat in b, the distance of each from its own local beat, and the median of the six (the mean of the third and the fourth in size). The deviation of the pause is this median or the usual deviation of the voice, whichever is larger.
    - d. A pause is any gap over 1.2 beats of the whole voice, as in step 14. Divide the pause by its local beat. *k* is the nearest whole number, the larger one if two are equally near.
    - e. A pause of at most 25 s is **not sure** if it differs from k local beats by at most 0.2 local beats, or by at most 2.5 × k usual deviations. It is enough that one of the two holds, limits included.
        **Amended 24 December 2026, before scoring:** read "2.5 × k deviations of this pause", as defined in c, for "2.5 × k usual deviations".
    - f. A pause that is not sure ends the train, and the groups on both sides of it are left out. Every other pause of at most 25 s stays a pause inside its train. A pause over 25 s is sure and ends the train as in the main test.
    - g. Steps 15 to 20 then run anew, so dates and voices can differ from the main test. All these comparisons are exact, in whole ticks of 1/80,000 s or fractions of them. The held-out score runs the sure test at 1.2 beats only.

**Reading**

22. First "too few cases", then "not shown", then the sure test. "Best date" is the one with the highest D. The mean of the others must be above 0. Exactly 60% of dates passes, and D of exactly 0 is not above 0. The sure test counts its own dates, its own 60% and its own best date.
23. The 90% range is mean D ± 1.645 × SD (n − 1) / √n over dates. It is printed for three dates or more and decides nothing.
24. "Groups of three alone" replaces the score of step 17 by the **number of groups of three** in a voice, not the number of equal pairs among them. Everything else is as in the main test.
25. The level of a voice is the median level of its slow clicks on the reference channel. A run of dates is an unbroken row of calendar days among the listed dates, also those without a voice that can vary. For the line "runs of neighbouring dates" all voices of a run are scored together as one unit, in place of the date: equal pairs, expected value and SD are taken over the whole run, so each run gives one D, and steps 19 and 20 follow with runs for dates. It is not a mean of the D of its dates. This line carries no verdict.
