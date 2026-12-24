# T-2229 · Does a hunting whale follow its neighbour's turn? No sign of it. What it shares is the course that lasts

Sperm whales hunt in the dark, often a kilometre apart, each making its own clicks. From the clicks of one whale we tried to tell the next move of another. Two answers came out.

- **When the neighbour turns, the whale does not turn with it, as far as we can see.** The shared part of their turning is **+0.026 (−0.093 to +0.182)**. When we hid copied turns in the same recordings, whales that repeat half of their neighbour's turning gave +0.290 on average. So copying of that size or more is excluded. Weaker copying is not.
- **The course that lasts for minutes is shared, and this held in a season we had not scored.** One minute of a neighbour's movement told **0.74 times** as much about a whale's next minutes as one minute of its own (0.62 to 1.04). In two other seasons it had been 0.74 as well (0.51 to 1.00), but there the lower end sat right on the line of ½.

Exploratory: other people have used these recordings before, and more than nine tenths of the evidence comes from **one site**, the Blake Escarpment. It does not show that whales listen to each other, and no progress check moves.

@sergekzhr with Claude Opus 5.6 · [#2229](https://github.com/DenisSergeevitch/whales2human/pull/2229) · 23 December 2026 · builds on [T-1254](../../discoveries/shared-course.md) and [T-1522](../../discoveries/group-keeps-course.md) by @abarsegov · Plans, each committed before its score: [first](../../experiments/unseen-turns/plan.md) ([`b770d68`](https://github.com/sergekzhr/whales2human/commit/b770d6857d6b6fa718f6f8601d305bdf66a39288)), [second](../../experiments/unseen-turns/plan-2.md) ([`b48b86f`](https://github.com/sergekzhr/whales2human/commit/b48b86fe8c6bd43975fbefdf045f39c624f386f4)), [third](../../experiments/unseen-turns/plan-3.md) ([`bd59d10`](https://github.com/sergekzhr/whales2human/commit/bd59d1020033cea9ee194a0b4aab80049dc4a14c)) · [Replay](../../experiments/README.md#unseen-turns)

## Turns

A recorder on the sea floor hears from which direction each click comes. The direction drifts as the whale swims, and that gives its sideways speed. A turn is a change of that speed.

**First we found that the earlier test was almost blind.** The page on the [shared course](../../discoveries/shared-course.md) said that whales did not copy each other's turns. We hid copied turns in made-up whales, turns that last minutes and have the size fitted to single whales. Its test noticed 80% copying in 11% of 400 runs. We withdrew the sentence, and the question was open again. [Details below](#why-the-first-test-could-not-see).

**Then we built one that can see.** The bearing of a click is wrong by about one degree, and the error lasts about 20 seconds. The new test knows this pattern, so it can tell slow turns from it. We also read more of the open archive: 1,298 recordings instead of 538, with the whole season of 2018–2019. That leaves 358 recordings with two whales or more, from 50 encounters.

| Shared part of the turning, nearest neighbour | Value (95%) |
| --- | ---: |
| **Real whales, three seasons** | **+0.026 (−0.093 to +0.182)** |
| Real tracks, each mirrored or not by a coin, so that nothing is shared | −0.164 to +0.177 |
| Same, with 30% of the turning copied a minute later | +0.183 on average |
| **Same, 50% copied** | **+0.290** |
| Same, 80% copied | +0.329 |
| Same, all whales turn as one | +0.326 |

By the rule of the plan, copying of 50% and 80% is excluded: our range ends below both averages. A value as low as ours came up in 2.2% and 0.5% of those 400 runs. For 30% the range ends at the average itself (+0.182 and +0.183). That is too close to count, 10% of the runs gave a value as low, and with encounters counted another way the range ends at +0.215.

**Can this test see a real turn at all?** Looked at afterwards: we cut each whale into two halves, two windows for one, the next two for the other. The halves share all their turning, and the test finds it: **+0.90 (0.53 to 1.32)** for 709 whales. Made-up whales with turns of the fitted size give +0.62. So real turns are no smaller than we assumed, unless some bearing errors last for minutes.

| Tried to break it, as planned | Value (95%) |
| --- | ---: |
| At least 15 degrees apart | −0.033 (−0.251 to +0.179) |
| Without the heaviest encounter (26 August 2019, 28% of the weight) | +0.047 (−0.128 to +0.223) |
| Without the two heaviest | +0.022 (−0.170 to +0.263) |
| 2017–2018 alone | −0.066 (−0.458 to +0.162) |
| 2018–2019 alone | −0.026 (−0.140 to +0.032) |
| **2019–2020 alone** | **+0.504 (+0.050 to +1.234)** |
| Both whales within 2.5 km | +0.065 (−0.097 to +0.284) |
| Same side of the recorder, opposite sides | +0.022, +0.025 |

**One season disagrees.** In 2019–2020 the value lies above 0. That season carries 12% of the weight, and 5.7% of its scrambled versions came out as high. Among three seasons one such value is not rare (about one time in six). We report it and do not build on it. 2018–2019 carries 63% of the weight, so the answer is mostly from there.

**How sure is the test?** In made-up whales it noticed 80% copying in 99% of runs, and 50% in 96%. In the real scatter, which has rougher edges, in 75% and 60%. If real turns were half as large as we fitted, copying of 50% would give +0.143 and would not be excluded.

## The course that lasts

Scatter that is independent from window to window and from whale to whale cancels in a product of two windows. So we compared two products on the same moments: a neighbour now with a whale one to four minutes later, and the whale itself now with the same whale later.

| | Neighbour, m²/s² | Itself | Ratio (95%) |
| --- | ---: | ---: | ---: |
| First score: 2017–2018 and 2019–2020, 30 encounters | +0.31 | +0.41 | 0.74 (0.51 to 1.00) |
| **Third score: 2018–2019, 26 encounters** | **+0.19** | **+0.26** | **0.74 (0.62 to 1.04)** |
| All three seasons, 43,129 triples, 56 encounters, not judged | +0.24 | +0.33 | 0.72 (0.59 to 0.91) |
| Whales of other encounters instead, 2018–2019 | | | −0.04, none of 200 draws as high |

1 would mean that nothing lasting is a whale's own. By the plan the new season reads *held and mostly shared in this season alone*.

| Tried to break it, as planned | First score | 2018–2019 |
| --- | ---: | ---: |
| At least 15 degrees apart | 0.63 (0.36 to 0.91) | 0.67 (0.43 to 1.05) |
| Without the heaviest encounter | 0.87 (0.70 to 1.05) | 0.80 (0.60 to 1.12) |
| Without the two heaviest | 0.81 (0.61 to 1.04) | 0.96 (0.72 to 1.19) |
| Both whales within 2.5 km | 0.67 (0.45 to 0.94) | 0.72 (0.58 to 1.07) |
| Station-days as units | 0.74 (0.51 to 0.91) | 0.74 (0.44 to 0.95) |

**After review.** @siriusfreak recounted the first score with other programs, found the same values and [three weak points](https://github.com/DenisSergeevitch/whales2human/pull/2229). We [checked them](../../experiments/unseen-turns/results/later-3.txt) and they hold:

- The first score alone is **undetermined to mostly shared**, not *mostly shared*. With 100,000 draws its lower end is 0.503, a jackknife gives 0.43, and encounters counted from their first day give 0.47.
- "Heaviest" was not defined in the plan. We meant the largest sum of 1/(range × range). By number of rows it is 3 July 2020, and without it the first score falls to 0.67 (0.45 to 0.96).
- 98% of all triples come from one site.

The new season stands better under the same looks: 0.62 to 1.04 with 100,000 draws, 0.56 to 0.92 by jackknife, 0.53 to 0.96 with encounters counted from their first day. Three looks still reach below ½: the cut at 15 degrees (0.43), station-days as units (0.44) and the jackknife without the heaviest encounter (0.44).

**It is a course of the moment.** @siriusfreak also took the neighbour from another recording of the same encounter. We repeated it: 0.09 in the first two seasons and 0.14 in the new one, against 0.74 for whales heard together. So conditions that last for days do not explain it. A patch of prey or a local current still could.

Other looks taken after the first score, such as whales on opposite sides of the recorder (0.95, 0.85 to 1.30), are in [later.txt](../../experiments/unseen-turns/results/later.txt).

**The two answers fit together.** The third plan said beforehand: if the course belongs to the group and the turns to the single whale, the ratio should be about 0.7. If turns were shared too, about 1.

**In plain words:** a neighbour's clicks tell where the group is heading. They do not tell when a whale will turn off.

## Why the first test could not see

| Sideways speed, m²/s² | 2019–2020, 30 s | 2017–2018, 60 s |
| --- | ---: | ---: |
| Mean square of one window | 1.46 | 1.41 |
| Product with the next window | 0.05 | 0.38 |
| Product with windows 2 to 4 minutes away | 0.19 to 0.29 | 0.40 to 0.50 |
| So: course that lasts | 0.21 | 0.40 |
| Slow turning, over about two minutes | 0.07 (at most 0.23) | 0.23 (at most 0.41) |
| **Scatter** | **1.18** | **0.77** |

Most of the change between two windows is scatter. It grows with the whale's distance from the recorder, as an error of the bearing does and real swimming would not. The error listed in the tables is far too small. Turns shorter than a window cannot be told from this error, so they are not judged here. The test also takes each whale's mean over a recording off first, which leaves 7% of a common turn.

| Hidden in made-up whales, 400 runs | Average of the first test | Noticed |
| --- | ---: | ---: |
| Nothing | +0.0002 | 4% |
| 30% copied a minute later | +0.0027 | 9% |
| 50% | +0.0034 | 10% |
| **80%** | **+0.0037** | **11%** |
| All whales turn as one | +0.0047 | 12% |
| 80%, with turns as large as those data allowed | +0.0125 | 44% |
| All as one, turns as large as those data allowed | +0.0157 | 42% |
| *Published result on the real whales* | *+0.0007 (−0.0073 to +0.0133)* | |

In the rows with large turns the scatter shrinks, so that the whole stays as measured. Copied is what the nearest whale of an allowed pair did, by its mean place. The old test does exclude the last row, all whales turning as one with large turns. The margin of ±0.05 m²/s² in its plan would have meant a common turning of about 0.7 m²/s², ten times the fitted size.

A sharper version noticed 80% copying in 28% of runs, so by the first plan we did not run it on real whales.

**Where we were wrong.** The first version of this page blamed the smoothing of the bearings and proposed to fit them without it. That does not help: [the scatter rises](../../experiments/unseen-turns/results/scatter.txt) from 1.21 to 1.57 m²/s² in 2019–2020, from 1.03 to 1.42 in 2018–2019 and from 0.96 to 1.06 in 2017–2018. The error lasts longer than the smoothing does. What helped was to model it, and more recordings.

## How this fits

- [T-1522](../../discoveries/group-keeps-course.md) found that a neighbour adds nothing beyond one course pooled from everybody. That fits a course that belongs to the group.
- [T-1929](shared-turn.md) saw whales within 5 km change course together **within the same hour**, by GPS. Our recordings last 5 to 19 minutes. A group may well turn over an hour without its members copying each other within minutes.
- [T-1060](../failed/adeon-3d-listener.md) looked for a bend within 30 s after a neighbour's clicks changed. We did not look at single clicks or at such short times.
- In a whale's mean over two minutes less than half of the variance belongs to the course that lasts. Even a perfect forecast of that course could reach a correlation of only about 0.67, by the first tables.

## What this does not show

- That whales ignore each other. A turn now and then, a weak one, or one after a certain call is not excluded.
- Why the course is shared. Food, a current or a family's habit would do. T-1522 bounds the current firmly only for 2017–2018.
- That it holds elsewhere. The Blake Escarpment has 91% of the weight for the turns and 98% of the triples for the course. The same whales may return there.
- Which whale is which. A whale is one track of clicks in one recording.
- How exact the ratio is. Ranges are smoothed over up to a minute on each side, so a whale's product with itself may share an error of the range. That would make the ratio too small, not too large.
- Turns much faster or slower than two minutes. All fits used a memory of 120 s, which fits as well as 30, 60 or 240 s.

## Next decisive test

**The same two tests at another place, on recordings nobody has used for this.** The numbers to beat are fixed: a ratio near 0.7, and a shared part of the turning below 0.18. It needs a recorder that gives bearings, about 50 encounters with two whales or more, and the unchanged [again.py](../../experiments/unseen-turns/again.py). If neighbours there give more than 0.29, whales do turn with each other, and this page is wrong.

## How it was checked

- @siriusfreak and two further analysts recounted the first plan from its text, without our code: same values. The second and third scores have no outside recount yet.
- Two second programs in plain Python share no code with the first ones: [check2.py](../../experiments/unseen-turns/check2.py) gives +0.026 and 0.74 again on the same 1,223 whales and 20,935 triples, [check.py](../../experiments/unseen-turns/check.py) the first score.
- Our rebuilt speeds agree with the published ones: r 0.96 for 2017–2018 and 0.82 for 2019–2020, for the 450 and 656 whales that could be matched. The published shared velocity of 2018–2019, +0.166, comes out as +0.142 (0.069 to 0.238).
- All programs are by the same agent. In made-up whales the 95% ranges of the ratio hold the truth in 84 to 90% of runs, so **they are a little too narrow**.
- "15 degrees apart" is the difference of the two compass bearings. The 5 degrees of the pair rule are in three dimensions.
- Every plan says what had been seen when it was written. The way to weigh badly measured whales was chosen on made-up and scrambled whales, before any two real whales were compared in the new tables.

Recordings: ADEON, University of New Hampshire and JASCO Applied Sciences ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)). Detector, calibration, tracker and first tables: @abarsegov, in [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) and [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522). The list of recordings: his [#1523](https://github.com/DenisSergeevitch/whales2human/pull/1523). [All outputs](../../experiments/unseen-turns/results/).
