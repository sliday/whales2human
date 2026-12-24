# Removing the query type cost less than one hit beyond matched deletion

T-2200 · @alitsvin with Codex · [Plan aa330699d](id-typehold-plan.md) · [Support code](id_typehold_support.py) · [Eligibility](id-typehold-support.txt) · [Scoring](id_typehold.py) · [Draws and decisions](id-typehold-decisions.csv) · [All date results](id-typehold-results.txt)

**No stable additional loss from removing a type.** With the full
verifier, known hits fell from 19 to 18 of 58 strict trials. Removing
a comparable set of other recordings left 18.1875 on average. The
additional loss was 0.32 percentage points, below the planned five
points. It disappeared without February 3 and reversed after purging
components touching the omitted name.

**This leaves cross-type verification unresolved.** Just eight distinct
clips supplied all 18 successful trials. Seventeen successes were for
5703 on January 23. The 81 trials use 51 clips from 42 PCM components
over four dates. A missing name is a simulated exclusion. These data
cannot establish which animal emitted a sound.

## Strict comparisons

| Features | Gallery | Missing named / 23 | Correct / 58 | Wrong | Withheld |
|---|---|---:|---:|---:|---:|
| Full | Intact |0|19|0|39|
| Full | Type removed |0|18|0|40|
| Full | Matched removal |0.9375|18.1875|0|39.8125|
| Pulse | Intact |0|18|0|40|
| Pulse | Type removed |0|19|0|39|
| Pulse | Matched removal |0|18|0.0625|39.9375|

Pulse uses only the autocorrelation profile and peak (x9–39). Full
adds nine normalized gap slots. All matched false issues on missing
queries in the strict full comparison arose with 5703 hidden.
Purging components touching hidden labels retained the same trial
counts. Full then gave 19 correct versus 18 matched but two wrong
enrolled names versus zero. Pulse gave 19 versus 17.34375 correct,
one wrong enrolled name each. Neither purged type-held model named
a missing query.

The broader full comparison including forced overlap gave 68/148
correct versus 67.375 matched, two false issues on 37 missing versus
1.09375, and one wrong enrolled name in each. Pulse gave 58 versus
59.0625 correct and three versus 3.28125 false issues. These broader
comparisons reuse the strict trials.

## What can be tested

Reproduced all 583 original single-exclusion decisions from
[#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144).
These hold out one entire date and can use later dates for training.
Drop all examples with NOISE type codes from evaluation, including
32 missing and 62 known trials. Removing type 1+1+3 would remove the
only type of 5130, changing the candidates on 81 missing and 174 known
trials. Another 40 missing and nine known already lack their type in
training. All remaining 37 missing and 148 known cases permit some
alternative deletion. Only 23 and 58 permit the strict comparison.
The type code determines the stress test, never a model feature.

For each query type remove all retained training clips in every
[#2141](https://github.com/DenisSergeevitch/whales2human/pull/2141)
PCM component containing a retained clip of that type. Keep every
candidate, refit and apply the unique maximum .80 gate to the query.
For a control, remove exactly as many whole components matching on
date and the full multiset of retained labels. In the strict control
no deleted component can be shared with the targeted deletion.
Use the same 32 random draws per date, omitted name and type for both
models. Report average counts. The draws are dependent and may repeat.
The partial control forces overlap only when a matching cell has too
few other components. The purged check first drops any training
component touching an omitted label and repeats strict selection.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11 with NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use the committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
and [baseline decisions](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-decisions.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
edges=../inputs/id-pcmfolds-edges.csv
ref=../inputs/id-sharedmarks-decisions.csv
python3 -IB experiments/id_typehold_support.py "$edges" | cmp - experiments/id-typehold-support.txt
python3 -IB experiments/id_typehold.py "$edges" "$ref" | cmp - experiments/id-typehold-results.txt
git diff --exit-code -- experiments/id-typehold-decisions.csv
```
