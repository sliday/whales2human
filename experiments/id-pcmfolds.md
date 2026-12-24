# T-2141. Equal recording weights only narrowly clear the one-name screen

[Plan 956490617](id-pcmfolds-plan.md) · [Results and omissions](id-pcmfolds-results.txt) · [Decisions](id-pcmfolds-decisions.csv) · [Shared audio](id-pcmfolds-edges.csv)

**Unstable.** In [#1538](id-verifier.md) folds, reweighting training
and reference pooling by recording component reduced false assignments
from 20 to 18 in 190 withheld-name trials. With one vote per component
the rate went from 10.59% to 9.72%. The direction survived dropping
each held day but the 10% limit failed without February 7 (10.45%)
or February 18 (11.97%). On February 17 alone errors grew from three
to four in 16 missing trials. Only five of 133 known 5560 trials were
correct under either fit. Keep the 0.80 gate retired.

## Dependence and attribution

Join two of the 231 [#1754 clips](id-pooledlag.md) on any exact
nonconstant 1102-sample window aligned to multiples of 1102 in
either clip. Every contiguous exact match of at least 2203 samples
contains such an aligned full window, detected if that window is
nonconstant. Silent or constant windows are ignored, and shorter
shared fragments can be missed. Follow chains transitively. No
component crosses a date.
There are 126 singletons, 38 pairs, four triples, three groups of
four and one of five. Of 69 direct links, 61 connect different catalog
labels. Of 46 larger components, 45 contain multiple labels (103
clips). Shared PCM can include the surrounding exchange. Different
names in one component need not be contradictory annotations.
Connectivity captures only some dependencies and cannot verify caller
identity. Components can also combine genuine distinct events.

The 190 eligible test clips represent 144 components. Refit after
excluding the entire held day and all examples of the masked name(s).
Original uses #1538 weights. Weighted gives each cross-date component
pair equal weight within an unordered label cell, retaining equal
cell mass within each class. Within candidate and date, pool by
component before averaging across dates. Purged also removes all
training components touching any withheld name. This diagnostic
requires hidden labels. Global connectivity can retain indirect links
through excluded clips. No held-date features enter the fit.

## Outcomes

Raw counts use dependent trials. Rates average trials within component,
then components equally, separately for missing and retained queries.
Precision divides weighted retained hits by weighted retained issues.
Across six two-name masks every eligible clip appears thrice in each
role. Rates here use different weights from the date and label means
in [#2138](https://github.com/DenisSergeevitch/whales2human/pull/2138).

| Mask and fit | Missing issued | Retained correct | Retained wrong | Block false | Block correct coverage | Block precision |
|---|---:|---:|---:|---:|---:|---:|
| One original |20/190|143/393|2|10.59%|40.88%|96.71%|
| One weighted |18/190|139/393|4|9.72%|40.28%|94.69%|
| One purged |20/190|117/393|7|10.76%|34.57%|90.73%|
| Two original |124/570|257/570|9|22.03%|47.29%|96.23%|
| Two weighted |125/570|259/570|10|22.26%|47.98%|95.84%|
| Two purged |120/570|231/570|15|22.07%|42.15%|93.10%|

For one hidden name, 32 mixed components had 12.50% false issues
and 24.48% correct coverage under weighting versus 8.93% and 44.79%
on the other 112. Date and name composition differ. The purge removed
up to 41 additional clips in one-name folds. Its effect varied by
mask. For 5561+5727 false issues rose from 21 to 34.

## Why did purging help when both 5560 and 5561 were absent?

Before purging, weighting increased correct answers from 67 to 68 and
false issues to 5130 from 38 to 39. Both fits made 43 false issues.
Purging the weighted fit reduced false issues from 43 to 20 of 111, correct
answers from 68 to 55 of 79. Of the 43 and 20 false issues, 39 and
18 went to 5130. Only three of its 16 references remained. In the
[post-score control d8cd6f357](id-pcmfolds-control-plan.md) we matched
the number retained per training label and date by random thinning.
Use the same random key per clip across all folds in each draw.
The [199 draws](id-pcmfolds-control.txt) gave median block false
23.81% (range 0–61.19%) and correct coverage 56.86%. Four matched or
improved both purge rates (17.26% false and 68.63% coverage). This
meets the exploratory rarity check. Different reference choices can
produce large swings. The mask was selected after scoring and the
purge still fails the false-issue limit. Test the influence of which
5130 clips remain before attributing the difference to shared audio.

## Exhausting the 72 ways to keep three 5130 references

[Additional plan 7752127a6](id-pcmfolds-5130-plan.md) · [Grid](id-pcmfolds-5130.csv) · [Summary](id-pcmfolds-5130.txt)

Each selection uses one of 12 clips from February 1 and two of four
from February 2. Neither date is tested. For each combination refit
each fold with all other names held at either their purged or their
original membership. Among the 84 missing and 68 retained components
the following sensitivity depends on which 5130 examples remain.

| Other names | False range | Correct coverage range | Passing all three | Variance Feb 1 / Feb 2 / interaction |
|---|---:|---:|---:|---:|
| Purged |0–59.76%|32.84–70.59%|20/72|79.79% / 4.07% / 16.14%|
| All |6.55–66.79%|47.30–83.82%|2/72|70.38% / 5.60% / 24.02%|

The variance shares divide population variance of row and column
means by total grid variance in false rates. The February 1 choice
dominates even after dropping each test day (minimum 66.76% across
both backgrounds). In each grid three selections tied or beat the
unique unlinked set on both false rate and correct coverage, counting
that set itself. That set gave 17.26% false with other names purged
and 42.26% without purging them. Among the six choices using the one
unlinked February 1 example the mean false rates were 7.24% and
20.44% versus 26.05% and 41.06% over the other 66. Keeping unlinked
February 2 examples went in the opposite direction. One February 1
example cannot separate a clip effect from sharing. These are
dependent sensitivity fits. Selecting a passing subset would use
the test labels. A new enrollment day for 5130 would help assess
whether this degree of dependence on the reference set recurs.
Undefined daily rates appear as nan when the denominator is zero.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Optional first command rebuilds edges from the [#1399 inputs](id-pulse.md#replay).
All scoring scripts regenerate the decision table from the committed
edges and [features](id-pooledlag-features.csv).

```sh
python3 -IB experiments/id_pcmfolds_raw.py ../inputs
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_pcmfolds.py > ../blocks.txt
cmp ../blocks.txt experiments/id-pcmfolds-results.txt
python3 -IB experiments/id_pcmfolds_control.py > ../thin.txt
cmp ../thin.txt experiments/id-pcmfolds-control.txt
python3 -IB experiments/id_pcmfolds_5130.py > ../grid.txt
cmp ../grid.txt experiments/id-pcmfolds-5130.txt
git diff --exit-code -- 'experiments/id-pcmfolds*.csv'
```
