# Five labels accumulate robust history but only three return afterward

[Plan](id-markfuture-plan.md) · [Frozen grid](id-markfuture-grid.csv) · [Deficient label-day waits](id-markfuture-waits.csv) · [Counts](id-markfuture-summary.csv)

All three first usable returns under the robust criterion occur on
Feb 3, 2005, eleven calendar days after first observation. For 5130
and 5703 every available query falls before eligibility. They reach
the required history at the end of their last observed day. The
remaining follow-up cannot test a supported return.

## From first observation

The robust criterion requires two dates after deleting any one
PCM component. Earlier material is admitted only after a recording
day closes. Delays below count calendar days, with observation
ending Mar 2.

| Label | First | Acquired at day end | Days elapsed | Next grid day | First usable return | Missed clips, first + later |
|---|---|---|---:|---|---|---:|
| 5130 | Feb 1 | Feb 2 |1|Feb 3|Censored at 29 days|12 + 4|
| 5560 | Jan 23 | Feb 1 |9|Feb 2|Feb 3|22 + 17|
| 5561 | Jan 23 | Feb 2 |10|Feb 3|Feb 3|19 + 7|
| 5703 | Jan 23 | Feb 18 |26|Mar 2|Censored at 38 days|21 + 28|
| 5727 | Jan 23 | Jan 26 |3|Feb 1|Feb 3|16 + 8|

For 5703 the sole Jan 26 component prevents robust use on Feb 18.
The 26 new blocks from Feb 18 exceed the one additional block
needed at that point. All arrive too late for that day's 27 clips.

Requiring single-label PCM components and unique detector sets,
or the stricter single-clip PCM components with unique sets, leaves
5130 with one block on Feb 1 and two on Feb 2. Three blocks in two
days fail the requirement even though either count alone equals
the respective minimum. Acquisition remains censored at 29 days.
The other four acquisition dates are unchanged. Strict history
filters leave all original query denominators intact.

## From the first chronological evaluation day

On Feb 1, 5727 was ready. The four remaining labels were deficient.
Only 5560 and 5561 have any usable subsequent query. Relative to
Feb 1, 5560 reaches readiness at the end of that day, 5561 and
5130 after one day and 5703 after 17. Of 67 missed chronological
queries, 29 fall on Feb 1 and 38 later.

| Earlier support | All 231 missed | Later than first label appearance | Early 87 missed | Chronological 144 missed |
|---|---:|---:|---:|---:|
| One day |90|0|78|12|
| Two days |127|37|87|40|
| Two after any one block loss |154|64|87|67|

All three history screens produce these same miss totals. The
early panel lacks the original verifier fit, so passing a label
history test there need not permit a prediction. A missed query
means only a structural deficit. These counts do not estimate
accuracy or the real waiting time in unrecorded periods.

## Verification

Starting with #2221 gallery membership, rebuild #2141 components
from edges and read ties from [markambiguity](https://github.com/alitsvin/whales2human/blob/4db5d7aeb0440b69c4128848975459fa7e67697f/experiments/id-markambiguity.md).
The reconstruction was frozen at 70e7ba92d before comparison with
[markpotential](id-markpotential.md).
The 90 comparable states agree in dates, block counts, query counts,
ordinary and robust support, and minimum historical additions.
This is a forward replay on shared data. It supplies no independent
cohort and does not verify biological identities.

In the waits CSV, missing dates indicate right censoring and elapsed
fields then give observed follow-up. A zero acquisition delay means
that the starting day supplies the missing support at close.
Landmarks overlap and their missed counts must not be summed.

Use Python 3.11 with sibling pcmfolds at cfe16459a, markambiguity
at 4db5d7aeb and the included markpotential tables.

```sh
PYTHON=python3 sh experiments/id-markfuture-run.sh | cmp - experiments/id-markfuture-results.txt
git diff --exit-code -- 'experiments/id-markfuture-*.csv'
python3 -IB experiments/id_markfuture_check.py experiments/id-markpotential-cells.csv
```
