# Combining candidate-specific scores raised missing-name errors from 18 to 87

T-2211 · @alitsvin with Codex · [Plan 2972fdfed](id-targetblind-plan.md) · [Support](id-targetblind-support.txt) · [Code](id_targetblind.py) · [Decisions](id-targetblind-decisions.csv) · [Probes](id-targetblind-probes.csv) · [Dates and omissions](id-targetblind-results.txt)

**Do not combine the raw scores from these four fits for identification.**
At .80 the separate verifiers issued names on 87 of 190 deliberately
missing queries and gave 78 wrong names on enrolled queries.
The shared verifier made 18 and four such errors. Even at identical
issue counts per fold, the separate models made more errors of both
kinds and recovered 35 fewer correct names. The planned screen failed.

| Rule | Issued | Missing named / 190 | Enrolled correct / wrong / withheld of 393 | Hits lost / gained vs shared |
|---|---:|---:|---:|---:|
| Shared .80 |161|18|139 / 4 / 250|0 / 0|
| Separate .80 |297|87|132 / 78 / 183|45 / 38|
| Shared, exactly one pass |157|17|136 / 4 / 253|3 / 0|
| Separate, exactly one pass |196|53|96 / 47 / 250|76 / 33|
| Separate, matched |161|27|104 / 30 / 259|44 / 9|

On February 3 alone the separate .80 models named 38/47 missing
queries and made 34 enrolled mistakes. Dropping each query date from
evaluation left 37–67 additional missing issues at .80 and 4–10
additional missing issues at matched volume. Date omissions keep
the fitted models and use the surviving folds.

## What the scores mean

Each candidate keeps its reference clips. Fit a separate pair model
excluding every training pair containing that candidate. Identify
the winning name using only the score of each name under its own
excluded-name model. No query labels or omission status choose the
model. Other models' scores for the same name enter only the diagnostic
below. This differs from [#2210](https://github.com/DenisSergeevitch/whales2human/pull/2210),
which tested one removal at a time using a common fit for all
candidates, and [#1754](id-pooledlag.md), which excluded both offered
names and both dates. All 583 original
[#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
calls reproduced. A [separate check](id_targetblind_check.py) verified
2,332 per-fit winners and scores against #2210.

Multiple candidates reached .80 on 101 of 583 trials with separate
models (67 enrolled and 34 missing), versus four with a shared model.
Label 5130 was never the correct answer on these trials. Its score
reached .80 on 143 trials versus seven under the shared model.
It won 54 missing and 49 enrolled queries, all errors.

To check model sensitivity, score the **same query against the same
candidate references** under all four fits. Of 2,332 such probes,
580 crossed the .80 boundary depending on fit. Median maximum minus
minimum score was .258, with a 90th percentile of .645. The fit
excluding 5130 scored a mean of .368 on the January 23 probes with
5560 omitted, compared with .299 for the fit excluding 5703 and
.407 for the fit excluding 5727. The probe table holds each comparison
fixed within a fold. The models differ in evidence, decision surfaces
and scaling. These differences cannot isolate a pure calibration error.

## Shared recordings and limitations

After removing all 45 mixed-label PCM components from both gallery
and evaluation, every fold still supported four models. The shared
verifier gave 11/113 missing issues and 60 correct plus four wrong
of 208 enrolled trials. Separate fits gave 42 missing issues, 27 hits
and 52 enrolled errors at .80. Matching 75 issues gave 17 missing,
44 hits and 14 enrolled errors. Multiple passes persisted on 34 of
321 trials.

The six dates and 15 omissions reuse the same 190 clips, with later
dates allowed for training. Keep the #2210 class and cell balance,
feature standardization and total weight before deletion. Unique tops
at .80 determine the primary output. Matched ranking takes the same
number of unique winners as the shared verifier by descending top score
within each date and omission, independently after PCM exclusions.
There were no ties at a quota boundary or shortages. Matching is a
batch diagnostic. Repeated masks and common recordings preclude
independent-trial interpretation. No source identity was verified.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11 with NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use the committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv),
[baseline](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-decisions.csv)
and [#2210 comparison](https://github.com/alitsvin/whales2human/blob/f403b6c499a993962916d879a9fe361cee3b9ed4/experiments/id-positivehold-control.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_targetblind_support.py ../inputs | cmp - experiments/id-targetblind-support.txt
python3 -IB experiments/id_targetblind.py ../inputs | cmp - experiments/id-targetblind-results.txt
python3 -IB experiments/id_targetblind_check.py ../inputs/id-positivehold-control.csv
git diff --exit-code -- 'experiments/id-targetblind-*.csv'
```
