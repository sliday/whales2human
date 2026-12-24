# T-1923 · Insufficient dates for cross-role tempo agreement (8 of 10 required)

[#1923](https://github.com/DenisSergeevitch/whales2human/pull/1923) · [First plan commit](https://github.com/weals-theater/whales2human/blob/ba45e1139a1485fc892e56de324b043ecbdebdfd/experiments/tempo-roles/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · [plan](../../experiments/tempo-roles/plan.md) · [original recording test #1882](https://github.com/DenisSergeevitch/whales2human/pull/1882)

**Insufficient dates.** Eight dates qualified against ten required. The 67.07% agreement gives a quarter of the weight to two dates with just one perfect choice each. The remaining six dates average **56.09%** in a check added after scoring. On comparable forms, the cross-role and within-focal estimates were 48.12% and 46.47%. These data do not distinguish shared tempo from differences in form coverage or identify a listener.

## What changed from the parent

[The weighting comparison](https://github.com/DenisSergeevitch/whales2human/pull/1921) uses the same underlying [S19A](../../SOURCES.md#s19a-retagged-deployment) field dates, regardless of role. Here we require a focal form X and a distinct outside form Y, each represented in **both** excerpts. The duration of an occurrence is the sum of its gaps. Rank the excerpts by their median duration within each role and form. Score 1 for matching ranks, 0 for opposite ranks and ½ on a tie. Average form choices within excerpt pair, then pairs per day and days equally. Independent random directions give 50% in expectation. Reusing excerpts means that a binomial calculation on the individual choices would be inappropriate. The shuffle below preserves that reuse.

The 2014–16 tags are separate from the original Mediterranean sample and the [2005–12 Dominica comparison](https://github.com/DenisSergeevitch/whales2human/pull/1899). Other project studies used the same encounters. Neither a separate group of whales nor independence across days is assured.

## Selection and counterexamples

Of 3,933 rows, selecting one tag per date and dropping sw133b without focal labels left 3,028 rows across 13 tags. Each tag corresponds to a single date, tag and unit group. The separate sensitivity restricted to dates with just one available tag starts from 1,962 rows. The count and metadata screen removed 111, invalid gaps five. There were no further removals for duplicates or role inconsistency. The 2,912 retained series comprised 1,104 focal and 1,808 outside calls, 14,961 clicks in 141 excerpts. Of 1,052 possible pairs, 795 lacked a shared form on at least one side and 160 had no allowed distinct form pair. The 97 remaining pairs used 1,758 calls containing 8,745 clicks. There were 149 agreements, 95 reversals and no ties.

| Day | Pairs | Agreement |
| --- | ---: | ---: |
| 2014-04-16 | 1 | 100.00% |
| 2014-04-24 | 1 | 100.00% |
| 2015-03-02 | 46 | 64.63% |
| 2015-03-19 | 3 | 53.33% |
| 2015-03-26 | 10 | 56.67% |
| 2015-03-31 | 12 | 41.67% |
| 2015-04-10 | 3 | 33.33% |
| 2016-04-12 | 21 | 86.90% |

**Uncertainty added after scoring, 23 December 2026.** The central 95% date bootstrap range is **50.65–83.97%** for the main median comparison and **44.00–85.46%** for different click counts. The different-count score is not separated from 50% by this measure. With only eight dates both ranges are rough. Adjacent dates may share animals, and resampling dates leaves the observations within each date fixed. Neither range changes the insufficient-dates verdict.

For each comparison separately, use the eight daily means printed by `run.py` in the corresponding `all median` block (nine decimals). Average eight draws with replacement, giving each date equal probability. Over all 8⁸ = 16,777,216 ordered resamples, take the smallest values whose cumulative shares reach 2.5% and 97.5%. These ranges describe how the date mix affects the estimate. The single-date deletions below measure the influence of one day.

There were no qualifying pairs on 29 April 2014, 1 or 7 April 2015, 24 April or 13 May 2016. Two of the eight contributing dates each had a single pair with perfect agreement. The most heavily sampled date supplied 46 pairs. Single-date deletions gave 62.36–71.89% overall and 61.93–76.22% for different counts. These ranges do not account for uncertainty within a day. Neither the 55% target nor agreement above 50% for different counts can override the support rule.

## Weights and competing explanation

Each column assigns equal weight to a different unit. The first four rows use both roles in each excerpt. The two matched rows additionally require form Y on the focal side in both excerpts. They compare exactly the same excerpt pairs and X,Y choices.

| Comparison | Days | Pairs | Choices | Day | Pair | Choice |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cross-role median | 8 | 97 | 244 | 67.07% | 65.20% | 61.07% |
| Different counts | 8 | 87 | 222 | 66.69% | 69.80% | 63.96% |
| Cross-role mean | 8 | 97 | 244 | 66.81% | 66.72% | 62.70% |
| Mean, different counts | 8 | 87 | 222 | 66.30% | 71.48% | 65.77% |
| Matched cross-role | 6 | 34 | 70 | 48.12% | 57.43% | 58.57% |
| Matched within focal | 6 | 34 | 70 | 46.47% | 50.25% | 50.00% |
| Outside label 2 only | 7 | 84 | 200 | 60.33% | 62.60% | 59.00% |
| Single-tag dates only | 3 | 77 | 216 | 69.40% | 69.67% | 61.57% |

On the 70 matched choices, 13 favored different roles, seven favored the focal role alone and 50 gave the same result. The date-weighted difference was +1.66 percentage points, from −1.11 to +3.10 on dropping one day. Restricting the outside role to Whale 2 **and** requiring different counts gave 51.86%, down to 43.84% on deleting one date. The matched and unrestricted populations differ in form coverage. Pooling instead gives a difference of +8.57 points (58.57% versus 50.00%). Only six dates contributed, with the date-weighted difference crossing zero on deletion. Differences in form coverage could explain the discrepancy. Neither weighting establishes a shared recording tempo.

## Additional checks after the second review

[@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/1923) suggested testing excerpt reuse and overlapping annotations. The checks below were added on 23 December 2026 after scoring. They leave the plan and its verdict unchanged.

**How often could a result this large arise with reused excerpts?** Only 46 excerpts contribute the 97 pairs. Fix the focal cells, the available forms and every comparison. Independently shuffle the outside **cell medians** across all excerpts carrying that outside form within the same tag and unit. Use one shuffled value for an excerpt and form everywhere it recurs. This keeps the reuse of excerpts and the missing cells. It assumes exchangeable medians, which can be wrong when sample sizes or behavioral contexts differ. It also breaks associations among outside forms. This is a sensitivity check, not a new decision rule.

| Weight | Observed | Middle 95% of shuffled scores | At least observed | One-sided fraction with correction |
| --- | ---: | ---: | ---: | ---: |
| Equal date | 67.07% | 30.41–69.64% | 1,015 / 20,000 | 0.0508 |
| Equal choice | 61.07% | 42.62–57.38% | 37 / 20,000 | 0.0019 |

Use Python Random(1923), restarting each permutation from the original vector. Take sorted draws 500 and 19,500 from one. Count equality within 10⁻¹² and add one to the tail count and denominator. Both shuffled means round to 50.04%. The date result is near the edge of the shuffled range. The pooled tail is small but sw061b contributes 171 of 244 choices. The bootstrap above asks about changing the mix of dates, while these shuffles remove associations conditional on the same dates.

**Could two role labels share a sound?** In each of the 141 excerpts, compare all retained focal and outside calls. Reconstruct marks from TsTo rounded to 10⁻⁷ s plus cumulative rounded gaps. There are 41 cross-role pairs starting within 50 ms, 375 within 0.5 s. For six pairs in sw061b, sw091b and sw100b, at least three focal marks have an outside mark within 10 ms inclusive. The same six survive one-to-one matching. This could reflect overlapping emissions, shared clicks in the annotations, an echo or role error. Coincidences alone cannot separate those explanations.

Remove both entire calls of every flagged pair before recomputing the medians. In the nearest-mark screen an outside mark can satisfy two focal marks. In the one-to-one screen, compare the earliest unused marks, consume both if within 10 ms and otherwise advance the earlier one. The two-match counts differ because some clicks are close together.

| Post-scoring screen | Flagged pairs | Calls removed | Excerpt pairs | Choices | Equal dates | Different counts, equal dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| At least three matches | 6 | 12 | 97 | 244 | 71.23% | 66.69% |
| At least two, one to one | 32 | 64 | 96 | 231 | 70.81% | 66.28% |
| At least two, nearest mark | 36 | 72 | 94 | 228 | 70.24% | 65.85% |

All three screens retain eight dates. Removing suspect rows does not cure the shortfall or verify identities. [#1969](https://github.com/DenisSergeevitch/whales2human/pull/1969) uses a different rhythm definition on more dates. [#1970](https://github.com/DenisSergeevitch/whales2human/pull/1970) tests time order directly. Neither supplies the missing original observations.

## Limits and replay

Focal 1 with Whale 1 and Focal 0 with positive Whale above 1 are retrospective assignments. An outside label can pool individuals. Echoes, caller mixtures, classification based on timing, clock variation and common behavioral context can change these comparisons. No sequence order, time of receipt or behavioral effect is inferred. A useful next sample would localize both callers on independent recorders and retain both forms for each on at least ten dates.

Assayag, Gero, Paradise and Diamant (2026), Dominica Sperm Whale Project, S19A aab40e2. No separate dataset licence established. Link only. The [plan](../../experiments/tempo-roles/plan.md) gives the release hash, tag selection and comparisons. The external file roles.csv is a local name for [dswp-2014-2016-retagged-maor-2025.csv](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). A separate rational-time calculation indexed files by role and form, matching all three weightings to nine decimal places. The 2,534 cross-check entries include repeated sensitivities and do not measure sample size. Use Python 3.11 or later from the repository root. Add `--cases` to the first or second command to inspect the assignments locally. The third runs the additional screens and shuffles.

```sh
python3 -I experiments/tempo-roles/run.py "$D/S19A/roles.csv"
python3 -I experiments/tempo-roles/check.py "$D/S19A/roles.csv"
python3 -I experiments/tempo-roles/diagnostics.py "$D/S19A/roles.csv"
```
