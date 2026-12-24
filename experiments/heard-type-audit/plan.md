# Plan: does T-1443 stand on corrected input, and what copy rate does it exclude?

Owner @cheack, with Claude Code. Written before any score below. **Exploratory audit of our own result on spent dates.** It can pass no check of the progress bar.

## Suspected errors

[T-1443](../../theories/failed/wearer-heard-type.md) found that the type of the coda a tagged whale just heard does not improve the forecast of its own next type (155 cases, −0.0286 bits).

1. **Input.** Faults of the table became known later. Some recorders ran on after the tag had left the whale ([T-1632](../behaviour-labels/deployments.csv), [#1953](../tag-off/README.md)), and some codas are credited to two wearers. T-1443 screened the second fault for the outcome coda X only, not for the wearer's own last coda P.
2. **Wording.** The page says the test "rules out copying near or above 30%". That was read off a power figure. Power says how often a planted effect would be found. It is not a limit on the copy rate given what was seen.

**Closest result, shared encounters and what would separate the explanations.** The closest results are T-1443 itself and [#2637](https://github.com/DenisSergeevitch/whales2human/pull/2637) (does she repeat her own call less after an answer?). All use the same S19A dates. If faulty cases hid copying, the corrected cases show more matches of X with the heard type H than H shuffled among cases with the same tag and the same own last type P. If she only continues her own repertoire, they do not.

## Rules

- **Cases:** the frozen T-1443 selection. Left out: P or X outside the attachment times of T-1632, P or X credited to two wearers by T-1443's own 2 ms rule, H that copies a wearer row of the same tag within 2 s. Counted already, without outcomes: 145 of 155 stay, in 8 groups.
- **Score 1:** the frozen T-1443 model, shuffle, placebo and verdict rule, unchanged, on the kept cases.
- **Score 2:** the copy rate q, meaning that X is replaced by H with chance q, as in T-1443's planting. Statistic: matches X = H above the exact mean when H is shuffled inside tag and P type. Bound: the first q on a grid of .02 rejected at one-sided 5% by 2,000 planted tables. Second reading: shuffled inside tag only, where the wearer's habit can pass for copying.
- **Also shown:** all 155 cases, each group left out in turn, and the cases whose heard caller is itself a tagged whale.

## Decision

- **The verdict stands** if score 1 is again `FAIL`. Otherwise the page gets the new verdict on top.
- **"Excludes 30%" stands** if the primary bound on the kept cases is below .30 and stays below without any one group. If only the first holds, the page says that it rests on that group. If the first fails, the sentence is withdrawn and the bound takes its place.
- p(copy) at or below .05 in the primary reading would be reported as an unplanned lead, not as support.

## What could this study detect?

Tried on planted tables made from the kept cases with every real link shuffled away, 400 for each rate (`--check`, about 2 min on 8 cores):

| Planted copy rate | Bound at or above it, planned 95% | Bound below .30 |
| ---: | ---: | ---: |
| 0 | 400 | 399 |
| .10 | 393 | 299 |
| .20 | 392 | 98 |
| .30 | 395 | 5 |
| .40 | 391 | 0 |

The bound is slightly cautious. With no copying it falls below .30 almost always, so the sentence can be tested. A rate of 20% usually leaves it open. The tables treat cases of one tag as independent. Real cases are not, so the leave-one-group rows matter more than the third digit. The bound is for these eight groups and not for whales in general.
