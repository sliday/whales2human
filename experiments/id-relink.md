# A later train recovered 47 of 64 earlier timing links

T-1612 · [Plan](id-relink-plan.md) at 54e8240a5 · [Trial records](id-relink.csv)

**Conditional result.** On 64 queries with a known early link and
at least one competing candidate, the late search recovered 47,
abstained on 17 and assigned none to a different candidate. Deleting
the reference option led to zero issues. There were only 18 distinct
within-file track pairs and no natural disappearance with competitors.
Earlier and later timing agreement is a repeatability measure, not a
verified whale identity.

## Method

[#1600](https://github.com/DenisSergeevitch/whales2human/pull/1600)
estimated a −51 s correction from six recording pairs and transferred
a chosen lag to later clicks. [#1608](https://github.com/DenisSergeevitch/whales2human/pull/1608)
tried to recover links from spectra and had trouble rejecting absent
candidates. Here the second search receives fresh pulse times and
the coarse correction. It does not get the earlier lag or pairing.
Candidates are unordered for the decision. Track IDs are local lookup
keys.

Divide each file pair into nine 20 s windows. Form hidden links using
AMAR384 seconds [2,7) and AMAR705 [0,10), removing collisions. The
earliest queried matching time on 705 is 11.02−2−0.005 = 9.015 s,
after the latest 7+2+0.005 = 9.005 s possible early match.
The blind search uses [11.02,16) against [9.01,19). It requires
five query marks and three per candidate, searching ±2 s at 1 ms
spacing. Each query mark contributes at most one hit within 5 ms.
The winning track must match at least four and 70% of marks, with
two more hits than the runner-up. Multiple query marks could use
the same candidate mark if tightly spaced. The pipeline uses offline
track grouping on both recorders.

## Results

Of 86 collision-free early links in 14 transfer recording pairs, eight
lacked query marks and 14 had no competitor. All remaining 64 had
the earlier partner among their late candidates. Eight file pairs
contributed. Reversal reverses the order of gaps in the query, keeping
its first and last times and total count.

| 2019 | Trials | Recovered | Abstained | Reversal hits |
|---|---:|---:|---:|---:|
| Oct 30 |19|11|8|0|
| Oct 31 |25|21|4|1|
| Nov 2 |2|1|1|1|
| Nov 5 |18|14|4|1|
| Total |64|47|17|3|

All planned thresholds passed. Recovery was 73.44%, up 68.75 points
over reversal and 61.54–73.33 points omitting each date. Removing
the two-hit lead requirement changed no decisions. Median absolute
lag difference from the hidden early match was 1 ms, maximum 8 ms.
The first observation of each pair gave 14/18 versus 2/18 reversed.
On the six clock-screen file pairs considered separately, only two
contributed. Six of eight links were recovered, three of four first
occurrences, no wrong or masked issues. A [separate enumeration](id_relink_recount.py)
from the same cached marks reproduced the [primary counts](id-relink-recount.txt).
It does not check the upstream extraction. Overlapping recordings and
repeated tracks cannot be counted as independent animals.

## Post-score challenges

[Selection checks](id-relink-controls.txt) frozen at 3c6967c46.
Replacing each target window by each of the other eight windows
in its recording led to 1/512 issues, all lists nonempty. This tests
wrong-time alignment and can include the same physical animal.
Removing one mark at a time from the query gave 67.17% mean
recovery, with 40/64 always correct. Deleting a reference-side
mark gave 68.45% and 39/64. Each trial has equal weight across
its possible deletions. Neither produced a wrong issue.

**The early-reference filter matters.** Across all 187 late queries
with at least two candidates, 71 received a suggestion and **24 had
no usable early reference**. There were four excess selections of
a candidate already chosen in that window. Thus 47/47 cannot be
extrapolated to the full stream.

[Later and reciprocal checks](id-relink-confirm.txt) frozen at 1100a1149.
Of 47 reference-backed suggestions, 29 selected the same track one
block later, eight abstained, five ended, four lacked query marks
and one had a missing target. Reversing recorder roles confirmed
42, with four abstentions and one short query. Of 24 unchecked
suggestions, ten recurred one block later, eight abstained, three
ended and three lacked query marks. Twelve pointed back, eleven
abstained and **one pointed to a different track**. These checks
also use timing and cannot certify the unverified cases.

## Replay

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
and the #1060, #1152 and #1600 analyses. Use the
[pinned #1600 checkout](https://github.com/alitsvin/whales2human/tree/c14b613eaa10c27ad0e2dc7a7128647687c0b849/experiments)
at ../research-id-twoarrays. Follow its id-twoarrays-replay.md for
the original 40 recordings and caches. Omit the automatic-only files.
From this repository root with Python 3.11 and NumPy 2.3.5 run

```sh
src=../research-id-twoarrays/experiments
data=../inputs/twoarrays
python3 -IB experiments/id_relink.py "$src" "$data" ../inputs/relink.csv
cmp ../inputs/relink.csv experiments/id-relink.csv
python3 -IB experiments/id_relink_controls.py "$src" "$data"
python3 -IB experiments/id_relink_confirm.py "$src" "$data"
```

The separate recount needs the #1600 manifest and track caches only.
It enumerates early lags directly, accumulates later votes by grid
index, and rebuilds all candidate lists without importing either
study's scorer. The first occurrence is per file and track pair.
An empty natural disappearance group has no rows.

```sh
python3 -IB experiments/id_relink_recount.py "$src/id-twoarrays.csv" "$data" > ../inputs/relink-check.txt
cmp ../inputs/relink-check.txt experiments/id-relink-recount.txt
```
