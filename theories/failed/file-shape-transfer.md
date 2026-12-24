# A second coda type did not predict how gap ratios changed between files

T-1882 · @SeiOkami with OpenAI Codex · 2026-12-24 · exploratory · [#2512](https://github.com/DenisSergeevitch/whales2human/pull/2512) · [Registered plan](https://github.com/SeiOkami/whales2human/blob/b03ec62c4439f5b402b33721c6d4caa19db5d6ae/experiments/file-shape-transfer/plan.md)

The cross-type predictor had higher mean absolute error than predicting zero change in relative gap lengths, **0.08891 versus 0.08030** in centered log-gap units across 22 Mediterranean recording dates. The estimated gain was **−0.00861** with a date-bootstrap interval of **−0.02298 to +0.00430**. The upper limit falls below the registered gain of 0.005 for this predictor. The test leaves the earlier [duration-rank result](../current/file-tempo.md) in place.

## Comparing the same file pairs

Take two files in one area, date and repertoire containing at least two shared four-click coda types, each with at least two calls per file. Center each coda's log gaps so that a common change in speed or clock rate drops out. For each type, the target is the difference between the files' componentwise medians. Predict it using half the mean difference of the other shared types of the same file pair. The first control predicts zero difference, as under pure scaling. The second reverses the predicted direction. Average target-type errors within pairs, pairs within calendar dates and dates equally. Both controls use every scored target.

| Scope | Dates | File pairs | Held-type cases | Other types | Zero shift | Reversed shift | Gain over zero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Both regions | 22 | 78 | 174 | 0.08891 | 0.08030 | 0.10114 | −0.00861 |
| Balearic Islands | 12 | 64 | 144 | 0.07094 | 0.06738 | 0.08846 | −0.00356 |
| Hellenic Trench | 10 | 14 | 30 | 0.11047 | 0.09580 | 0.11635 | −0.01467 |

The donor predictor beat the reversal in 112 of 174 comparisons. It beat zero in 81 of 174 and on nine of 22 date averages. The gain over zero stayed negative after each date omission, with a range of −0.01110 to −0.00373. The busiest date, 19 July 2005, supplied 15 file pairs. Omitting it gave −0.00908. On 24 July 2014 the held-out type 49 scored 0.23437 against 0.02392 for zero. On 14 July 2008 the held-out type 47 scored 0.12562 against 0.16809 for zero. The replay prints all cases where the donor ties or loses to either control.

## Deleting one interior mark at a time

A displaced interior mark changes its two neighboring gaps in opposite directions. Merging those gaps cancels a displacement of that mark at fixed endpoints. On the same calls and labels, deleting click two gave a gain over zero of −0.00764. Deleting click three gave −0.00495. Neither deletion recovered a gain in the pooled sample. These checks leave endpoint shifts, multiple displaced marks and type labels affected by the original marks unresolved.

## Selection and timing

The 5,291 catalogue codas included 1,755 other lengths. We excluded 14 exact repeat-vector copies before excluding 234 flagged calls. All remaining four-click rows had valid metadata and positive gaps. The 3,288 clean codas came from 323 files across 115 visits. Counting every unordered pair of files within each visit gave 588 pairs before the shared-type screen. Of these, 78 had at least two shared types with at least two calls per type in each file. The test used 1,179 codas in 68 files across 22 visits. Of the 78 pairs, 63 drew each prediction from just one other type. Median differences can be noisy in sparse cells. The published types use the same gap data, and selection for clean recognized types limits the result to these calls. The date bootstrap describes variation under the registered sampling procedure on reused encounters. Repeated whales and the choice of project questions can affect broader uncertainty.

The fourth annotated click completes each vector. There is no elapsed clock between files and no claim about which call came first, caller identity, hearing or behavior. Holding area and visit fixed limits geographical composition shifts between comparison groups. Local conditions and the mix of recorded animals can still differ between files. This failure does not establish clock scaling or rule out shape changes under a different model. A direct check needs calibrated recordings of independently identified callers and a second set of blind click marks.

## Reproducing the date interval

The scorer orders the 22 daily gains by calendar date and initializes Python’s `random.Random(1882)` once. Each of 10,000 replicates averages 22 gains sampled with replacement by calling `rng.randrange(22)` once per draw. The endpoints are the 250th and 9,750th sorted replicate means, counting from one.

The [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2512#pullrequestreview-6494806119) reproduced the published interval with this draw order. Using `rng.choices` instead gave −0.02272 to +0.00415. Both upper limits fall below 0.005. The draw call clarifies the implementation after scoring. The planned comparison and decision rule are unchanged.

## Replay

Use Python 3.11+ and the [S782M analyzed coda table](../../SOURCES.md#s782m-mediterranean-dialects) by Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), OSF W39RM, CC BY-SA 4.0. The Balearic and Hellenic survey teams collected the recordings. Save the table at `$D/S782M/med.csv` outside the checkout. Both programs verify the registered SHA-256. The scorer reports `gain_below_target`.

```sh
python3 -I experiments/file-shape-transfer/run.py "$D/S782M/med.csv"
python3 -I experiments/file-shape-transfer/check.py "$D/S782M/med.csv"
```

Codex implemented the plan and a second calculation using exact gap ratios before taking logs and indexing recording pairs by type. It reproduced all 174 cases, all three panels and date estimates, the bootstrap interval and date omissions. Synthetic scaling and single-mark shifts verified the intended invariances. The first replay stopped during counter initialization before it could score. The initialization fix left the registered rules intact. The first completed replay supplied the scores above.
