# Updating references alone creates eight false names and prevents none

[T-2146](https://github.com/DenisSergeevitch/whales2human/pull/2146) · [Plan ea67c810c](id-frozenupdate-plan.md) · [Counts and omissions](id-frozenupdate-results.txt) · [2005 decisions](id-frozenupdate-decisions.csv) · [2007 transfer](id-frozenupdate-transfer.csv)

**Reject freezing.** With updated references, the previous scorer issued
29 false names in 115 missing trials versus 20 after refitting. Even
matching volume within each date and omission gave 17 versus 13 false
names with 36 versus 40 correct retained hits. Neither scorer cleared
the planned 10% false issue limit.

| Scorer | References | False /115 | Hits /157 | Wrong known | Answers |
|---|---|---:|---:|---:|---:|
| Previous | Previous |21|45|2|68|
| Previous | Updated |29|45|2|76|
| Updated | Previous |16|43|5|64|
| Updated | Updated |20|47|2|69|

Cross [#1538](id-verifier.md) scaling and fitted coefficients with
reference clips on [#2143](https://github.com/DenisSergeevitch/whales2human/pull/2143)'s
six 2005 test dates. Withhold each target ID before fitting or building
references. Compare all earlier dates to all except the latest earlier
date, retaining equal reference date weighting and the .80 gate.
The 157 retained controls reuse clips. The equal-volume comparison
takes the smaller answer count in each fold and ranks above-threshold
scores in each batch of missing and retained trials together.

Updating references first added eight false issues. Subsequent
refitting added seven and prevented 16, gaining 11 known hits and
losing nine. Updating the scorer first added six false issues and
prevented 11. Adding references then introduced five and prevented
one. The split depends on order. Refitting on updated references
lowered false issues after each query date omission by 3–9.

## A new name dominates one gallery

On Feb 2 with 5561 hidden, the frozen scorer using updated references
answered 5130 on all 11 clips. That accounts for seven false issues
and four correct arrivals, reported separately from common controls.
The fully updated scorer missed all four arrivals and misnamed one.

Across all adjacent earlier prefixes, freezing gave 77 false issues
in 351 repeated missing trials and 80 wrong names in 435 retained
controls. Of these, 47 missing issues and 78 retained errors named
5130 after the Feb 1 update. Dropping that update leaves 29 versus
28 false issues and 130 versus 129 retained hits for freezing versus
full updating. The apparent size of the difference depends heavily
on one enrollment.

## Outsiders on Feb 15, 2007

Repeat [the transfer test](id-verifier-transfer.md) without artificial
deletions on all seven adjacent steps. On final references the initial
Jan 23/26 scorer gave 6/13 false issues and the final scorer 3/13.
Keeping the lowest clip per audio component gave 6/12 and 3/12.
Both channels gave these counts on the same recordings. On the Feb 1
step, updating references alone gave 8/13 versus 2/13 with refitting.
On Feb 2, freezing gave 2/13 versus 4/13 with refitting. There are no
known controls in 2007. These reused, partly acoustic catalogue labels
cannot independently verify source identity.

## Replay

Follow [#1538 transfer](id-verifier-transfer.md#local-replay) for S01 and
S07 inputs including 777–816 (Sharma et al., Paradise et al. and DSWP,
CC BY 4.0). The pinned scripts are in this tree. Tested on Python 3.11,
NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_frozenupdate.py ../inputs | cmp - experiments/id-frozenupdate-results.txt
git diff --exit-code -- experiments/id-frozenupdate-decisions.csv experiments/id-frozenupdate-transfer.csv
```
