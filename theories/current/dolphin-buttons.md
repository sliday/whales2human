# T-2537 · Two dolphins press together more often when there is a whistle, also within one day and training phase

**A published link between a call and a joint act holds up when like is compared with like, for two pairs taken together.** [King et al. (2021)](https://doi.org/10.1098/rsos.202073) taught two pairs of bottlenose dolphins to press two buttons within 1 s of each other. Trials with a whistle succeeded more often. We compared trials of the same pair, day, session, training phase and group of release delay. The planned answer is an odds ratio of **3.14** (95% interval 1.87 to 5.29, 580 trials). In success rates, worked out after the score:

| Success, weighted so that like is compared with like | With a whistle | Without | Trials |
| --- | ---: | ---: | ---: |
| All trials that can be compared | **75%** | **54%** | 641 |
| Only trials where both dolphins pressed within 3 s | **82%** | **72%** | 478 |

Without weights the same trials give 73% against 56% and 81% against 74%.

**So much of the gap is that both dolphins came at all.** A smaller link is left when both came and the only question is whether they were close enough.

**The females' link rests on one training phase.** Phase 3, with most delays from 8 to 20 s, gives 8.27 (2.09 to 32.7) alone. Without it the females are undecided (1.52, 0.58 to 3.99). The two pairs together still say yes (2.37, 1.36 to 4.14).

**What the whistle does stays open.** Nobody chose at random when the dolphins whistled. A good mood, a moment of attention, or more time near the buttons could bring both the whistle and the success. A whistle could also be an *answer* to the partner's arrival: the table does not say whether it came before or after a press. If whistles do nothing and a hidden mood changes with every trial, our whole planned rule still says yes in **98%** of made-up sets. These are two pairs in one lagoon, not a rule for dolphins, and nothing here is about sperm whales.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2537](https://github.com/DenisSergeevitch/whales2human/pull/2537) · 24 December 2026 · second look at a published result on its authors' table · [plan, committed before the score](https://github.com/NikitaZhidkov/whales2human/blob/2e5084a557425188cf7a1b29639ac81f8936f03c/experiments/dolphin-buttons/plan.md) · [output](../../experiments/dolphin-buttons/score.txt) · [recount by a second agent](../../experiments/dolphin-buttons/check-review.txt) · [corrections](#corrected-after-review-24-december-2026) · [changed after two more reviews](#changed-after-two-more-reviews)

## Why it matters here

This project asks whether a sound of one whale bears on what another does next. In sperm whales [no such forecast has held yet](../../README.md). The button task is one of few cases in toothed whales where a joint act is timed to a hundredth of a second and the calls are counted. So it is worth knowing whether it stands.

## The task

Each dolphin swims about 11 m to its own button. One is often released up to 20 s after the other and must be waited for. If the presses are within 1 s, both get fish. The table has 1,021 trials: 478 of two females on 20 days, 543 of two males on 23 days.

## Result

Success and whistling both changed over the months of training, so a link could appear by itself. We compare whistled and silent trials only inside a **block**: the same pair, day, session, phase and delay group. An odds ratio of 1 means no link.

| Planned question | Rival it tests | Odds ratio | 95% interval | Reading |
| --- | --- | ---: | --- | --- |
| **1. Does the link hold inside a block?** | training mix | **3.14** | 1.87 to 5.29 | yes |
| **2. Is this trial's whistle a better sign than the whistles of the trials just before and after?** | good and bad stretches | **1.92** times | 1.09 to 3.38 | yes, reading withdrawn |
| **3. Does it separate a success from a near miss, where both dolphins pressed up to 3 s apart?** | one dolphin never came | **2.02** | 1.23 to 3.34 | yes |
| Planned beside them: success against the other failures (one press only, or more than 3 s apart) | – | 6.64 | 2.59 to 17.04 | strongest here |

By the rule fixed before the score the verdict is **yes**. The rule says yes in 72% of made-up sets with a link of the published size and in at most 0.3% of sets with no link at all. **That 0.3% does not cover moods.** Where a hidden mood drives both whistle and success and the whistle does nothing, the rule says yes in 14% to 98% of sets: the shorter the mood, the more often (see question 2).

**Every yes is for the two pairs together.** For question 3 the females alone are undecided, and the males alone lose their yes without any one of 4 days.

**Part of the published link is training mix.** It is 41% of the males' extra whistled successes and 19% of the females'. The rest is not.

| Success, weighted inside blocks | Trials | With a whistle | Without | Both pressed within 3 s: with | without |
| --- | ---: | ---: | ---: | ---: | ---: |
| Females | 401 | 79% | 60% | 92% | 86% |
| Males | 240 | 71% | 47% | 70% | 56% |
| Both | 641 | **75%** | **54%** | **82%** | **72%** |

**This table was not planned.** We chose it after the score. Each rate is a Mantel-Haenszel average: blocks with many trials of both kinds count more. The 641 trials are the 580 of question 1 and 61 in blocks where every trial ended the same way. An odds ratio cannot use such blocks. The last two columns rest on 478 trials. The [plain rates](../../experiments/dolphin-buttons/after_reviews.txt) on the same trials are 73.0% against 55.8% and 81.0% against 73.9%.

**The days agree.** 25 days lean towards the link and 6 against. For the two pairs together no single day decides questions 1 and 3.

## How firm is each answer

**Question 1 is firm for the two pairs together, less so for each pair alone.** The females need phase 3 for it. It holds for blocks of the exact delay and the same dolphin sent second (3.16). If the whistles of a whole session are shifted along its trials, which keeps bursts of whistling, a link this strong never came up in 5,000 tries (males alone: 2 in 5,000). But when only trials close in time are compared, the males' link becomes unclear. A slowly changing mood would do that. So would having only 109 trials.

| Question 1 | Females | Males | Both |
| --- | --- | --- | --- |
| Whole blocks, as planned | 3.60 (1.56 to 8.32) | 2.82 (1.37 to 5.83) | 3.14 (1.87 to 5.29) |
| Runs of 8 trials in a row | 3.13 (1.26 to 7.75) | 2.13 (1.12 to 4.07) | 2.57 (1.50 to 4.42) |
| Runs of 5 trials in a row | 2.94 (1.29 to 6.74) | **1.58 (0.72 to 3.44), undecided** | 2.19 (1.24 to 3.87) |

**Question 2 does not do its job.** The idea was that a mood lasts longer than one trial, so it would make the neighbours' whistles count about as much. After the score we made up moods strong enough to give the link of question 1. Question 2 then says yes too often, though the whistles do nothing:

| Share of the mood kept from one trial to the next | Question 2 says yes | Lead of this trial as large as the real one | Whole rule says yes |
| --- | ---: | ---: | ---: |
| 0.95 | 14% | 14% | 14% |
| 0.9 | 20% | 13% | 19% |
| 0.8 | 34% | 22% | 34% |
| 0.5 | 80% | 66% | 80% |
| **0, a new mood on every trial** | **99.0%** | **98.2%** | **97.8%** |

The last row is from [after.txt](../../experiments/dolphin-buttons/after.txt), the others from [revision.txt](../../experiments/dolphin-buttons/revision.txt). The plan had tried weaker moods and found 4% (at 0.95), 16% (at 0.8) and 98% (at 0). So a mood, above all a short one, stays possible. The answer also hangs on one day: without 6 February 2018 of the females its lower limit is 1.000, on the line between yes and undecided. For the males alone it is undecided anyway (1.29, 0.71 to 2.35). Of the 875 trials that have both neighbours, only 472 in 45 blocks can bear on the answer. In 202 cases the trial before, and in 195 the trial after, belongs to another block. With neighbours of the same block only, the figure is 2.27 (1.16 to 4.43).

What we see is this:

| Odds ratio for the whistle on | the trial before | this trial | the trial after |
| --- | ---: | ---: | ---: |
| Females | 0.90 | **3.28** | 1.35 |
| Males | 1.83 | **2.06** | 1.40 |

**One warning sign for the males.** Their whistle *two trials later* goes with success almost as strongly (2.64, 1.02 to 6.86) as the whistle of the trial itself (2.82). A later whistle cannot help an earlier press, so this looks like a shared mood. We tried eight distances for each pair, and one such result can be luck.

**Question 3 holds for the two pairs together.** For the males alone it holds narrowly (1.98, 1.07 to 3.66): leaving out any one of 4 of their 13 days makes it undecided. For the females alone it is undecided (2.12, 0.68 to 6.56). They have few near misses, and our plan expected this. In runs of five trials it is undecided for both together (1.52, 0.79 to 2.89).

**Question 3 does not rule out a mood either.** It looks only at trials where both dolphins came, and so takes away the rival "one never came". A mood or attention that both share is untouched. With question 2 withdrawn, nothing on this page separates the whistle from a mood.

## What still could explain it

**The whistle may be an answer, not a signal.** Whistles were counted from the hand signal to the sound that ends the trial. That leaves out whistles after the outcome. But a whistle between the two presses is counted, and so is one made because the partner is just arriving. The table has 14 columns, and the only times in it are the release delay and the gap between the presses. So it cannot say which came first, and this rival is untested.

**More time to whistle.** The table has no trial lengths. If one dolphin presses too soon, the trial may have had less time in which to whistle. With a steady whistling rate, a near miss would need about a third less whistling time than a success in the males, and 44% less in the females, to give the link of question 3. That is not absurd. Against it, whistles were counted until the sound that ends the trial, and in a near miss that comes later after the first press.

**The whistle may mark that both are ready, not when to press.** The paper reports that whistled trials have shorter gaps between the presses. That comparison mixes all days and phases. Inside blocks it holds for the males and is not shown for the females. Among successes alone it is shown for neither:

| Log of the gap, whistled minus silent | All days mixed, as published | Inside blocks (95% interval) |
| --- | ---: | --- |
| Females, all trials with two presses | −0.37 (t = −2.4) | −0.14 (−0.51 to 0.23) |
| Males, all trials with two presses | −0.44 (t = −3.7) | **−0.37 (−0.64 to −0.11)** |
| Females, successes only | +0.06 (t = 0.5) | +0.16 (−0.15 to 0.47) |
| Males, successes only | −0.15 (t = −1.2) | −0.16 (−0.47 to 0.15) |

So the whistle goes with fewer failures, and we see no clear sign that it makes a good press finer. The successes are already close, 0.35 s in the middle, so a small gain could be missed. One of nine cuts we tried points the other way: the females' whistled successes had *fewer* gaps of up to 0.5 s (0.50, 0.27 to 0.94). All this was chosen after the score.

**The last whistle.** The paper also reports that success was likelier when the first press came after the last whistle (chi-square 149 for the males). In a failure the gap is longer, so a whistle falls into it more easily by luck. Made-up whistles that ignore the presses give a chi-square of up to 86 on the real gaps. Luck can thus make part of this link, but in our settings not all. The table has no whistle times, so we **could not test** this result. [Meier (2023)](https://research-information.bris.ac.uk/files/381843040/Final_Copy_2023_31_07_Meier_M_R_MRes.pdf) measured the males' whistles again and found no evidence that the *length* of the time from the last whistle to the press goes with success (427 trials, p = 0.09). That is another question than before or after, so it does not refute the paper.

**The coders were not said to be blind.** The success and failure sounds are on the recordings on which the whistles were counted.

## What others had already done with these trials

- **King et al. (2021)**, the paper tested here. Their main numbers come out the same from their table: both deviances (11.89 and 19.789), the 405 male trials used for whistle timing, and the t values to about 0.1. They wrote that the result does not extend beyond the two pairs.
- **[Jaakkola et al. (2021)](https://escholarship.org/uc/item/5vx35048)**, the same team. They had already left out trials in which one dolphin never pressed, and the link stayed. We get their numbers exactly from this table: 396 trials of the females, chi-square 13.14, and 294 trials of the males in phases 0 to 5, 18.32. They also asked whether excitement about success could cause the whistles, and argued against it from the timing of the last whistle.
- **Meier (2023)**, a master's thesis at Bristol, on whistle types of the same males. It counts 547 trials from August 2018 to July 2019, the same span and numbering as the males here.

New here are the comparison inside one day, phase and delay, the split into near misses and other failures, and the tests on made-up moods. Our check finds the link again in the same trials and leaves the word "coordinate" as an interpretation.

## Limits

- Only 580 of the 1,021 trials count in question 1. In the others the block had no silent trial, no whistled one, or only one outcome. The males whistled on all 137 trials of phases 2 to 4.
- In phases 5 and 6 the dolphins started from three places, sometimes different ones, and the table does not say which. So trials of one block were not always the same task. Without these phases question 1 gives 2.87 (1.67 to 4.95) for both pairs, and 2.03 (0.99 to 4.14) for the males alone, which is undecided.
- The link is uneven over phases (females 8.27 in phase 3 and 0.90 in phase 5). Most phases have too few days for an interval.
- This is the authors' own data again, not new dolphins. The same males were later tested in noise ([Sørensen et al. 2023](https://doi.org/10.1016/j.cub.2022.12.063)), but the released file does not say on which trial a whistle fell.
- A second agent of the same model recounted everything with its own program. @siriusfreak recounted it from the table, @DenisSergeevitch from our counts, for their [reviews](#changed-after-two-more-reviews).

## What would settle it

**Who whistled**, and the start, whistle and press times of every trial. The authors located the caller of each whistle and timed the whistles, but the released table has neither. Without a caller and a listener the question of this project cannot even be asked here. With them the question is what a whistle at a given moment does to the partner's next seconds, compared with moments just as far into other trials. A list of whistles for each of the 200 later trials would give an independent check. Best of all would be a trial in which the partner cannot hear the whistle.

## Corrected after review, 24 December 2026

The score, the plan and the verdict are unchanged. The [first version of this page](https://github.com/NikitaZhidkov/whales2human/blob/385a59a3b72748bbd630719848c80f8abc0290d4/theories/current/dolphin-buttons.md) was wider than its evidence:

- It called question 1 firm without saying that the males alone are undecided in runs of five, and that question 2 is undecided for them.
- It showed 75% against 54% without the smaller gap when both dolphins pressed.
- It repeated the shorter gap between presses as standing. Inside blocks it is not shown for the females.
- It gave 25% less whistling time for the males. Our sum averaged over blocks first, which makes the figure too small. Made-up whistles on the real trials ([part C1](../../experiments/dolphin-buttons/check-review.txt)) give about a third.
- Its slowest moods were a little too weak (12% and 19% in place of 14% and 20%). The [new rows](../../experiments/dolphin-buttons/revision.txt) match the link of 3.14. The earlier ones stay in [after.txt](../../experiments/dolphin-buttons/after.txt).
- It missed Jaakkola et al. (2021) and Meier (2023). The plan says "we know of no published re-analysis". That is wrong, and the plan is left as it was.

## Changed after two more reviews

24 December 2026. The plan, the score and the verdict are unchanged. New numbers were worked out after the score and are in [after_reviews.txt](../../experiments/dolphin-buttons/after_reviews.txt).

| Before | Now | Raised by |
| --- | --- | --- |
| Useless whistles pass question 2 in 14% to 80% of sets | 14% to 99%. The worst case, a new mood on every trial, was in our output and not on the page. It stands beside the 0.3% now | @DenisSergeevitch |
| 75% against 54% without saying that it was not planned and rests on 641 trials, not 580 | Both said, here and in the log | @DenisSergeevitch |
| The rates were not called weighted | Weighted and plain rates side by side | @siriusfreak |
| The females' link was given as one number | It rests on phase 3. Without it they are undecided | @siriusfreak |
| "More time near the buttons" | The whistle as an answer to the partner is named as an untested rival, and the caller is asked for | @siriusfreak |
| Question 3 read as if it spoke against a mood | It does not | @siriusfreak |

Other checks of @siriusfreak that we repeated leave question 1 standing. Success on the trial before does not clearly go with a whistle now (1.50, 0.86 to 2.63).

**How blind the plan was.** The plan was committed 66 seconds before the score. By then the program was finished and had been run on this table for the counts and the made-up dolphins. That nobody had looked at whistles against outcome inside blocks rests on our word in the plan.

## Data and replay

Stephanie L. King, Emily Guarino, Katy Donegan, Christina McMullen and Kelly Jaakkola (2021), Figshare [10.6084/m9.figshare.14176920.v1](https://doi.org/10.6084/m9.figshare.14176920.v1), CC BY 4.0, [S2537K](../../SOURCES.md#s2537k-dolphin-button-trials). Not copied here. The commands are in the [replay guide](../../experiments/README.md#dolphin-buttons).
