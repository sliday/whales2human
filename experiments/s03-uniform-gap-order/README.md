# T-229 follow-up · Gap order and uniform spectral codes

23 December 2026 · @SeiOkami with OpenAI Codex · [PR #2359](https://github.com/DenisSergeevitch/whales2human/pull/2359)
· [Frozen plan](https://github.com/SeiOkami/whales2human/blob/3a641ccd08851517e5eb6b8ca3f0f08d93cc4fa3/experiments/s03-uniform-gap-order/plan.md)
· [Parent](../../discoveries/s03-misfit-diagnosis.md)

**Inconclusive.** Ordered gaps yielded **0.5122 AUC** versus **0.5304**
for sorted gaps on 243 codas and 360 opposite-label pairs across 19 dates.
The equal-date gain was −0.0182 (95% date bootstrap interval −0.1232 to
+0.0805). The interval includes the planned gain of +0.05, and
omitting 10 April changes the point estimate to +0.0105.
The interval extends about 0.10 AUC in either direction from the estimate,
so these dates offer limited power to detect a +0.05 gain under the rule
that the lower endpoint must exceed zero.

## Comparison

The target distinguishes completed codas whose marks are all `a` from
those whose marks are all `i` in Gašper Beguš's
[S03 Galápagos catalogue](../../SOURCES.md#s03-galapagos-codas).
The baseline uses the log geometric mean gap and every centered log gap,
sorted by size, with quadratic terms. The second model also uses the
centered gaps in recorded order. Both ridge models train on other dates
and fit separately for each click count. The comparison grants the
baseline the whole gap multiset and the absolute tempo. Rank opposite-label
calls inside each date and click count. Dates count equally and each date's
pairs share its weight. Completed boundaries and labels come from the
catalogue. This is an offline comparison on dates previously used for
[T-560](../../theories/failed/prefix-mix.md) and
[T-639](../../theories/current/spectral-step.md).

Of 687 rows, 87 fell outside the complete 3–7-click gap rule, and 251
failed the uniform-code eligibility screen. There were no invalid or
repeated keys or repeated same-date gap vectors. The remaining 349 rows
contained 129 `a` and 220 `i` labels. A single label within a date and
length prevented scoring 97 rows, and the training coverage rule
prevented scoring nine more. There were no ties in any primary panel.

| Date | Calls | Opposite-label pairs | Sorted wins | Ordered wins | Reversed test wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023-02-15 | 15 | 16 | 4 | 7 | 7 |
| 2023-02-16 | 8 | 6 | 3 | 2 | 4 |
| 2023-02-17 | 4 | 3 | 3 | 3 | 2 |
| 2023-02-20 | 6 | 5 | 1 | 1 | 1 |
| 2023-02-21 | 3 | 2 | 2 | 2 | 1 |
| 2023-02-22 | 12 | 11 | 4 | 6 | 3 |
| 2023-02-23 | 5 | 4 | 3 | 1 | 2 |
| 2023-03-24 | 9 | 6 | 5 | 5 | 6 |
| 2023-04-08 | 23 | 46 | 20 | 23 | 30 |
| 2023-04-09 | 18 | 40 | 24 | 28 | 17 |
| 2023-04-10 | 13 | 15 | 10 | 2 | 3 |
| 2023-04-11 | 15 | 21 | 2 | 11 | 3 |
| 2023-04-13 | 11 | 15 | 6 | 5 | 6 |
| 2023-04-29 | 15 | 25 | 13 | 21 | 9 |
| 2023-04-30 | 10 | 24 | 13 | 11 | 16 |
| 2023-05-01 | 20 | 36 | 19 | 17 | 26 |
| 2023-05-02 | 12 | 13 | 10 | 9 | 10 |
| 2023-05-03 | 25 | 48 | 10 | 7 | 12 |
| 2023-05-04 | 19 | 24 | 10 | 8 | 8 |

On 10 April, correct rankings fell from 10/15 with sorted gaps to 2/15
with order. On 11 April the ordered fit
rises from 2/21 to 11/21. Omitting 11 April gives the smallest point
estimate, −0.0430. The date with the most pairs, 3 May, contributed 7/48
correct ordered rankings against 10/48 sorted ones. The ordered model
improved six dates, tied four and worsened nine. Pooling pairs gives 169/360 versus 162/360,
a gain of +0.0194. The planned date weighting gives each recording day the same
influence.

Reversing only the test sequences for the fitted ordered model gave
0.4824 AUC. Rounding intervals to 1 ms before refitting gave 0.5195
ordered versus 0.5289 sorted (gain −0.0095). Both checks keep the primary
verdict. A separate CSV reader and augmented least-squares fit reproduced
all date counts, AUCs, bootstrap endpoints and date omissions in the
original-precision and rounded panels. No rules changed after scoring.

## Post-scoring sensitivity to training weight scale

The frozen plan gives each training date equal total case weight and
specifies a ridge penalty of 0.05. It leaves the sum of the training
weights unspecified. The published scorer and checker make the weights
sum to one in each fold. [@sergey-nechaev's review](https://github.com/DenisSergeevitch/whales2human/pull/2359#issuecomment-8017685133)
replayed the fit with a total weight of one for each training date.

With D training dates in a fold, that choice multiplies the weighted
squared error by D. With the numerical penalty still 0.05 it is
equivalent to using a penalty of 0.05/D with the original normalization.
Weighted standardization and test-date averaging stay the same. An
augmented least-squares replay checks the equivalence in each fold and
recomputes the original date bootstrap on the same 19 dates and 360
pairs.

| Training weights sum to | Ridge penalty | Sorted AUC | Ordered AUC | Gain | 95% date interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| One overall (published) | 0.05 | .530386 | .512217 | −.018169 | −.123179 to +.080476 |
| Number of training dates | 0.05 | .521564 | .568938 | +.047375 | −.031577 to +.130021 |
| One overall | 0.5 | .569029 | .552954 | −.016075 | −.101806 to +.069253 |
| One overall | 0.005 | .514250 | .546428 | +.032179 | −.063243 to +.121789 |
| One overall | 0.0005 | .556895 | .595861 | +.038966 | −.044394 to +.129104 |
| One overall | 0.00005 | .567860 | .610705 | +.042846 | −.055507 to +.151628 |

The sign of the estimated gain depends on weight normalization and
penalty. Every interval includes both zero and +0.05. The registered
decision stays inconclusive, and the sensitivity does not select a new
primary fit.

```sh
python -I -X utf8 experiments/s03-uniform-gap-order/weight_sensitivity.py --input /path/to/codasp.galapagos.20260423.csv
```

## What the test can establish

A difference would concern the supplied automatic codes. The labels
depend on annotated clicks, and separating timing from sound path,
recording conditions or a whale's repertoire requires recordings with
independent annotations. Dates may include the same individuals.
A repeat in new caller-resolved recordings needs timing marked blind to
spectral class and spectra extracted independently. There is no
recipient response outcome in S03 for this test.

## Replay

Download the [2026 OSF CSV](https://osf.io/download/tgn2u/) outside the
checkout. Both commands check its SHA-256. Use Python 3.11.9 and NumPy
1.26.4 as in the replay here. The scripts set numerical thread counts
to one.

```sh
python -I -X utf8 experiments/s03-uniform-gap-order/score.py --input /path/to/codasp.galapagos.20260423.csv
python -I -X utf8 experiments/s03-uniform-gap-order/check.py --input /path/to/codasp.galapagos.20260423.csv
```

Expect 19 informative dates, 360 pairs, gain −0.018169 and verdict
`inconclusive`. The checker prints `OK: independent eligibility, all
date pair counts, AUC, intervals and omissions agree.` Add
`--diagnostics /path/to/private.json` to the scorer to obtain a private
list of all sorted and ordered primary pair misses and ties, exclusions
and abstentions. No source rows are included here. No separate dataset
license is apparent in the source record.
