# A third label changes both scores through the shared verifier

[Plan 90813e114](id-pcm207-plan.md) · [Stages](id-pcm207-stages.csv) · [Feature exchanges](id-pcm207-swaps.csv) · [Date counts](id-pcm207-counts.csv)

**Only removing 207 from verifier training changed the two decisions
in reduced histories.** Both February 3 queries carry label 5561.
All eight stage combinations in each background ranked 5560 first
and 5561 second. Clip 207 belongs to 5130. Its gallery removal changed
only the 5130 score. The finalists' direct classifier never uses it.
The shared verifier learns from cross-date pairs involving 5130 as
well as the finalists. Its scale and coefficients can therefore change
both finalists' scores even when their own examples are untouched.

| Other clips excluded | 213 leader score with → without 207 | 219 leader score with → without 207 | Direct P(5561), 213 / 219 | Wrong agreement calls |
|---|---:|---:|---:|---:|
| None |.7663 → .7964|.8005 → .8478|.0811 / .5668|0 → 0|
| 22 outside pcmfour |.7709 → .8055|.7985 → .8570|.0846 / .4542|0 → 2|
| All other 25 |.7724 → .8239|.7749 → .8657|.0600 / .2517|0 → 2|

Only six and nine removals respectively predate these queries.
On intact background 213 stays below .80 and 219 lacks direct
agreement. All fits retained support. The stage CSV codes exclusion
as 1 in verifier, gallery and direct order.

## Same counts, different features

Keep the gallery and direct fits unchanged. Exclude 207 from verifier
training and put its features in the slot of another 5130 clip from
February 2 of the same 1+1+3 type. The three alternatives are 204,
206 and 208, with 208 already excluded in the 25 background.
The two reduced histories thus give five exchanges per feature set.

| Features transferred from 207 | 213 wrong calls | 219 wrong calls |
|---|---:|---:|
| Normalized gaps alone |5/5|5/5|
| Autocorrelation and peak alone |0/5|0/5|
| All 40 |0/5|0/5|

Every avoided error became an abstention. On intact background all
three alternatives and feature sets retain abstention. Counts by day
and name are fixed across exchanges. In the 22 background, for example,
5560 and 5561 have 21 and 18 clips on January 23, 15 and zero on
February 1, zero and seven on February 2. That imbalance alone cannot
explain the exchange contrasts. The different backgrounds also vary
in composition, so their differences cannot be attributed to counts
alone. Partial exchanges are synthetic. Five overlapping comparisons
on two previously selected cases cannot establish a general acoustic
identity signal or distinguish source from recording effects.
A further diagnostic could separate peak lag from profile shape.

## Replay

S07 boat recordings joined to S01 catalogue labels, credit Paradise
et al., DSWP and Sharma et al. [Sources](../SOURCES.md). Python 3.11.6,
NumPy 2.4.6 and scikit-learn 1.7.2. The script adapts mark161 and
uses #2221 72e6cb5dc, pcmexclusive b7944d50e and pcmfour f013519f2.
Inputs include #2141 edges, #2215 witnesses and #2218 shortlist
decisions. Endpoints reproduce pcmfour. For every whole-vector swap
the original #2221 verifier independently reproduces all scores to
1e-10 when dropping the donor instead and using the same reduced
donor gallery on both sides of that check.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcm207.py ../inputs ../research-id-runoff/experiments experiments/id-pcmexclusive-clips.csv experiments/id-pcmfour-focus.csv
git diff --exit-code -- 'experiments/id-pcm207-*.csv'
```
