# Agreement leaves 18 false offers on two clips

The [planned agreement test](id-audioguardconsensus-plan.md) fails.
On 1,021 commonly searchable slots, both methods issue the same
name 85 times. **67 are hits and 18 are outsider errors.** The
15 additional double issues disagree and are withheld. Agreement
eliminates wrong member assignments, but random thinning of the
interval guard alone yields slightly fewer expected outsider issues.
All common slots come from February 3.

| Rule on common support | Issues | Hits | Member errors | Outsider errors |
|---|---:|---:|---:|---:|
| Agreement |85|67|0|18|
| Height, random |85|56.48|8.77|19.74|
| Height, lag distance gap |85|59.06|6.35|19.59|
| Guard, random |85|64.25|3.19|17.56|
| Guard, lag distance gap |85|65.49|0|19.51|
| Height, all |155|103|16|36|
| Guard, all |213|161|8|44|

Fractional outcomes are exact expectations under uniform thinning
or randomized ties at the daily boundary. The gap is the runner-up
distance minus the winning distance in lag samples. Boundary ties
cover 17 height issues and 129 guard issues. Neither alternative
uses the test labels for selection. The daily quota is retrospective.

## How many separate errors?

All 67 hits come from clips 237–240 (17, 17, 17 and 16).
Clip 256 produces 13 errors and clip 257 five. The 18 errors
use 13 distinct earlier pairs but just seven earlier PCM components.
At most three can avoid repeated reference components and **two**
can avoid reuse across all roles. These are upper bounds on separate
recordings. No independent day repeats the result.

Removing 256 and recomputing the quota gives 67 hits and five
outsider errors in 72 agreement issues versus 68.57 and 3.43 by
guard gap. The other 18 single-query omissions favor agreement
over guard gap for both metrics. Agreement beats random height
thinning on both metrics in all 19 omissions.

On the 20 unmixed common slots all methods make the same 13 issues.
Five hits use clip 216 and eight outsider errors use 241–244.
Both earlier pairs share a reference component, leaving at most
one disjoint error. All 34 calibrated unmixed slots still yield
those same agreement decisions.

## Missing searches and replay

Of 1,753 calibrated broad slots, 732 cannot run the guard, including
all 70 February 7 slots. Agreement withholds all of them. With all
slots included it holds 915 members and 753 outsiders versus 543
and 393 on common support. Equal quotas on all slots include a zero
quota for February 7. A new comparison needs multiple supported
dates and distinct reference recordings.

[Code](id_audioguardconsensus.py) · [Policies and query omissions](id-audioguardconsensus-summary.csv) · [Error reuse](id-audioguardconsensus-errors.csv).
Clip rows report each contribution to a daily policy. The quota
column there counts agreements for that clip only. Daily controls
may allocate different numbers to that clip.

The replay checks audioguardreject 0d75c01c7 offers against recomputed
lag decisions and verifies agreement packing by independent enumeration.
It uses the same [S07](../SOURCES.md#s07-wham-clips) and
[S01](../SOURCES.md#s01-dominica-dialogues) materials from the Dominica
Sperm Whale Project via Paradise et al. and Sharma et al. Catalogue
agreement cannot certify the emitting individual.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardconsensus.py ../inputs
```
