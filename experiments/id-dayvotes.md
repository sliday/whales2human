# The two-day confirmation advantage depends on Feb 3

[T-2145](https://github.com/DenisSergeevitch/whales2human/pull/2145) · [Plan 110def0b1](id-dayvotes-plan.md) · [Counts and omissions](id-dayvotes-results.txt) · [Decisions and daily scores](id-dayvotes-decisions.csv)

**Reject the rule.** On the latest past-only galleries of
[#2143](https://github.com/DenisSergeevitch/whales2human/pull/2143)
two-day confirmation saved two false names at equal volume. Omitting
Feb 3 erased the advantage. False acceptance reached 12/115 (10.43%),
over the 10% limit. Correct coverage was 31/157 (19.75%), below 25%.
Known precision was 31/32.

| Gallery | Original | Two dates | Matched volume |
|---|---:|---:|---:|
| Latest past only |20 / 47 / 2|12 / 31 / 1|14 / 29 / 1|
| Without latest past day |21 / 45 / 2|14 / 23 / 2|16 / 21 / 2|
| Other dates, single omission |20 / 143 / 2|16 / 135 / 1|16 / 135 / 1|
| Other dates, double omission |43 / 67 / 0|34 / 65 / 0|38 / 61 / 0|

Cells give missing named / known correct / known wrong. The past-only
rows share 115 missing queries and 157 repeated known trials on six
dates. The last two rows reuse future dates as diagnostics on
[#1538](id-verifier.md) (190 missing, 393 known) and
[#2138](https://github.com/DenisSergeevitch/whales2human/pull/2138)
(111 missing, 79 known).

## What the extra requirement changes

Hide each target across training before fitting #1538. Require the
original unique winner at .80 to reach .80 on at least two separate
reference dates, averaging pair scores within each. No retry. Of 157
known controls, 150 had two dates for their true label. All 25 vetoed
winners had two or more dates but insufficient scores. Confirmation
retained 5/10 original hits for 5560, 5/9 for 5561, 20/27 for 5703 and
1/1 for 5727. Of four separately evaluated 5130 arrivals the original
misnamed one and confirmation withheld all four.

Match the 44 confirmed answers using the top original scores within
each date and omission. This batch comparison changed 16 decisions
across just three of 12 folds. Without Feb 3 both policies gave six
false names and 22 correct retained names. Feb 18 supplied 20 of the
31 confirmed hits, all 5703.

Compared with the preceding gallery, confirmed answers introduced
six false names and prevented eight. Known hits gained 16 and lost
eight. The two dates share a fitted model, and the same clips appear
in multiple comparisons. Catalogue labels partly depend on acoustics.
These checks cannot establish independent caller identity.

## Replay

Follow [#1399](id-pulse.md) for S01 and S07 inputs (Sharma et al.,
Paradise et al. and DSWP, CC BY 4.0). Tested on Python 3.11, NumPy
2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. Parent logs go to stderr.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_dayvotes.py ../inputs | cmp - experiments/id-dayvotes-results.txt
git diff --exit-code -- experiments/id-dayvotes-decisions.csv
```
