# A shared recording changes the depleted fit far more than the full fit

[Plan](id-markinfluence-plan.md) · [Component interventions](id-markinfluence-summary.csv) · [Changed queries](id-markinfluence-changes.csv) · [Ranges](id-markinfluence-results.txt)

**No one January 23 recording accounts for the February 1 collapse
from 14 forced rerank hits to one.** Deleting one of 55 January 23
components from the full training history leaves at least 11 hits.
Yet the already depleted fit can gain twelve by returning three
previously filtered clips from component 101. This sensitivity
depends on what else is in training.

## February 1

All 17 enrolled queries carry catalogue label 5560. The other
12 carry 5130, absent from earlier history. Each intervention
kept all prior label-date cells and both training pair classes.

| Changed clips by label | Interventions | Hits after change, min / median / max |
|---|---:|---:|
| Restore 5560 only |12|0 / 1.5 / 11|
| Restore 5560 with others |6|2 / 5.5 / 13|
| Restore other labels |5|0 / 0 / 1|
| Delete 5560 only |13|11 / 14 / 15|
| Delete 5560 with others |9|13 / 15 / 15|
| Delete other labels |33|13 / 14 / 16|

Restoring 101, 113 and 121 within component 101 adds 5561, 5560
and 5703 examples. It yields 13 hits, while clip 31 alone yields
11. Five restorations yield at least ten hits. The median across
all 23 restorations is two. Component 101 raises hit mass from
0.5 to 9 across 18 query components with one unit per component.
The leading pair changes only twice among 17 enrolled queries.
No enrolled query passes .80 after this restoration. All eight
thresholded calls and both agreement calls are on unknown 5130.
This is a change in forced discrimination with no usable gain in
correct issuance that day.

Deleting the entire 101 component from full history also takes
out 127, which survived the filter. It increases February 1 hits
from 14 to 15. Deleting 110 gives the largest net loss of three.

## Other dates and scope

For the 69 later queries whose original full fit chose 5560 and
5561, restoring component 101 to filtered history changes 38 hits
to 45. Feb 2 changes from one to two, Feb 3 from 24 to 30. Feb 7,
Feb 17 and Mar 2 have no net change. The earlier label pair may
change after intervention. Over 144 queries the total changes
from 73 to 92, gaining 21 and losing two. Deleting the entire
component from full history instead gives 91, gaining two and
losing three.

These are extremes among many correlated interventions on dates
already identified in [markfit](id-markfit.md)
and [markdrop](id-markdrop.md).
The changes combine history size, component weights, gallery
composition and two refits. They cannot be added or used to select
training clips. A shared PCM component can include multiple labels.
There is no independent evidence for a biological signature.

## Replay

As in [markdrop](id-markdrop.md), use sibling runoff at 72e6cb5dc,
markambiguity at b5058e110, [markfit](id-markfit.md) and the three
original input tables in ../inputs. Use Python 3.11, NumPy 2.4.6,
SciPy 1.17.1 and scikit-learn 1.7.2. The script confirms all
original and filtered natural calls. In the changes file each
pipe-delimited vector gives first, rerank, base, gate and top pair.

```sh
PYTHON=python3 sh experiments/id-markinfluence-run.sh | cmp - experiments/id-markinfluence-results.txt
git diff --exit-code -- 'experiments/id-markinfluence-*.csv'
```
