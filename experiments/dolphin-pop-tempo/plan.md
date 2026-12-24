# Plan: do two male dolphins that pop together follow each other's tempo?

24 December 2026, @NikitaZhidkov with Claude (Opus 5.6). Written before the score. The program is [score.py](score.py), its run on made-up dolphins is [made-up.txt](made-up.txt).

## Question

Two or three allied male bottlenose dolphins herd a female together. They threaten her with *pops*, short low sounds in a row of about ten a second, called a *train*. [Moore et al. (2020)](https://doi.org/10.1098/rspb.2019.2944) found that when two males pop at once, the time from pop to pop in one male goes with that in the other: r = 0.91 over 96 pairs of intervals. They conclude that males "actively match" each other's tempo. Later papers build on it ([2024](https://doi.org/10.1098/rstb.2023.0194), [2026 review](https://doi.org/10.1186/s12915-026-02675-8)).

If true, this is what the project looks for: one animal's sound sets the timing of another's, in a toothed whale. So we ask whether the released numbers show it.

## The rival

In these trains the two males pop one after the other: A, B, A, B. **Two trains that go one for one must have about the same tempo, or one male would soon pop twice in a row.** So any two trains picked because they go one for one will agree in tempo, also when the males take no notice of each other. The published chance level pairs a male with a random train of a lone male that has the same number of pops. It does not ask that the two go one for one.

What separates the two:

| | Published r | Following inside a train |
| --- | --- | --- |
| Males take no notice, trains go one for one | high | near the level of such made-up pairs |
| Males follow each other | high | clearly above that level |

*Following* is the correlation after the mean of each train is taken away. It asks: when one male speeds up in a train, does the other?

A second rival is one fast dolphin counted as two. It would give perfect "following". Only the direction of the sound can exclude it.

A second look at the released R code raised two more points, which we check: the random intervals are laid out in another order than the real ones (by pop number, not by train), and the p for one pair of males (PB) is read from another pair's (KS) results.

## Closest results

[T-2381](https://github.com/DenisSergeevitch/whales2human/pull/2381) tested the click turns of dwarf sperm whales on their authors' data. That was about failed directions; this is about what "one for one" implies. We found no work on dolphin pops or on this paper in LOG, SOURCES, theories, discoveries or pull requests, and no published re-analysis. No whale recording is shared with other work here.

## Data

Moore, Connor, Allen, Krützen and King (2020), Dryad [10.5061/dryad.r2280gb9h](https://doi.org/10.5061/dryad.r2280gb9h), CC0, from the [Zenodo copy 4943486](https://zenodo.org/records/4943486). SHA-256 in [inputs.sha256](inputs.sha256).

| File | What we use |
| --- | --- |
| `Multi_male_pop_analysis.csv` | 21 trains of two males, told apart by direction: 96 pairs of intervals, from five pairs of males of five alliances (RR 10 trains, KS 4, PB 3, SB 3, AC 1) |
| `full_dataset_for_linear_regression.csv` | trains of one male (label `IPI`, column `Duration (s)`): 279 with two or more intervals, 2,413 intervals. Two trains with one interval are left out, as in the paper |
| `Moore_et_al_localised_pop_data_for_Proc_B.xlsx`, sheet 3 | directions of consecutive pops of two males |

The independent units are the 21 trains, and above them only five pairs of males.

**Not used:** the other 151 or so trains of two males. Their intervals are given without saying which male popped, so one fast dolphin could not be told from two. Also not tested: the paper's separate finding that three pairs start and stop trains together.

**Already seen:** the paper with all its r values and figures; the first rows of each table; the lengths and labels of all trains; our own recount of r (0.913; RR 0.91, KS 0.69, PB 0.76, SB 0.62, AC 0.05), which agrees with the paper. **Not seen:** following inside trains, any chance level, any comparison of directions.

The order of the labels A and B was seen too: the next pop is the other male's in about nine of ten steps, and 12 of the 17 longer trains go one for one throughout. So the rival's condition holds for most of the data, not for all of it. That is why we use a strict and a loose chance level.


## Method

An interval is taken as printed. For following we take logs and subtract each male's mean in that train. Following = the sum of products over all trains, divided by the root of the product of the two sums of squares.

**Chance level.** For each real train with *n* intervals we draw two trains from two different sources, take from each a random run of *n* intervals, and let the second male start at a random moment inside the first interval of the first. The pair is kept only if it passes the rule:

| Name | Trains drawn from | Rule |
| --- | --- | --- |
| **strict** | lone males | A, B, A, B to the end |
| **mates** | the 21 real trains, never both from the same one | the same. A length without 50 such pairs is left out, and the real value is then taken over the same trains |
| **loose** | lone males | only the same count in the same time: the last pops of the two are less than one interval apart |
| free (shown only) | lone males | none, as in the paper |

1,500 accepted pairs for each length, at most 3 million tries. 4,000 made-up tables of 21 trains for each level. *Mates* keeps the style males have when they pop together, which may differ from that of a lone male.

**One dolphin or two.** Localised trains with at least 7 pops. Mean step in direction from a pop to the next, divided by the mean step to the next but one. One animal with random error gives about 1 or less; two animals in turn give more. A train counts as "two" above the 95% point of 4,000 single animals with random error and the same number of pops. We use the order of the pops only, not the labels.

**The published test again.** For each pair of males, male 1 against random lone trains with the same number of intervals, 10,000 draws, once as in the released code and once with the drawn intervals in step with the real ones. Trains with two intervals drop out, as in the paper.

## Decision

- **FOLLOW**: following is above the 97.5% point of both *strict* and *mates*; it stays above the 95% point of *strict* when any one pair of males is left out; and at least 70% of the longer trains count as two dolphins.
- **NOT SHOWN**: following is at or below the 95% point of *loose*, the weakest rule.
- **UNDECIDED**: all else.

Separately we state whether the published r alone can show matching: **it cannot if at least 5% of *strict* tables reach it.** The re-run of the published test is reported for each pair and decides nothing.

## Made-up dolphins

The program was run only on made-up tables. Half of the lone trains played the animals, the other half gave the chance level. 1,000 tables of each kind ([made-up.txt](made-up.txt)):

| Kind | Published r, median | FOLLOW | NOT SHOWN |
| --- | ---: | ---: | ---: |
| Males that take no notice, one for one | **+0.85** | 0.0% | 86.2% |
| The same, same count only | +0.70 | 0.0% | 92.3% |
| The same, with a livelier style than when alone | +0.76 | 0.0% | 88.6% |
| Male 2 takes 30% of the changes of male 1 | +0.97 | 8.2% | 50.1% |
| 50% | +0.98 | 46.8% | 13.1% |
| 60% | +0.98 | 65.9% | 6.9% |
| **70%** | +0.99 | **82.9%** | 2.6% |
| 85% | +0.99 | 95.6% | 0.3% |
| **One fast male counted as two** | +0.98 | **90.0%** | 0.1% |

- Males that take no notice already give r near the published 0.91. So the rival can produce the number.
- The rule gives no false yes in 3,000 such tables. It is strict, and finds following of 0.7 and more. The paper reports 0.62 to 0.91 for four of the pairs. A weak link, 30%, would be missed.
- One dolphin counted as two passes the test of tempo. The check of directions is needed for that: one animal passes in 5% of trains, two animals 4.4 degrees apart (the mean step in the paper) in 91%.

## What it cannot show

- Following would not tell listening from a common cause, such as a female that turns away and excites both males.
- Time order cannot help: the measure is the same when time runs backwards. We print male 1 against the pops of male 2 one step before and after, without a decision.
- NOT SHOWN would not mean that males ignore each other. Going one for one may itself be an agreement between them, and we do not test how rare it is without one. We only print how often two lone trains do it by luck.
- Five pairs of males are too few to speak for the population, and dolphins are not sperm whales.

After the score nothing in this plan or in `score.py` changes. Later checks are labelled as such.


## Notes added after the score, 24 December 2026

The text above is as committed before the score, in `25c9e63f1`. The program `score.py` has not changed. Two rules were left open, found by the second agent and by @siriusfreak in [#2526](https://github.com/DenisSergeevitch/whales2human/pull/2526):

- **How a *strict* or *mates* pair ends.** The plan asks for A, B, A, B to the end. `score.py` also asks that the last pop of male 2 come less than the last interval of male 1 after his last pop. The plan does not name this.
- **"Less than one interval apart" in *loose*.** `score.py` takes the last interval of the male who ends first. The plan does not say which interval.

Both readings of each are in [after_reviews.txt](after_reviews.txt). The verdict is NOT SHOWN with all of them. The published r is a different matter: 0.91 is reached by 4% of *strict* tables as worded here, and by 10% with the extra line. So the statement "it cannot if at least 5% of *strict* tables reach it" is not made.
