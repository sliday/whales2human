# No natural two-day agreement call survives every component refit

[Plan](id-markdays-plan.md) · [Query outcomes](id-markdays-queries.csv) · [Deletion diagnostics](id-markdays-events.csv) · [Dates and omissions](id-markdays-summary.csv) · [Totals](id-markdays-results.txt)

The original 28 calls comprised 27 hits and one error on 144 natural
queries. **Requiring stability loses every call.** The 24 hits on Feb 18
all require component 161 to retain a second date for 5703. Omitting
only that deletion from the unanimity requirement preserves 23 calls,
all on that one label and day. There is no positive equal-volume
comparison on natural queries at zero coverage.

## What breaks the confirmation?

Among 3,859 dependent component deletions on the 28 calls, 36 break
the original decision. Count first failures in the planned order.
24 lose a required date. Nine lose the second daily score while
retaining all dates. One each fails through ranking, the .80 mean
threshold or the direct comparison.

| Date | Original | Failure examples |
|---|---|---|
| Feb 1 | One error | Clip 187 loses a daily confirmation on removal of 70 or 155 |
| Feb 3 | One hit | Clip 221 loses a daily score on 158 or 206 and agreement on 72 |
| Feb 7 | One hit | Clip 276 loses mean threshold on 110 and daily confirmation on 210 |
| Feb 17 | One hit | Clip 307 changes rank on 242 |
| Feb 18 | 24 hits | All lose a date on 161. Clip 327 also loses a daily score on 83, 158, 160 or 181 |

Feb 2 and Mar 2 had no original calls. Among the 12 newcomers,
only 187 had been issued. The four returning 5130 queries had
one earlier date. Historical folds with no initial model support
(Jan 23 and 26) are outside the 144 queries. Omitting the direct
agreement test also leaves zero natural survivors from 29 calls.

## Masked schedules

| Rule | Calls / 305 | Hits | Wrong known | New errors | Hidden errors |
|---|---:|---:|---:|---:|---:|
| Original two-day agreement |39|32|0|1|6|
| All deletions |6|3|0|0|3|
| Skip 161 deletion |31|28|0|0|3|
| Same volume by score |6|2|0|0|4|
| Same volume by gap |6|3|0|0|3|

Among 3,860 variants of the 39 masked calls, 26 first failures
lose a date, 33 lose a daily score with unchanged dates and two
lose direct agreement. Of six surviving calls four come from
Feb 3 (three hits) and two from Feb 17 (both wrong). Without
Feb 3 only the two errors remain. Omitting Feb 18 from evaluation
leaves the same six survivors. Neither mask repetitions nor refits
represent independent encounters.

## Definition and replay

Keep the original [#2221](https://github.com/DenisSergeevitch/whales2human/pull/2221)
leader scoring at least .80 in agreement with the all-prior pair
choice. Require two earlier dates with a mean score of at least
.80 for that leader, following [#2145](https://github.com/DenisSergeevitch/whales2human/pull/2145).
In each of 1,789 historical refits compute these scores again. The
same issued label must still qualify. Losing an original confirming
date can be offset by a new qualifying date. All model fits and
pairs remained supported. The script checks the earlier daily
counts and original gate-change counts. Matched quotas use only
original daily calls within date and mask, with no cutoff ties.

Use ../research-id-runoff at 72e6cb5dc and ../research-id-markambiguity
at [4db5d7aeb](https://github.com/alitsvin/whales2human/blob/4db5d7aeb0440b69c4128848975459fa7e67697f/experiments/id-markvote.md).
The [coverage table](id-markcoverage.md) is included here.
As for runoff, place id-pcmfolds-edges.csv,
id-shortlist-decisions.csv and id-frontier-witnesses.csv in
../inputs. Use Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and
scikit-learn 1.7.2.

```sh
PYTHON=python3 sh experiments/id-markdays-run.sh | cmp - experiments/id-markdays-results.txt
git diff --exit-code -- 'experiments/id-markdays-*.csv'
```
