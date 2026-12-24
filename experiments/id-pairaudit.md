# Gallery weights prioritize damaging exchanges but leave slightly more errors

The [planned comparison](id-pairaudit-plan.md) passes for the structural
queue on both damage measures. At the same review budget it catches
**0.215 more new wrong names and 0.739 more lost hits** than uniform
review in expectation. But restoring an exchanged pair can also undo
an accidental improvement. The structural queue leaves **22.201 total
errors versus 22.103** under uniform review. Acoustic ranking fails
the damage screen. These results do not support claiming better
overall identification accuracy.

## What is being reviewed?

Reuse [#2208](https://github.com/DenisSergeevitch/whales2human/pull/2208)
single exchanges and full refits. Unlike [#1511](id-coincident.md),
both queues give the same priority if the pair's assigned names are
reversed. The score asks how much the pair could matter before fitting.
It never predicts an order or detects which pair actually changed.
The candidate list and ranking are reconstructed before loading the
outcome table. Prior aggregate results on these data were known.

Assume one uniformly random exchange in each training fold. A reviewed
pair is restored perfectly to the original catalogue if it was exchanged.
This is a hypothetical upper limit on correction for that review list.
A real reviewer might have no way to recover the original labels.

| Queue | New wrong names caught / 5.746 | Of which missing / enrolled | Lost hits caught / 8.052 | New hits undone | Prevented errors undone |
|---|---:|---:|---:|---:|---:|
| Uniform | 2.520 | 2.258 / 0.262 | 2.939 | 0.772 | 1.421 |
| Structural | 2.735 | 2.440 / 0.295 | 3.678 | 0.894 | 1.712 |
| Acoustic | 1.965 | 1.919 / 0.045 | 3.151 | 0.750 | 2.050 |

Each original query and exclusion has unit mass, divided evenly across
eligible exchanges. The outcomes are expected counts across 190 missing
and 393 enrolled opportunities. New wrong names include a switch from
one wrong answer to another. A hit becoming a wrong name contributes
to both damage measures. Do not sum those columns.

| After intervention | Missing false | Enrolled wrong | Enrolled hits |
|---|---:|---:|---:|
| No review | 20.214 | 2.981 | 132.911 |
| Uniform | 18.947 | 3.157 | 135.079 |
| Structural | 19.007 | 3.195 | 135.696 |
| Acoustic | 19.942 | 3.338 | 135.312 |
| Restore every exchange | 18 | 4 | 139 |

## Budget and dependencies

The [queue table](id-pairaudit-queues.csv) lists every eligible pair
in each fold. A fold reviews the ceiling of one quarter of its M
pairs (2–37), totaling 84 of 302 fold-specific opportunities across
15 folds. The uniform expectation is the fold budget divided by M.
These are hypothetical review lists, repeatedly using the same 37
training blocks. They do not represent 84 distinct pairs.

Structural priority sums both gallery weights. Each is the reciprocal
product of the name's training day count and its component count on
that day. Every fold has a structural cutoff tie. Fractional selection
averages over uniform tie resolution. Four folds reduce exactly to
uniform review. Across folds, 17 distinct pairs receive positive
structural probability. Cosine distance of the two x9–38 pulse profiles
selects 12 distinct pairs without boundary ties. Both rank high first.

The structural queue's advantages over uniform after excluding each
test day range from 0.128 to 0.229 new wrong names and 0.170 to 0.739
lost hits. Both stay positive after removing any of 144 query blocks
or any of 37 exchanged blocks from the sums, holding weights fixed.
Giving each query block equal weight separately within status yields
1.730 versus 1.607 new wrong names and 1.175 versus 0.876 lost hits
caught. Acoustic ranking catches fewer new wrong names after every
day omission. Reused dates and overlapping masks limit interpretation.
The intervention assumes an error frequency unrelated to either queue.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Use Python 3.11 standard library. In ../inputs place id-pcmfolds-edges.csv
from [#2141](https://github.com/alitsvin/whales2human/tree/a0a91d012083103887596795f7a09ffbc7f5049f/experiments),
id-sharedmarks-anchors.csv from [#2144](https://github.com/alitsvin/whales2human/tree/676467c20b76b8c25db8b325f1bd5dd5f1c78dd2/experiments)
and id-labelswap-decisions.csv from [#2208](https://github.com/alitsvin/whales2human/tree/1165f435907b33c6f0a740868650310c0b4918a8/experiments).
The [script](id_pairaudit.py) checks digests. In the [summary](id-pairaudit-summary.csv)
caught_gained and caught_averted denote accidental gains undone by
restoration. The final three columns give outcomes after review.

```sh
python3 -IB experiments/id_pairaudit.py ../inputs
git diff --exit-code -- experiments/id-pairaudit-*.csv
```

[Post hoc tie sensitivity](id-pairaudit-ties.md) compares shared random priorities with the exact uniform expectation and paired uniform lists.
