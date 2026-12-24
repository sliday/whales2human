# Removing both endpoints preserves three newcomer errors and adds two enrolled errors

[Plan 6c5856df3](id-pcmpurge-plan.md) · [Decisions](id-pcmpurge-decisions.csv) · [Training counts](id-pcmpurge-history.csv) · [Results by day, omission and ID](id-pcmpurge-summary.csv)

All three original .80 agreement errors for first-day 5130 on February 1
remain after removing both sides of 13 unavoidable collisions and
refitting. Clip 185 receives 5561, clips 187 and 192 receive 5727.
With all 34 possible endpoints removed, clip 185 loses direct agreement
(probability for 5561 falls from .733 in the 26 refit to .297).
Both full refits newly misname 5561 clips 213 and 219 as 5560 on
February 3. Gallery edits alone introduce neither error.

| Natural agreement | Hits / errors on 144 | Withdrawn / added vs original | Hits / errors on common 114 |
|---|---:|---:|---:|
| Original |31 / 3|0 / 0|31 / 3|
| Gallery 26 |33 / 3|0 / 2|32 / 3|
| Refit 26 |35 / 5|1 / 7|34 / 5|
| Gallery 34 |32 / 3|0 / 1|31 / 3|
| Refit 34 |35 / 4|2 / 7|34 / 4|

Withholding flagged queries separately removes 24 or 30 natural slots,
leaving 120 or 114. At 26 all agreement counts survive withholding.
At 34 both edited arms lose one correct call on 256. No fold lost
candidate support. Both refits withdraw the correct call on 307.
On common support dropping February 3 removes both added errors and
the entire net hit gain. Dropping February 1 removes all newcomer
errors. Forced direct hits on 144 stay at 92 in both refits despite
seven and five switches respectively.

On 305 repeated single-mask slots original agreement has 38 hits,
13 hidden and three natural errors. Both refits give 39 hits, 11 hidden,
three natural and two enrolled errors, withdrawing three calls and adding
four. Both gallery edits lose one hit without changing error counts.
Withholding removes 60 or 78 slots. On the common 227 both refits give
34 hits and 13 errors versus 32 and 12 intact. Masks reuse clips.

This exploratory sensitivity cannot isolate the effect of peak reuse
from training sample loss. Compare matched deletions within date and
label next. Catalogue labels on S07 boat recordings joined to S01
cannot certify emitters or support a deployment claim. Credit Paradise
et al., DSWP and Sharma et al. [Sources](../SOURCES.md).

## Replay

Python 3.11.6, NumPy 2.4.6 and scikit-learn 1.7.2. Use pcmoffset
b83553b41, pcmexclusive b7944d50e, #2141 edges and [#2221](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoffmask.md) at 72e6cb5dc.
The optional cross-check also reads #2218 shortlist decisions and
#2215 frontier witnesses from the inputs directory. Intact decisions
match all 449 original slots. The original routines independently
reproduce all 898 refit leaders, runners-up, top scores and direct
probabilities within 1e-12 and every agreement decision.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
P=experiments
python3 -IB experiments/id_pcmpurge.py "$P/id-pcmoffset-pairs.csv" "$P/id-pcmexclusive-clips.csv" ../inputs/id-pcmfolds-edges.csv ../research-id-runoff/experiments/id-runoffmask-decisions.csv
python3 -IB experiments/id_pcmpurge_check.py ../inputs ../research-id-runoff/experiments "$P/id-pcmexclusive-clips.csv"
git diff --exit-code -- 'experiments/id-pcmpurge-*.csv'
```
