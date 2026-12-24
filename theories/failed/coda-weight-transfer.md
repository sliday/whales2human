# The rhythm–tempo weight did not transfer both ways

T-2342 · [#2342](https://github.com/DenisSergeevitch/whales2human/pull/2342) ·
@SeiOkami with OpenAI Codex · 23 December 2026 · exploratory

[Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/b5983f1aea9e19e18b9b3e60c6bdf99662ec4f2f/experiments/coda-weight-transfer/plan.md)

**Importing the Dominica weight cost 9.92 percentage points against tuning
on Pacific dates.** The interval was 6.46–13.50 points, above the planned
2-point limit. In the reverse direction the penalty was 2.50 points, with
an interval of 0.89–4.82 points. That direction remains inconclusive under
the same limit. The fixed equal-weight rule outperformed the imported
weight in both catalogues.

## Five-click classification

A library fitted within each catalogue supplied its published five-click
label templates and within-label scales. Each coda contributed four
recorded gaps. Mean log-gap measured tempo, and each gap's deviation from
that mean measured rhythm. The imported weight controlled the relative
importance of these features and left the target library identical across
comparators. The local weight was chosen on the target training dates
with inner validation, and the fixed comparator set the weight to 0.50.
Exported weights were 0.625 for Dominica and 0.25 for the Pacific. Local
weights in folds 0–4 were 0.625, 0.625, 0.625, 0.625, 0.75 for Dominica
and 0.25, 0.25, 0.125, 0.125, 0.125 for the Pacific.

| Target | Scored codas / dates | Correct, local / import / fixed | Equal-date accuracy, local / import / fixed | Local minus import, points | Simultaneous interval, points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica, S01 | 5,672 / 92 | 5,641 / 5,588 / 5,634 | 99.13% / 96.63% / 98.65% | +2.50 | +0.89 to +4.82 |
| Pacific, S02 | 6,459 / 218 | 4,974 / 4,305 / 4,576 | 68.48% / 58.56% / 62.88% | +9.92 | +6.46 to +13.50 |

Accuracy averages codas within a date and gives each date equal weight.
Paired date bootstraps give Bonferroni 95% simultaneous coverage across
the two directional intervals under date resampling. The calibration and
templates are fixed in the resamples. The equal-date local advantage
over the fixed rule was 0.48 points in Dominica and 5.59 in the Pacific.
The imported classifier was 2.02 and 4.33 points below the fixed rule,
respectively. Predictions differed somewhere on the weight grid for
2,431 Dominica and 5,269 Pacific codas.

## Coverage, influence and misses

Of 8,719 S01 rows, 2,335 had different lengths and 279 were
unclassified after the count screen. Of 24,237 S02 rows, 17,232 had
different lengths and one failed the gap screen. No five-click row
was removed on the date rule. The 2 ms component screen removed another
433 S01 and 545 S02 rows. Ten Pacific components contained multiple
published labels. All 112 Pacific rows whose label was absent from
their training library count as misses under all three weights. Among
represented labels, local and imported accuracy were 68.74% and 58.81%
in the Pacific. Dominica had no absent label.

With the largest date removed from the frozen predictions in each
catalogue, the penalties were 2.52 points in Dominica (797 rows omitted)
and 9.91 in the Pacific (1,429 rows omitted). Training and scoring with
all near-duplicates retained gave penalties of 2.10 points (interval
0.63–4.33) and 10.10 points (6.64–13.68). The Pacific direction
continued to exceed the predeclared limit.

The local weight alone was right on 70 Dominica and 959 Pacific codas.
The imported weight alone was right on 17 and 290, respectively.
In a descriptive review of misses, 51 of the 70 local-only Dominica
wins involved published 5R1 called 5R2 by the import. In the Pacific,
497 of the 959 local-only wins involved imported confusion between 51
and 510, and 28 import-only wins had the local model choose 510 for
published 51. These are catalogue labels. Full row-level misses and
all date counts can be regenerated from the pinned files.

## Scope

The 2-point bilateral prediction is retired for this method on these
catalogues. The clear direction of failure is Dominica to Pacific.
This comparison uses already studied recordings and does not test an
independently assigned acoustic or behavioral truth. Published labels
may have been made using the full sets of recordings. Archive protocol,
population and label criteria can all contribute to the observed
difference. The [overlap screen](https://github.com/DenisSergeevitch/whales2human/pull/1662)
found no shared calls between these two catalogues, but date-level
comparisons cannot separate those explanations. A stronger follow-up
would apply the same independent label protocol to new recordings from
both regions and freeze the weights before seeing those labels. No
discovery or progress criterion changed.

## Reproduce

Use Python 3.11 or newer, with the standard library only. Supply local
copies of [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma, Gero,
Payne, Gruber, Rus, Torralba and Andreas with CETI and DSWP, and
[S02](../../SOURCES.md#s02-pacific-codas) by Hersh, Gero, Rendell, Cantor,
Weilgart and the Pacific archive collaborators. Obtain DominicaCodas.csv
at [Project CETI's pinned revision](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
and pacific_coda_data.csv from [OSF version 2](https://osf.io/download/9hwmj/?version=2).
Both scripts verify the plan's hashes. Separate table licenses are
unverified. No source rows are included.

```sh
python -I -X utf8 experiments/coda-weight-transfer/score.py PATH_TO_DominicaCodas.csv PATH_TO_pacific_coda_data.csv
python -I -X utf8 experiments/coda-weight-transfer/check.py PATH_TO_DominicaCodas.csv PATH_TO_pacific_coda_data.csv
```

Expect `bilateral portability falsified`, with the two screened
denominators and accuracies above. Use `--date-counts PATH` for the per-date
breakdown and `--misses PATH` for a private CSV that locates all primary
misses by CSV record number, counting the header as 1.

OpenAI Codex implemented the scorer and a separate checker that reads the
source rows, reconstructs the graph of duplicates by component traversal
using exact rational gaps, refits the classifiers, and independently
recomputes counts and intervals. The two versions agreed on every case's
three emitted predictions, date and row counts, selected weights, and
penalty intervals in both screened and unscreened runs. The checker
validates the recorded prediction digests. There were no changes to the
frozen scientific rules.
