# T02 · Does a faster rhythm persist for a full turn?

**Only one six-start passage accounts for all three strict hits.**
On March 2, 2015, local roles 3, 1, 2, 3, 1, 2 started five-click
series over 6.2234 seconds. Each role shortened its return interval
twice. The last reduction for role 2 was only 10.5 ms.

| Local role | S01 CSV lines | Earlier interval (s) | New interval (s) | Return (s) |
| --- | --- | ---: | ---: | ---: |
| 3 | 565, 569, 572, 575 | 5.4133 | 4.4994 | 2.7903 |
| 1 | 568, 570, 573, 576 | 3.7512 | 3.6670 | 3.5012 |
| 2 | 567, 571, 574, 577 | 4.6277 | 3.8879 | 3.8774 |

The windows beginning at 572, 573 and 574 share starts. Calling each
first voice the leader would assign three leaders to the same run.
All three intervals ending at 572–574 began before line 572. The
order of completions cannot establish who influenced whom.

## Planned test

Following [#307](https://github.com/DenisSergeevitch/whales2human/pull/307)
and [#282](https://github.com/DenisSergeevitch/whales2human/pull/282),
require four consecutive starts A B C A within ten seconds. Each
of the first three roles must have two previous starts within 30 s.
Given a shorter A interval, ask whether B and C also speed up and
A retains at least half the reduction. This is conditional on
observed order, not a forecast of the order itself.
[Plan](../../experiments/tempo-loop-plan.md) at 28efeb5.

Both B and C accelerated in 10 of 38 cases. A retained at least
half the reduction in eight of those ten. At line 408, A slowed
from 3.0719 to 3.6456 s, losing the entire reduction. Line 837
shows why the definition matters. A went from 9.4732 to 1.4804
to 4.3869 s, enough to pass despite slowing on return. The stricter
check requiring no slowing was added after scoring at ae7cc12.

| Date | Hits / opportunities | Mean hits under rotation | Disjoint targets |
| --- | ---: | ---: | ---: |
| March 2 | 8/37 | 6.08 | 6/23 |
| March 19 | 0/1 | 0.20 | 0/1 |

Rotate B and C acceleration labels independently by local role
within recording, preserving their runs and keeping A, its return
and the order fixed. Across 9,999 draws the mean pooled count was
6.28, close to the exact expectation of 6.29 from the product of
the two role rates for each retained A. The planned equal-date
score was **10.81% vs 18.28%** under rotation (upper tail .401).
Removing one date leaves an excess of +5.19 or −20.13 percentage
points. One window carries half the date weight. Disjoint targets
gave 13.04% vs 18.44%. Removing disputed recordings changed nothing.
On 37 cases with earlier labels, substituting each role's preceding
available acceleration gave six hits compared with eight current hits.

**Inconclusive.** Only two dates met the selection rules, below
the required three. Rotations disrupt shared activity. Earlier labels
can also reflect that activity. Neither test establishes transmission,
identity, a shared emotional state or direct reception.

## Coverage and replay

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
Seven reused development dates, one primary tag per date, no fitting.
Of 2,453 starts, 283 lacked three following rows, 2,023 had another
order, three were late, 50 lacked usable history or had tied marks
and 56 had no initial acceleration. Four recordings contributed.
Incomplete annotations cannot establish silence or exclude another
voice. Local labels and near-simultaneous paths need verification.

Run `python3 -I experiments/tempo_loop.py ../sperm-whale-dialogues.csv`
with the pinned dialogue file outside the checkout. Cases list
recording, four CSV lines, B and C acceleration, A retention, hit,
preceding-label hit, disjoint and clean flags. Retention lines show
the three A intervals in seconds and strict status. No manual scoring.
A separate decimal-time role scan matched all 38 windows, individual
flags, prior comparisons, disjoint selections and strict hits.

On independent localized trios, test whether B and C change intervals
that begin after A's cue. Compare against a model of common activity
before attributing any direction to the sequence.
