# T-1921 · Recording ranks agreed in 62–70% of comparisons across four weightings on later tags

[#1921](https://github.com/DenisSergeevitch/whales2human/pull/1921) · [First plan commit](https://github.com/weals-theater/whales2human/blob/d6e677ff498e690bf948de51df44a06fd1bfc83b/experiments/tempo-weights/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/tempo-weights/plan.md) · [Mediterranean parent #1882](https://github.com/DenisSergeevitch/whales2human/pull/1882) · [historical Dominica #1899](https://github.com/DenisSergeevitch/whales2human/pull/1899)

**The later sample clears the original rule and its four-weight extension.** The answer to “which recording was faster?” agreed across two different coda forms on 64.62% of comparisons with equal date weights. All four planned median estimates exceeded 55%. In both earlier cohorts, pooling individual comparisons pushed the estimate below 55%. Which observations receive the most weight matters.

## What was compared

Take two excerpts on one tag and date. If one has a shorter median duration for one form, does it have a shorter median for another form present in both excerpts? A form is the supplied type and number of clicks. Duration is the sum of the gaps from first to last click. Score one for agreement, zero for opposite rankings and half for any tie. Independent random directions give 50% in expectation.

The same 442 comparisons give four answers. The **date** estimate gives every date equal weight after averaging within each excerpt pair and then over pairs. A **recording** gets its average over all its eligible partners before recordings receive equal weight. The **pair** estimate gives every excerpt pair equal weight. The **comparison** estimate pools every pair of shared forms on every excerpt pair. These are distinct questions about an average date, recording, pair or comparison. They use the same calls.

| Median, 2014–16 | Units | Agreement | Remove one date | Resample dates, 95% range | Effective date count from weights |
| --- | ---: | ---: | ---: | ---: | ---: |
| Date | 13 | 64.62% | 61.67–67.22% | 53.92–75.78% | 13.00 |
| Recording | 81 | 65.42% | 62.80–66.44% | 57.77–72.75% | 8.95 |
| Pair | 173 | 69.98% | 65.02–70.98% | 60.92–77.45% | 4.87 |
| Comparison | 442 | 62.22% | 59.57–65.24% | 56.92–70.54% | 2.71 |

Effective date count is one divided by the sum of squared normalized date weights. It measures concentration only. We resampled contributing dates 10,000 times as blocks, retaining internal multiplicities. Repeated whales and adjacent dates can narrow the apparent uncertainty. No pair or comparison is treated as a fresh independent trial.

## Where the evidence comes from

| Date | Tag | Pairs | Form comparisons | Pair mean on date |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 4 | 11 | 58.33% |
| 2014-04-24 | sw114b | 1 | 1 | 100.00% |
| 2014-04-29 | sw119a | 0 | 0 | — |
| 2015-03-02 | sw061b | 57 | 255 | 68.41% |
| 2015-03-19 | sw078a | 11 | 25 | 58.18% |
| 2015-03-26 | sw085a | 19 | 36 | 65.79% |
| 2015-03-31 | sw090a | 17 | 19 | 60.78% |
| 2015-04-01 | sw091b | 4 | 4 | 50.00% |
| 2015-04-07 | sw097a | 1 | 3 | 33.33% |
| 2015-04-10 | sw100b | 6 | 10 | 61.11% |
| 2016-04-12 | sw103a | 45 | 66 | 84.07% |
| 2016-04-24 | sw115b | 1 | 3 | 33.33% |
| 2016-05-12 | sw133b | 5 | 7 | 66.67% |
| 2016-05-13 | sw134a | 2 | 2 | 100.00% |

In [S19A](../../SOURCES.md#s19a-retagged-deployment) the most populated tag on each date retained 3,185 of 3,933 rows. We dropped 115 for count and five for invalid gaps. No further duplicates were removed. The 3,065 calls contained 15,793 clicks in 155 excerpts. Of 1,143 possible pairs, 970 lacked two shared forms. The remaining 173 used 2,356 calls with 12,081 clicks. There were 275 agreements and 167 reversals, no ties. Restricting forms to different counts left 156 pairs on 13 dates, 2,218 calls with 11,391 clicks and 262 agreements against 143 reversals.

The three dates with only one pair averaged 55.56%, the other ten 67.33%. Pooling comparisons inside each day before averaging dates gives 61.34%. With 1 April 2015 omitted and the remaining nearby days grouped as planned, the ten groups average 65.95%. Neither the most populated date nor the three sparse dates explain the whole result.

## Choices within a recording

In each file and form, replace the median span with an arithmetic mean or a mean after trimming 20% from each tail, rounded down to whole calls. Neither change affects eligibility. The guard requires different click counts.

| Span summary | Forms | Date | Recording | Pair | Comparison |
| --- | --- | ---: | ---: | ---: | ---: |
| Median | All | 64.62% | 65.42% | 69.98% | 62.22% |
| Mean | All | 68.45% | 65.63% | 70.67% | 62.67% |
| Trimmed | All | 68.39% | 65.49% | 70.38% | 62.67% |
| Median | Different counts | 64.49% | 67.42% | 72.55% | 64.69% |
| Mean | Different counts | 68.66% | 68.35% | 73.94% | 65.19% |
| Trimmed | Different counts | 68.58% | 68.18% | 73.60% | 65.19% |

The different-count median minima after a date deletion were 61.53%, 64.73%, 67.88% and 62.24%. Thus the sample met the minimum of ten main dates and five guard dates, ≥55% overall, >50% in the guard and >50% on every date deletion in both panels for all four weights.

## Reference samples, scored separately

| Source and forms | Dates | Pairs | Choices | Date | Recording | Pair | Comparison |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Mediterranean](../../SOURCES.md#s782m-mediterranean-dialects) all | 57 | 308 | 1,153 | 64.35% | 62.00% | 58.43% | 53.51% |
| Mediterranean different counts | 47 | 174 | 690 | 59.17% | 58.90% | 60.08% | 54.78% |
| [Dominica 2005–12](../../SOURCES.md#s82r-recording-identifiers) all | 29 | 130 | 458 | 58.90% | 59.83% | 62.41% | 53.71% |
| Dominica 2005–12 different counts | 29 | 124 | 412 | 57.48% | 57.85% | 61.00% | 53.88% |

Both original date scores reproduce. Pair and comparison weights can pull in opposite directions. A pair sharing eight forms contributes 28 comparisons, a pair sharing two contributes one. The program prints every center, date and weighting for each sample.

## Additional checks after seeing the results

The [additional script](../../experiments/tempo-weights/extra.py) shuffles median spans between eligible excerpts separately within date, tag, unit and form. It keeps form availability and reuses each assignment everywhere that excerpt and form appear. Among 9,999 shuffles with seed 1882, 167 reached or exceeded the date estimate, giving a one-sided (167+1)/10,000 = .0168. The different-count value was .0289. This benchmark assumes medians are exchangeable despite different sample sizes and measurement precision. It is exploratory, without multiple-test adjustment.

* The busiest dates (2 March 2015 and 12 April 2016) supplied 321 of 442 comparisons. With both omitted, 11 dates, 71 pairs and 121 comparisons remain. Agreement was 62.50%, 60.39%, 62.30% and 58.68% respectively. The date shuffle value rose to .0638, or .0898 for different counts. The magnitude remained positive while statistical support weakened.
* Dropping sw103a (unidentified group) and sw133b (missing focal labels) together left 11 dates and 369 comparisons, 62.66% by date and 59.62% by comparison. The date shuffle value rose to .0567. No omission changed the planned verdict.

## What this leaves open

The 2014–16 dates were absent from both parent samples. They are extensively reused in other project analyses. We use guy_coda_type here because the later deployment rows lack the historical ELKI2name labels. The type assignments, caller mixture, sound path, file clocks and incomplete annotation can all affect the ranks. Excerpts on a tag are not necessarily independent sessions. [The cross-role test](https://github.com/DenisSergeevitch/whales2human/pull/1923) uses the same recordings and cannot serve as replication. [The 2019–20 comparison](https://github.com/DenisSergeevitch/whales2human/pull/1922) uses another definition of form. There is no prediction of a listener's behavior or evidence of a specific meaning.

Assayag et al. (2026), Diamant et al. (2026), Project CETI, DSWP and Hersh et al. (2026), Balearic and Hellenic survey teams. The plan pins each source and specifies terms. No recording rows redistributed. The second implementation reads workbook cells independently, uses exact fractions and indexes recordings by form. It reproduced all 10,680 entries including repeated guard and center calculations. For comparison identifiers append `--cases` to the first two commands. Run from the repository root with the three paths in the [plan](../../experiments/tempo-weights/plan.md) under D.

```sh
python3 -I experiments/tempo-weights/run.py "$D"
python3 -I experiments/tempo-weights/check.py "$D"
python3 -I experiments/tempo-weights/extra.py "$D"
```
