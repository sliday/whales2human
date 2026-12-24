# Stable offers beat daily thinning but lose every late hit

[Plan 5a4eb18d8](id-offerstable-plan.md) · [Code](id_offerstable.py) · [Queries](id-offerstable-queries.csv) · [1,573 refits](id-offerstable-trace.csv) · [Coverage and losses](id-offerstable-summary.csv) · [Exact allocation comparisons](id-offerstable-comparisons.csv)

On 2,676 named S01 calls, deleting each gallery date in turn and
requiring the same #2333 offer after every refit retains **55 hits
and 18 errors**. Precision rises from 39.9% to 75.3% while coverage
falls from 15.36% to 2.73%. All 55 hits are historical. The only
two surviving 2014–16 offers are wrong. Neither 6070 on March 19,
2015 nor 5151 on March 31 has a matching earlier template.

| Cumulative condition | Offers | Right | Wrong known | Missing template | Expected right at daily budget |
|---|---:|---:|---:|---:|---:|
| Original | 411 | 164 | 67 | 180 | 164 |
| Winner on two dates | 200 | 105 | 41 | 54 | 103.18 |
| Also retain a rival on every deletion | 129 | 82 | 38 | 9 | 80.97 |
| Also stable geometry | 73 | 55 | 13 | 5 | 48.44 |

The first step loses 211 offers, the second 71. For 5586 on March
2, 2015 these two steps remove 102 and 36 wrong offers respectively.
None of those 138 errors tests geometric stability. Excluding that
day leaves 164/273 original and 55/73 stable hits on 2,343 calls.
Across 1,066 open queries nine offers pass support and five survive
geometry. The three early surviving open errors are 5561 on March 3,
2010.

## Incremental value of geometry

Of 56 failures after support checks, 48 fall outside the radius in
at least one refit without ever issuing another name, one switches
only and seven exhibit both. No ties occur. These losses include 27
correct suggestions, 25 wrong enrolled and four open errors.

Uniformly keeping the same number per query date **from the 129
support survivors** gives 49.94 expected hits and 5.12 open errors.
Only eight dates permit different hit counts. Convolving exact
hypergeometric counts gives an inclusive upper tail of 0.00761
for 55 hits, unchanged without March 2. This clears the planned
comparison, with little improvement on missing names. It measures
random allocation on fixed calls. Repeated calls are dependent.

[Post hoc concentration check 02770f362](id-offerstable-concentration-plan.md)
finds 34 hits on 5562 and 15 on 5722. Without 5562 the gain falls
to 21 vs 19.31 expected (tail 0.226). Without February 11, 2010
it falls to 35 vs 33.44 (0.251). These exclusions retain fitted
forecasts. They provide no assurance of transfer.

Unlike the audio #2130 and #2142 screens, this refits daily means
and rival radii on the supplied unit/type/count catalogue. No missing
name is artificially deleted. Reused [S01](../SOURCES.md#s01-dominica-dialogues)
labels from Gero and colleagues cannot establish physical identity.

Run `python3 -IB experiments/id_offerstable.py ../inputs`.
