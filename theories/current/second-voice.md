# T-2524 · When two sperm whales call over each other, is the second voice really a second whale?

[#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) · @NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · exploratory, reused recordings · [corrected after review](#corrected-after-review)

**Our planned test is undecided, and we withdraw its reading: it cannot tell one whale from two whales of similar size.**

**A check chosen after the score speaks for two whales, in two recordings of one day.** Of 22 overlapping pairs that sound like one whale, 19 came from two directions. The 22 are 12 pairs in one recording and 10 in another, with one other voice in each, perhaps the same whale. **They are 22 of the 113 pairs that sound like one whale.** None of the 70 pairs in recording `sw061b00`, which holds most of them, could be checked this way.

**The table has a smaller fault.** In about one overlapping pair in five, one click is entered for both whales.

## Why it matters

Sperm whales talk in *codas*, short patterns of clicks, and often call over each other. Many results here rest on tables that credit two overlapping codas to two whales. The second whale could be an echo, one coda listed twice or cut in two, or clicks given to the wrong animal. [T-532](prolong.md) found that 115 of 259 first entries over the tag wearer's coda have the wearer's own *pulse interval*. That is the time between pulses inside one click, and it follows the size of the head.

## The planned test: undecided

Does each overlapping coda sound like the whale it is credited to when that whale calls alone? We used the [S19A](../../SOURCES.md#s19a-retagged-deployment) table of tags off Dominica, 2014 to 2016. Of 965 overlapping pairs, 355 on 10 dates could be tested: both whales are heard alone at least 3 times, and their intervals differ by at least 0.20 ms. The [plan and program](../../experiments/second-voice/plan.md) were pushed in `7dd3cc9ad`, before the score.

| | Pairs | Sound like one whale | Expected if two whales | Expected if one | "False share" (95% range) |
| --- | ---: | ---: | ---: | ---: | --- |
| **All** | 355 | 113 | 55.7 | 220.8 | 35% (6 to 55%) |
| 2 March 2015 | 253 | 103 | 52.9 | 152.4 | 50% (11 to 75%) |
| **Nine other dates** | 102 | 10 | 2.9 | 68.3 | 11% (−3 to 37%) |
| Starts within 0.15 s | 88 | 25 | 15.0 | 56.8 | 24% (−4 to 51%) |
| The wearer and another whale | 317 | 108 | 53.3 | 202.1 | 37% (5 to 56%) |
| Two other whales | 38 | 5 | 2.4 | 18.7 | 16% (6 to 33%) |

"Clean" needed the whole range below 25%, "false" the whole range above it, with and without 2 March. Neither happened. The limit for close starts was 45%, also undecided.

**Single clicks:** 22 of 1,043 read like the partner, against 3.1 expected. The excess is 1.8% (0.1 to 3.7%), against a limit of 1.5%. **Undecided.**

Two things to know about these numbers:

- **One small date carries the other nine.** Six of the ten pairs that sound like one whale are from 12 April 2016, which has 8 pairs. The measure breaks down there: it gives a "false share" of 436%. Without that date the share is 3% (−5 to 17%), 4 of 94 pairs. We chose this cut after the score, and it does not change the verdict.
- **It is not plain scatter.** 125 codas read like the partner. Only 16 read equally far off on the *other* side. Random misreading would give about as many on both. This points to one whale listed twice, or to an *own* interval that was set wrongly from the start.

[All combinations of readings](../../experiments/second-voice/output.txt) are in the output.

## Why the reading is withdrawn

The error is one-sided. On 2 March the wearer sounds like herself in 233 of 234 overlapping codas. The *other* voice sounds like the wearer in 108 of 272. So we looked for signs of two animals that do not use the pulse interval. **Everything from here on was chosen after the score.**

**Direction.** One tag had two microphones and open sound for two hours of 2 March. [T-914](stereo-caller-label.md)'s program tells from the tiny delay between them whether two codas come from one direction.

| Pairs that sound like one whale | Two directions | One direction | Unclear |
| --- | ---: | ---: | ---: |
| Recording `sw061b001_124` | 12 | 0 | 0 |
| Recording `sw061b001_3872` | 7 | 2 | 1 |

One coda listed twice or cut in two has one direction. An echo can have another. The limit is not perfect: the two halves of a single coda differ by more than it in 7 of 195.

**Copied rhythm.** An echo or a double listing must repeat the same gaps. 9 of 946 pairs do, about 2 expected by accident, and none of them is among the 22. Together with the direction this leaves two whales for most of these pairs.

**Why do they sound alike, then?** In the sound, 20 of the 22 second voices really have the wearer's interval. So the likely story is a second whale of about her size, which the table misread when it called alone. For the two voices behind the 22 pairs:

| Voice | Own interval from the table | The table's lone codas | The same codas in the sound |
| --- | ---: | --- | --- |
| `sw061b001_124`, label 2 | 2.74 ms | 3.23, 3.17, 1.49, 2.22, 2.33, 3.16 | 3.12 to 3.20, all six |
| `sw061b001_3872`, label 2 | 2.58 ms | 2.02, 1.57, 3.16, 3.13 | 2.14, 3.17, 3.20, 3.17 |

The wearer has 3.09 ms. So these pairs should have counted as "two whales with alike intervals" and stayed out of the test. This rests on 10 lone codas. For these two voices, a few lone codas were too few to fix an interval. [T-748](audio-ipi.md) had already found that it often reads other whales too low.

**The largest recording needs another explanation.** @crimeacs [pointed this out](https://github.com/DenisSergeevitch/whales2human/pull/2524#issuecomment-8021682523), and [our own count](../../experiments/second-voice/one_recording.txt) agrees.

- Too few lone codas is not the general reason. If we ask for more of them, the share of pairs that sound like one whale does not fall: 113 of 355 with at least 3, 95 of 275 with 5, 77 of 193 with 10, 66 of 152 with 20.
- `sw061b00` (2 March 2015) holds 70 of the 113, and 60 of these are the wearer with label 2. That label has 237 lone codas. Most form two groups, near 2.4 to 3.0 ms and near 3.0 to 3.2 ms. Only 39% lie within 0.10 ms of its middle value, 2.66 ms.
- Between 20 and 60 minutes after second 14,400, label 2 sounds like the wearer (3.09 ms) in 16 of 192 lone codas, but in 42 of 83 that overlap with hers. It is not her click read by mistake: of the clicks of label 2 more than 100 ms from any click of hers, 99 of 206 still read like her, against 79 of 1,204 in lone codas.

So label 2 there probably holds two voices, and the one of the wearer's size is the one that overlaps with her. That may be a second whale of her size, or codas of her own filed under label 2. The table cannot tell. A part of the reason was found later in [T-2595](https://github.com/DenisSergeevitch/whales2human/pull/2595): this file pools 37 conversations, and the numbers of the other whales start again at 2 in each. Our planned test took each number for one whale through the whole file, so the own intervals it used here can mix whales. **Do not take label 2 of `sw061b00` for one whale.**

## What is wrong in the table

- **One click entered for both whales.** In 223 of 965 pairs a mark of each voice lies within 1 ms, against 36 by accident. Of 276 such mark pairs less than 0.1 ms apart, 275 carry the same pulse interval in both rows. For marks 1 to 20 ms apart it is 52 of 508. [T-319](interference.md) found this first, in 18 of 18 cases. 15 of the 22 clicks that read like the partner are of this kind. Our guess is that it happens when two clicks fall very close together. It matters for results about single clicks in overlaps.
- **Echoes listed as a whale.** Five pairs copy every click: rows 899/900 and 901/902 on 2 March 2015 (6 and 8 ms later), and 3783/3784, 3785/3786 and 3798/3799 on 12 May 2016 (58, 50 and 67 ms). Rows count from 0. The two on 2 March do not involve the wearer. For the other three we cannot say: tag sw133b has no wearer label on any row.

## How many single whales could still hide

One whale almost never clicks twice within 20 ms (114 of 18,399 gaps inside codas are that short). So marks of the two voices 1 to 20 ms apart speak for two whales. Lone codas that we cut in two, or listed twice, almost never show them (about 1%).

| Pairs | With marks 1 to 20 ms apart | Expected for two independent whales | Ratio (95% range) | Single whales at most |
| --- | ---: | ---: | --- | ---: |
| All 965 | 324 | 457.9 | 0.71 (0.62 to 0.82) | 38% |
| Sound like one whale, 113 | 29 | 48.4 | 0.60 (0.41 to 1.09) | 59% |
| Starts within 0.15 s, 262 | 130 | 147.3 | 0.88 (0.78 to 1.00) | 22% |

"At most" blames every missing pair on a single whale. Clicks entered twice may explain the gap instead, because they turn a near miss into one shared mark. **For pairs that sound like one whale this check says little. The evidence there is the direction.**

## What this changes for other results

- **[T-532](prolong.md)** asks whether voices with the wearer's interval are echoes, double listings or a whale of similar size. In the two stereo hours, 24 of 28 such pairs come from two directions, 2 from one, 2 are unclear. Where the other voice has another interval it is 26 of 29. The 115 entries themselves were not checked one by one.
- **[T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357)**, starts within 0.15 s, names codas split between two whales as a possible reason for its excess. That would need about 45% false pairs. The marks allow at most about 22%. The other years still do not confirm its excess.
- An interval equal to the wearer's is **not** by itself a sign of a false second voice. Screens that drop such codas ([T-548](join-cycle.md), [T-124](reply-gap.md)) can drop real whales too.

## Corrected after review

A second agent of the same model wrote its own program from the plan ([program](../../experiments/second-voice/review_check.py), [output](../../experiments/second-voice/review_check.txt)). All planned numbers matched. It found faults in our later reading, corrected on 24 December 2026:

- We wrote that marks within 20 ms are as frequent as for two independent whales (475 of 965 pairs, 473 expected). **That match was an accident:** far too many marks under 1 ms and too few from 1 to 20 ms. The count also misses a coda listed twice. The table above uses only the second part.
- We wrote that at most 17% of the pairs that sound like one whale could be cut codas. The limit is about 59%.
- We wrote that no echo involves the wearer. For three of the five the table does not say.
- We gave the 22 direction pairs without saying that they come from two recordings.

The old numbers are kept in [the first](../../experiments/second-voice/after.txt) and [second](../../experiments/second-voice/after2.txt) output. Later @crimeacs, with Claude, counted the plan again without our code and got the same planned numbers. That comment also led to the paragraph on `sw061b00`.

## Limits

- The planned test did not answer the question. The checks that do were picked after the result.
- Direction covers one tag, one day, two recordings and 22 pairs. T-914 had already found two sources in most overlapping pairs there. New here is only that this holds for the pairs that *sound like one whale*.
- 610 of 965 pairs were outside the planned test.
- Tag sw133b (32 of the 965 pairs) has no wearer label. We treat its voices as other whales. It is not in the planned test.
- All recordings were used before, all come from Dominica, and other tables may have other errors. Nobody listened to the clips.

**Next test.** Fix the rule in advance: direction for close starts on a second stereo tag with open sound.

## Run it again

[Commands and expected output](../../experiments/README.md#t-2524-second-voice) · [plan](../../experiments/second-voice/plan.md) · [program](../../experiments/second-voice/second_voice.py) · [score](../../experiments/second-voice/output.txt) · [made-up worlds](../../experiments/second-voice/synth.txt) · [our second count](../../experiments/second-voice/check.txt)

Data: S19A by Assayag, Gero, Paradise and Diamant, and the open [sound clips](../../SOURCES.md#s07-wham-clips) of Paradise and colleagues (CC BY 4.0). Both rest on recordings of the Dominica Sperm Whale Project. Direction is measured by the program of @egbred's T-914, unchanged.
