# T-1930 · Whales tagged on different dates pass a test for companions in up to half of all tries

**Two whales tagged on different dates were not diving together. We set them side by side as if they were companions, and every test they passed was a false alarm.**
**When their first hunts begin together, two usual ways to work out chance fail for hunting in the same minutes:** scattering one whale's hunts calls strangers partners in 52% of made-up studies, sliding its record round in 30%. It should be 5%.
**Shuffling the whale's own hunts and pauses, with its first start kept, was fair or nearly fair for all five scores** (2 to 9%, once 11% in the checks).

**The reason is the cycle and nothing social.** Whales hunt for about the same time and rest for about the same time. Two that begin together stay in step for a while. Made-up whales without any memory do it as well (slide 34%). The error returns weakly when the first hunts lie one whole cycle apart, 40 to 65 minutes (12%).

**Two of our own accepted results hold against strangers.** [T-1351](hunt-together.md): companions +.39, strangers with the same first hunts +.02 (95% up to +.10). [T-1546](after-tagging.md): 6 joint departures of 37, strangers begun in step 1.4.

@Danikanik · [#1930](https://github.com/DenisSergeevitch/whales2human/pull/1930). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/strangers/plan.md) · [output](../../experiments/strangers/output.txt) · [replay](../../experiments/README.md#strangers). It says nothing about communication.

## The score

50 whales, each the only tag of its date in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), 527 hunts. A study is 14 pairs of strangers, drawn 2,000 times from 1,500 pairs. The numbers are the share of studies with p ≤ .05, first and second seed.

**First hunts within 10 minutes of each other**

| Chance for the second whale | Same minutes | Start within 2 min | Stop within 5 min after | Same depth | Nearer in one dive |
| --- | ---: | ---: | ---: | ---: | ---: |
| Scatter: each hunt to any time | **52, 52** | **20, 16** | 14, 7 | 3, 3 | 1, 2 |
| Slide: the record round its end | **30, 29** | **18, 16** | 12, 6 | 5, 4 | 3, 5 |
| Short slide: by 20 to 60 min only | **34, 30** | **21, 17** | 13, 7 | 6, 9 | 8, 10 |
| **Shuffle: hunts and pauses reordered** | 5, 6 | 5, 6 | 7, 3 | 6, 7 | 4, 4 |

**First hunts up to 3 hours apart**

| Chance for the second whale | Same minutes | Start within 2 min | Stop within 5 min after | Same depth | Nearer in one dive |
| --- | ---: | ---: | ---: | ---: | ---: |
| Scatter | 7, 8 | 4, 5 | 10, 6 | 5, 4 | 2, 2 |
| Slide | 6, 6 | 4, 5 | 9, 5 | 6, 5 | 7, 7 |
| Short slide | 6, 9 | 4, 5 | 9, 6 | 7, 5 | 9, 10 |
| Shuffle | 7, 5 | 3, 3 | 7, 5 | 7, 6 | 4, 5 |

By the rule in the plan up to 7% is fair, 7 to 10% a little easy, above 10% too easy. **The cells are rough.** All studies share 50 whales, and the two seeds differ by up to 7 points. Read only the large numbers as findings.

- **As expected:** the slide is fair unless the first hunts begin together.
- **Not as expected:** the shuffle was not too easy for depth, although neighbouring dives are alike ([T-1376](dive-memory.md)).

## What to do in a pair test

1. Look when the first hunts of the two whales began. If within some 10 minutes, or about one cycle apart, do not let the first start move.
2. Better still, run the same score on strangers with the same gap between the first hunts. [replay_1351.py](../../experiments/strangers/replay_1351.py) does it and can be changed for another score.
3. **A fair chance costs power for some scores and not for others.** We gave the second whale a true link: a quarter of its later hunts began with the first whale's, if within 30 minutes. With the shuffle "start within 2 min" finds that in 99% of studies, "same minutes" in 57% and "stop after stop" in 19%. If half are linked: 100, 95 and 25%. For the two depth scores we did not test it.

