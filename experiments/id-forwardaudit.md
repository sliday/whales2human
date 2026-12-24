# A gallery update creates nine false names and prevents ten

[T-2143](https://github.com/DenisSergeevitch/whales2human/pull/2143) · [Plan fda31fae9 and diagnostic 8c6164fbb](id-forwardaudit-plan.md) · [Counts and omissions](id-forwardaudit-results.txt) · [Paired decisions](id-forwardaudit-decisions.csv) · [Order check](id-forwardaudit-order.csv)

**No stable increase.** Compare the same 115 clips on six future
dates from Feb 2 through Mar 2, 2005. Withhold the true label from
all training dates, refit [#1538](id-verifier.md) at .80 using only
earlier days, and compare with withholding the latest earlier day too.
Unlike [transfer](id-verifier-transfer.md), both galleries face the
same deliberately absent labels.

| Hidden label | Queries | Older false | Updated false | New | Prevented |
|---|---:|---:|---:|---:|---:|
| 5560 |45|2|9|8|1|
| 5561 |33|19|11|1|9|
| 5130, 5703 and 5727 |37|0|0|0|0|
| Total |115|21|20|9|10|

One 5561 query changed from one wrong name to another. Without the Feb 3
test date false issues rise from 4 to 6 on 68 queries. Equal weight
across dates within each label and then across labels yields +0.09
percentage points overall. Four hidden 5130 clips had no prior examples
before the update. All four were withheld twice.

The 157 retained controls repeat clips under different masks. Correct
names rose from 45 to 47 (11 gained and 9 lost), with two wrong names
each time. Four other controls acquired their true label only in the
updated gallery. All were withheld before and one misnamed afterward.

## A single update drives the repeated comparisons

Across all 351 adjacent-prefix comparisons of the same 115 queries,
false issues rose from 29 to 48 and correct retained names from
145 to 178 of 435. Remove the Feb 1 update and false issues tie at
28/236. Dropping query dates alone misses this dependence.

Feb 1 added 17 clips of returning 5560 and 12 of new 5130, subject to
each mask. It was the only enrollment after the first two dates. On
all 115 later hidden queries, reusing Jan 23 and 26 as the starting
gallery, false names went from 1 to 26 after adding 5560 and then to 20
with 5130. Reversing the order post hoc gave 1 to 0 to 20. Both orders
ended with 20 of 33 hidden 5561 queries named 5560. Retained hits went
from 14 to 49 of 157, via 38 or 17 respectively. In the primary
comparison only Feb 2 directly tests this update (0 to 1 false in 11).

Adding examples of a returning name can create false matches under
refitting. These reused clips cannot separate changes to fitting and
reference scores, establish a general effect of new names or verify
caller identity independently of partly acoustic catalogue labels.

## Replay

Follow [#1399](id-pulse.md) for S01 and S07 inputs (Sharma et al.,
Paradise et al. and DSWP, CC BY 4.0). Tested on Python 3.11, NumPy
2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. Parent logs go to stderr.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_forwardaudit.py ../inputs | cmp - experiments/id-forwardaudit-results.txt
git diff --exit-code -- experiments/id-forwardaudit-decisions.csv experiments/id-forwardaudit-order.csv
```
