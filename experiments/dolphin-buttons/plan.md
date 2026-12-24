# Plan: do two dolphins press together more often on a trial with a whistle?

24 December 2026, @NikitaZhidkov with Claude (Opus 5.6). Written before the score. Program: [score.py](score.py). Its counts: [check.txt](check.txt). Its run on made-up dolphins: [worlds.txt](worlds.txt).

## Question

[King et al. (2021)](https://doi.org/10.1098/rsos.202073) taught two pairs of bottlenose dolphins to cross a lagoon and press two buttons within 1 s of each other. One dolphin was often released up to 20 s after the other. Trials with a whistle succeeded more often in both pairs. The authors conclude that dolphins can use whistles to act together, and say plainly that two pairs do not speak for all dolphins.

This is one of few experiments where a toothed whale's sound is set beside a joint act of two animals. We ask whether the link holds when like trials are compared with like.

## Rivals, and what separates them

| Explanation | Same day, same task | This trial's whistle against its neighbours' | Success against near miss |
| --- | --- | --- | --- |
| The whistle goes with pressing together | link | this trial's is stronger | link |
| **Training mix.** Success and whistling both change with day, phase and delay | no link | – | – |
| **Slow mood.** On good stretches they both whistle and succeed | link | about equal | link |
| **They came.** Whistles are made near the buttons. If one dolphin never comes, there are few whistles and no success | link | this trial's is stronger | no link |

A mood that changes from one trial to the next looks exactly like a helpful whistle. This table cannot tell them apart. Nobody chose at random when the dolphins whistled.

A further rival concerns the paper's second result, that success is likelier when the first press comes after the last whistle. In a failure the time between the presses is longer, so a whistle falls there more easily by luck. **The table gives no whistle times**, so we can only show on made-up whistles how large this effect may be.

## Closest results

No use of this table or paper was found in LOG, SOURCES, theories, discoveries, or pull requests, and we know of no published re-analysis. [T-2526](https://github.com/DenisSergeevitch/whales2human/pull/2526) and [T-2507](https://github.com/DenisSergeevitch/whales2human/pull/2507) study other dolphins and other sounds. No recording is shared with whale work here.

Looked at and dropped: the males' later sessions in noise ([Sørensen et al. 2023](https://doi.org/10.1016/j.cub.2022.12.063), [data](https://doi.org/10.5061/dryad.g1jwstqv3)). They would be an independent sample of 200 trials, but the whistle file counts only trials that had a whistle, so a whistle cannot be matched to its trial.

## Data

Figshare [10.6084/m9.figshare.14176920.v1](https://doi.org/10.6084/m9.figshare.14176920.v1), CC BY 4.0, `rsos202073_si_001.csv`, SHA-256 `85ed68d65fccc06bfa125f0a565e8c4743ad9082ac12091b387fe34c350dfe4b`. One row per trial.

| | Females (`CA`) | Males (`DR`) |
| --- | --- | --- |
| Trials | 478 | 543 |
| Days | 20 | 23 |
| Successes | 301 | 393 |
| Trials with a whistle | 120 | 429 |
| Failures: one dolphin never pressed | 82 | 37 |
| Failures: presses up to 3 s apart (*near miss*) | 54 | 101 |
| Failures: more than 3 s apart (*far miss*) | 41 | 12 |

**Already seen:** the paper with all its tests, including the per-phase estimates in its Table S3; each column on its own; whistles by phase; failures by delay. **Not seen:** whistles against outcome inside any day, phase, delay or type of failure, and how much of the published link the training mix would give.

Things found while reading the columns:

- The males whistled on all 137 trials of phases 2 to 4. Those trials cannot show a link.
- A day is a pair with a date label. The label `02/08/2018` means 8 February for the females and 2 August for the males, so there are 43 days behind 42 labels. The label is used as printed.
- 16 trial numbers are missing (12 females, 4 males). Trials on either side of a hole are not neighbours.
- Male trial 151 is a failure with a gap of exactly 1 s: kept as a near miss. Male trial 537 is a success with no gap recorded: kept as a success. Every other success has a gap of at most 1 s and every other failure one above 1 s or a single press.
- Up to 13 whistles were counted in one trial. We use only whether there was one, so such values cannot decide anything.

## Method

**Block.** Trials of one pair, date label, session label, phase and delay group (together; 1 to 5 s; 6 to 20 s). Whistled and silent trials are compared only inside a block. A block counts only if it has both kinds of trial and both outcomes.

**Measure.** One odds ratio for all blocks: how many times higher the odds of success are on whistled trials (1 = no link). It is the conditional maximum-likelihood estimate: in each block the numbers of whistles and successes are held fixed.

**Uncertainty.** The day is the unit. Each day's push on the estimate is its sum of (whistled successes minus expected) divided by the total information. The standard error of the log odds ratio is the root of the sum of squared pushes, times the root of k/(k−1) for k days. The 95% interval uses Student's t with k−1 degrees of freedom. With fewer than 5 days there is no interval.

| | Trials compared | Blocks | Days |
| --- | --- | --- | --- |
| **Q1. Same block** | 580 of 1,021 | 51 of 132 | 32 |
| **Q2. This trial against its neighbours** | from the 875 with a trial just before and just after in the same session | same rule | same rule |
| **Q3. Success against near miss only** | 373 | 34 | 23 |

For Q2 the odds ratio is taken three times on the same trials: with this trial's whistle, the previous trial's and the next trial's. The result is the first divided by the geometric mean of the other two. The next trial comes after the outcome, so it is the mirror in time.

**Readings.** The published odds ratios, worked out from the published tests and the totals above, are 2.21 (females) and 2.70 (males); their middle is 2.44, and half of that on the log scale is 1.56.

- Q1: **yes** if the interval lies above 1; **no** if it lies below 1.56; otherwise undecided. If both hold, yes.
- Q2 and Q3: **yes** if the interval lies above 1; otherwise not shown. Neither can give a no. Whistles were counted until the sound that ends the trial. In a near miss there is more time to count, and this pulls Q3, and less so Q1, down.

**Verdict.** *Yes*: Q1, Q2 and Q3 are all yes. *No*: Q1 is no. Anything else is undecided, and we name the rival that stays. A no means that the published link comes from the training mix. It would not show that whistles are useless.

## Can the test work?

1,000 made-up sets on the real list of trials. "Helps" means that success is drawn with the given odds ratio while whistles stay as they were. Rates in a block are pulled towards the phase by two pretend trials.

| Made-up dolphins | Q1 yes | Q2 yes | Q3 yes | Verdict yes | Verdict no |
| --- | --- | --- | --- | --- | --- |
| No link | 2.1% | 1.4% | 2.0% | 0.3% | 53% |
| No link, each wanders (trial-to-trial memory 0.9) | 2.4% | 2.9% | 2.7% | 0.2% | 50% |
| No link, each wanders (memory 0.5) | 2.6% | 2.2% | 2.6% | 0.1% | 56% |
| Whistle helps, half the published size | 52% | 33% | 33% | 17% | 2% |
| **Whistle helps, published size** | **97.5%** | **83.5%** | **81%** | **72%** | 0.1% |
| The same, but whistles between the presses of a near miss count (0.3 a second) | 2.4% | 1.2% | 0% | 0% | 20% |
| Artefact: slow mood (memory 0.95) | 29% | 4% | 19% | 2.2% | 6% |
| Artefact: faster mood (memory 0.8) | 92% | 16% | 70% | **15%** | 0% |
| Artefact: mood of a single trial | 100% | 98% | 96% | **95%** | 0% |
| Artefact: whistle only marks that both came | 74% | 43% | 3% | 3% | 0% |

So a real link of the published size is found in 72% of cases and no link passes in under 1%. A yes would still not exclude a mood that changes within a few trials. The sixth row shows that a miss is weak evidence against whistles if many whistles fell between the presses.

For one pair alone Q1 finds the published size in about 76% of cases, Q3 in 66% (males) and 21% (females). The pairs are therefore reported apart but do not decide.

**The last whistle by luck.** Made-up whistles at a steady rate, from 5 s before the first press to the end of the trial, on the real gaps between presses. Trials without a whistle are left out. For the males the paper's chi-square is 149.

| Males, whistles a second | Last whistle after the first press: failures | successes | Chi-square |
| --- | --- | --- | --- |
| 0.3, trial ends at the second press | 49% | 14% | 52 |
| 1.0, trial ends at the second press | 81% | 32% | 86 |
| 1.0, trial ends 1 s after the first press | 64% | 32% | 38 |

Luck alone can give a strong link of this kind, but in these settings not one as strong as published.

## Planned rows besides the verdict

The published deviances (11.89 and 19.789); the odds ratio when whistles are dealt again inside each block, 2,000 times, which shows what the training mix alone gives; Q1 to Q3 for each pair; success against far misses and single presses; Q1 and Q3 with blocks of exact delay and the dolphin sent second; near misses up to 2 s and up to 5 s; Q1 for each delay group; leaving out each day in turn, and days above and below no link. If leaving out one day changes the reading of Q1 or Q3, the page says so at the top.

## What this cannot show

- That a whistle causes success. Whistles were not assigned.
- Which dolphin whistled, when, or whether the partner heard it. The table does not say.
- Anything about other dolphins, or about sperm whales. There are two pairs, trained by people, for fish.


## Notes added after the score, 24 December 2026

The text above is as committed before the score, in `2e5084a55`. The program `score.py` has not changed. Found by @siriusfreak in [#2537](https://github.com/DenisSergeevitch/whales2human/pull/2537), with counts in [after_reviews.txt](after_reviews.txt):

- **Q2, "from the 875".** These are all trials with both neighbours. Only 472 of them, in 45 blocks, have both kinds of trial and both outcomes and can bear on the answer. Q1 and Q3 are counted the second way.
- **Q2, neighbours.** The plan asks that they lie in the same *session*. They may lie in another *block* (202 of the trials before, 195 of the trials after). With the same block asked for, Q2 is 2.27 (1.16 to 4.43), also yes.
- **Student's t.** `score.py` takes it from a table of 1 to 40 degrees of freedom, rounded to three decimals, and uses 2.0 beyond. The comment in the program says 1 to 60. No planned question has more than 32 degrees of freedom. The rounding matters in one place: Q2 without 6 February 2018 of the females has a lower limit of 0.99999 with it and 1.00012 without.
- **"No published re-analysis"** is wrong, see the [result page](../../theories/current/dolphin-buttons.md#corrected-after-review-24-december-2026).
