# Seven natural rerank choices depend on query anchors, one crosses .80

[Plan](id-markstress-plan.md) · [Every option](id-markstress-variants.csv) · [Ranges](id-markstress-queries.csv) · [Dates, labels, masks and omissions](id-markstress-summary.csv) · [Recount](id-markstress-results.txt)

For the 144 natural #2221 queries, all equally supported detection
sets give **89–96** possible correct forced choices after reranking.
The original choice gives 92. The first-stage winner has a narrower,
lower range of 69–74. Thus even the low endpoint for reranking
exceeds the high endpoint for the first stage on this panel. These
are per-query envelopes. Selecting favorable options would require
the answers. Training crops and gallery anchors were frozen.

| Forced decision | Changed | Original correct | Correct across all options | Could be correct |
|---|---:|---:|---:|---:|
| First choice |7|73|69|74|
| Rerank using shared dates |5|88|84|89|
| Rerank using all earlier dates |7|92|89|96|

Of the 33 ambiguous queries, 22 are labelled 5560 and 11 are 5561.
The leading pair changes twice. Four all-prior decisions change for
5560 and three for 5561. One is on Feb 1, three on Feb 3 and three
on Feb 17. Leaving one evaluation date out removes at most three
changes. Withholding all ambiguous cases retains 71 correct forced
answers among 111, versus 89 among 137 when requiring unanimity.

## Issued answers

**Only clip 230 on Feb 3 crosses .80.** The top score ranges from
0.7023 to 0.8046. The original decision withheld. One alternative
issues 5561 before replacement and the correct catalogue label 5560
after replacement. Requiring agreement always withholds this clip.

| Rule | Issued / 144 | Correct | Wrong known | Absent | Changed decision |
|---|---:|---:|---:|---:|---:|
| .80 first |43|32|3|8|1|
| .80 then replace |43|34|1|8|1|
| .80 and pair agrees |34|31|0|3|0|

Unanimity retains every original issued decision. Requiring a unique
detection set instead loses one correct answer per rule. The 12
natural arrival queries are all unambiguous. No anchor choice here
can repair the eight absent-name errors from the first two rules.

## Repeated omitted-gallery trials

In 305 diagnostic trials, 75 have multiple sets. Nine replacement
decisions change, all on Feb 3. Five concern a hidden label and
four concern enrolled labels. Original replacement gives 40 hits
and 20 absent errors, with six of the latter on naturally absent
queries. Unanimity gives 39 and 16. Single-set filtering gives
36 and 14. Removing Feb 3 leaves zero changed replacements.
These trials reuse clips and fitted models. They do not replicate
the natural arrival on other days.

## Replay

Use this checkout with [#2221](https://github.com/alitsvin/whales2human/tree/72e6cb5dc720b636fbfd242a615eecc3fb029f7b) at ../research-id-runoff and its input directory D at ../inputs.

The script reproduces the original [#2221](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoff.md)
fits and component weights from 72e6cb5dc, rebuilding only query
variables from each [markambiguity](id-markambiguity.md)
set at b5058e110. It verifies all 449 original score rows and
decisions. Calendar, cutoffs and chronological component exclusion
are unchanged. Seven-day date omissions summarize fixed predictions.
The 588 scored variants are dependent. These are catalogue labels.

Use raw S07 mono in D, [edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
at cfe16459a, Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn
1.7.2.

```sh
export OPENBLAS_NUM_THREADS=1
python -IB experiments/id_markstress.py ../inputs \
  experiments/id-markambiguity-sets.csv \
  ../inputs/id-pcmfolds-edges.csv \
  ../research-id-runoff/experiments | cmp - experiments/id-markstress-results.txt
git diff --exit-code -- 'experiments/id-markstress-*.csv'
```
