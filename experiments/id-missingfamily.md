# Removing 5560 and 5561 together still yields 43 false names

[T-2138](https://github.com/DenisSergeevitch/whales2human/pull/2138) · [Plan 3116e55c5 and diagnostic d9995c8c0](id-missingfamily-plan.md) · [Results and date omissions](id-missingfamily-results.txt) · [Decisions](id-missingfamily-decisions.csv) · [Reduced gallery](id-missingfamily-reduced.csv)

**Reject the paired exclusion rule.** Refit [#1538](id-verifier.md)
on every other date after removing both names from all dates. This
avoids [#2136](https://github.com/DenisSergeevitch/whales2human/pull/2136)'s
discrete rank cutoff. Of 111 excluded queries, 43 (38.74%) got a name.
Of 79 still enrolled, 67 were named correctly and 12 withheld. The 100%
precision on retained labels falls to 67/110 in this artificial mixture.

| Removed | False / excluded | Right / retained | Wrong retained | Equal-weight false | Matched control |
|---|---:|---:|---:|---:|---:|
| 5560 + 5561 |43/111|67/79|0|35.38%|31.96%|
| 5560 + 5703 |16/115|34/75|0|15.96%|15.20%|
| 5560 + 5727 |33/96|70/94|0|34.69%|17.73%|
| 5561 + 5703 |8/94|31/96|1|16.26%|23.72%|
| 5561 + 5727 |20/75|55/115|4|27.18%|30.15%|
| 5703 + 5727 |4/79|0/111|4|4.38%|15.09%|

Average within dates, then across dates per label, then equally over
excluded labels. Controls remove the same true name plus either
nonpartner. For 5560 + 5561 the control minus observed difference
ranges from −12.75 to +11.37 percentage points after dropping a test
date from summaries. Only Jan 23 or Feb 3 removal makes it positive.
None of the six deletions met both false issue and retained hit limits.

## Intact gallery and uneven support

The 190 queries cover six 2005 dates. 5560 and 5561 appear on four and
three scored dates, 5703 and 5727 on three and five. The two sides
overlap on Jan 23, Feb 3 and Feb 7. Only 7/111 adult queries got a name,
five on the right side, compared with 56/79 on the other side, all
correct. Combining 5560 and 5561 gives 61/63 correct binary decisions,
up from 60 exact hits. The other two partitions give 62 and 60 binary
hits. All three exact errors were on Feb 17, when only adults were
tested. High pooled precision hides the near absence of adult hits.

## A fifth training ID matters

5130, enrolled from 16 clips on two untested dates, drew 16 errors
from 5560 and 22 from 5561. Refit without 5130 post hoc and 24/111
excluded queries still got a name. Retained hits were 66/79. Equal
false rates changed to 23.98% versus 70.82% for controls. Both the
learned scorer and available names changed. Dropping a competing ID
cannot establish specificity or meet the original 10% limit here.

These reused, partly acoustic catalogue labels and overlapping tests
cannot verify caller identity independently. Two labels grouped for
scoring need not share kinship or any perceptual category.

## Replay

Follow [#1399](id-pulse.md) for S01 and S07 inputs (Sharma et al.,
Paradise et al. and DSWP, CC BY 4.0). Tested on Python 3.11, NumPy
2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. Parent logs go to stderr.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_missingfamily.py ../inputs | cmp - experiments/id-missingfamily-results.txt
git diff --exit-code -- experiments/id-missingfamily-decisions.csv experiments/id-missingfamily-reduced.csv
```
