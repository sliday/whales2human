# A prospective gap quota has one informative target day per schedule

Local [plan](id-galleryfuture-plan.md) · [Code](id_galleryfuture.py) · [Every date and mask](id-galleryfuture-support.csv)

**Stop before estimating a cutoff.** With at least two earlier
days of .80 calls and both kept and declined calls in that
history, only one target day in each schedule retained some
but declined other .80 calls. The planned minimum was two per
schedule. There is no replicated comparison of an interior
quota. No forecast or new decisions were computed.

## Historical opportunity

Replay each target mask unchanged on every earlier trainable
day, including days when the omitted label was absent from the
query set. Remove earlier components touching the masked name.
Count calls and survival without using error status. Only after
establishing support, count errors of the original frozen rules.
This differs from #2198's threshold based on past simulated
errors and from choosing a gap cutoff on the current scores.

| Schedule | Ready folds / all | Ready queries | .80 calls / errors | Veto calls / errors | Days with partial retention |
|---|---:|---:|---:|---:|---|
| Natural |4 / 7|57 / 144|29 / 0|24 / 0|Feb 18|
| Masks |6 / 13|120 / 305|20 / 12|6 / 1|Feb 3|

The natural gated sample has no .80 errors to distinguish.
On February 18, one of 16 historical calls had survived against
24 of 27 that day. Dropping that day leaves two natural calls,
both vetoed, and one query with no call. For the only informative
masked fold, omitting 5561 on February 3, two of seven earlier
calls survived against five of 17 on that date.

The February 18 fold omitting 5727 would otherwise contribute
26 of 27 surviving calls. None of its 13 earlier calls survived
the identical-mask veto. Borrowing another mask's retention or
using the current scores would change the proposed task. A
larger series of dates with both retained and declined calls
after the initial history period is needed to test transfer.

## Replay

Run `python3 -IB experiments/id_galleryfuture.py ../inputs` using
the [galleryjack](id-galleryjack.md) inputs and environment.
An optional second argument specifies its decisions CSV in a
separate directory. The recomputation verifies all 449 original
.80 calls and veto decisions. The table gives raw and retained
counts, denominators and errors including all unsupported folds.
