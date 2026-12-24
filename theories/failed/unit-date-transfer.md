# T-1663 follow-up · Does an acoustic coda type transfer to an unseen social unit?

[Draft #2318](https://github.com/DenisSergeevitch/whales2human/pull/2318) · [review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2318#pullrequestreview-6485233158)

**Inconclusive. No same-unit advantage was demonstrated; this is not evidence of equivalence.** The frozen date-balanced macro type-recovery accuracy was 98.7825% with date-held training and 98.8372% when training excluded the test date and social unit. The date-held minus unit-held difference was −0.0547 percentage points (10,000 date bootstrap replicates, 95% interval −0.8496 to +0.5137 points). The interval permits a small same-unit advantage. The high accuracy ceiling and only 26 changed predictions leave little power for a small effect.

## Frozen comparison

The [initial plan](https://github.com/SeiOkami/whales2human/blob/fd0c304103b103cb59a279e5475fb347626775be/experiments/dominica-unit-date-transfer/plan.md) and [dated training-class clarification](https://github.com/SeiOkami/whales2human/blob/ef958a748992236e15ebf534ea06c0077a199be0/experiments/dominica-unit-date-transfer/plan.md) were committed before scoring. The test set is one recorded social-unit/date cell. For each cell the date-held training pool excludes the whole test date; the unit-held pool excludes both that date and the test social unit. Both models score the same test codas.

The input is the 2005–2012 subset of S01 `DominicaCodas.csv`, pinned at SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Dates use day-first parsing. Source labels F and U are grouped as F+U according to [T-1663](../current/encounter-gap.md). No dialogue roles are joined. Eligibility requires five clicks, a known unit, a non-noise `CodaType`, and four finite positive intervals. The feature is the four log inter-click intervals in milliseconds. Training classes are defined only by the two training pools (at least five records per type in each), including a class absent from the test cell. Each supported type uses the same training count in both models, capped at 20. All five classes were supported in all folds.

| Measure | Date-held | Unit-held plus date-held |
| --- | ---: | ---: |
| Date-balanced macro type-recovery accuracy | 98.7825% | 98.8372% |
| Eligible codas scored | 3,197 | 3,197 |
| Unit/date cells | 82 | 82 |
| Date clusters | 78 | 78 |
| Recorded social units | 10 | 10 |
| Supported types per fold | 5 | 5 |

The [score script](../../experiments/dominica-unit-date-transfer/score.py), [second implementation checker](../../experiments/dominica-unit-date-transfer/check.py), [date table](../../experiments/dominica-unit-date-transfer/date_scores.csv), [unit table](../../experiments/dominica-unit-date-transfer/unit_scores.csv), and [summary](../../experiments/dominica-unit-date-transfer/summary.json) reproduce the primary contrast. `summary.json` and the CSV columns now name the arms `date_held` and `unit_held`; the numerical values and the date-balanced macro definition did not change.

## Post-score review and sensitivity checks

Every item in this section is post hoc and does not alter the frozen primary score. The #2318 review independently reproduced all 78 date results and the primary result. A separate recount also confirmed the additional values below. The repository checker is a second implementation by the same agent; its diagnostics were extended after the primary run, so it is a reproducibility check rather than an external analysis.

- On pooled coda counts, the date-held fit made 27 errors and the unit-held fit 37; 26 coda predictions differed. This call-weighted sensitivity favors date-held by 0.3128 percentage points, unlike the small negative date-balanced macro difference. The date-balanced macro difference was exactly zero on 68 of 78 dates.
- Across 410 date-held class centroids, 212 (51.7%) contained at least one training coda from the test unit, while 198 (48.3%) contained none. The same-unit share has median 5.0% and mean 12.7%, so representation is often thin and may dilute the contrast.
- On 5 May 2008, the F+U cell held eight codas, all `1+1+3`: date-held recovered 6/8, unit-held 8/8. That date's −25 percentage-point cell difference contributed −0.3205 points to the equally weighted 78-date estimate. Omitting the date changes the estimate to +0.2693 points.
- Removing the 20-row cap while keeping equal training counts by type and fold is an uncapped post-hoc sensitivity: 17 versus 18 pooled errors, a date-balanced macro difference of +0.058275 points, and interval [0, +0.174825] points; 77/78 dates were tied. It does not replace the planned capped result.
- The frozen bootstrap draws 78 date indices with `random.Random(16).randrange` per replicate, sorts 10,000 replicate means, then takes indices 249 and 9,749. Repeated `choice` index draws are equivalent for this generator; `choices(k=78)` uses a different sampling path and gives [−0.865324, +0.507136] points. The interval still crosses zero.
- The reviewer obtained differences of −0.0085, −0.0003 and −0.0587 percentage points using alternative labels for the hash that orders training rows. All three estimates stayed below zero. The exact labels were unavailable for replay. Removing the cap changed the sign in our separate check above.
- The unit-held fit missed 37 of 3,197 codas. Even perfect classification in the other arm could improve the pooled score by at most 37/3,197, or 1.16 percentage points. This ceiling applies to the pooled score. The primary comparison weights dates equally.

## Limits and history

The result is inconclusive, with little power to detect a small same-unit contribution. The same-unit representation is thin (median 5.0% of a centroid's training rows), macro and pooled metrics point in opposite directions, and the date result depends on one eight-coda date. `CodaType` labels and ICI features come from the same acoustic annotation scheme, so type recovery is partly circular and does not independently validate biological call categories. Recorded social-unit labels are retrospective; they do not establish caller identity, hearing, or response. The reused S01 dates are not new whale populations.

The first scorer invocation wrote aggregate CSVs but stopped while assembling summary JSON because of a mismatched count key. The key was corrected without changing the frozen rule; corrected replay overwrote the outputs. A later output-field rename from `date_balanced_macro_accuracy` / `unit_balanced_macro_accuracy` to `date_held` / `unit_held` also changed names only, not calculations.

This follow-up changes no discovery or progress-bar stage. A decisive next test needs independently assigned social units and type labels from additional encounters.

## Reproduce

From the repository root with the staged S01 file:

```text
python -I experiments/dominica-unit-date-transfer/score.py ../private/DominicaCodas.csv
python -I experiments/dominica-unit-date-transfer/check.py ../private/DominicaCodas.csv
```

Source credit: Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas with Project CETI and the Dominica Sperm Whale Project, *Contextual and combinatorial structure in sperm whale vocalisations* (2024), [Nature Communications](https://doi.org/10.1038/s41467-024-47221-8), [pinned repository](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e). The article is CC BY 4.0; no separate license for the table was identified. This contribution publishes code and aggregate summaries only.
