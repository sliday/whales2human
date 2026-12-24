# T-2357 · On the tags of 2014 to 2016 whales start codas too close together to be only answering. Elsewhere this is not confirmed

**A tagged whale and another whale start codas within 0.15 s of each other 2.4 times as often as chance. Planted whales that only answer the codas they hear do so 1.06 times as often (0.81 to 1.33).** None of 1,000 planted worlds reached the real ratio. Answering alone is rejected, also without the largest date.

**It did not repeat elsewhere.** A second plan looked for the same excess in three other collections. May 2018 and the remote recordings of 2022–23 are undecided, the birth of 2023 fails the rule ([below](#other-years)). So this may belong to these dates, or to how these tables were made.

**On those tags at least part of the link is something else:** a shared moment, another cue than the coda, or anticipation. We cannot say which. Whales may answer each other as well.

**Our second prediction missed.** We expected that answers in both directions would make [T-865](../current/lead-placebo.md)'s placebo fail clearly. They move it, but less than our limit.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2357](https://github.com/DenisSergeevitch/whales2human/pull/2357) · 23 December 2026 · [plan, public before the score](../../experiments/answer-or-together/plan.md) · [output](../../experiments/answer-or-together/output.txt) · [replay](../../experiments/README.md#whales-that-only-answer) · **exploratory, every date was used before**

A **coda** is a short pattern of clicks. The **wearer** is the whale that carries the tag. A **planted world** is a made-up recording in which we know what links the whales.

## Why

When another whale starts a coda, the wearer is about 2.5 times as likely to start one within a second ([T-737](../current/wearer-join.md)). Is that an answer? T-865 compared codas the wearer had just heard with codas that began just *after* its own start, which it cannot have heard. Both went with its start, so much of the link seemed to need no hearing. But the *other* whale can have heard the *wearer*. [T-902](arrival-order.md) named this rival and left it open.

An answer takes time. Starts closer together than the shortest reaction time cannot be answers.

**[T-1099](last-round.md) saw the fast starts first:** 62 within 0.15 s against 40.8 expected, on the same recordings. We missed that page when planning and [say so in the plan](../../experiments/answer-or-together/plan.md#notes-added-after-scoring). It left three things open, and they are what is new here:

- what answering whales would do by themselves. After an answer their own rhythms can bring them close again a cycle later, and two whales can answer a third;
- whether the result holds without 2 March 2015, where its own interval began at 1.00;
- whether missed first clicks could make real answers look too fast.

## Result

One tag for each of 14 dates, 2014 to 2016, 65 stretches of calling, 2,559 codas. Expected counts come from sliding the other whales by 2 to 10 s.

| Other whale's start, seen from the wearer's | Observed | Expected | Ratio |
| --- | ---: | ---: | ---: |
| 0.15 to 1 s before | 181 | 135.4 | 1.34 |
| **Within 0.15 s** | **116** | **48.4** | **2.40** |
| 0.15 to 1 s after | 192 | 138.3 | 1.39 |

The planted whales keep their own gaps and coda lengths. They answer a heard coda after 0.15 s or more, just often enough to match the first and last row.

| Planted world | Ratio within 0.15 s, 95% of worlds | Share as high as observed |
| --- | ---: | ---: |
| **Only answers** | 1.06 (0.81 to 1.33) | **.001** |
| Only answers, without 2 March 2015 (observed 2.76) | 1.08 (0.71 to 1.49) | .001 |
| Only answers, 5% of first clicks missed | 1.12 (0.85 to 1.40) | .001 |
| Starts drawn together, no shortest time | 2.05 (1.69 to 2.39) | not a test |

.001 is the smallest value 1,000 worlds can give. All 500 "together" worlds lie above the range of the answering ones, so the test could tell them apart. **The real ratio is high even for the "together" worlds:** it lies at the upper end of their range, so our simple picture of starting together is not a full account either.

**By date** the ratio is above 1 on 13 of 14 dates. The exception is 24 April 2014, 0 against 0.9 expected.

## Trying to break it

**Planned:**

- **Another shortest time.** 0.05 s: 1.86 against 1.19, p .008. 0.10 s: p .001. 0.20 s: p .001. Even whales that react within 0.05 s would not do this.
- **10% of first clicks missed, or answers spread evenly over the second:** p .001 each.
- **One coda split between two whales?** 98 of the 116 pairs are also in the older S01 annotation, and there, too, all 98 are two voices. The two tables share an origin, so this is weak. On one tag [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) found two directions for all 13 pairs within 0.2 s that it could measure (not recomputed).

**Chosen after the score:**

- **Many more missed first clicks.** With 80% missed, answering whales reach 1.55 (1.22 to 1.85).
- **Both answer a third whale?** Only 7 of 116 pairs follow the start of a third voice within 1.5 s, and 6 the end of one.
- **Answers timed from the *end* of a coda** come closest: 1.66 (1.39 to 1.94) when half of all codas are answered. Still short of 2.40. If only wearer starts with no other whale's coda ending in the 3 s before are counted, the real ratio is 2.89.
- **Redrawing the dates:** 2.06 to 3.40. Leaving out any one date: 2.29 to 2.76.

**How much cannot be an answer?** 41% of all extra starts within a second lie within 0.15 s (31 to 58%, redrawing the dates; after the score). The rest may be answers or not.

## Other years

One whale cannot start two codas 0.15 s apart, so such pairs are two whales even where nobody knows who called. We compared how densely pairs lie within 0.15 s and from 0.15 to 0.5 s ([second plan](../../experiments/answer-or-together/elsewhere-plan.md), pushed in `477386673` before any of these counts, [output](../../experiments/answer-or-together/elsewhere.txt)). 1 means that starts ignore each other.

| Collection | Pairs within 0.15 s / 0.15 to 0.5 s | Density ratio (95%) | By the rule |
| --- | ---: | ---: | --- |
| Tags 2014 to 2016, used to set up the measure | 142 / 251 | 1.32 (1.04 to 2.02) | |
| Tags of May 2018 | 20 / 63 | 0.74 (0.34 to 1.07) | undecided |
| Remote recordings 2022–23 | 44 / 100 | 1.03 (0.62 to 1.42) | undecided |
| Birth of July 2023, marked by a program | 289 / 773 | 0.87 (0.74 to 0.99) | does not repeat |
| *Planted, only answers* | | *0.60 (0.49 to 0.76)* | |
| *Planted, no link* | | *1.04 (0.81 to 1.29)* | |

**No collection shows the excess.** None clearly looks like answering alone either: every range reaches above 0.74.

**The limits come from a slightly different selection.** The planted ranges were made inside the screened stretches of calling, while the counts use whole recordings (found in the same review). They were fixed before the other collections were counted, so we leave them. On the same stretches 2014 to 2016 gives 1.26 (1.02 to 1.91) instead of 1.32, still above 0.76 ([output](../../experiments/answer-or-together/elsewhere-same-selection.txt)). For the other collections this is not known.

After the score: May and the remote recordings together give 0.91 (0.63 to 1.18). 2014 to 2016 lies above them by a factor of 1.44 (1.00 to 2.46), so a real difference is likely but not certain.

**Why they may differ.** Other whales and situations. Or the closest pairs are missed more often: a program separated the voices at the birth, and on a remote recorder two whales are about equally loud. Or the tables of 2014 to 2016 split some codas between two whales. We cannot tell these apart without the sound.

## What it says about the placebo

We ran T-865's own model on the planted worlds.

| How much likelier the wearer starts beside a coda | Already heard | Not yet heard | Heard / not yet heard |
| --- | ---: | ---: | ---: |
| The real codas used here | 2.05 | 1.43 | 1.44 |
| Only answers | 1.42 (1.22 to 1.67) | **1.33 (1.12 to 1.57)** | 1.07 (0.85 to 1.37) |
| Starts drawn together | 1.67 (1.37 to 1.93) | 1.46 (1.20 to 1.69) | 1.14 (0.91 to 1.38) |

**By our rule the placebo is not shown to fail:** we asked for 1.5 and got 1.33. Read after the score, two things matter. The not-yet-heard coda rises above 1 although only answers link these whales. And the ratio looks nearly the same in both worlds, so **a ratio near 1 cannot tell answers in both directions from starting together.** The starts within 0.15 s can.

T-865's reading that part of the link needs no hearing is therefore supported here, by another route.

## Limits

- **Not shown on any independent set,** see [other years](#other-years). All four collections were used before for other questions, and all are from Dominica.
- **"Something else" is not named.** Sonar clicks, touch, sight and unlisted codas are not in the tables. Annotators may also mark close pairs more readily than others.
- **No reaction time of a sperm whale is known.** 0.15 s leans on three trained dolphins ([S81D](../../SOURCES.md#s81d-dolphin-response-time)).
- **The planted whales are simple.** They have no memory of the last round and call evenly. A world with answers and shared busy moments is not "only answers" and was not scored.
- **2 March 2015** supplies 51 of the 116 pairs.
- This is timing. It shows no meaning and no cause, and no progress check moves.

## Checks

- **A second program**, written by a separate agent of the same model from the plan alone, without our code or output ([check](../../experiments/answer-or-together/check.txt)). It finds the same tags, stretches and counts (116, 181 and 192). It works out chance by moving the codas step by step and gets 48.3 for the middle row and a ratio of 2.40. Our first program gave 48.9 and 2.37, and we explained the gap the wrong way round. The error was ours, see below. Its own planted whales give 1.05 (0.80 to 1.34), none of 1,000 as high. Without 2 March 2015: 2.76 against 1.06 (0.71 to 1.48), none as high. It did not repeat the placebo part, the missed first clicks or the other shortest times, so those rest on one program.
- **Corrected after review, 23 December 2026.** @siriusfreak [recomputed everything](https://github.com/DenisSergeevitch/whales2human/pull/2357#issuecomment-8008372719) and found that our program did not hold the shifted codas inside a stretch. That counted up to a second too much at each end and made the ratio slightly too *low*. All numbers for 2014 to 2016 here are from the corrected program. No verdict changed. The first outputs are kept: [score](../../experiments/answer-or-together/output-before-review.txt), [later checks](../../experiments/answer-or-together/posthoc-before-review.txt).
- **Order of work.** Plan and program were pushed in `1f1b7e1da` before the only planned run. The checks marked as chosen after the score came later.

- **Other years, second count.** Another program by the same agent, with its own readers and screen, gives 1.30, 0.75, 1.00 and 0.87 ([output](../../experiments/answer-or-together/elsewhere-check.txt)). Single counts differ by up to 14 pairs, because it tries more echo lags.

## Next test

Listen to the pairs within 0.15 s of 2014 to 2016, blind, beside pairs 0.15 to 0.5 s apart. Are there two whales in both? If yes, look for what differs from May 2018 and the remote recordings. If not, the excess is a matter of labels. Do not use the balance of *before* and *after* to decide whether whales answer.

Data: Assayag, Gero, Paradise and Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment); Sharma et al., [S01](../../SOURCES.md#s01-dominica-dialogues); Gubnitsky et al., [S04](../../SOURCES.md#s04-may-recordings) and [S62R](../../SOURCES.md#s62r-remote-codas); Aluma et al., [S05](../../SOURCES.md#s05-birth-encounter). Field recordings by the Dominica Sperm Whale Project. Model of the placebo: @YevgeniyMovsesov, [#865](https://github.com/DenisSergeevitch/whales2human/pull/865), after @Takexito, [#737](https://github.com/DenisSergeevitch/whales2human/pull/737).