## Checks

| Check | Same minutes |
| --- | --- |
| Six pairs in a study instead of 14, within 10 min | scatter 33%, slide 19%, shuffle 7% |
| Without Norway, 34 whales, within 10 min | scatter 56%, slide 30%, shuffle 8% |
| **Without the 12 whales exposed to sonar**, 38 left, within 10 min *(2026-12-23, [#2373](https://github.com/DenisSergeevitch/whales2human/pull/2373))* | scatter 57%, slide 32%, short slide 33%, shuffle 7% |
| The same, up to 3 h | scatter 12%, slide 9%, short slide 10%, shuffle 8% |
| Whales without memory, within 10 min *(later)* | scatter 61%, slide 34%, shuffle 5% |
| Whales without memory, up to 3 h | scatter 8%, slide 4%, shuffle 3% |
| First hunts 10 to 20, 20 to 40, 40 to 65, 65 to 100 min apart *(later)* | slide 8, 2, 12 and 6%; shuffle 5, 8, 6 and 9% |
| A second program, slide only | 25 to 32% within 10 min with four seeds, 8% up to 3 h |

*Later* means chosen after the score. Other cells above 10%: without Norway, within 10 minutes, "nearer in one dive" under the slide (12%) and short slide (17%) and "same depth" under the short slide (13%). Without Norway, up to 3 hours, "same minutes" under scatter (12%) and short slide (11%) and "nearer in one dive" under the short slide (12%). With six pairs "nearer in one dive" under the short slide (11%). For whales without memory "nearer in one dive" passes in 10 to 16% under slide, shuffle and short slide.

## Two accepted results again

Both after the score.

**T-1351 used the slide.** We replaced every whale by a stranger, the same one in all pairs of a date, with its first hunt at the moment of the real one. The gaps run from 0 to 284 minutes, only 4 of the 14 pairs lie within 10. All minutes: +.39 against +.015 (95% up to +.104). Away from shared clicks: +.29 against −.001 (up to +.113). Both p = .0003, the smallest possible.
So T-1351 is more than cycles that begin together. **What explains it was found before:** in [T-1357](../failed/stay-in-step.md), by a shuffle, the first start of the day is not enough (+.29 against +.09, p = .0004), common starts after rests are (+.31, p = .76). An adjustment dive by dive is not shown.

**T-1546.** Six of 37 later departures were joint, within a minute. For strangers laid so that one dive of each began in the same second it is 1.4 (95% at most 3, p = .002). Within 10 seconds five against 0.2 (p = .0002). Pressure records of 13 tags, [S06](../../SOURCES.md#s06-depth-and-posture).

## Corrected

- **Our first run gave 55% for the slide and 59% for the short slide.** A hunt slid over the end of the record was lost instead of going on at its start, which made chance too low. Our second program disagreed, and that is how we found it. The plan's own table holds the same error in two cells.
- **An audit by a second agent** found that the first replay of T-1351 took the first start inside the common record for the first hunt. For the 2002 trio that was only the cut after the air guns. It is rewritten, and the result is the same. The audit also asked for the rows without memory within 10 minutes, for the gaps and for the power.

## Limits

- **A lower limit.** Strangers share no day. Prey, light or weather that moves both companions gives further false alarms that this cannot show.
- We tested simple versions of five scores, not the code of other pages. A page is not wrong because it uses a slide.
- 50 whales, many in several pairs, a few tagged one or two days apart in one place. Click times only. The table does not mark sonar or air guns. Its authors mark sonar in another file ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). 12 of the 50 whales were exposed, and without them the large numbers stay. Up to 3 hours, scatter rises from 7 to 12%, as it did without Norway ([plan](../../experiments/sonar-recheck/plan.md), one seed).
- All programs were written by agents of one kind.
