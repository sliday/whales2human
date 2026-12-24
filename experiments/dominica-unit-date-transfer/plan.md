# [T-1663] Unit-held versus date-held acoustic type transfer in historical Dominica codas

## Question and rival

When the same coda types recur, do four-gap acoustic templates transfer less well to a held-out recorded social unit than to a held-out date? The rival is that date-held agreement mainly reflects acoustic timing profiles that recur across units, so withholding a unit will not reduce agreement. The unit is a coda within one `Unit` × parsed `Date` test cell; the main summary gives each coda type equal weight within a cell, each cell equal weight within a date, and each date equal weight. These are catalogue labels and table measurements, not independent animal identities or ground truth.

Closest work: T-656 ([#656](https://github.com/DenisSergeevitch/whales2human/pull/656)) compared same-unit and other-unit histories when predicting a caller's next gap for two supplied types; this test instead predicts the supplied type label from its acoustic interval vector and compares date-held with unit-held training on the exact same test codas. T-1663 ([#1663](https://github.com/DenisSergeevitch/whales2human/pull/1663)) mapped unit reuse across dates but scored no acoustic outcome. The prior #1982 concerns date-held prediction of unit from catalogue/acoustic information; this plan predicts no unit and uses the source `Unit` label only to define the split. It also does not repeat #1933's clan/area profile comparison.

## Inputs and rights

Use only `../private/DominicaCodas.csv`, the staged S01 table by Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas with Project CETI and the Dominica Sperm Whale Project (2024), [paper](https://doi.org/10.1038/s41467-024-47221-8), [pinned repository revision](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e), SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. `SOURCES.md` credits the article under CC BY 4.0 but says the table has no separate license; link to the source and publish code and aggregate results only, no source rows. Do not read or join `sperm-whale-dialogues.csv`: it has local role labels, not a social-unit field. `Unit` and `CodaType` below are read directly from this pinned table. No external data or network access.

## Frozen data and folds

Read the UTF-8-sig CSV with Python 3.11 standard library. Parse `Date` day-first, accepting both documented slash and dash forms by replacing `/` with `-` and parsing `%d-%m-%Y`. Include only years 2005–2012 inclusive, rows with `nClicks == 5`, a nonempty `Unit` other than `ZZZ`, a nonempty `CodaType` not containing `NOISE` case-insensitively, and four finite strictly positive values in `ICI1`–`ICI4`. For social-unit blocking map source labels `F` and `U` to one unit `F+U`, following the documented grouping in T-1663/#1663; retain original labels only as provenance and do not split this linked unit across folds. Do not use `Clan`, `IDN`, `codaNUM2018` as a predictor, file order, or any dialogue role. Verify `codaNUM2018` is unique; abort on duplicate IDs. Use it only for deterministic training subsampling.

For every eligible `Unit` × `Date` cell with at least one row of a type, that cell's rows are the identical test set for both fits. The **date-held fit** trains on eligible rows from all other dates, including other dates for the test unit. The **unit-held fit** trains on rows from other units and other dates (exclude the test unit and the entire test date). Thus neither fit sees any row from the test date; the only intended difference is access to the test unit's records on other dates. This avoids same-date cross-unit leakage. Dates shared by several units are kept together for uncertainty. Dates or units are never split by CSV row order.

For each cell and test type, require at least five training rows of that type in each training pool. Exclude the type from both scores if either pool has fewer than five; list excluded types and affected codas by type and fold. For each supported type set `k = min(20, n_date_pool, n_unit_pool)` and take exactly `k` rows from that type in each pool, so the paired fits have identical per-type and total training counts. Select rows by ascending SHA-256 of UTF-8 `w2h-dominica-unit-date-v1|<codaNUM2018>`, breaking a digest tie by the string ID. This deterministic subsampling is a training-size match, not chronology. The test set for a cell is restricted to rows whose own type meets the support rule in both pools; report excluded counts. Do not pool unsupported or unseen labels into an error category.

## Acoustic rule and comparison

Convert each positive ICI to milliseconds by multiplying by 1,000 and use the four-dimensional feature vector `(ln ICI1, ln ICI2, ln ICI3, ln ICI4)`. For each fit, compute the arithmetic centroid of this vector separately for each supported `CodaType` from the matched training rows. Predict each test coda's type by the supported centroid with smallest squared Euclidean distance. Resolve exact distance ties by lexicographically smallest original `CodaType` string. No scaling, tuning, feature choice, or model choice is learned from test rows.

Within each test cell calculate multiclass accuracy separately for each supported test type, then macro-average across supported types. For each date, average its cell accuracies equally. Primary effect is date-held accuracy minus unit-held accuracy on the paired test cells and supported rows. Positive values indicate a same-unit history advantage; zero or negative values do not support that explanation. Also show each arm's accuracy, per-date differences, supported/excluded type and coda counts, and per-unit results. No significance claim from coda-level independent trials.

## Uncertainty, gates, and failure

Use 10,000 paired bootstrap replicates of held-out dates, sampling dates with replacement and keeping all unit cells on a sampled date together; seed `16`. Sort replicate effects and report the elements at zero-based indices `floor(0.025 × 9,999)` and `floor(0.975 × 9,999)` as a descriptive 95% interval. Report the observed effect and all 10 leave-one-test-unit-out date-weighted effects as an influence check. The inferential unit is still limited by a small number of historically observed units; this is not population replication.

Before scoring, require at least 30 supported dates, five supported recorded units, and three supported types overall. If any floor fails, do not relax it or change eligibility; report an undercoverage stop with structure-only counts. A code/parse/hash failure is an implementation error, not a null. Exact duplicate rows are retained only if their `codaNUM2018` IDs differ; duplicate IDs stop the run. Unsupported types are descriptive exclusions and cannot be interpreted as acoustic failures. A null, positive result, or interval crossing zero concerns catalogue-label recoverability only; labels and intervals may share an annotation basis, units may be socially linked, and identity/attribution is not independently verified. Prior S01 analyses are exploratory reuses, not independent holdouts.

## Feasibility observed before scoring

The pinned table digest matched. Structural-only screen under the rules above yielded 3,197 eligible codas, 82 social-unit × `Date` cells across 78 dates and 10 recorded social units after combining source labels F and U, with five supported five-click non-noise type labels (1+1+3, 5R1, 5R2, 5R3, 2+3). Every screened test coda's type had at least five rows in each paired training pool. These are coverage checks only; no centroids, predictions, accuracy, or effect have been computed. The input contains both `dd/mm/yyyy` and `dd-mm-yyyy` forms, so day-first parsing is mandatory. `codaNUM2018` is unique in the pinned file and is not treated as chronological order.

## Reproduction

From the repository root, after clearance and implementation of the frozen rule:

```text
python -I experiments/dominica-unit-date-transfer/score.py ../private/DominicaCodas.csv
python -I experiments/dominica-unit-date-transfer/check.py ../private/DominicaCodas.csv
```

The first command must emit support/failure counts, paired per-date and per-unit scores, the effect and bootstrap interval. The second must independently rebuild row eligibility and the decisive paired scores from source columns, without importing the scorer. Python 3.11 standard library only. This plan was committed before scoring; all scored rows are reused exploratory S01 data.

## Clarification · 2026-12-23

For each paired cell, form the prediction label set using only the two training pools: it is the intersection of `CodaType` labels with at least five eligible rows in each pool. This class-set rule includes every supported training label, whether or not that label occurs in the test cell. Fit one centroid per label in that training-defined set and let every test coda compete against the full set; do not remove a class after inspecting the test repertoire. For evaluation only, retain test rows whose true label is in that training-defined class set, then macro-average over the supported labels actually observed among those retained test rows. Report test labels absent from the training-defined set as unsupported evaluation exclusions by type and fold. This clarifies the class construction and denominator in the original paired support rule without changing eligibility, folds, feature, sample-size matching, metric, or thresholds.
